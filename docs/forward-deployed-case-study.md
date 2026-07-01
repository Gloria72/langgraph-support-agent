# Forward-Deployed Case Study

This repo is framed around a common customer-facing problem for AI infrastructure products: technical users have docs, examples, and benchmark scripts, but they still get blocked by setup order, missing context, and uncertainty about which failure belongs to which component.

## Scenario

A small AI infrastructure team supports three developer-facing repos:

- `sglang-observability-router`: OpenAI-compatible routing and latency reports.
- `flashinfer-kernel-bench`: correctness-first attention and sampling benchmarks.
- `rust-candle-gateway`: a Rust inference gateway with health checks and metrics.

The customer-facing goal is not to replace engineers. The goal is to deflect repetitive setup questions, route ambiguous issues to the right repo, and escalate when the retrieved evidence is thin.

## Workflow

1. A user asks a question or submits a support ticket.
2. The agent classifies intent: setup, debug, benchmark, onboarding, or concept.
3. A local retriever finds matching project notes and returns source paths.
4. The answer node writes a grounded response with citations.
5. The quality gate checks confidence and marks low-evidence cases for escalation.
6. Eval cases keep the workflow stable as docs and repos change.

## What is implemented

- LangGraph state machine for classify, retrieve, answer, onboarding, and quality gate.
- CLI support for direct questions with `support-agent ask`.
- Mock ticket ingestion with `support-agent ticket examples/github_issue_ticket.json`.
- Local markdown knowledge base for three AI infrastructure repos.
- Deterministic answer generation so CI can run without model credentials.
- Eval set for support/onboarding behavior.

## What this demonstrates

- Translating a messy support/onboarding workflow into a concrete agent graph.
- Keeping the first version deterministic and testable before adding model variance.
- Treating docs, evals, escalation, and operator experience as part of the product.
- Preserving an AI infrastructure center of gravity while adding a customer-facing delivery layer.

## Extension path

The next production-shaped steps would be:

- Add a FastAPI endpoint for a support widget or internal tool.
- Replace the local lexical retriever with embedding retrieval while keeping citation checks.
- Store graph traces and retrieval hits in LangSmith or a local trace table.
- Add connectors for GitHub Issues, Slack, Zendesk, or Linear.
- Report groundedness, escalation rate, and recurring documentation gaps.
