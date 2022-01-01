# VolSurface

Build a local educational FastAPI + React workbench. No market inputs or investment recommendations. Compare SVI, SSVI and lognormal SABR fits on a reproducible noisy Heston chain. Use Python, NumPy and SciPy on CPU.

## Contract and acceptance

* Unit forward and discount factor. Six maturities, 21 log strikes. Integrate the Heston characteristic function, compare quadrature orders and invert call prices in parallel within no-arbitrage bounds. Check ATM analytically, full chain repricing and monotonicity. Apply seeded observation noise in volatility units and optionally hide wings. Preserve noiseless truth for separate evaluation.
* Fit independent raw SVI slices, joint power-law SSVI with positive increasing ATM variances and fixed-beta SABR smiles. Compare residuals on observations and against the full truth. Bound parameters, reject invalid prices or unconverged solutions and show gaps in diagnostics. Check discrete butterfly convexity on actual strikes and calendar total variance at fixed log moneyness. Test both deliberate violations. Show Dupire and forward volatilities only where derivatives are available and meaningful. Test a flat reference.
* React perspective surface with keyboard view controls, model comparison and tabular fallback. Validate bounded integer settings in a loopback API, reject stale revisions and unexpected origins. SQLite holds only settings. Test contention, corruption and interrupted transactions. Check keyboard save, restart, mobile layout and both themes offline.
* Time 30 populated fits, capture host, samples and linear percentiles. Pin runtimes and dependencies. Audit, verify clean Windows online and cached setup under non-ASCII paths and export repeatable source ZIP. Fast target 60 s. macOS shell syntax only until runtime tested.

## Design self-review

A sparse in-sample fit can hide wing instability. Keep the evaluation grid unchanged as observations disappear. Finite-grid checks cannot certify continuous absence of arbitrage. Local volatility is sensitive to time spacing and curvature. References include [Gatheral & Jacquier](https://arxiv.org/abs/1204.0646) and [QuantLib SABR](https://github.com/lballabio/QuantLib/blob/master/ql/termstructures/volatility/sabr.cpp).
