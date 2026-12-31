---
name: scientific-research-computing
description: Design, implement, organize, or review pure-Julia scientific computing projects, including 数值模拟, 科研脚本, 物理计算, 论文复现代码, and Julia CairoMakie plotting. Treat files as implementation organization, not namespaces; do not create Julia modules or package ceremony unless the project actually needs an importable reusable package.
---

# Julia Scientific Computing

Optimize for scientific clarity, reproducibility, and numerical correctness. Treat this as application/research code by default, not library design.

## Core rules

1. **Use pure Julia end-to-end.** Put models, discretization, solvers, optimization, statistics, simulation state, diagnostics, scientific transformations, and publication figures (`CairoMakie` via `julia-img plot`) in Julia. Do not introduce `CondaPkg` or Python scripts for new work.
2. **Keep plotting decoupled from numerics.** Plotting scripts read persisted numerical outputs (`.npz`, `.json`, `.csv`, `.jld2`) and apply `FigureStyle.jl`; they must not reimplement the model or solver, and numerical kernels must not depend on `CairoMakie`.
3. **Do not package by reflex.** A paper calculation, parameter sweep, or simulation repository does not need a public package API merely because it has several files.
4. **Files are not modules.** Split `.jl` files for readability without wrapping each file in `module ... end`.
5. **Put computational work in functions.** Avoid long mutable top-level workflows and performance-sensitive global state.
6. **Keep scientific assumptions visible.** Surface units, boundary/initial conditions, tolerances, discretization choices, precision, seeds/RNG handling, and solver options.
7. **Prefer concrete scientific concepts over software frameworks.** Organize around the model, discretization, experiment, objective, diagnostics, or data product rather than `Manager`, `Engine`, or generic base classes.
8. **Current version and modern architecture first.** When updating features or upgrading dependencies (including `QuKit.jl`, `QuantumToolboxAddons.jl`, or upstream Julia packages), target the current library version and clean architecture directly—do **not** add backward-compatibility shims, version branches, or adapters for older libraries, legacy scripts, or historical Beads records.
9. **Prefer GPU where it is likely to help on the workstation.** At the project entry point, choose GPU when CUDA is functional and the workload, required precision, and experience on this host indicate a likely benefit. Compare representative runs if the choice is uncertain. Use CPU when CUDA is unavailable or CPU is likely to perform better. Respect explicit overrides, record the selected device, and pass `:gpu` or `:cpu` to the library. Omitted devices and library `:auto` both select CPU.
10. **Validate the science.** Prefer analytical/reference cases, conservation laws, symmetry/unitarity checks, convergence tests, and deterministic seeds over brittle implementation tests.

## Project shape

Use the lightest structure that keeps the code readable and reproducible:

```text
project/
├── Project.toml
├── Manifest.toml
├── assets/fonts/{times-new-roman,stix}/
├── src/
│   ├── model.jl
│   ├── solve.jl
│   └── diagnostics.jl
├── scripts/
│   ├── FigureStyle.jl
│   ├── run_sweep.jl
│   └── plot_figures.jl
├── data/
├── figs/
└── test/
    └── runtests.jl
```

Split files by scientific responsibility, not to force module boundaries or meet arbitrary line-count targets. Read [project architecture](references/architecture.md) for small vs. multi-experiment layouts.

## Julia practices and naming

Read [Julia guidance](references/julia.md) for function design, structs, multiple dispatch, mutation (`!`), type stability, threading/BLAS discipline, and performance.

Use clear scientific names outside compact mathematical kernels (`residual_norm`, `time_step`, `pressure_field`, `stiffness_matrix`, `boundary_values`, `maximum_iterations`). Local `A`, `b`, `u`, `dt`, `i`, or `j` are appropriate when the surrounding mathematics makes them obvious. Use `!` for mutating functions. Read [naming guidance](references/naming.md) for details.

## Julia plotting boundary

- run plotting via `/usr/local/bin/julia-img plot scripts/plot_*.jl` so the compute `Project.toml` stays lightweight without `CairoMakie`;
- load persisted results (`.npz`, `.json`, `.csv`, `.jld2`) and allow lightweight filtering, aggregation, unit conversion, and reshaping needed for a figure;
- use `FigureStyle.jl` (`Times New Roman` + `STIXGeneral`, `finalize_figure` → vector PDF + 300 DPI PNG) and verify embedded fonts via `pdffonts`;
- do not implement governing equations, optimizers, or solvers inside plotting scripts;
- do not make numerical kernels depend on plotting.

Read [Julia plotting guidance](references/julia-plotting.md) when figures are part of the task.

## Review/refactor workflow

1. identify scientific responsibilities and run entry points;
2. remove accidental module-per-file structure before inventing new abstractions;
3. move hot/top-level computation into functions;
4. separate plotting and experiment I/O from numerical kernels;
5. make hidden numerical assumptions explicit;
6. drop obsolete compatibility shims and adopt current dependency APIs/architectures directly;
7. add or preserve analytical/reference/convergence tests and simplify before generalizing.

Read [review checklist](references/review-checklist.md) before considering a substantial implementation or refactor complete.

## Escalation to a package

If the user's real goal becomes an importable, versioned, reusable library for other Julia projects, stop applying research-project defaults and use the [scientific-package-development](../scientific-package-development/SKILL.md) skill instead. Do not gradually invent a package API inside a research repository without that intent.
