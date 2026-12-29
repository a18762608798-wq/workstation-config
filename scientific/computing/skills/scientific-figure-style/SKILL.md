---
name: scientific-figure-style
description: Style or check Matplotlib scientific figures, including 画图风格, 配色, 字体, 线宽, Sugawa, Okabe-Ito, accessibility, and vector export. Use paper skills for LaTeX placement and captions.
---

# Scientific Figure Style

Style-only guardrail for matplotlib figures: same palette, fonts, and line discipline on every figure. No paper layout.

Why this exists: hand-tuned rcParams drift across figures. A shared helper plus a fixed palette keeps color meaning stable and print-readable. Palette alone is never a compliance claim; always pair color with linestyle/marker.

## Workflow

### 1. Apply style before plotting

```python
from figure_style import apply_figure_style, finalize_figure, DEFAULT_PALETTE
apply_figure_style()
```

Check the project's plotting helper, figure conventions and accepted version first.
Use the bundled `scripts/figure_style.py` as a starting point for new work. Preserve
project-specific mappings and helper functions. A skill update alone does not
require regenerating accepted figures. Figure size is caller-controlled.

For new categorical plots the default cycle is `SUGAWA_PALETTE`, starting with
red and blue. Use `apply_figure_style(palette=OKABE_ITO_SUBSET)` to reproduce the
previous cycle. For a Beads project, check the applicable spec and style decision
with `scientific-experiment` before changing an accepted figure.

Read `references/figure-style-spec.md` for palette sources and limits.
Read `docs/README.md` for the project's fixed paths. For Beads projects, iterate on appearance under
`figs/.drafts/<work>/` with `figure-draft`. Keep exploration plots in
`explore/<work>/`. Only adopted figures enter acceptance. Final output stays in
`figs/<feature>/`; Chinese paper fonts and LICENSE belong in
`assets/fonts/noto-serif-cjk/`. Local plotting fonts belong in
`assets/fonts/times-new-roman/`: `times.ttf`, `timesbd.ttf`, `timesi.ttf`,
`timesbi.ttf` (regular, bold, italic, bold italic). They are distinct assets.
For a new project, run
`bash /opt/workstation-config/scientific/install-fonts.sh <project-root> plot`
from the machine holding the skill source. This copies the four TTFs and
their original licensing notes into the project. Keep the notes with the fonts.

`apply_figure_style()` registers all four local faces via Matplotlib addfont
on every plotting process, preferring them over same-name system copies.
Discovery walks upward from the helper file, not cwd; `font_dir=...` can
supply an explicit directory. A partial local directory or wrong family is
an error. A project with no local directory retains the old system fallback.
For formal export, call the helper first, then check the project Python's
font manager with `fallback_to_default=False`; when local assets exist,
the resolved paths for all four faces must point into the local directory.
Preview-only fallback must be reported. Existing embedded-font PDFs do not
require plotting fonts merely to compile the manuscript.

### 2. Build the figure OO-style

- Use `fig, ax = plt.subplots()`; never rely on bare `plt.plot` state for multi-panel work.
- Keep each category consistent across related panels. Combine color with markers, line styles, direct labels or hatching. For grouped bars, use pale, solid and hatched fills to distinguish a second variable when appropriate.
- Forbidden: `jet`/`rainbow`/`turbo` colormaps, red-vs-green as the only contrast, lettering placed over shaded data, legend covering data.
- Axes labels carry units in parentheses: `t (ms)`, `R (10^3 Ω)`. Write `0.2`, not `.2`. Prefer integer ticks; keep equal decimals on one axis.
- Math labels use built-in mathtext: raw string + `$...$`, e.g. `ax.set_xlabel(r"$a_1$ (ms)")`. Bare `a_1` is forbidden. Full LaTeX (`text.usetex`) is out of scope. Serif stack uses `mathtext.fontset=stix` to match Times.
- Panel identifiers `(a)`, `(b)` … are `ax.text` in axes-fraction coordinates **inside** the frame corner (default upper-left `(0.035, 0.93)`, `va="top"`, `ha="left"`), colored for contrast against the panel background. Do not hand-tune their `fontsize`; `uniform_text` normalizes them with everything else.
- Sequential data: `viridis`/`plasma`/`cividis`. Diverging with a real center: `coolwarm`/`RdBu_r` with explicit norm.

### 2b. Print legibility floor (APS / Nature Portfolio)

At the **final printed size** (APS single column 86 mm; *Communications Physics* / Nature Portfolio 88–89 mm single column, 120–136 mm intermediate, 180–183 mm full width — see `VENUE_PRINT_WIDTHS` in `scripts/figure_style.py`), the figure must still pass:

| Item | Floor | Where it lives |
|---|---|---|
| smallest letter/number | 2 mm cap height (≈8 pt effective) | `uniform_text(fig, font_pt_for(fig, printed_width_pt))`: every text prints at caption size (9 pt) |
| data-point diameter | 1 mm | `lines.markersize=6` |
| curve linewidth | 0.18 mm (0.5 pt) | `lines.linewidth=1.8` |

