---
name: cli
description: Slidev command-line interface reference
---

# CLI Commands

The examples use `slidev` as shorthand for the installed project CLI. Check workspace scripts, the target entry and output directories before running a command.

## Dev Server

```bash
slidev [entry]
slidev slides.md
```

Options:
| Option | Default | Description |
|--------|---------|-------------|
| `--port` | 3030 | Server port |
| `--open` | false | Open browser |
| `--remote [password]` | - | Listen publicly and enable remote control |
| `--bind` | 0.0.0.0 | Bind address in `--remote` mode |
| `--base` | / | Base URL path |
| `--log` | warn | Log level |
| `--force` | false | Force optimizer re-bundle |
| `--theme` | - | Override theme |

Examples:
```bash
slidev --port 8080 --open
slidev --remote mypassword
slidev --base /talks/my-talk/
```

## Build

```bash
slidev build [entry]
```

Options:
| Option | Default | Description |
|--------|---------|-------------|
| `--out` | dist | Output directory |
| `--base` | / | Base URL for deployment |
| `--download` | false | Include PDF download |
| `--theme` | - | Override theme |
| `--without-notes` | false | Exclude presenter notes |

Examples:
```bash
slidev build --base /my-repo/
slidev build --download --out public
slidev build slides1.md slides2.md  # Multiple builds
```

## Export

```bash
slidev export [entry]
```

Options:
| Option | Default | Description |
|--------|---------|-------------|
| `--output` | - | Output filename |
| `--format` | pdf | pdf / png / pptx / pptx-editable / md |
| `--timeout` | 30000 | Timeout per slide (ms) |
| `--range` | - | Slide range (e.g., 1,4-7) |
| `--dark` | false | Export dark mode |
| `--with-clicks` | false | Include click steps |
| `--with-toc` | false | PDF table of contents |
| `--wait` | 0 | Wait ms before export |
| `--wait-until` | networkidle | Wait condition |
| `--omit-background` | false | Transparent background |
| `--executable-path` | - | Browser path |

Examples:
```bash
slidev export
slidev export --format pptx
slidev export --format png --range 1-5
slidev export --with-clicks --dark
slidev export --timeout 60000 --wait 2000
```

## Format

```bash
slidev format [entry]
```

Formats the slides markdown file.

## MCP Server

```bash
slidev mcp [entry]
```

Starts an MCP (Model Context Protocol) server over stdio for AI agents to inspect and edit the slides. When a dev server is running, an HTTP MCP endpoint is also available at `http://localhost:<port>/__mcp`. See [tool-mcp](tool-mcp.md).

## Theme Eject

```bash
slidev theme eject [entry]
```

Options:
| Option | Default | Description |
|--------|---------|-------------|
| `--dir` | theme | Output directory |
| `--theme` | - | Theme to eject |

Extracts theme to local directory for customization.

## Example for a standalone npm package

In package.json:
```json
{
  "scripts": {
    "dev": "slidev",
    "build": "slidev build",
    "export": "slidev export"
  }
}
```

With arguments (note `--`):
```bash
npm run dev -- --port 8080 --open
npm run export -- --format pptx
```

## Presenting with pnpm (Local & SSH)

In a `pnpm` workspace (`pnpm-lock.yaml` / `packageManager: "pnpm@..."`):

```bash
# Local desktop (opens browser)
pnpm run dev
pnpm exec slidev slides.md --open

# SSH / headless session (loopback + SSH port forwarding)
pnpm run dev -- --no-open --port 3030
pnpm exec slidev slides.md --no-open --port 3030

# SSH / remote direct access (LAN or Tailscale)
pnpm exec slidev slides.md --remote=your_password --bind 0.0.0.0 --port 3030 --no-open
```

Prefer `pnpm exec slidev ...` when `package.json` wraps shell commands or hardcodes `--open` that would fail over headless SSH. See [presenter-remote](presenter-remote.md) for SSH port forwarding and proactive post-edit preview rules.

## Boolean Options

```bash
slidev --open           # Same as --open true
slidev --no-open        # Same as --open false
```

## CLI version

Use the version locked by the owning package. Follow the project setup instructions if the local CLI is missing.
