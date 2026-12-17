---
name: style-themes-and-effects
description: Official Slidev galleries, community themes, borrowable dynamic effects/addons, and our reusable academic-3d preset
---

# Themes, Dynamic Effects & Style References

When styling a new Slidev deck or borrowing specific visual/dynamic effects, combine our proven **Academic 3D Preset** (`assets/academic-3d-preset/`) with targeted features from the official Slidev ecosystem.

## 1. Official Portals (Reference & Inspiration)

- **Theme Gallery**: https://sli.dev/resources/theme-gallery (also https://sli.dev/themes/gallery)
- **Addon Gallery** (composable effects & scientific tools): https://sli.dev/addons/gallery
- **Community Showcases** (real decks with source repos): https://sli.dev/resources/showcases
- **Animations Guide**: https://sli.dev/guide/animations

## 2. Community Theme Landscape

Switch themes via `theme: <name>` in headmatter (`slides.md`). Useful references by style:

| Style | Themes | Notes |
| --- | --- | --- |
| Academic / Beamer | `academic`, `hep`, `scholarly`, `frankfurt` | Paper-ready author metadata, section progress, citations (`hep` for physics, `scholarly`/`frankfurt` for Beamer feel) |
| Editorial / Formal | `seriph` (official) | Serif typography and generous whitespace for reviews or reports |
| Modern Tech / Minimal | `vercel`, `dracula`, `apple-basic` | High-contrast clean UI or dark-mode engineering talks |
| Sketch / High-Impact | `excali-slide`, `takahashi` | Hand-drawn whiteboard style vs. ultra-large keyword pacing |

## 3. Borrowable Dynamic Effects & Addons

Even when keeping our custom `default`-based styling, individual Slidev mechanics and addons can be layered in cleanly:

- **Embedded Interactive Web / 3D / Chart Demos (`<iframe>` or `components/*.vue`)**:
  - Showcase pattern (e.g. `https://vueday-2021.linusb.org/7` embedding a live TroisJS 3D scene): embed interactive Three.js / Canvas / Plotly / ECharts parameter sliders or 3D state visualizers directly inside a slide for live drag/hover inspection.
  - **Offline classroom rule**: never rely on external `https://...` iframe URLs if the deck must run in `exports/offline-web/`. Bundle self-contained HTML + local assets under `public/demos/<name>.html` (`<iframe src="/demos/<name>.html" ...>`) or author a local `components/*.vue` widget. (Note: `slidev export` PDF captures the initial state only.)
- **Cross-Slide Element Morph (`transition: view-transition`)**: Add `view-transition-name: <id>` on matching images/headings across adjacent slides of similar aspect ratio for smooth spatial morphing (avoid across radically different aspect ratios).
- **SVG Step-Highlight Overlays**: Wrap static circuit or phase-diagram images in `relative` and overlay `<svg viewBox="0 0 W H" class="absolute inset-0 w-full h-full pointer-events-none">` driven by `v-click` / `$clicks` + `stroke-dashoffset` / `opacity` to progressively draw arrows or highlight specific layers/bonds.
- **Code / Formula Step Evolution (`magic-move`)**: See [code-magic-move](code-magic-move.md) for Shiki token-level diff animation across code or structured snippets.
- **Spring Choreography (`v-motion`)**: Combine staggered `:enter="{ ..., transition: { duration, delay } }"` with `:click-N` states for cover cards, section headers, and summary tables (see [core-animations](core-animations.md)).
- **Interactive & Presentation Addons** (`addons:` in headmatter):
  - **Visual focus**: `Spotlight` (dim everything except cursor/region), `Zooming` (zoom into dense multi-panel figures), `Fancy Arrow` (pointer/connector arrows).
  - **Live diagramming & STEM**: `tldraw` (live canvas), `tikzjax` (LaTeX TikZ/Chemfig), `STEM`, `Typst`, `Python Runner`.

## 4. Our Proven Academic 3D Preset (`assets/academic-3d-preset/`)

Instead of starting from raw `theme: default`, copy the tested baseline from `../assets/academic-3d-preset/`:

- [`style.css`](../assets/academic-3d-preset/style.css): Light-blue radial cover, blue-cyan gradient `h1` accent bars, `.card` / `.card-accent` / `.pill` containers, deep-navy aurora-grid `.slidev-layout.section`, 3D stage (`#slideshow` `perspective: 1800px`) with `flip-fwd | flip-bwd`, `cube-fwd | cube-bwd`, `zoom-fwd | zoom-bwd`, ambient `@keyframes` (`aura-breathe`, `gradient-shift`, `spin-slow`, `bond-pulse`), and mobile single-slide presenter rules.
- [`global-bottom.vue`](../assets/academic-3d-preset/global-bottom.vue): Auto-hidden on `cover`, reads `$slidev.configs.title`, adapts text color on `section`, renders page counter + progress bar.
- [`components/HandCircle.vue`](../assets/academic-3d-preset/components/HandCircle.vue): Zero-drift relative SVG hand-drawn highlight circle safe under 3D transforms and inline KaTeX.
