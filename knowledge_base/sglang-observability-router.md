# sglang-observability-router

Small OpenAI-compatible proxy for running SGLang serving experiments without losing track of routes, latency, and request shape.

## Install and test

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Start mock gateway

```bash
python -m sglang_observability_router.server \
  --host 127.0.0.1 \
  --port 8088 \
  --short-backend mock://short \
  --long-backend mock://long \
  --json-backend mock://json
```

## Run benchmark

```bash
python -m sglang_observability_router.benchmark \
  --url http://127.0.0.1:8088/v1/chat/completions \
  --requests 24 \
  --concurrency 4 \
  --out reports/sglang-gateway
```

## Common issues

- `Operation not permitted` when connecting to localhost can happen in restricted environments. Run the server and benchmark in a normal terminal or grant local network permissions.
- The current first-token metric is first byte timing, not parsed SSE token TTFT.
- Real SGLang usage requires running an OpenAI-compatible SGLang server separately and pointing backend URLs at it.

## Routing

- JSON-mode requests route to `json`.
- Long prompts route to `long`.
- Other requests route to `short`.

