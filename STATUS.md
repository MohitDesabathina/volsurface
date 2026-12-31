# Development notes

GitHub records December 30, 2026 (UTC) as the creation date of this repository. Earlier commit dates include reconstructed milestones and cannot establish the original development timeline.

OpenAI Codex assisted with documentation and CI configuration. See the [workflow](.github/workflows/ci.yml) for the checks it runs and [GitHub Actions](https://github.com/MohitDesabathina/volsurface/actions/workflows/ci.yml) for results by commit. The [benchmark notes](BENCHMARK.md) describe the available measurements.

## Historical log

The entries below retain the original build notes. Pending tasks, local paths and packaging results reflect those runs. Some referenced files are outside this repository. Follow the [README](README.md) for current instructions.

# 15 · Building

Read approval row and portfolio. Checked for an existing project and completed the design self-review. Reusing platform tooling with isolated caches.

## Integrated checks

verify.bat full exited 0 with 9 tests, including API validation, numerical invariants, settings corruption, contention and interrupted transactions. Chrome launched the real app twice and confirmed persisted keyboard edits. Inspected light desktop and dark mobile views from browser-481umfqw. scripts/audit.py and npm audit reported zero findings. Retain the Starlette deprecation warning for the test client. First measurement exited 1 on raw SVI convergence after eight tests passed. Added weak regularization and Jacobian scaling. Identical 30-seed rerun and eight tests exited 0.

## Next action

Run scripts/release.ps1 -Online -StageBase ../../.. and compare the extracted copies. Hold for independent review.
