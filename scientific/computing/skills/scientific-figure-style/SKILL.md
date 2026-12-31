---
name: scientific-figure-style
description: Style or check Julia CairoMakie scientific figures (via `julia-img plot`), including 画图风格, 配色, 字体, 线宽, Sugawa, Okabe-Ito, accessibility, and vector export. Use paper skills for LaTeX placement and captions.
---

# Scientific Figure Style

Use consistent palettes, Times New Roman text, STIX math typography, and line weights across Julia CairoMakie figures.

## 1. Apply the project style

Run `/usr/local/bin/julia-img plot script.jl` with the workstation's precompiled plotting image. Check the project's helper, conventions, and accepted version first. For new work, start from [`scripts/FigureStyle.jl`](scripts/FigureStyle.jl). Preserve existing category mappings and helper functions. A skill update alone does not require regenerating accepted figures.

```julia
using CairoMakie, LaTeXStrings
include("FigureStyle.jl")
using .FigureStyle

w_pt = 466.0
fs = font_pt_for(w_pt, PRINT_COL_PT)  # 9 pt at a printed width of 245 pt
set_figure_style!(fontsize = fs)
```

For other print widths, pass the actual width in points to `font_pt_for` and use the returned `fs` for all text. For new or migrating projects, install the Times New Roman and STIX plotting fonts with `bash /opt/workstation-config/scientific/install-fonts.sh <project-root> plot`. Read the [figure style spec](references/figure-style-spec.md) for font files, palette provenance, venue widths, and Beads draft and acceptance paths.

## 2. Build and check the figure

- Use explicit `Figure(size = (w_pt, h_pt))`, `Axis`, and `GridLayout`; size is caller-controlled in points (`1 in = 72 pt`).
- Default to the red/blue-first `SUGAWA_PALETTE` for new categorical plots. Use `set_figure_style!(palette = OKABE_ITO_SUBSET)` for the previous cycle. Pair color with markers, line styles, labels, or hatching and check grayscale separation.
- At printed size target 9 pt text with an 8 pt floor. Use curves at 1.8 pt, axes and ticks at 1.0 pt, markers at least 6 pt, and all four spines. Keep global `Scatter.strokewidth = 0.0` for error-bar caps.
- Include all data and error bars in the limits. Match limits and ticks for comparable quantities, use at most five ticks per ordinary axis, and use three per axis and colorbar for cramped 2×2 heatmaps.
- Put units in parentheses, use `LaTeXStrings` or Makie `rich` for math and mixed text, and keep frameless legends clear of data. Consult the [figure style spec](references/figure-style-spec.md) for panel labels, tick formatting, and heatmap and colorbar settings.

## 3. Export and report

```julia
finalize_figure(fig, "fig1")  # fig1.pdf (pt_per_unit=1) and fig1.png (300 DPI)
```

Use a white opaque background. Keep line art vector and rasterize dense heatmap layers only as needed. Verify embedded Times New Roman and STIX fonts with `pdffonts fig.pdf`. Include the [figure style check block](references/figure-style-spec.md#report-structure) with every report.
