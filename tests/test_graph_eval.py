from __future__ import annotations

from langgraph_support_agent.corpus import DEFAULT_CORPUS_DIR
from langgraph_support_agent.cli import format_ticket_question
from langgraph_support_agent.evaluator import load_cases, run_eval
from langgraph_support_agent.graph import run_agent


def test_agent_answers_rust_test_question() -> None:
    result = run_agent("How do I run tests for the Rust Candle gateway?", corpus_dir=DEFAULT_CORPUS_DIR)

    assert result["intent"] == "setup"
    assert not result["escalate"]
    assert "cargo test" in result["answer"]
    assert "cargo check" in result["answer"]


def test_agent_onboarding_path_mentions_all_repos() -> None:
    result = run_agent("I am new to these repos. What order should I try them in?", corpus_dir=DEFAULT_CORPUS_DIR)

    assert result["intent"] == "onboarding"
    assert "sglang-observability-router" in result["answer"]
    assert "flashinfer-kernel-bench" in result["answer"]
    assert "rust-candle-gateway" in result["answer"]


def test_ticket_payload_can_drive_support_flow() -> None:
    question = format_ticket_question(
        {
            "id": "GITHUB-17",
            "source": "github_issues",
            "title": "Run the Rust gateway tests before endpoint changes",
            "labels": ["setup", "rust"],
            "body": "I cloned rust-candle-gateway. Which command should I run before trying the mock endpoint?",
        }
    )
    result = run_agent(question, corpus_dir=DEFAULT_CORPUS_DIR)

    assert result["intent"] == "setup"
    assert not result["escalate"]
    assert "cargo test" in result["answer"]


def test_eval_set_passes() -> None:
    report = run_eval(load_cases("evals/support_cases.jsonl"), corpus_dir=DEFAULT_CORPUS_DIR)

    assert report["total"] == 4
    assert report["passed"] == 4
