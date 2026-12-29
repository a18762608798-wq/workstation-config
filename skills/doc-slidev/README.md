# Slidev skill

This user-level skill is enabled by explicit request. Keep it under `~/.agents/skills/doc-slidev/`. Preserve the manual invocation setting, local references, assets and export templates when merging upstream changes.

## What's Included

The skill covers the following topics.

- **Core Syntax** - Markdown syntax, slide separators, frontmatter
- **Animations** - Click animations, transitions, motion effects
- **Code Features** - Line highlighting, Monaco editor, code groups, magic-move
- **Diagrams** - Mermaid, PlantUML, LaTeX math
- **Layouts** - Built-in layouts, slots, global layers
- **Presenter Mode** - Recording, timer, remote access
- **Exporting** - Single-file interactive HTML by default, optional PDF on request, SPA hosting

## Usage

Ask the agent to use the `doc-slidev` skill and identify the target deck. Follow its project instructions and README for the runtime, scripts and deployment process. Use the [offline export template](references/core-exporting.md#standalone-template) only for an independent deck without an exporter.

### Example Prompts

```
Use the slidev skill to create a Slidev presentation about TypeScript generics with code examples
```

```
Use the slidev skill to add a two-column slide with code on the left and explanation on the right
```

```
Use the slidev skill to set up click animations to reveal bullet points one by one
```

```
Use the slidev skill to configure the presentation for PDF export with speaker notes
```

## Documentation

- [Slidev Documentation](https://sli.dev)
- [Theme Gallery](https://sli.dev/resources/theme-gallery)
- [Showcases](https://sli.dev/resources/showcases)

## License

MIT
