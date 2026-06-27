# LangGraph Support Agent

[![CI](https://github.com/Gloria72/langgraph-support-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/Gloria72/langgraph-support-agent/actions/workflows/ci.yml)

A small technical support agent built with LangGraph.

It answers setup, debugging, benchmark, and onboarding questions for a few AI infrastructure repos. The first version runs without an API key: LangGraph handles the workflow, local retrieval finds relevant docs, and the answer generator stays template-based so tests are deterministic.

I built it as a small version of the support flow I would want for technical users: classify the question, retrieve the right repo notes, answer with citations, and escalate when the evidence is thin.

## What is here

- A LangGraph workflow with classify, retrieve, answer, onboarding, and quality-gate steps.
- Local markdown knowledge base for:
  - `sglang-observability-router`
  - `flashinfer-kernel-bench`
  - `rust-candle-gateway`
- CLI for asking questions and running a small support evaluation set.
- Simple escalation logic when the retrieved evidence is weak.
- GitHub Actions CI.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Ask a question:

```bash
support-agent ask "How do I run the Rust gateway tests?"
```

Run the eval set:

```bash
support-agent eval --cases evals/support_cases.jsonl
```

## LangSmith

If you want LangSmith traces, set the usual environment variables before running the CLI:

```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY="..."
export LANGSMITH_PROJECT="langgraph-support-agent"
```

The agent does not require LangSmith to run locally.

## Current status

- The retriever is local and lightweight, not an embedding model yet.
- The answer step is deterministic so CI can test it without model credentials.
- A useful next step is adding an optional LLM-backed answer node while keeping the same graph state and evals.

## Next things I would add

- LangSmith traces for each graph node and retrieval result.
- A small FastAPI endpoint for support widget integration.
- Optional embedding retrieval over README/source files.
- A larger eval set with escalation-rate and documentation-gap reporting.