- Draw bigger than the slot and let LaTeX scale down; never draw at 1:1 and shrink fonts.
- **Effective size is what counts:** `effective_pt = drawn_pt × target_width_mm / drawn_width_mm`. The rcParams sizes (`font.size=13`, labels 15, titles 16, ticks 13, legend 14) are drawn placeholders only. After all drawing, call `uniform_text(fig, font_pt_for(fig, printed_width_pt))` with the real printed width (`PRINT_COL_PT` single column, `PRINT_TEXT_PT` full width) so every text object — ticks, labels, titles, legends, panel tags, annotations, figure-level legends — prints at caption size (9 pt). Never hand-tune individual `fontsize=` for the final size; `uniform_text` is the single authority. Run `effective_min_text_pt(fig, target_width_mm)` after `uniform_text` (must read ≈ target, floor 8 pt); it covers all text artists.
- At the 86 mm APS single column, a default 163 mm canvas shrinks by 0.53 (13 pt ticks → 6.9 pt: too small) and a 107 mm canvas by 0.80 (13 pt → 10.4 pt). Reserve the 163 mm canvas for full-width figures; draw single-column figures at ~107 mm — then `uniform_text` lifts the print size back to 9 pt.
- Ticks stay sparse: `finalize_figure` thins default auto locators to at most `max_ticks=5` (5 ticks = 4 bins); explicit locators (π ticks, rank labels) are left alone.
- Tick ranges are data-driven: include every point and error bar, set explicit limits with a small margin, and never clip data to make a tick land on the frame. Do not build ticks by filtering an auto locator down to a partial interval.
- Axis padding is per-axis and symmetric. The x axis only needs half a marker/cap width; the y axis must include the full error bar. Never add one-sided x space to protect a y-error bar: an asymmetric blank strip at one end is a defect, not padding.
- For ordinary line/error-bar panels, use 4–5 ticks (never more than 5); reserve 3-tick axes for the small-heatmap rule below. Prefer one readable step per axis: `0.5, 1, 1.5, 2, 2.5, 5 × 10^n`.
- Panels showing the same quantity on a comparable scale share y limits and tick positions, both across columns and across rows of a comparison. Hide redundant axis labels on inner panels, but never hide tick values when the numeric scale differs.
- For signed quantities centered near zero, prefer symmetric limits and a common integer step (for example `-2, -1, 0, 1, 2`) over an asymmetric range whose ticks stop before the data do.
- Different-scale panels in one row may keep separate limits, but should use the same tick count when a clean step exists (for example, four ticks on both cost panels).
- Format every tick on an axis with the same number of decimals, including zero (`0.0` when the axis uses one decimal).
- Explicit locators bypass `finalize_figure` thinning; manual tick sets must enforce the tick budget themselves.
- Heatmap tick count follows the printed panel width: **5 ticks per axis for a standalone single-column heatmap** (≈86 mm), **3 ticks per axis when it is one of a 2×2 block** (≈41 mm each). The **colorbar follows the same count** as the axes (5 or 3, at min / mid / max). For 3-tick panels use `0, 0.5, 1` / `-3, 0, 3`. Fewer ticks is the fix for a small panel, never smaller text (`uniform_text` keeps the printed size at 9 pt regardless).
- Closed box: all four spines on at 1.0 pt; no half-open frames.
- Heatmaps are **cell-edge** bins: build edges with `cell_edges(centers, lo=..., hi=...)`, draw with `pcolormesh(..., shading="flat")`, and set the axis limits to the plotted range so endpoint ticks land on the frame corners. Never mix centre-based shading (`shading="auto"/"nearest"`) with endpoint ticks: the outer half-cells get clipped and the tick stops marking a boundary.
- Legends default **inside the axes** (`frameon=False`, no box) at a `loc` that avoids data. When every inside spot covers data (multi-panel shared series), use one shared figure-level legend **below the axes in a single row** (`fig.legend(..., loc="lower center", ncol=<n series>)`, frameless) and reserve bottom margin with `fig.subplots_adjust(bottom=...)` so it never collides with tick labels. A per-axes legend pasted over data, or a multi-row stack colliding with tick labels, is the defect — not the outside placement itself. Figure-level legends are normalized by `uniform_text` like everything else.

### 3. Export vector master

```python
finalize_figure(fig, "fig1.pdf")   # vector master
finalize_figure(fig, "fig1.png")   # 300dpi preview
```

- Vector PDF/SVG for line art; PNG 300dpi only as preview.
- `bbox_inches="tight"`, `facecolor="white"`, `transparent=False`.
- Grayscale sanity: desaturate a copy; series still separable by style/marker.

## Report structure

Always close with this compact block:

```markdown
## figure style check
- palette and category mapping used (Sugawa by default for categorical data): ...
- fonts: serif Times New Roman (+STIX math), embedded Type 42: yes/no; uniform printed 9pt via uniform_text+font_pt_for: yes/no
- legibility: effective smallest text ≈ 9pt (>= 8pt floor) at final size: yes/no
- lines: curves 1.8pt, axes 1.0pt, markers 6pt
- box: four spines on: yes/no
- ranges/ticks: all data and error bars inside limits: yes/no; same quantity shares limits+ticks where comparable: yes/no; <=5 ticks with consistent step/decimals: yes/no
- redundancy: color + linestyle/marker: yes/no
- export: figN.pdf (vector) + figN.png (300dpi)
- remaining risk: ...
```

## Examples

**Example 1:**
Input: 对比两条失谐曲线，统一一下风格
Output: `apply_figure_style()` + 两色+两线型 + `finalize_figure(fig,"fig1.pdf")` + 上面report block

**Example 2:**
Input: 把这个jet图改成色盲友好的
Output: 连续色图改用 viridis，分类曲线用不同点形和线型，核对实际印刷尺寸与灰度可读性。
