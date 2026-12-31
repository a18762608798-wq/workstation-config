---
name: paper-figure-layout
description: Professional LaTeX figure and table positioning. Handle float placement, subfigure/subtable layouts, side-by-side arrangements, and cross-column figures. Does NOT adjust sizes, widths, or scaling.
---

# LaTeX Figure and Table Layout

Guidance for positioning figures and tables in LaTeX documents: float placement, subfigure/subtable arrangements, side-by-side layouts, and cross-column positioning.

**Scope boundary**: Does NOT modify sizes, column widths, scaling, or table typography (only positioning and float arrangement).

## Position Specifiers

| Parameter | Meaning | Priority |
|-----------|---------|----------|
| `[h]` | Here (exact location) | Highest |
| `[t]` | Top of page | Medium |
| `[b]` | Bottom of page | Medium |
| `[p]` | Separate float page | Lowest |
| `[!]` | Override LaTeX defaults | - |

Default to `\begin{figure}[htbp]`; use `\begin{figure}[!htbp]` for important floats to force LaTeX to respect the preferred order. Avoid standalone `[h]`, which often causes floats to drift.

## Quick Decision Table

| Request / Issue | Approach | Reference |
|-----------------|----------|-----------|
| Figure drifts to end / next page | Change `[h]` to `[htbp]` or `[!htbp]` | [Float Positioning](references/float-positioning.md) |
| Figure takes entire page alone | Remove `p` (`[htb]`) or adjust placement/flow | [Float Positioning](references/float-positioning.md) |
| Figure far from text reference | Move near reference, use `[!htbp]`, or add `\FloatBarrier` | [Float Positioning](references/float-positioning.md) |
| 2 side-by-side or 2x2 grid subfigures | Use `subfigure` (`subcaption`) with `\hfill` / `\\` | [Subfigure Layout](references/subfigure-layout.md) |
| Figure + table side by side | Use `minipage` or `\subcaptionbox` | [Subfigure Layout](references/subfigure-layout.md) |
| Subfigures / captions misaligned | Add `[t]`/`[b]`/`[c]` alignment, `\centering`, and width | [Subfigure Layout](references/subfigure-layout.md) |
| Wide figure or table spans both columns | Use `figure*` or `table*` | [Float Positioning](references/float-positioning.md) |

## Best Practices

1. Use `[htbp]` by default to balance flexibility and source order.
2. Use `[!htbp]` for important floats that must stay near their discussion.
3. Place floats near their first text reference in source order.
4. Use `booktabs` for tables (formatting itself is outside this skill).
5. Prefer `subcaption` over legacy `subfig` for subfigures/subtables.
6. Use `\FloatBarrier` from `placeins` when floats must not cross section boundaries.

## Required Packages

```latex
\usepackage{subcaption}  % For subfigure/subtable
\usepackage{booktabs}    % For professional tables (not positioning)
\usepackage{placeins}    % For \FloatBarrier
```

## References

- Float algorithm, specifiers, `placeins`/`flafter`, cross-column `figure*`/`table*`, troubleshooting: [Float Positioning Guide](references/float-positioning.md)
- `subcaption` vs `subfig`, 2-up/grid/row subfigures, subtables, `minipage`/`subcaptionbox` figure+table, alignment fixes: [Subfigure and Subtable Layout Guide](references/subfigure-layout.md)
