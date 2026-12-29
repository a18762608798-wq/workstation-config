# Julia Plotting Boundary (`CairoMakie` + `julia-img plot`)

## Separation of concerns

Compute scripts and plotting scripts belong to separate stages, even though both are written in Julia:

- **Compute (`julia --project=<root>`)** produces explicit persisted results (`.npz`, `.json`, `.csv`, `.jld2`) without importing `CairoMakie`.
- **Plotting (`julia-img plot scripts/plot_*.jl`)** loads persisted outputs, applies `FigureStyle.jl`, and writes vector `.pdf` + 300 DPI `.png` via `finalize_figure`.

Keeping plotting outside the compute `Project.toml` avoids compiling Makie/Cairo in numerical environments and eliminates cold-start TTFP via the workstation precompiled `plot` sysimage.

## Standard pattern

```julia
using CairoMakie, Colors, LaTeXStrings, NPZ
include(joinpath(@__DIR__, "FigureStyle.jl"))
using .FigureStyle

w_pt = 466.0
fs = font_pt_for(w_pt, PRINT_COL_PT)
set_figure_style!(fontsize = fs)

fig = Figure(size = (w_pt, 320.0))
ax = Axis(fig[1, 1]; xlabel = L"s", ylabel = L"E")
# plot from persisted data ...
finalize_figure(fig, joinpath(@__DIR__, "..", "figs", "fig1"))
```

## Practical Makie / MathTeXEngine guardrails

1. **Fonts**: Always call `set_figure_style!(fontsize = fs)` (which binds local `Times New Roman` + `STIXGeneral` + `STIXNonUniIta` and overrides `MathTeXEngine._default_fonts[:math]`). Audit built PDFs with `pdffonts` to confirm zero `NewCMMath` leakage.
2. **Unsupported macros**: `MathTeXEngine 0.6` does not implement `\widehat` or `\widetilde` — use `\hat` and `\tilde`. Never put Chinese or plain words with spaces directly inside bare `$...$`; use Makie `rich(L"...", " (ms)")` for mixed math + text.
3. **Errorbar caps**: Keep global `Scatter.strokewidth = 0.0` (already set in `FigureStyle.jl`) because Makie draws `errorbars!` whisker caps via `scatter!`; set `strokewidth` / `strokecolor` explicitly on data `scatter!` calls.
4. **Colorbar Float32 endpoints**: When `heatmap!` sets `colorrange = (lo, hi)`, Makie stores it as `Vec2f`. Pass `ticks = (Float64.(Float32.(cbticks)), cblabels)` so `Float32` rounding never drops an endpoint tick such as `0.2`.
5. **Layout stability & tight margins**: Makie's `Figure(size=(w, h))` is a hard outer box (unlike Matplotlib's `bbox_inches="tight"`, which expands outward around external legends). Always use tight `figure_padding` (default `(8, 8, 6, 6)` in `FigureStyle.jl`) and explicit `rowgap!`/`colgap!` (e.g., `8–12 pt` between panels and `4–8 pt` above/between bottom legends) so external legends do not squish subplots vertically. Set `tellwidth = false` on full-width shared bottom `Legend` or `Label` elements; place outer `(a)`–`(f)` panel tags via `Label(grid[r, c, Top()], ...)` instead of `text!` outside the axis box.
6. **Rasterized heatmaps**: Use `heatmap!(ax, edges_x, edges_y, Z; rasterize = 4)` on dense 2D grids to keep vector PDFs compact while keeping axes, ticks, colorbar frame, and text 100% vector.
