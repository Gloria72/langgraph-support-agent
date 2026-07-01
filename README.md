# LangGraph Support Agent

[![CI](https://github.com/Gloria72/langgraph-support-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/Gloria72/langgraph-support-agent/actions/workflows/ci.yml)

A small LangGraph agent for technical support and onboarding across AI infrastructure repos.

It answers setup, debugging, benchmark, and onboarding questions for a few AI infrastructure repos. The first version runs without an API key: LangGraph handles the workflow, local retrieval finds relevant docs, and the answer generator stays template-based so tests are deterministic.

I built it as the customer-facing layer I would want around developer tools: classify the question, retrieve the right repo notes, answer with citations, and escalate when the evidence is thin. The repo stays centered on AI infrastructure, but the workflow is shaped like something a forward-deployed engineer could adapt for onboarding, support, or internal enablement.

## What is here

- A LangGraph workflow with classify, retrieve, answer, onboarding, and quality-gate steps.
- Local markdown knowledge base for:
  - `sglang-observability-router`
  - `flashinfer-kernel-bench`
  - `rust-candle-gateway`
- CLI for asking questions and running a small support evaluation set.
- Mock ticket ingestion for a GitHub Issues-style payload.
- Simple escalation logic when the retrieved evidence is weak.
- GitHub Actions CI.
- A forward-deployed case study and operator runbook.

## Why this project exists

AI infrastructure repos often have enough documentation for experts, but not enough guided context for a new technical user under time pressure. This project treats support as an engineering workflow:

- route the intent before answering;
- retrieve source-backed notes instead of relying on memory;
- return citations and next steps;
- escalate low-confidence cases instead of pretending;
- keep behavior covered by evals.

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

Answer a mock support ticket:

```bash
support-agent ticket examples/github_issue_ticket.json --json
```

Run the eval set:

```bash
support-agent eval --cases evals/support_cases.jsonl
```

## Demo path

1. Ask an onboarding question:

   ```bash
   support-agent ask "I am new to these repos. What order should I try them in?"
   ```

2. Run the mock GitHub Issues flow:

   ```bash
   support-agent ticket examples/github_issue_ticket.json --json
   ```

3. Run the eval set:

   ```bash
   support-agent eval --cases evals/support_cases.jsonl
   ```

The JSON output exposes `intent`, retrieved `hits`, `confidence`, `escalate`, and `trace`, which are the pieces I would use for debugging a customer-facing support flow.

## Docs

- [Forward-deployed case study](docs/forward-deployed-case-study.md)
- [Operator runbook](docs/operator-runbook.md)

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
- The ticket flow is a mock connector, not a live GitHub/Zendesk/Slack integration.
- A useful next step is adding an optional LLM-backed answer node while keeping the same graph state and evals.

## Next things I would add

- A small FastAPI endpoint for support widget integration.
- Optional embedding retrieval over README/source files.
- A larger eval set with escalation-rate and documentation-gap reporting.
- LangSmith or local trace persistence for each graph node and retrieval result.
- Live connectors for GitHub Issues, Slack, Zendesk, or Linear.
