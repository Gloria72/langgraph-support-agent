# rust-candle-gateway

Small Rust HTTP gateway shaped like an inference service.

## Run

```bash
cargo run -- --host 127.0.0.1 --port 8090
```

## Request

```bash
curl -s http://127.0.0.1:8090/v1/completions \
  -H 'content-type: application/json' \
  -d '{"prompt":"Explain KV cache in one sentence","max_tokens":32}'
```

## Metrics

```bash
curl -s http://127.0.0.1:8090/metrics
```

## Test

```bash
cargo test
cargo check
```

## Current status

- The default engine is mock-based.
- The repo does not include model weights or a tokenizer.
- The `InferenceEngine` trait is the extension point for a future Candle-backed engine.

## Existing tests

Unit tests cover mock engine token limits, rough token counting, metrics rendering, HTTP method/path parsing, JSON field extraction, and JSON response escaping.

