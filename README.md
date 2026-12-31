# VolSurface

Fit volatility smiles to a synthetic Heston grid. Withhold the outer strikes and compare their errors with the errors on fitted strikes to see how well the curve extrapolates.

[Implementation](engine.py) · [Tests](tests/test_engine.py) · [Specification](SPEC.md) · [Screenshot](docs/light.png) · [CI runs](https://github.com/MohitDesabathina/volsurface/actions/workflows/ci.yml)

[Regression test](https://github.com/MohitDesabathina/volsurface/blob/cd466b187bfb959f86f2b39fb6d544a9f8994f52/tests/test_engine.py#L10) · Price calls at 20% volatility and check that inversion recovers the input across the grid.

> **Project history.** Published on GitHub in December 2026. The commit history includes reconstructed milestones. [Development notes](STATUS.md) explain the dates and the scope of the tests.

Wing validation separates RMSE on retained strikes from RMSE on omitted wings, both
against the synthetic Heston grid. Zero trimming gives no withheld score. The signed
worst error is fitted minus reference IV. Inspect flagged maturities and strike ranges
for negative convexity, decreasing total variance and call slope violations. Slopes use
actual strike spacing. No guarantee is made between grid points or on market data.

## Local installation

On Windows x64 run setup.bat online then run.bat. Open http://127.0.0.1:8815/ and stop with Ctrl+C. Run verify.bat fast or verify.bat full. For macOS use sh setup.sh online, sh run.sh and sh verify.sh full. Both macOS targets are unverified and depend on compatible wheels. Full checks require Chrome for the DevTools pipe. Node 24.22.3 and the browser build dependencies are installed locally by setup.

For offline setup copy .tools/cache/runtime and .tools/cache/wheels, the Node distribution archive in .tools and .tools/npm/_cacache from a verified installation on the same platform into matching paths in a fresh extraction and pass offline to setup. Setup verifies the archive before extraction, builds a virtual environment and installs from a hash-locked wheel cache. Run the PowerShell 7 release script from the project directory with -Online -StageBase followed by a short existing staging path for clean source checks. It retains fresh installations, stage logs and hashes under .runtime.

Only save synthetic settings. Settings live in .runtime/scenario.db. Keep the loopback server private. Anyone with local access can modify settings. If a save conflicts, reload before retrying. Preserve a damaged settings file and use a fresh directory for recovery.

## Experiment

Calculate or save a seed, standard deviation in volatility basis points and number of quotes hidden at each edge. Switch models and rotate the orthographic 3D mesh. Expand the table for exact fitted values. Prices come from normalized Fourier inversion with mean reversion 1.8, long variance .04, initial variance .05, correlation −.65 and vol of variance .35. Noise is applied after IV inversion. No market data.

Raw SVI has a small parameter penalty (0.001 times displacement in the least-squares residual). SSVI shares correlation and power-law shape across maturities. SABR fixes beta at one. Inspect strike convexity and total variance before interpreting the finite-difference Dupire output. The last column uses variance differences to the next quoted expiry.
