# flashinfer-kernel-bench

Small benchmark harness for attention and sampling code paths used in LLM decoding.

## Install and test

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Run local benchmark

```bash
python -m flashinfer_kernel_bench.benchmark \
  --backend numpy \
  --cases tiny,small \
  --out reports/flashinfer-bench
```

## Torch backend

```bash
python -m flashinfer_kernel_bench.benchmark \
  --backend torch \
  --cases tiny,small \
  --out reports/torch-bench
```

## FlashInfer path

On a CUDA machine, install FlashInfer and run:

```bash
python -m flashinfer_kernel_bench.benchmark \
  --backend flashinfer-auto \
  --cases tiny,small,medium \
  --out reports/flashinfer-gpu
```

## Notes

- NumPy is the reference backend.
- Correctness is measured as max absolute error versus NumPy.
- `flashinfer-auto` currently records whether FlashInfer is installed and falls back to NumPy.
- Useful follow-up metadata: hardware, CUDA version, dtype, warmup runs, and package versions.

