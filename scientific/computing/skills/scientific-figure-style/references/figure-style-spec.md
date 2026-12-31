# Figure Style Spec (style-only, no journal layout)

Source of truth for palette, fonts, lines, axes, and export in Julia `CairoMakie` (`FigureStyle.jl`, run with `/usr/local/bin/julia-img plot`).
Size is caller-controlled. Use the paper skills for journal layout, captions, and REVTeX.

## Project setup and accepted figures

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
Use the bundled [`scripts/FigureStyle.jl`](../scripts/FigureStyle.jl) as a starting point for new work. Preserve
project-specific mappings and helper functions. A skill update alone does not
require regenerating accepted figures. Figure size is caller-controlled.

For new categorical plots the default cycle is `SUGAWA_PALETTE`, starting with
red and blue. Use `set_figure_style!(palette = OKABE_ITO_SUBSET)` to reproduce the
previous cycle. For a Beads project, check the applicable spec and style decision
with `scientific-experiment` before changing an accepted figure.

Read `docs/README.md` for the project's fixed paths. For Beads projects, iterate on appearance under
`figs/.drafts/<work>/` with `figure-draft`. Keep exploration plots in
`explore/<work>/`. Only adopted figures enter acceptance. Final output stays in
`figs/<feature>/`.

## 1. Palette: data semantics first

- **Qualitative (unordered categories)** use `DEFAULT_PALETTE = SUGAWA_PALETTE`
  in the order `#D62728`, `#3A66B0`, `#2E8B57`, `#D99B26`, `#000000`.
  These are the Pak-script choices inspired by Sugawa et al., Science 360,
  1429 (2018), Fig. 5B–E. The project defines the physical meaning of each
  color. Preserve existing mappings across plots, legends and captions.
  Use red and blue for a new pair. Amber needs extra contrast on white,
  such as a dark edge on a filled marker. Check the printed grayscale result.
- **Previous categorical cycle** `OKABE_ITO_SUBSET` preserves the order
  `#0072B2` `#D55E00` `#009E73` `#CC79A7` `#000000`.
  Source: Wong, Nature Methods 8, 441 (2011).
- **Full Okabe-Ito (8):** add `#E69F00` `#56B4E9` `#F0E442` when needed.
  Yellow `#F0E442` is weak on white; use for fills, not thin lines.
- **Many categories (up to 9):** Paul Tol muted
  `#CC6677 #332288 #DDCC77 #117733 #88CCEE #882255 #44AA99 #999933 #AA4499`.
  Source: SRON/EPS/TN/09-002 issue 3.2. Do not interpolate qualitative palettes.
- **Sequential:** `:viridis` / `:plasma` / `:cividis` (or white-to-color single-hue gradient matching a category).
  **Diverging with a real center:** `:coolwarm` / `Reverse(:RdBu)` / `cgrad([blue, :white, red])` with explicit `colorrange`.
  Never `:jet` / `:rainbow` / `:turbo`.
- Palette alone is not accessibility. Every series gets color **plus**
  linestyle or marker. Red-vs-green as sole contrast is forbidden.

## 2. Fonts and text

- Chinese paper fonts and LICENSE belong in `assets/fonts/noto-serif-cjk/`.
- Local plotting fonts belong in:
  - `assets/fonts/times-new-roman/`: `times.ttf`, `timesbd.ttf`, `timesi.ttf`, `timesbi.ttf` (regular, bold, italic, bold italic)
  - `assets/fonts/stix/`: `STIXGeneral.ttf`, `STIXGeneralItalic.ttf`, `STIXGeneralBol.ttf`, `STIXGeneralBolIta.ttf`, `STIXNonUniIta.ttf` (+ `LICENSE_STIX`)
- For a new or migrating project, install both families via the command below. From the public checkout, set `WORKSTATION_TIMES_FONT_DIR` to the directory holding the four licensed Times New Roman TTF files.
  ```bash
  bash /opt/workstation-config/scientific/install-fonts.sh <project-root> plot
  ```

- **Text font (non-math):** local `Times New Roman` (`assets/fonts/times-new-roman/{times,timesbd,timesi,timesbi}.ttf`),
  discovered by walking upward from `FigureStyle.jl` to `assets/fonts/{times-new-roman,stix}`, with fallback to
  `/opt/workstation-config/scientific/computing/assets/fonts/`.
- **Math font:** local `STIXGeneral` (`assets/fonts/stix/{STIXGeneral,STIXGeneralItalic,STIXGeneralBol,STIXGeneralBolIta,STIXNonUniIta}.ttf`,
  SIL OFL 1.1), bound to `MathTeXEngine` by `configure_times_math!()` so every math symbol, italic Greek letter,
  `\mathcal{A..Z}` (via `STIXNonUniIta.ttf` PUA `0xE22D..0xE246`), accent (`\hat`, `\tilde`), and delimiter `(`, `)`
  matches the Times serif stack. The helper overrides `MathTeXEngine._default_fonts[:math]` to prevent `NewCMMath` leakage in delimiters.
- **Uniform printed size:** canvas `size = (w_pt, h_pt)` is specified in points (`1 in = 72 pt`).
  Compute `fs = font_pt_for(w_pt, printed_width_pt)` (targeting `CAPTION_PT = 9.0` at final printed width, floor `8 pt`),
  and pass `fontsize = fs` to `set_figure_style!`. All text elements — ticks, axis labels, titles, colorbar labels,
  legends, and panel tags — inherit `fs`. Keep individual labels at `fs`.
