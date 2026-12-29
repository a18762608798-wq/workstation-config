---
name: local-layout-latex-3d
description: Practical layout, KaTeX/HTML mixing, figure splitting, 3D transition, and zero-drift HandCircle SVG patterns for Slidev v52+
---

# Practical Layout, LaTeX, and 3D Effects Guide

Distilled from academic Slidev decks (e.g. `16:9`, `canvasWidth: 980`, `colorSchema: light`).

## 1. Canvas Budget & Figure Density

- Recommended headmatter baseline:
  ```yaml
  theme: default
  colorSchema: light
  aspectRatio: 16/9
  canvasWidth: 980
  ```
- At `16:9` + `canvasWidth: 980`, total canvas height is `552px`; usable body height after header/padding is ~`448px`.
- Avoid cramming `2x2` or `3x2` multi-panel plots into a half-column: split into <= 2 panels per slide (`h-[300px]` to `h-[370px]`) with intact axis labels and legends, paired with a single compact takeaway footer (`text-[10px]` / `text-[11px] text-slate-500`).
- Layout choice by aspect ratio:
  - Square-ish phase diagrams or circuit figures -> 2-column grid (`grid-cols-12`, `col-span-6`/`7` + `col-span-5`).
  - Wide `>= 2:1` side-by-side plots -> full-width top figure + compact bottom summary/2-col takeaways.
- Store static figures under `public/figs/` and reference as `/figs/...` (never `../other-repo/` relative paths).

## 2. KaTeX + HTML / Markdown Mixing Pitfalls

### Inline `$...$` inside `<div ...>`
- If an opening HTML block tag is immediately followed by text without a blank line, Markdown treats the block as raw HTML and skips KaTeX rendering (leaving literal `$...$`).
- **Always leave an empty line after `<div ...>` and before `</div>`**:
  ```markdown
  <div class="text-xs text-slate-500">

  Inline math $\widetilde{Z}_R$ and $\hat{S}(\pi)$ renders properly.

  </div>
  ```
- Inside indented HTML `<span>` badges (e.g. inside `v-motion` containers), avoid `$...$` and use plain HTML (`<i>Q</i>`, `<sub>R</sub>`) or break out into blank-line Markdown.

### Vertical bars `|` in Markdown tables
- Inside Markdown table cells, raw `|` in `$|0\rangle$` splits the table column and breaks KaTeX.
- **Always use `\lvert`, `\rvert`, or `\vert`** inside tables:
  ```markdown
  | State | Ket |
  | --- | --- |
  | Reference | $\lvert 0\rangle^{\otimes 8}$ |
  ```

## 3. Custom 3D Page Transitions (`style.css`)

- Slidev reads `transition` from the **leaving slide** on forward navigation (`N -> N+1`), and from the **target slide** (using the right side of `fwd | bwd`) on backward navigation (`N+1 -> N`).
- Vue `<TransitionGroup>` uses `.name-enter-active` / `.name-leave-to` directly (no `slidev-transition-` prefix).
- Enable a global 3D stage on `#slideshow`:
  ```css
  #slideshow {
    perspective: 1800px;
    perspective-origin: 50% 50%;
    transform-style: preserve-3d;
    overflow: hidden;
  }
  ```
- Keep Y-axis rotation within `±64deg` (for `flip-fwd | flip-bwd` with `scale(0.92)`) or `±70deg` edge-pivoted (for `cube-fwd | cube-bwd` on section dividers) to avoid `±90deg` edge clipping. Use `zoom-fwd | zoom-bwd` (`scale(0.88)` / `scale(1.08)`) for summary-to-ending transitions.
- Only use `transition: view-transition` when consecutive slides share `view-transition-name` elements of similar aspect ratio.

## 4. Zero-Drift Hand-Drawn Circle (`HandCircle.vue`)

- Built-in `v-mark.circle` (`@slidev/rough-notation`) snapshots `getBoundingClientRect()` at click time and bakes an absolute overlay path; during 3D `rotateY`/`scale` transitions or subpixel KaTeX reflows, the circle often drifts permanently.
- **Fix**: Place a flow-relative `<svg>` inside `components/HandCircle.vue` (`relative inline-block` wrapper + `viewBox="0 0 120 44"` + `preserveAspectRatio="none"` + `vector-effect="non-scaling-stroke"`), animated via `v-click="at"` and `stroke-dashoffset` (`pathLength="100"`, `stroke-dasharray: 102`). It stays locked to inline `$...$` math across any 3D transform or zoom level.
- Similarly, for precision annotations on top of figures, wrap `<img>` in `relative` and overlay an `<svg viewBox="0 0 W H" class="absolute inset-0 w-full h-full pointer-events-none">` driven by `v-click` and `$clicks`.
