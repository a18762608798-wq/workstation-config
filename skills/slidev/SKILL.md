---
name: slidev
disable-model-invocation: true
description: >-
  Create, style, present, and export web-based slidedecks using Slidev with Markdown, Vue components,
  LaTeX/KaTeX math, custom 3D transitions, and single-file offline HTML presentations (exports/).
  ONLY invoke when the user explicitly requests the `slidev` skill (e.g., `/slidev` or asking to use
  Slidev guidelines); do not load or trigger automatically for general tasks.
---

# Slidev - Presentation Slides for Developers

Web-based slides maker built on Vite, Vue, and Markdown.

## When to Use

- Technical presentations or slidedecks with live code examples
- Syntax-highlighted code snippets with animations
- Interactive demos (Monaco editor, runnable code)
- Mathematical equations (LaTeX) or diagrams (Mermaid, PlantUML)
- Record presentations with presenter notes
- Preview edits live, export interactive HTML when the deck is finished, or host an SPA
- Code walkthroughs for developer talks or workshops

## Start with the target deck

1. Identify the intended entry file (often `slides.md`). If several decks match, resolve the target before editing. Check the active MCP entry with `slidev-get-info` when available.
2. From the target directory, find the Git root with `git rev-parse --show-toplevel`. Read applicable `AGENTS.md` files from that root down to the deck, even when the session starts in a subdirectory. Outside Git, use the enclosing project or workspace. Read the relevant README and scripts.
3. Locate the package that owns the task. Several decks may share one manifest, lockfile, CLI and exporter. Inspect `packageManager`, lockfiles (`bun.lock` or `bun.lockb`, `pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`) and actual script definitions. Follow the project's runtime and install procedure. Resolve conflicting signals before installing anything.
4. Run the selected script from its owning directory, for example `bun run <script>`, `pnpm run <script>`, `npm run <script>` or `yarn run <script>`. Confirm which deck it selects and whether it publishes. For local checks, keep outputs away from live site directories. Verify the expected entry, preview URL or generated files.
5. For a new deck, follow the workspace's existing layout. Only scaffold a separate package for an independent project. Keep a single package manager and use the local CLI. Commands in references illustrate syntax and must be adapted to the project.
6. After editing a deck, use its [live web preview](#live-web-preview-during-editing). Regenerate the offline HTML when the user indicates the deck is finished or requests an export. See [Export workflow](#export-workflow).

## Basic Syntax

```md
---
theme: default
title: My Presentation
---

# First Slide

Content here

---

# Second Slide

More content

<!--
Presenter notes go here
-->
```

- `---` separates slides
- First frontmatter = headmatter (deck config)
- HTML comments = presenter notes

## Core References

| Topic | Description | Reference |
|-------|-------------|-----------|
| Markdown Syntax | Slide separators, frontmatter, notes, code blocks | [core-syntax](references/core-syntax.md) |
| Animations | v-click, v-clicks, motion, transitions | [core-animations](references/core-animations.md) |
| Headmatter | Deck-wide configuration options | [core-headmatter](references/core-headmatter.md) |
| Frontmatter | Per-slide configuration options | [core-frontmatter](references/core-frontmatter.md) |
| CLI Commands | Dev, build, export, theme commands | [core-cli](references/core-cli.md) |
| Components | Built-in Vue components | [core-components](references/core-components.md) |
| Layouts | Built-in slide layouts | [core-layouts](references/core-layouts.md) |
| Exporting | Single-file HTML and optional PDF | [core-exporting](references/core-exporting.md) |
| Hosting | Build and deploy to various platforms | [core-hosting](references/core-hosting.md) |
| Global Context | $nav, $slidev, composables API | [core-global-context](references/core-global-context.md) |

## Feature Reference

### Code & Editor

| Feature | Usage | Reference |
|---------|-------|-----------|
| Line highlighting | `` ```ts {2,3} `` | [code-line-highlighting](references/code-line-highlighting.md) |
| Click-based highlighting | `` ```ts {1\|2-3\|all} `` | [code-line-highlighting](references/code-line-highlighting.md) |
| Line numbers | `lineNumbers: true` or `{lines:true}` | [code-line-numbers](references/code-line-numbers.md) |
| Scrollable code | `{maxHeight:'100px'}` | [code-max-height](references/code-max-height.md) |
| Code tabs | `::code-group` (requires `comark: true`) | [code-groups](references/code-groups.md) |
| Monaco editor | `` ```ts {monaco} `` | [editor-monaco](references/editor-monaco.md) |
| Run code | `` ```ts {monaco-run} `` | [editor-monaco-run](references/editor-monaco-run.md) |
| Edit files | `<<< ./file.ts {monaco-write}` | [editor-monaco-write](references/editor-monaco-write.md) |
| Code animations | `` ````md magic-move `` | [code-magic-move](references/code-magic-move.md) |
| TypeScript types | `` ```ts twoslash `` | [code-twoslash](references/code-twoslash.md) |
| Import code | `<<< @/snippets/file.js` | [code-import-snippet](references/code-import-snippet.md) |

### Diagrams & Math

| Feature | Usage | Reference |
|---------|-------|-----------|
| Mermaid diagrams | `` ```mermaid `` | [diagram-mermaid](references/diagram-mermaid.md) |
| PlantUML diagrams | `` ```plantuml `` | [diagram-plantuml](references/diagram-plantuml.md) |
| LaTeX math | `$inline$` or `$$block$$` | [diagram-latex](references/diagram-latex.md) |

### Layout & Styling

| Feature | Usage | Reference |
|---------|-------|-----------|
| Canvas size | `canvasWidth`, `aspectRatio` | [layout-canvas-size](references/layout-canvas-size.md) |
| Zoom slide | `zoom: 0.8` | [layout-zoom](references/layout-zoom.md) |
| Scale elements | `<Transform :scale="0.5">` | [layout-transform](references/layout-transform.md) |
| Layout slots | `::right::`, `::default::` | [layout-slots](references/layout-slots.md) |
| Scoped CSS | `<style>` in slide | [style-scoped](references/style-scoped.md) |
| Global layers | `global-top.vue`, `global-bottom.vue` | [layout-global-layers](references/layout-global-layers.md) |
| Draggable elements | `v-drag`, `<v-drag>` | [layout-draggable](references/layout-draggable.md) |
| Icons | `<mdi-icon-name />` | [style-icons](references/style-icons.md) |
| Local LaTeX, 3D & HandCircle | Blank lines in `<div>`, `\lvert`, `#slideshow` 3D, relative SVG | [local-layout-latex-3d](references/local-layout-latex-3d.md) |

### Animation & Interaction

| Feature | Usage | Reference |
|---------|-------|-----------|
| Click animations | `v-click`, `<v-clicks>` | [core-animations](references/core-animations.md) |
| Rough markers | `v-mark.underline`, `v-mark.circle` | [animation-rough-marker](references/animation-rough-marker.md) |
| Drawing mode | Press `C` or config `drawings:` | [animation-drawing](references/animation-drawing.md) |
| Direction styles | `forward:delay-300` | [style-direction](references/style-direction.md) |
| Note highlighting | `[click]` in notes | [animation-click-marker](references/animation-click-marker.md) |
| Themes, Addons & Effects | Galleries, interactive demos/`<iframe>`, `view-transition`, `academic-3d-preset` | [style-themes-and-effects](references/style-themes-and-effects.md) |

### Syntax Extensions

| Feature | Usage | Reference |
|---------|-------|-----------|
| Comark syntax | `comark: true` + `{style="color:red"}` | [syntax-comark](references/syntax-comark.md) |
| Block frontmatter | `` ```yaml `` instead of `---` | [syntax-block-frontmatter](references/syntax-block-frontmatter.md) |
| Import slides | `src: ./other.md` | [syntax-importing-slides](references/syntax-importing-slides.md) |
| Merge frontmatter | Main entry wins | [syntax-frontmatter-merging](references/syntax-frontmatter-merging.md) |

### Presenter & Recording

| Feature | Usage | Reference |
|---------|-------|-----------|
| Recording | Press `G` for camera | [presenter-recording](references/presenter-recording.md) |
| Timer | `duration: 30min`, `timer: countdown` | [presenter-timer](references/presenter-timer.md) |
| Remote control | `slidev --remote` | [presenter-remote](references/presenter-remote.md) |
| Ruby text | `notesAutoRuby:` | [presenter-notes-ruby](references/presenter-notes-ruby.md) |

#### Live web preview during editing

Use the deck's live web preview during editing, including over SSH. For an export-only request, go straight to the exporter.

1. **Shared Dell workspace.** Use the existing [8101 catalog](https://dell-precision-7875-tower.taila2e529.ts.net:8101/) and its `/preview/<deck>/` links on both the workstation and authorized tailnet devices. The `slidev-previews.service` boot service discovers decks and manages their processes. From the workspace root, use `bash scripts/preview.sh <deck>` to check the URL once when needed. The user opens the link in a browser. Ordinary saves update the existing page through Vite HMR.
2. **Other workspaces.** Reuse the documented preview URL first. Start a missing service with the project's documented command. In a remote session, keep it bound to loopback with browser auto-open disabled and follow the project's documented browser access route. See [remote preview setup](references/presenter-remote.md#live-preview-over-ssh).

Give the user the complete clickable URL. Keep using it across edit rounds. For the shared Dell workspace, service troubleshooting is documented in the [project runbook](/srv/projects/shared/slidev/docs/dev/migration-and-gate.md#22-本机-systemd-用户服务). Static builds and offline exports are separate operations.

### Simplified Chinese decks

Set top-level `lang: zh-CN` in the opening headmatter. Include `Noto Sans CJK SC` in the deck’s font stack and check the installed family with `fc-match "Noto Sans CJK SC"`. During single-file offline HTML export, `portable.py` automatically subsets and inlines `Noto Sans` (Regular/Italic/Bold/BoldItalic), `Noto Sans Mono` (Regular/Bold), and for Chinese decks `Noto Sans CJK SC` (Regular/Medium/Bold) as WOFF2 data URIs when system `fontTools` + `brotli` are available (override with `SLIDEV_PORTABLE_FONTS=0` or `=1`). When PDF is requested, verify the exported PDF with `pdffonts` and inspect Chinese glyphs in the rendered title and body. See [PDF font checks](references/core-exporting.md#simplified-chinese-pdf-checks).

### Export & Build

| Feature | Usage | Reference |
|---------|-------|-----------|
| Export options | `slidev export` | [core-exporting](references/core-exporting.md) |
| Build & deploy | `slidev build` | [core-hosting](references/core-hosting.md) |
| Build with PDF | `download: true` | [build-pdf](references/build-pdf.md) |
| Cache images | Automatic for remote URLs | [build-remote-assets](references/build-remote-assets.md) |
| OG image | `seoMeta.ogImage` or `og-image.png` | [build-og-image](references/build-og-image.md) |
| SEO tags | `seoMeta:` | [build-seo-meta](references/build-seo-meta.md) |

#### Export workflow

- Run the project's export entry point when the user indicates the deck is finished or explicitly requests an export. If the deck appears ready and their intent is unclear, ask whether to export now. Use live preview for intermediate edits.
- Verify and link the updated `exports/<deck>.html`. Keep caches, temporary assets and locks outside the delivery directory. Publish the hosted site only on request.
- Only when the user requests PDF, add `--pdf` to the portable exporter and check the resulting click steps and fonts. Do not generate PPTX, presentation archives, launcher binaries, playback scripts or duplicate exports.
- For Windows, deliver a [self-contained interactive file](references/core-exporting.md#windows-playback-guide) that opens directly in Edge or Chrome. Verify it offline in isolation. Never require the presenter to run commands, start a server, enter a loopback address or change security settings.
- For a standalone deck without an exporter, see [single-file export setup](references/core-exporting.md#standalone-template). Keep shared exporter code at workspace level.

### Editor & Tools

| Feature | Usage | Reference |
|---------|-------|-----------|
| Side editor | Click edit icon | [editor-side](references/editor-side.md) |
| VS Code extension | Install `antfu.slidev` | [editor-vscode](references/editor-vscode.md) |
| Prettier | `prettier-plugin-slidev` | [editor-prettier](references/editor-prettier.md) |
| Eject theme | `slidev theme eject` | [tool-eject-theme](references/tool-eject-theme.md) |
| MCP server (AI agents) | `http://localhost:<port>/__mcp` or `slidev mcp` | [tool-mcp](references/tool-mcp.md) |

### Lifecycle & API

| Feature | Usage | Reference |
|---------|-------|-----------|
| Slide hooks | `onSlideEnter()`, `onSlideLeave()` | [api-slide-hooks](references/api-slide-hooks.md) |
| Navigation API | `$nav`, `useNav()` | [core-global-context](references/core-global-context.md) |

## Common Layouts

| Layout | Purpose |
|--------|---------|
| `cover` | Title/cover slide |
| `center` | Centered content |
| `default` | Standard slide |
| `two-cols` | Two columns (use `::right::`) |
| `two-cols-header` | Header + two columns |
| `image` / `image-left` / `image-right` | Image layouts |
| `iframe` / `iframe-left` / `iframe-right` | Embed URLs |
| `quote` | Quotation |
| `section` | Section divider |
| `fact` / `statement` | Data/statement display |
| `intro` / `end` | Intro/end slides |

## Resources

- Documentation: https://sli.dev
- Theme Gallery: https://sli.dev/resources/theme-gallery
- Addon Gallery: https://sli.dev/addons/gallery
- Showcases: https://sli.dev/resources/showcases
- Animations Guide: https://sli.dev/guide/animations
- Reusable Local Preset: [academic-3d-preset](assets/academic-3d-preset/style.css) (see [style-themes-and-effects](references/style-themes-and-effects.md))
