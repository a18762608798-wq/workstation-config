---
name: exporting
description: Export one self-contained HTML file by default and add a PDF only on explicit request
---

# Exporting Slides

Use live web preview during editing. When the user indicates the deck is finished or requests an export, generate one self-contained HTML file by default and add a PDF only on explicit request.

Start with the [single-file workflow](#standalone-template). The browser and raw CLI sections below are for explicitly requested additional formats.

## Browser Exporter

Access at `http://localhost:3030/export`:
- Select format and options
- Preview and download

## CLI Export

Use the project's export script first. Here `slidev` denotes its local CLI. For browser-based exports, check Playwright, Chromium and any configured `--executable-path`. If a dependency is missing, use the owning package's install process and lockfile.

### PDF Export

```bash
slidev export
slidev export --output my-slides.pdf
```

### PNG Export

```bash
slidev export --format png
slidev export --format png --range 1-5
```

### Markdown Export

```bash
slidev export --format md
```

## Export Options

### With Click Steps

Export each click as separate page:
```bash
slidev export --with-clicks
```

### Dark Mode

```bash
slidev export --dark
```

### Slide Range

```bash
slidev export --range 1,4-7,10
```

### Table of Contents

PDF with clickable outline:
```bash
slidev export --with-toc
```

### Timeout

For slow-rendering slides:
```bash
slidev export --timeout 60000
```

### Wait

Wait before capture:
```bash
slidev export --wait 2000
```

### Wait Until

Wait condition:
```bash
slidev export --wait-until networkidle   # Default
slidev export --wait-until domcontentloaded
slidev export --wait-until load
slidev export --wait-until none
```

### Transparent Background

```bash
slidev export --omit-background
```

### Custom Browser

```bash
slidev export --executable-path /path/to/chrome
```

## Headmatter Options

```yaml
---
exportFilename: my-presentation
download: false             # Avoid generating a PDF during normal builds
export:
  format: pdf
  timeout: 30000
  withClicks: false
---
```

## Troubleshooting

### Missing Content

Increase wait time:
```bash
slidev export --wait 3000 --timeout 60000
```

### Wrong Global Layer State

Use `--per-slide` or use `slide-top.vue` instead of `global-top.vue`.

### Broken Emojis

Use system fonts or install emoji font on server.

### CI/CD Export

Use the project's pinned browser or provision Chromium with the installed Playwright CLI. Check the runner's browser path and system dependencies.

## Single-file offline HTML

### Windows playback guide

Give the presenter just `exports/<deck>.html`. It opens directly in Edge or Chrome, including from a USB drive. Never require commands, a server, a URL or security changes. Do not distribute intermediate build folders, executables, helper scripts, instructions, archives or duplicate HTML files.

Test the HTML in an empty directory with networking disabled. Check every slide and click step, animation, figure, font and full-screen navigation. Check for console errors and external or missing local resources. Report any unsupported features.

In an embedded T3 preview with per-file preference storage, the HTML restores the saved settings, slide number and click step. With other viewers that restrict browser storage, the export starts from defaults and keeps changes for the current page.

### Standalone template

Use an existing workspace exporter when available. For independent decks using Slidev 52.20 and Vite 8:

1. Copy [export_public_template.sh](../scripts/export_public_template.sh) to `scripts/export_public.sh`, with [portable.py](../scripts/portable.py) and [portable-vite.ts](../scripts/portable-vite.ts) beside it. Ignore `exports/` and `.cache/` in version control.
2. Import `{ portable }` from `./scripts/portable-vite.ts` in the deck's Vite configuration and merge it with any existing settings. Only portable builds enable it. Register custom image props in the Slidev Vue template's `transformAssetUrls`, retaining the standard image, SVG and media tags. Verify dynamic URLs and external media separately.
3. Build with Linux, Python 3.10+, the project runtime and local Slidev dependencies. Run `bash scripts/export_public.sh` from the deck root. Use `--force` to rebuild after external tool changes.
   - **Automatic offline font subsetting**: When system `fontTools` and `brotli` are installed, `portable.py` scans the deck sources (`slides.md`, `src:`-included Markdown, `pages/`, `components/`, `layouts/`, `styles/`, `snippets/`, `global-*.vue`, `style.css`, and root `.ts`/`.js`/`.mjs` except `vite.config.ts`), subsets system `Noto Sans` (400/700 normal & italic), `Noto Sans Mono` (400/700), and—when CJK characters or `lang: zh-CN`/`zh-Hans` are detected—`Noto Sans CJK SC` (400/500/700) to WOFF2, and embeds them inside `<style id="portable-fonts">`. It also sets `html, body, #app, #page-root` and `code, kbd, samp, pre, .font-mono` fallbacks (overriding Slidev's default `Avenir Next` stack) so footer text and monospace labels stay consistent across Windows/macOS/Linux. Set `SLIDEV_PORTABLE_FONTS=0` to skip or `SLIDEV_PORTABLE_FONTS=1` to fail if fonts or `fontTools`/`brotli` are missing.
4. Only if requested, add `--pdf` for a PDF with click steps. This requires Playwright and a browser. A normal run leaves previously requested PDFs untouched. Verify the HTML independently using the playback checks above.

## Simplified Chinese PDF checks

Set `lang: zh-CN` at the top level of the first frontmatter block. Check that both online and offline HTML have `<html lang="zh-CN">`. Keep `Noto Sans CJK SC` ahead of system fallbacks in the CSS. Use the deck’s own language for other locales.

Run `pdffonts exports/<deck>.pdf` after direct exports. The portable script checks fresh and cached PDFs for decks marked `zh-CN` or `zh-Hans`. With Poppler installed it rejects a known Japanese fallback when no recognized Simplified Chinese family appears. Mixed fonts trigger a warning. Review intentional multilingual content and custom font names manually. If the check is skipped, install Poppler utilities or inspect the font list in a PDF viewer.

Render representative pages with `pdftocairo` and inspect regular and bold glyphs such as 聆 and 复. Text extraction alone cannot verify glyph shapes. Keep solid title text in `.print-slide-container` because Slidev uses screen media during PDF export.
