# Julia Package Review Checklist

## Public surface

- The main user operations are obvious without reading internal files.
- Exports/public names are deliberate rather than a dump of helpers.
- Public types/functions have domain meaning and documentation.
- Normal users do not need private fields or internal namespaces.

## Package structure

- `src/PackageName.jl` owns the top-level package module.
- Implementation files are included into that module by default.
- Submodules exist only for real namespace/API boundaries.
- Examples, benchmarks, docs, and experiments do not leak into core dependencies.

## Julia design

- Multiple dispatch represents real semantic variation.
- Abstract types are justified by an extension/interface need.
- Structs model domain data/state/invariants rather than management plumbing.
- Mutating methods use `!` and have clear semantics.
- Type restrictions are no narrower than the supported algorithm requires.

## API evolution

- Changes target the current version and cleanest modern architecture rather than preserving legacy designs.
- No unnecessary backward-compatibility wrappers, deprecation shims, or dead aliases were introduced.
- Affected callers, tests, and docs are updated together with the new API.

## Dependencies

- Mandatory dependencies match the package's core promise.
- Optional ecosystems are isolated when practical.
- GPU-accelerated kernels isolate `CUDA` via `[weakdeps]`/`[extensions]` and default `:auto` to GPU when the CUDA extension is active, `CUDA.functional()` is true, and GPU delivers a verified net speedup (falling back cleanly to CPU otherwise).
- Core kernels do not depend on plotting, CLI, repository-relative paths, or experiment files.

## Testing

Use `test/runtests.jl` as the package test entry point.

Test:

- public constructors and core operations;
- documented error conditions;
- numerical invariants/reference cases;
- type-generic behavior where promised;
- mutation semantics for `!` functions;
- extension points or optional integrations when supported;
- regressions for previously fixed bugs.

Avoid tests that merely encode internal file organization or private helper call sequences.

## Readability

- A contributor can find the public API, core types, algorithms, and extension points quickly.
- Module nesting is simpler than a module-per-file design.
- Code is split for cohesion/testing/dependency isolation rather than line-count quotas.

## Review/refactor workflow

When reviewing an existing Julia package:

1. identify the current public surface and target the cleanest modern design;
2. distinguish public API from accidental exports/internal namespaces;
3. flatten module-per-file structure when it adds no real namespace value;
4. simplify type hierarchies, manager objects, and obsolete compatibility wrappers that do not represent current domain semantics;
5. keep numerical kernels independent of CLI, repository-relative paths, and plotting;
6. minimize mandatory dependencies and isolate optional integrations;
7. update directly to the current version/API and migrate callers, tests, and docs together instead of retaining legacy shims;
8. test from the downstream user's perspective.

Do not enforce arbitrary file/function line-count limits. Split implementation when cohesion, navigation, testing, or dependency isolation improves.

## Documentation and examples

Document public types and functions. Examples should show the intended user path through the API rather than internal modules or private helpers.

Keep examples runnable and close to real use. Do not turn experimental paper workflows into the core API; place them under examples or separate research projects when appropriate.
