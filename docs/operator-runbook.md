# Operator Runbook

This runbook is for validating the support agent before using it in a customer demo or as an internal onboarding helper.

## Local Smoke Test

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Ask a direct support question:

```bash
support-agent ask "How do I run the Rust gateway tests?"
```

Run the mock GitHub Issues flow:

```bash
support-agent ticket examples/github_issue_ticket.json --json
```

Run the eval set:

```bash
support-agent eval --cases evals/support_cases.jsonl
```

## Expected Signals

- Direct setup questions should mention the relevant smoke-test command.
- Benchmark questions should point users to the smallest benchmark case first.
- Onboarding questions should recommend an order across all three AI infrastructure repos.
- Low-evidence questions should set `escalate` to `true` and ask for the exact repo, command, and error output.

## Demo Script

1. Start with the onboarding question: "I am new to these repos. What order should I try them in?"
2. Ask a setup question for `rust-candle-gateway`.
3. Run the mock ticket flow to show how a GitHub issue payload can enter the same graph.
4. Run `support-agent eval` to show regression coverage.
5. Open the JSON output and point to `intent`, `hits`, `confidence`, `escalate`, and `trace`.

## Common Failure Modes

- Empty or irrelevant answer: update the markdown knowledge base or add an eval case for the missing topic.
- False confidence: tighten the quality gate or require citations from at least one repo-specific source.
- Setup drift: rerun each referenced repo smoke test and update the corresponding knowledge base note.
- Model-backed answers become flaky: keep deterministic mode in CI and test the LLM-backed node separately.

## Productionization Checklist

- Add a web API boundary for support widgets or internal tools.
- Persist ticket metadata, graph traces, citations, and escalation outcomes.
- Add auth and rate limits before exposing the endpoint.
- Separate customer-visible text from operator/debug metadata.
- Track case deflection, escalation rate, groundedness, and repeated documentation gaps.
