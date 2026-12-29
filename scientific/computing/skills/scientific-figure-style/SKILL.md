---
name: scientific-figure-style
description: Style or check Julia CairoMakie scientific figures (via `julia-img plot`), including 画图风格, 配色, 字体, 线宽, Sugawa, Okabe-Ito, accessibility, and vector export. Use paper skills for LaTeX placement and captions.
---

# Scientific Figure Style

Style-only guardrail for Julia `CairoMakie` figures: same palette, exact Times New Roman + STIX math typography, and line discipline on every figure. No paper layout.

Why this exists: hand-tuned attributes drift across figures. A shared `FigureStyle.jl` helper plus fixed palettes and vendored fonts keeps color meaning stable, math typography uniform, and every vector PDF print-readable. Palette alone is never a compliance claim; always pair color with linestyle/marker.

## Workflow

### 1. Apply style before plotting (via `julia-img plot`)

Run plotting scripts with the workstation precompiled plotting sysimage (`/usr/local/bin/julia-img plot script.jl` — renders in ~1–5 s with zero `CondaPkg`/Python).

```julia
using CairoMakie, LaTeXStrings
include("FigureStyle.jl")
using .FigureStyle

w_pt = 466.0  # drawn canvas width in pt
fs = font_pt_for(w_pt, PRINT_COL_PT)  # prints at 9 pt on a 245 pt single column
set_figure_style!(fontsize = fs)
```

Check the project's plotting helper, figure conventions, and accepted version first.
Use the bundled `scripts/FigureStyle.jl` as a starting point for new work. Preserve
project-specific mappings and helper functions. A skill update alone does not
require regenerating accepted figures. Figure size is caller-controlled.

For new categorical plots the default cycle is `SUGAWA_PALETTE`, starting with
red and blue. Use `set_figure_style!(palette = OKABE_ITO_SUBSET)` to reproduce the
previous cycle. For a Beads project, check the applicable spec and style decision
with `scientific-experiment` before changing an accepted figure.

Read `references/figure-style-spec.md` for palette sources and limits.
Read `docs/README.md` for the project's fixed paths. For Beads projects, iterate on appearance under
`figs/.drafts/<work>/` with `figure-draft`. Keep exploration plots in
`explore/<work>/`. Only adopted figures enter acceptance. Final output stays in
`figs/<feature>/`.

#### Fonts (Times New Roman + STIXGeneral)

- Chinese paper fonts and LICENSE belong in `assets/fonts/noto-serif-cjk/`.
- Local plotting fonts belong in:
  - `assets/fonts/times-new-roman/`: `times.ttf`, `timesbd.ttf`, `timesi.ttf`, `timesbi.ttf` (regular, bold, italic, bold italic)
  - `assets/fonts/stix/`: `STIXGeneral.ttf`, `STIXGeneralItalic.ttf`, `STIXGeneralBol.ttf`, `STIXGeneralBolIta.ttf`, `STIXNonUniIta.ttf` (+ `LICENSE_STIX`)
- For a new or migrating project, install both families via:
  ```bash
  bash /opt/workstation-config/scientific/install-fonts.sh <project-root> plot
  ```
- `FigureStyle.jl` walks upward from its file location to discover project-local `assets/fonts/{times-new-roman,stix}`, falling back to `/opt/workstation-config/scientific/computing/assets/fonts/`. It binds `MathTeXEngine` strictly to `STIXGeneral` (+ `STIXNonUniIta` for `\mathcal{A..Z}`) and overrides `MathTeXEngine._default_fonts[:math]` so parentheses/delimiters never leak `NewCMMath`.
- For formal export, verify the built vector PDF with `pdffonts fig.pdf`: embedded fonts must contain only `TimesNewRoman*` and `STIXGeneral*` (plus `STIXNonUnicode-Italic` when `\mathcal` is used), with **zero** `NewCMMath` or `DejaVu`.

### 2. Build the figure with explicit `Figure` / `Axis` / `GridLayout`

