# Julia Package API Design

## Start from user operations

List the stable operations downstream users need before deciding exports or type hierarchies.

A good API often centers on a small number of generic functions:

```julia
problem = Problem(...)
solution = solve(problem; options...)
value = evaluate(solution, query)
assemble!(buffer, operator, state)
```

The exact names should follow the domain.

## Exports and public surface

Export names that users are expected to call frequently and that the package is prepared to support.

Do not export implementation helpers merely to shorten internal qualified names.

A symbol can remain accessible through qualification without becoming part of the recommended user path. Keep documented/public behavior deliberate.

## Constructors and invariants

Constructors should establish valid domain objects. Validate materially invalid configurations near construction or API boundaries rather than allowing errors to surface deep inside numerical kernels.

Avoid constructors that perform surprising expensive simulations or hidden file I/O unless that behavior is central and clearly documented.

## Accessors versus fields

If users need a concept and the internal representation may change, prefer a stable operation/accessor over requiring direct field access.

Direct field access is fine when the field layout is intentionally part of the supported data model and the package is willing to maintain it.

## Generic functions and dispatch

Use a shared generic function when different types implement the same semantic operation.

Good:

```julia
apply!(y, op::FiniteDifferenceOperator, x)
apply!(y, op::SpectralOperator, x)
```

Questionable:

```julia
abstract type AbstractSolver end
```

when the concrete solvers share no stable operation beyond having loops.

## Keyword arguments and options types

Use keyword arguments for small optional behavior that is easy to understand independently.

Use an options struct when:

- many options travel together;
- validation/invariants matter;
- the options are reused across calls;
- the configuration itself is a meaningful domain concept.

Avoid huge unstructured keyword bags that become an accidental configuration language.

## Results

Return ordinary Julia values or a meaningful result type. Do not force users to parse internal logs or mutable manager state to obtain outputs.

Expose diagnostics that are scientifically meaningful and stable enough to support.

## Errors

Document important error conditions at public boundaries. Prefer errors that explain which user-level invariant was violated.

## Interface checklist

Prefer APIs built from:

- domain types with clear invariants;
- a small set of meaningful generic functions;
- constructors that establish valid states;
- mutation-marked operations such as `assemble!` when mutation is part of the contract;
- result types or ordinary Julia values that are easy to inspect and compose.

Avoid exposing:

- helper functions solely because another source file uses them;
- internal storage fields as the only supported access path;
- file names/submodules as part of the user mental model;
- generic `Manager`, `Engine`, `Processor`, or `Handler` abstractions with no domain meaning.

A source file boundary is not an API boundary.

## API evolution (current-version first)

Prioritize the current version and clean modern architecture over backward compatibility. When updating features, upgrading dependencies, or improving a public name, signature, return convention, or semantic:

1. design the cleanest current interface directly without legacy constraints;
2. avoid adding backward-compatibility wrappers, deprecation shims, old aliases, or multi-version branches unless the user explicitly requires an external compatibility guarantee;
3. update known downstream callers, tests, and documentation together to match the new design;
4. remove obsolete compatibility glue rather than accumulating historical layers.

Do not promise stability for private implementation details. Keep private helpers unexported and undocumented as public API.

Prefer accessor functions or clear domain operations over requiring callers to depend directly on internal fields when field layout may change.
