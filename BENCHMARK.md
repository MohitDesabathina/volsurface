# Local benchmark

Run .venv/Scripts/python.exe scripts/measure.py with OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. 30 seeds, 126 prices, 102 observations, 13 optimizations per run including the shared fit, diagnostics and held-out comparison. Linear p50/p95/p99 in ms were 307.13 / 479.72 / 553.16. See docs/raw.json. Excludes server and UI.

The measurement script overwrites the [committed sample](docs/raw.json). Run it in a separate working copy to preserve the original measurements for comparison.