- Construct explicit `fig = Figure(size = (w_pt, h_pt))` and `ax = Axis(fig[r, c]; ...)`; specify `size` in points (`1 in = 72 pt`).
- Keep each category consistent across related panels. Combine color with markers, line styles, direct labels, or hatching (`hatch_pattern(...)`). For grouped bars, use pale (`pale_fill`), solid, and hatched fills to distinguish a second variable when appropriate.
- Forbidden: `jet`/`rainbow`/`turbo` colormaps, red-vs-green as the only contrast, lettering placed over shaded data, legend covering data.
- Axes labels carry units in parentheses: `L"t\ \mathrm{(ms)}"` or `rich(L"t", " (ms)")`. Write `0.2`, not `.2`. Prefer integer ticks; keep equal decimals on one axis (`fmt_ticks`).
- Math labels use `LaTeXStrings` (`L"..."`) rendered via STIX `MathTeXEngine`, or Makie `rich(..., subscript(...), superscript(...))` when mixing math and non-ASCII/Chinese text. Bare `a_1` is forbidden. Avoid unsupported `MathTeXEngine` macros (`\widehat` → `\hat`, `\widetilde` → `\tilde`).
- Panel identifiers `(a)`, `(b)` … go inside the frame corner (`text!(ax, 0.035, 0.93; text = "(a)", space = :relative, align = (:left, :top), fontsize = fs)`), colored for contrast against the panel background (or `Label(grid[r, c, Top()], "(a)"; ...)` when an existing project places them above the frame). Keep their size equal to `fs`.
- Sequential data: `:viridis` / `:plasma` / `:cividis`. Diverging with a real center: `:coolwarm` / `Reverse(:RdBu)` or `cgrad([blue, :white, red])` with explicit `colorrange`.

### 2b. Print legibility floor (APS / Nature Portfolio)

At the **final printed size** (APS single column `245 pt` / 86 mm; *Communications Physics* / Nature Portfolio `249.45 pt` / 88 mm single column, `340.16 pt` / 120 mm intermediate, `510.24 pt` / 180 mm full width — see `VENUE_PRINT_WIDTHS` in `scripts/FigureStyle.jl`), the figure must still pass:

| Item | Floor | Where it lives |
|---|---|---|
| smallest letter/number | 2 mm cap height (≈8 pt effective) | `fs = font_pt_for(w_pt, printed_width_pt)` passed to `set_figure_style!(fontsize = fs)` (prints uniformly at 9 pt) |
| data-point diameter | 1 mm | `markersize ≈ 6–8` (explicitly set per scatter; global `Scatter.strokewidth = 0.0` avoids black borders on `errorbars!` caps) |
| curve linewidth | 0.18 mm (0.5 pt) | `linewidth = 1.8` |

- Pass the exact `fs` from `font_pt_for(w_pt, printed_width_pt)` into `set_figure_style!(fontsize = fs)` so every text element (ticks, axis labels, titles, colorbar labels, legends, panel tags) prints uniformly at caption size (`9 pt`). Do not hand-shrink individual labels below `fs`.
- Keep ticks sparse (≤5 ticks per axis on ordinary panels via `linear_y_ticks`, 3 ticks per axis on cramped 2×2 heatmaps). For `Colorbar` ticks touching `colorrange` endpoints, pass `Float64.(Float32.(cbticks))` so Makie's `Float32` `Vec2f` range never silently drops an endpoint tick.
- Axis limits are data-driven and symmetric per axis: include all error bars, never clip data to force a tick onto the frame.
- Legends are frameless (`framevisible = false`). Prefer inside an open corner; for multi-panel shared series, place a single centered horizontal `Legend(fig[end+1, :], ...; orientation = :horizontal, tellwidth = false)` below the axes.

### 3. Export vector master + 300 DPI preview

```julia
finalize_figure(fig, "fig1")   # writes fig1.pdf (pt_per_unit=1) + fig1.png (300 DPI)
```

- Vector PDF for line art (heatmaps may pass `rasterize = 4` on `heatmap!` to keep PDF size compact while keeping axes/text vector); PNG 300 DPI as preview.
- White opaque background (`backgroundcolor = :white`).
- Grayscale sanity: desaturate a copy; series still separable by style/marker.

## Report structure

Always close with this compact block:

```markdown
## figure style check
- palette and category mapping used (Sugawa by default for categorical data): ...
- fonts: Times New Roman + STIXGeneral (zero NewCMMath via `pdffonts`): yes/no; uniform printed 9pt via `font_pt_for`: yes/no
- legibility: effective smallest text ≈ 9pt (>= 8pt floor) at final size: yes/no
- lines: curves 1.8pt, axes 1.0pt, markers >= 6pt
- box: four spines on: yes/no
- ranges/ticks: all data and error bars inside limits: yes/no; same quantity shares limits+ticks where comparable: yes/no; <=5 ticks with consistent step/decimals: yes/no
- redundancy: color + linestyle/marker: yes/no
- export: figN.pdf (vector) + figN.png (300dpi)
- remaining risk: ...
```
