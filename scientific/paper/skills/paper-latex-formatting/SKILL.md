---
name: paper-latex-formatting
description: Handle LaTeX formatting, templates, and styling for academic papers. Set up journal/conference templates (PRA, Communications Physics, ICML, ICLR, NeurIPS, AAAI, ACL), fix formatting issues, manage packages, and ensure venue-specific compliance. Use when setting up a paper template, fixing LaTeX formatting, or preparing submission. Does NOT draft or revise prose content, position combined floats/subfigures, or scale figure sizes.
---

# LaTeX Formatting

Set up and manage LaTeX formatting for academic papers.
For prose, first read [writing-policy.md](../paper-writing-section/references/writing-policy.md) (retain informative scientific qualifications, drop repetitive defensive wording). Prose-only changes normally need TeX checks and compilation; inspect the PDF only when requested, when it is the only input, or for a concrete layout issue.

Before creating or adapting a template, read `docs/README.md` for fixed paths. Follow the path contract and font setup (`assets/fonts/noto-serif-cjk/` and `install-fonts.sh`) in [venue-templates.md](references/venue-templates.md).

## Input

- `$0` — Action: `setup`, `fix`, `check`
- `$1` — Venue name (for `setup`) or `.tex` file path (for `fix`/`check`)

## Scripts

Run with the project's Python interpreter (e.g. `.CondaPkg/.pixi/envs/default/bin/python` when `CondaPkg.toml` is present, or `python3` for stdlib-only scripts).

```bash
# Pre-submission format checker (word count, required sections via recursive \input{}, TODOs, anon, env checks, stats)
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue pra
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue commsphys
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue neurips --check-anon

# Auto-fix after checking (applies clean_latex.py, writes main_fixed.tex)
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue pra --fix

# Clean LaTeX text (skips math environments; flags: --dry-run, --tables-only)
python3 .agents/skills/paper-latex-formatting/scripts/clean_latex.py \
  --input docs/paper/main.tex --output docs/paper/main_cleaned.tex

# Validate citations & figures independently per language (--tex recursively expands uncommented \input{})
python3 .agents/skills/paper-gamma-hunter/scripts/validate_citations.py \
  --tex docs/paper/main.tex --bib docs/paper/references.bib --check-figures
python3 .agents/skills/paper-gamma-hunter/scripts/validate_citations.py \
  --tex docs/paper/main-zh.tex --bib docs/paper/references.bib --check-figures
```

## References & Templates

- Bundled templates: `assets/templates/pra/` (`main.tex`, `main-zh.tex`) and `assets/templates/commsphys/` (`main.tex`, `main-zh.tex`, `supplementary.tex`, `supplementary-zh.tex`)
- Venue specs, path contract, fonts, packages, commands: [venue-templates.md](references/venue-templates.md)
- PRA class options, front matter order, citations, floats, length: [pra-notes.md](references/pra-notes.md) (REVTeX 4.2 Author's Guide)
- PRA language and argument moves: [pra-writing-style.md](references/pra-writing-style.md) (15 PRA quantum papers 2021–2026 + APS guides)
- PRA figure placement & stuck floats (mechanics in `paper-figure-layout`): [pra-figures.md](references/pra-figures.md)
- Communications Physics structure, stats, declarations, supplement: [commsphys-notes.md](references/commsphys-notes.md)
- Communications Physics voice & section moves: [commsphys-writing-style.md](references/commsphys-writing-style.md)
- Communications Physics artwork, panel letters, legends, separate files: [commsphys-figures.md](references/commsphys-figures.md)

## Actions

- **`setup`**: Copy the venue template from `assets/templates/` into `docs/paper/`, adapting paths to `docs/README.md` (create directories only when needed). Enable `hyperref` (`colorlinks=true`, `bookmarksnumbered=true`; add `unicode=true` for XeLaTeX CJK twins) in both `main.tex` and `main-zh.tex`. For Chinese twins, verify both OTFs and `LICENSE` exist in `assets/fonts/noto-serif-cjk/` and compile from `docs/paper/` with `xelatex`.
- **`fix`**: Fix unescaped special chars, math mode errors, float placement, overfull/underfull boxes, and cross-reference issues.
- **`check`**: Run `latex_checker.py`. Verify page count, anonymization, required sections, TODO markers, figure links (`\includegraphics` / `\graphicspath` vs compilation directory and existing products; remove obsolete search paths and reconcile conflicting examples), and file-based CJK font paths / `LICENSE`. If figures were regenerated, verify actual plotting fonts and embedded PDF fonts.

## Related Skills

- Writing: [paper-writing-section](../paper-writing-section/)
- Citations: [paper-gamma-hunter](../paper-gamma-hunter/)
- Figure placement: [paper-figure-layout](../paper-figure-layout/)
- Compile directly with the project's configured tools; no compilation skill is required.
