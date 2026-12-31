# Research Computing Review Checklist

## Scientific intent

- The main scientific questions/tasks are obvious from the tree and entry scripts.
- Parameters, units, boundary/initial conditions, tolerances, and solver choices are discoverable.
- Stochastic runs have controlled RNG/seed behavior when reproducibility matters.

## Julia structure

- Numerical work is inside functions rather than long performance-sensitive top-level code.
- File boundaries follow useful scientific concepts.
- Files are not wrapped in modules merely because they exist.
- No generic framework or abstract hierarchy exists without a stable semantic need.
- Domain structs represent meaningful data/state rather than software management roles.
- Code targets current dependency versions and modern architecture directly, without backward-compatibility shims for older libraries, legacy scripts, or historical Beads records.
- Project runners prefer GPU where a functional CUDA backend is expected to help on this host. Check CPU fallback, explicit overrides, actual device reporting, and numerical agreement. Use a representative end-to-end comparison when performance evidence is inconclusive.
- Threaded hot kernels avoid captured-variable `Core.Box` allocations (verified with `@allocated`) and cap `--threads` at physical core count rather than SMT logical threads.

## Data flow

- Numerical kernels receive explicit data/options and return results.
- CLI parsing, file paths, persistence, and plotting are outside core kernels.
- Plotting scripts (`julia-img plot` + `FigureStyle.jl`) only read persisted results and never reimplement the numerical model or solver.
- Built vector PDFs embed only `TimesNewRoman*` + `STIXGeneral*` (zero `NewCMMath` via `pdffonts`).

## Reproducibility

- The Julia project environment is explicit.
- A manifest/version/provenance strategy matches the reproducibility needs.
- Result files contain enough metadata to identify the run.

## Numerical validation

- Important invariants or analytical/reference cases are tested when available.
- Convergence and tolerance behavior are checked where relevant.
- Precision and normalization assumptions are intentional.

## Readability

- Names are semantic outside compact mathematical kernels.
- A new contributor can find model, discretization, solver/optimizer, diagnostics, and run entry points quickly.
- Code is split for comprehension/testing rather than arbitrary line-count quotas.
