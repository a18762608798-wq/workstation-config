---
name: exporting
description: Export presentations to PDF, PPTX, PNG, or Markdown
---

# Exporting Slides

Export presentations to PDF, PPTX, PNG, or Markdown.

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

### PowerPoint Export

```bash
slidev export --format pptx           # each slide as an image
slidev export --format pptx-editable  # native shapes, selectable text
```

`pptx-editable` measures the rendered slides and rebuilds them as PowerPoint shapes. SVG (including Mermaid), canvas, iframes, KaTeX formulas, gradients and CSS filters stay pictures, and any slide that cannot be rebuilt falls back to the image export on its own. Fonts are named, not embedded. `--per-slide` is not supported with it.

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
download: true              # Add download button in build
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

## Offline Classroom Bundle (`exports/`)

Check the selected deck's export wrapper and the workspace scripts first. Run the documented entry point from its expected directory. Preserve the shared implementation and any custom output names. Verify the complete bundle using a loopback HTTP server. Opening `site/index.html` via `file://` can break ES modules.

For an independent deck without Go, a browser-ready static site and a PDF can still be generated with the project CLI. Run `slidev build --base ./ --router-mode hash --out exports/offline-web/site` and `slidev export --with-clicks --output exports/slides.pdf` from the deck directory. Serve the site with `python3 -m http.server 4173 --bind 127.0.0.1 --directory exports/offline-web/site` on the presentation machine. This option requires Python there and omits native launchers.

### Standalone template

Only for an independent deck with `slides.md`, a local `@slidev/cli` in `node_modules` and no existing exporter.

1. Place [export_public_template.sh](../scripts/export_public_template.sh) as `scripts/export_public.sh`, with [portable.py](../scripts/portable.py), [launcher.go](../scripts/launcher.go), [launcher_windows.go](../scripts/launcher_windows.go) and [launcher_unix.go](../scripts/launcher_unix.go) beside it. Ignore `exports/` in version control.
2. Build on Linux with Python 3.10+, Playwright, Chromium and Go 1.25+. Set `SLIDEV_GO` if Go is outside PATH. The template uses system Chrome when available. It selects Bun for Bun projects and Node for npm, pnpm or Yarn projects. Set `SLIDEV_RUNTIME` to `bun`, `node` or an absolute runtime path to override this choice. It never installs dependencies.
3. Run `bash scripts/export_public.sh` in the deck. This builds a relative-base SPA with hash routing, native launchers and `exports/<deck>.pdf` with click steps. Use `--force` after changes to external tools or resources. Cached outputs are checked for damage. Replaced outputs are moved to the user’s trash.
4. Copy the complete `exports/` folder. Under `offline-web/`, select Windows.exe, Linux-x64, macOS-Intel or macOS-AppleSilicon. Launchers open a random loopback port. Use `--no-open` to print the URL and Ctrl+C to stop. The shell and batch wrappers can fall back to Python 3.7+ on port 4173. Use the PDF if the device restricts unsigned executables.
5. Test with networking disabled, especially media, animations, presenter mode and JavaScript requests. The static audit covers common HTML and CSS asset references only.

## Simplified Chinese PDF checks

Set `lang: zh-CN` at the top level of the first frontmatter block. Check that both online and offline HTML have `<html lang="zh-CN">`. Keep `Noto Sans CJK SC` ahead of system fallbacks in the CSS. Use the deck’s own language for other locales.

Run `pdffonts exports/<deck>.pdf` after direct exports. The portable script checks fresh and cached PDFs for decks marked `zh-CN` or `zh-Hans`. With Poppler installed it rejects a known Japanese fallback when no recognized Simplified Chinese family appears. Mixed fonts trigger a warning. Review intentional multilingual content and custom font names manually. If the check is skipped, install Poppler utilities or inspect the font list in a PDF viewer.

Render representative pages with `pdftocairo` and inspect regular and bold glyphs such as 聆 and 复. Text extraction alone cannot verify glyph shapes. Keep solid title text in `.print-slide-container` because Slidev uses screen media during PDF export.