- **Math labels:** use `L"..."` (`LaTeXStrings`) for pure math; use Makie `rich(L"...", " (ms)")` for mixed math + text/units.
  For non-ASCII or Chinese labels, use Makie `rich(..., subscript(...), superscript(...))` as needed. Bare `a_1` is forbidden. Use `\hat` / `\tilde` rather than `\widehat` / `\widetilde` (unsupported in `MathTeXEngine 0.6`).

## 3. Lines, markers, axes

- Construct explicit `fig = Figure(size = (w_pt, h_pt))` and `ax = Axis(fig[r, c]; ...)`; specify `size` in points (`1 in = 72 pt`).
- Keep each category consistent across related panels. Combine color with markers, line styles, direct labels, or hatching (`hatch_pattern(...)`). For grouped bars, use pale (`pale_fill`), solid, and hatched fills to distinguish a second variable when appropriate.
- Forbidden: `jet`/`rainbow`/`turbo` colormaps, red-vs-green as the only contrast, lettering placed over shaded data, legend covering data.
- Panel identifiers `(a)`, `(b)` … go inside the frame corner (`text!(ax, 0.035, 0.93; text = "(a)", space = :relative, align = (:left, :top), fontsize = fs)`), colored for contrast against the panel background (or `Label(grid[r, c, Top()], "(a)"; ...)` when an existing project places them above the frame). Keep their size equal to `fs`.

- Curves `1.8 pt`, axes/ticks `1.0 pt`. APS floor is `0.5 pt`; grids off by default.
- Markers: `markersize >= 6` (set explicitly on data `scatter!`; keep global `Scatter.strokewidth = 0.0` so `errorbars!` whisker caps do not acquire unwanted black strokes).
- Ticks: outward by default (`tick_direction = :out`; `:in` allowed when a project convention uses inward ticks), `ticksize = 4.0`, `tickwidth = 1.0`.
- Ranges: derive limits from all plotted data including error bars; add a small margin and never clip data to force a tick onto the frame.
- Padding is per-axis and symmetric: x limits need only half a marker/cap width beyond the data, while y limits must contain the full error bar.
- Tick step: use one readable decimal step per axis (`1, 1.5, 2, 2.5, 3, 5 × 10^n`) via `linear_y_ticks`, with 4–5 ticks (never >5) on ordinary panels.
- Shared quantities: panels with the same quantity on a comparable scale share limits and tick positions. Suppress only redundant axis labels; keep tick values when the numeric scale differs.
- Signed quantities centered near zero use symmetric limits and a common step (`-2, -1, 0, 1, 2`).
- Decimal formatting is uniform within an axis (`fmt_ticks`), including zero (`0.0` when the axis uses one decimal). Prefer integer ticks where appropriate. Write `0.2` with its leading zero.
- Heatmap ticks by printed width:
  - standalone single-column heatmap (≈86 mm): **5 ticks per axis**;
  - one panel of a 2×2 block (≈41 mm each): **3 ticks per axis**, at min / mid / max (`0, 0.5, 1`; `-3, 0, 3`).
  The **colorbar uses the same count** as the axes (5 or 3) and the same `fs`. Pass `Float64.(Float32.(cbticks))` for endpoint ticks so Makie's `Float32` `colorrange` never drops boundary ticks.
- Heatmaps: cell-edge convention. Compute edges with `cell_edges(centers; lo=..., hi=...)`, draw with `heatmap!(ax, edges_x, edges_y, Z; colorrange=..., rasterize=4)`, and set `limits = (lo_x, hi_x, lo_y, hi_y)` to that exact range so endpoint ticks land on frame corners with no half-cell clipping.
- Spines: all four on (closed box), `1.0 pt`. No half-open frames.
- Axis labels carry units in parentheses: `t (ms)`, `R (10^3 Ω)`. Use `L"t\ \mathrm{(ms)}"` or `rich(L"t", " (ms)")` for formatted units.
- Legend: frameless (`framevisible = false`), default **inside** the axes where no data is covered. For multi-panel shared series, use one figure-level horizontal `Legend(fig[end+1, :], ...; orientation = :horizontal, tellwidth = false)` below the axes.
- Default sequential colormap is `:viridis`.

### Print legibility floor (APS / Nature Portfolio)

At the **final printed size** (APS single column `245 pt` / 86 mm; *Communications Physics* / Nature Portfolio `249.45 pt` / 88 mm single column, `340.16 pt` / 120 mm intermediate, `510.24 pt` / 180 mm full width — see `VENUE_PRINT_WIDTHS` in [`FigureStyle.jl`](../scripts/FigureStyle.jl)), the figure must still pass:

| Item | Floor | Where it lives |
|---|---|---|
| smallest letter/number | 2 mm cap height (≈8 pt effective) | `fs = font_pt_for(w_pt, printed_width_pt)` passed to `set_figure_style!(fontsize = fs)` (prints uniformly at 9 pt) |
| data-point diameter | 1 mm | `markersize ≈ 6–8` (explicitly set per scatter; global `Scatter.strokewidth = 0.0` avoids black borders on `errorbars!` caps) |
| curve linewidth | 0.18 mm (0.5 pt) | `linewidth = 1.8` |

## 4. Export

- Vector master `.pdf` (`pt_per_unit = 1.0`) for line art. Dense heatmap layers may use `rasterize = 4` to keep the PDF compact while axes and text stay vector. Export `.png` 300 DPI (`px_per_unit = 300 / 72`) for preview, via `finalize_figure(fig, basepath; dpi=300)`.
- White opaque background (`backgroundcolor = :white`).
- For formal export, verify the built vector PDF with `pdffonts fig.pdf`: embedded fonts must contain only `TimesNewRoman*` and `STIXGeneral*` (plus `STIXNonUnicode-Italic` when `\mathcal` is used), with **zero** `NewCMMath` or `DejaVu`.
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
