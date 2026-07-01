from __future__ import annotations

from pathlib import Path
from typing import Literal

from langgraph.graph import END, START, StateGraph

from .corpus import DEFAULT_CORPUS_DIR
from .models import Hit, Intent, SupportState
from .retriever import LocalRetriever


def build_agent():
    graph = StateGraph(SupportState)
    graph.add_node("classify", classify_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("answer", answer_node)
    graph.add_node("onboarding", onboarding_node)
    graph.add_node("quality_gate", quality_gate_node)
    graph.add_edge(START, "classify")
    graph.add_edge("classify", "retrieve")
    graph.add_conditional_edges("retrieve", route_after_retrieve, {"onboarding": "onboarding", "answer": "answer"})
    graph.add_edge("onboarding", "quality_gate")
    graph.add_edge("answer", "quality_gate")
    graph.add_edge("quality_gate", END)
    return graph.compile()


def run_agent(question: str, *, corpus_dir: str | Path = DEFAULT_CORPUS_DIR) -> SupportState:
    app = build_agent()
    return app.invoke({"question": question, "corpus_dir": str(corpus_dir), "trace": []})


def classify_node(state: SupportState) -> SupportState:
    question = state["question"].lower()
    intent: Intent = "concept"
    if any(term in question for term in ["install", "run", "start", "test", "setup"]):
        intent = "setup"
    if any(term in question for term in ["benchmark", "latency", "p95", "numpy", "cuda", "flashinfer"]):
        intent = "benchmark"
    if any(term in question for term in ["error", "cannot", "fail", "debug", "permission", "localhost"]):
        intent = "debug"
    onboarding_terms = ["new to these repos", "onboard", "what order", "which order", "try them"]
    if any(term in question for term in onboarding_terms):
        intent = "onboarding"
    return {"intent": intent, "trace": [*state.get("trace", []), f"classify:{intent}"]}


def retrieve_node(state: SupportState) -> SupportState:
    retriever = LocalRetriever.from_corpus(state.get("corpus_dir", str(DEFAULT_CORPUS_DIR)))
    hits = retriever.search(state["question"], k=4)
    serialized = [serialize_hit(hit) for hit in hits]
    return {"hits": serialized, "trace": [*state.get("trace", []), f"retrieve:{len(serialized)}"]}


def route_after_retrieve(state: SupportState) -> Literal["onboarding", "answer"]:
    return "onboarding" if state.get("intent") == "onboarding" else "answer"


def answer_node(state: SupportState) -> SupportState:
    hits = state.get("hits", [])
    if not hits:
        return {
            "answer": "I could not find enough matching project documentation to answer this confidently.",
            "confidence": 0.0,
            "trace": [*state.get("trace", []), "answer:no_hits"],
        }

    bullets = []
    for hit in hits[:3]:
        excerpt = compact_excerpt(str(hit["text"]))
        bullets.append(f"- From `{hit['repo']}`: {excerpt}")

    answer = "\n".join(
        [
            f"Intent: `{state.get('intent', 'concept')}`",
            "",
            "Relevant notes:",
            *bullets,
            "",
            "Suggested next step:",
            next_step_for_intent(state.get("intent", "concept")),
        ]
    )
    confidence = min(1.0, float(hits[0]["score"]) / 3.0)
    return {"answer": answer, "confidence": round(confidence, 3), "trace": [*state.get("trace", []), "answer"]}


def onboarding_node(state: SupportState) -> SupportState:
    answer = "\n".join(
        [
            "Suggested onboarding order:",
            "",
            "1. `sglang-observability-router`: start with the mock gateway and benchmark so the support flow has an HTTP service example.",
            "2. `flashinfer-kernel-bench`: run the NumPy benchmark next to understand the benchmark report shape before using CUDA.",
            "3. `rust-candle-gateway`: run `cargo test` and `cargo check`, then try the mock completion endpoint.",
            "",
            "After those pass, capture one support question from each repo and add it to `evals/support_cases.jsonl`.",
        ]
    )
    return {"answer": answer, "confidence": 0.9, "trace": [*state.get("trace", []), "onboarding"]}


def quality_gate_node(state: SupportState) -> SupportState:
    confidence = float(state.get("confidence", 0.0))
    answer = state.get("answer", "")
    escalate = confidence < 0.25
    if escalate:
        answer += "\n\nEscalation: the retrieved evidence is weak. Ask for the exact repo, command, and error output."
    return {"answer": answer, "escalate": escalate, "trace": [*state.get("trace", []), f"quality:{confidence:.2f}"]}


def serialize_hit(hit: Hit) -> dict[str, object]:
    return {
        "repo": hit.chunk.repo,
        "path": hit.chunk.path,
        "title": hit.chunk.title,
        "text": hit.chunk.text,
        "index": hit.chunk.index,
        "score": hit.score,
    }


def compact_excerpt(text: str, *, max_len: int = 280) -> str:
    one_line = " ".join(text.split())
    if len(one_line) <= max_len:
        return one_line
    return one_line[: max_len - 3].rstrip() + "..."


def next_step_for_intent(intent: str) -> str:
    if intent == "setup":
        return "Run the documented install/test command first, then paste the exact failing command if it breaks."
    if intent == "debug":
        return "Confirm the service is running, include the full error output, and check whether local network permissions are blocking localhost."
    if intent == "benchmark":
        return "Start with the smallest benchmark case, save the generated JSON/Markdown report, then scale shape or backend."
    return "Open the referenced repo README and run the smallest smoke path before changing code."
