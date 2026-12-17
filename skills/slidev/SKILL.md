---
name: slidev
disable-model-invocation: true
description: >-
  Create, style, present, and export web-based slidedecks using Slidev with Markdown, Vue components,
  LaTeX/KaTeX math, custom 3D transitions, and cross-platform offline classroom export bundles (exports/).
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
- Export to PDF, PPTX, or host as SPA
- Code walkthroughs for developer talks or workshops

## Start with the target deck

1. Identify the intended entry file (often `slides.md`). If several decks match, resolve the target before editing. Check the active MCP entry with `slidev-get-info` when available.
2. From the target directory, find the Git root with `git rev-parse --show-toplevel`. Read applicable `AGENTS.md` files from that root down to the deck, even when the session starts in a subdirectory. Outside Git, use the enclosing project or workspace. Read the relevant README and scripts.
3. Locate the package that owns the task. Several decks may share one manifest, lockfile, CLI and exporter. Inspect `packageManager`, lockfiles (`bun.lock` or `bun.lockb`, `pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`) and actual script definitions. Follow the project's runtime and install procedure. Resolve conflicting signals before installing anything.
4. Run the selected script from its owning directory, for example `bun run <script>`, `pnpm run <script>`, `npm run <script>` or `yarn run <script>`. Confirm which deck it selects and whether it publishes. For local checks, keep outputs away from live site directories. Verify the expected entry, preview URL or generated files.
5. For a new deck, follow the workspace's existing layout. Only scaffold a separate package for an independent project. Keep a single package manager and use the local CLI. Commands in references illustrate syntax and must be adapted to the project.
6. After every slide edit, proactively present the updated deck according to the current session environment (local desktop vs. SSH/remote), unless the user only asked for a static build/export or explicitly opted out of previewing. See [Proactive presentation workflow](#proactive-presentation-workflow-local-ssh--pnpm).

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
| Exporting | PDF, PPTX, PNG export options | [core-exporting](references/core-exporting.md) |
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

#### Proactive presentation workflow (Local, SSH & pnpm)

After finishing edits to a deck, proactively launch or verify a live presentation server for the user based on the current environment:

1. **Detect environment and existing server**:
   - Check whether a dev/preview server for this deck is already listening. If Vite HMR already serves the updated deck (and no config/entry restart is needed), confirm it is up and return the URL instead of spawning duplicate instances.
   - Distinguish **local desktop** (interactive GUI with `DISPLAY` or `WAYLAND_DISPLAY` and no SSH-only constraint) from **SSH / headless** (`SSH_CONNECTION`, `SSH_CLIENT`, or `SSH_TTY` set, or no GUI display).
2. **Local desktop presentation**:
   - Start with the project's owning package manager (e.g., `pnpm run dev`, `pnpm exec slidev --open`, `bun run dev`, or the workspace's deck-specific script) so the browser opens locally, and share `http://localhost:<port>/`.
3. **SSH / remote presentation**:
   - **Never rely on `--open`** over headless SSH (`xdg-open` will fail or hang). Pass `--no-open` or invoke the local CLI without `--open`.
   - **For `pnpm` projects**: use `pnpm run dev -- --no-open --port 3030` or invoke `pnpm exec slidev slides.md --no-open --port 3030` directly (prefer `pnpm exec slidev` whenever `package.json` hardcodes `--open` or wraps chained shell commands that interfere with forwarded flags). Apply the same pattern for `bun` / `npm` / `yarn` workspaces.
   - **Loopback + SSH port forwarding (default safe choice)**: omit `--remote` so Slidev listens on localhost, run it in the background, verify the actual listening port (Slidev increments if `3030` is busy), and give the user `ssh -L <port>:127.0.0.1:<port> <host>` together with `http://localhost:<port>/`.
   - **Direct remote / LAN / Tailscale access**: pass `--remote` (or `--remote=<password>` to protect presenter controls; optionally `--bind <ip>`, which applies in `--remote` mode) with `--no-open`, run as a background/daemon process (or in `tmux` when run manually), and report the reachable URL (`http://<host>:<port>/` and `/presenter`). Avoid unprotected `--remote` on untrusted networks.
   - Keep live preview isolated from production/hub publish directories unless the user asks to publish. See [presenter-remote](references/presenter-remote.md) and [core-cli](references/core-cli.md).

### Simplified Chinese decks

Set top-level `lang: zh-CN` in the opening headmatter. Include `Noto Sans CJK SC` in the deck’s font stack and check the installed family with `fc-match "Noto Sans CJK SC"`. Verify the exported PDF with `pdffonts` and inspect Chinese glyphs in the rendered title and body. See [PDF font checks](references/core-exporting.md#simplified-chinese-pdf-checks).

### Export & Build

| Feature | Usage | Reference |
|---------|-------|-----------|
| Export options | `slidev export` | [core-exporting](references/core-exporting.md) |
| Build & deploy | `slidev build` | [core-hosting](references/core-hosting.md) |
| Build with PDF | `download: true` | [build-pdf](references/build-pdf.md) |
| Cache images | Automatic for remote URLs | [build-remote-assets](references/build-remote-assets.md) |
| OG image | `seoMeta.ogImage` or `og-image.png` | [build-og-image](references/build-og-image.md) |
| SEO tags | `seoMeta:` | [build-seo-meta](references/build-seo-meta.md) |

**Export workflow**

- Use the project's existing export entry point. Check its Playwright dependency, browser configuration, output paths and cache behavior before changing dependencies.
- For offline presentations, verify the complete web bundle, launchers and PDF fallback. Check fonts and interactive assets with networking disabled. Generate PPTX only on request.
- For a standalone deck without an exporter, see [offline bundle setup](references/core-exporting.md#offline-classroom-bundle-exports). Keep shared exporter code at workspace level.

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
