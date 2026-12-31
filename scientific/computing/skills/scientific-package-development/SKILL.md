---
name: scientific-package-development
description: Design, implement, review, refactor, or prepare reusable Julia packages and internal or registered libraries for downstream using/import. Cover public APIs, exports, dispatch, module structure, tests, docs, and extensions, prioritizing the current version and clean modern architecture over backward compatibility. Exclude one-off simulations and research applications unless they are being turned into reusable libraries.
---

# Julia Package Development

Build a reusable Julia library around the clean scientific operations its downstream users need today.

## Structure and dependencies

- Define one top-level module in `src/PackageName.jl`. Include implementation files in that namespace by default.
- Use a submodule for a genuine qualified API, independently extensible subsystem, structural name conflict, or extension/loading boundary. Split files for cohesion, navigation, testing, or dependency isolation.
- Keep CLI, repository-relative paths, plotting, and active research workflows outside core kernels. Limit mandatory dependencies to the package's core purpose and isolate optional ecosystems (e.g., `CUDA`, plotting) through package extensions (`[weakdeps]`/`[extensions]`).
- For GPU-capable operations that provide a verified net speedup, expose an explicit device option (e.g., `device = :auto | :gpu | :cpu`) where `:auto` prefers the active CUDA extension when `CUDA.functional()` is true and falls back cleanly to CPU otherwise, rather than hard-defaulting to CPU.
- When arranging files, choosing module boundaries, or adding integrations, read [package architecture](references/architecture.md) for the package tree, entry module, dependency direction, and experiment layouts.

## Public interface and evolution

- Use clear domain types, valid constructors, and a small set of generic functions. Keep private fields and internal namespaces out of normal user workflows.
- Use functions and multiple dispatch for semantic variation. Add abstract types only for a real shared interface or extension point. Use `!` for mutation and keep supported numeric arguments generic.
- **Current version and modern architecture first**: when updating features, dependencies, or APIs, adopt the cleanest current design directly and update affected downstream callers, tests, and docs together. Do **not** keep backward-compatibility wrappers, deprecation shims, legacy aliases, or version branches for older releases unless the user explicitly asks for a compatibility guarantee.
- Read [public API design](references/api-design.md) when shaping exports, constructors, accessors, results, or API changes. Refer to [Julia library idioms](references/julia.md) for dispatch, typing, imports, and performance, and [naming](references/naming.md) when choosing public names.

## Tests, docs, and review

- Test from `test/runtests.jl` through current public operations. Cover scientific invariants, documented errors, and supported extensions.
- Document public types and functions. Keep runnable examples on the intended user path.
- Read the [review checklist](references/review-checklist.md) before completing a package change. It covers refactoring, testing, and documentation in detail.

For paper computations, parameter sweeps, and one-off scientific studies, use [scientific-research-computing](../scientific-research-computing/SKILL.md).
