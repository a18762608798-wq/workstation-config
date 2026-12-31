# Julia Package Architecture

## Contents

- Standard shape
- Main module
- Files versus submodules
- Dependency direction
- Extensions and optional dependencies
- Examples and experiments
- Growth signals
- Anti-patterns

## Standard shape

```text
MyPackage.jl/
├── Project.toml
├── src/
│   ├── MyPackage.jl
│   ├── types.jl
│   ├── model.jl
│   ├── operators.jl
│   └── solve.jl
├── test/
│   └── runtests.jl
├── ext/                        # optional package extensions
├── docs/                       # optional
├── examples/                   # optional
└── benchmark/                  # optional
```

Only create optional directories when the package needs them.

## Main module

The main source file owns the package namespace:

```julia
module MyPackage

using LinearAlgebra

export Problem, Solution, solve, assemble!

include("types.jl")
include("model.jl")
include("operators.jl")
include("solve.jl")

end
```

Keep this file focused on package composition: imports, public declarations, includes, and small initialization logic.

## Files versus submodules

Implementation files normally share the package namespace.

Prefer:

```text
src/MyPackage.jl
src/types.jl
src/operators.jl
src/solve.jl
```

with plain included definitions.

Create a submodule when a qualified namespace is a deliberate user/developer concept, not because a file exists.

Good submodule signals:

- independently meaningful API that users intentionally access through a qualified namespace;
- substantial independently extensible subsystem;
- unavoidable structural name conflicts;
- package extension integration;
- separate loading/ownership semantics that materially improve design.

Bad submodule signals:

- one submodule per file;
- one submodule per generic software layer;
- splitting only to satisfy a size quota;
- translating Python package directories or Java namespaces mechanically into Julia modules.

## Dependency direction

A simple package flow is:

```text
downstream caller
  -> public generic functions/types
  -> package implementation
  -> mandatory dependencies
```

Optional integrations should attach at the edge rather than forcing their dependency stacks into the core.

Do not let core numerical code depend on:

- CLI parsing;
- experiment-relative filesystem layout;
- plotting code;
- examples or benchmarks;
- mutable global registries unless the package domain truly requires them.

## Extensions and optional dependencies

Use package extensions when optional functionality should activate only when another package is present.

Use weak/optional dependencies where appropriate. Keep extension-specific imports and methods outside the core loading path. Plotting, file formats, and GPU stacks should be mandatory only when central to the package promise.

Do not make Python a runtime dependency merely for plotting. Package examples may write result data that external Python scripts visualize, but Julia library functionality should stand on its own unless cross-language integration is explicitly part of the product.

Keep extension code localized and avoid duplicating the package's core algorithm there. The extension should normally provide integration methods/adapters for an optional ecosystem.

For GPU/CUDA extensions: keep `CUDA` as a weak dependency (`[weakdeps]` + `[extensions]`) so CPU-only environments still load cleanly, but expose a clear device selector (such as `device = :auto | :gpu | :cpu`) on accelerated kernels. When GPU execution yields a verified net speedup (above transfer/launch overhead), `:auto` should detect whether the CUDA extension is loaded and `CUDA.functional()` is true to prefer GPU by default, falling back cleanly to CPU otherwise—do not force `:cpu` as the default solely for portability.

## Examples and experiments

Examples demonstrate API usage. They should consume the public API as a user would.

Research workflows, parameter sweeps, paper figures, and large experiment-specific configurations should not dictate the package's core API. Keep their lifecycle outside the package core, for example in `experiments/`, `examples/`, or a separate experiment/application environment.

## Growth signals

Refactor when:

- users need internal modules or fields to perform common tasks;
- exports have grown into an accidental dump of helpers;
- optional integrations inflate startup/dependency cost for all users;
- a type hierarchy exists but dispatch does not use it meaningfully;
- module nesting mostly mirrors source filenames;
- public and private behavior are hard to distinguish;
- obsolete compatibility shims or legacy aliases clutter the API.

Do not refactor solely because a file crossed an arbitrary line count.

## Anti-patterns

### Module-per-file

Avoid a tree of `Types`, `Model`, `Solver`, `Diagnostics` submodules with repeated imports and re-exports when all concepts belong to one package API.

When refactoring module-per-file code, flatten definitions directly into the package module and update callers/tests—do not retain legacy compatibility wrappers unless explicitly requested by the user.

### Export everything

Do not make every helper public for convenience. Keep the supported user surface deliberate.

### Manager architecture

Avoid a giant mutable object that owns I/O, configuration, numerical state, solver execution, plotting, and persistence.

### Experiment paths in a library

A package should not assume a repository-relative run directory, writable installation directory, or paper-specific output location.
