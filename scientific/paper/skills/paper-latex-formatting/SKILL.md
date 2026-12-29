---
name: paper-latex-formatting
description: Handle LaTeX formatting, templates, and styling for academic papers. Set up journal/conference templates (PRA, Communications Physics, ICML, ICLR, NeurIPS, AAAI, ACL), fix formatting issues, manage packages, and ensure venue-specific compliance. Use when the user needs to set up a paper template, fix LaTeX formatting, or prepare for submission.
---

# LaTeX Formatting

Set up and manage LaTeX formatting for academic papers.
For prose, first read `../paper-writing-section/references/writing-policy.md`:
retain informative scientific qualifications and remove repetitive defensive wording.
Prose-only changes normally need TeX checks and compilation; inspect the manuscript
PDF only when requested, when it is the only input, or for a concrete layout issue.

Read `docs/README.md` for fixed paths before creating or adapting a template.
Reuse the existing figure products in `figs/<feature>/`; both manuscript languages
reference the same files. Resolve image paths from the actual compilation directory
(`../../figs/<feature>/<figure>.pdf` when compiling from `docs/paper/`).
Keep template defaults, directory examples, and generated files consistent with the
project path contract; correct conflicting examples instead of creating another
figure directory, copying figure assets, or asking permission for routine template fixes.
Set `\graphicspath` only for real, needed directories confirmed by that contract.
The manuscript belongs in `docs/paper/`, planning in `docs/planning/`, and CJK
fonts with LICENSE in `assets/fonts/noto-serif-cjk/`. Do not create root-level
copies. The Chinese template loads fonts by file path from `docs/paper/`.
For a new Chinese template, install the two OTFs and LICENSE with
`bash /opt/workstation-config/scientific/install-fonts.sh <project-root> paper`.
The `plot` option supplies the four Times New Roman faces in
`assets/fonts/times-new-roman/` for the plotting helper. Keep their original
licensing notes separate from Noto's SIL OFL.

## Input

- `$0` — Action: `setup`, `fix`, `check`
- `$1` — Venue name (for `setup`) or `.tex` file path (for `fix`/`check`)

## Scripts

Run the helper scripts below with the project's configured Python interpreter
(e.g. `.CondaPkg/.pixi/envs/default/bin/python` when `CondaPkg.toml` is present,
or `python3` for stdlib-only scripts).

### Pre-submission format checker
```bash
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue pra
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue commsphys
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue neurips --check-anon
```

Checks: word count, required sections (recursively expanding `\input{}`), TODO markers, anonymization, mismatched environments, content stats.

### Validate citations and references
```bash
python3 .agents/skills/paper-gamma-hunter/scripts/validate_citations.py \
  --tex docs/paper/main.tex --bib docs/paper/references.bib --check-figures
python3 .agents/skills/paper-gamma-hunter/scripts/validate_citations.py \
  --tex docs/paper/main-zh.tex --bib docs/paper/references.bib --check-figures
```

`--tex` recursively expands uncommented `\input{}` directives from the specified main `.tex` file, so English and Chinese manuscripts in `docs/paper/` can be validated independently without mixing labels.

### Clean LaTeX text (fix special characters)
```bash
python3 .agents/skills/paper-latex-formatting/scripts/clean_latex.py \
  --input docs/paper/main.tex --output docs/paper/main_cleaned.tex
```

Replaces special/non-UTF8 characters with LaTeX equivalents, skips math environments.
Key flags: `--dry-run`, `--tables-only`

### Auto-fix after checking
```bash
python3 .agents/skills/paper-latex-formatting/scripts/latex_checker.py docs/paper/main.tex --venue pra --fix
```

Runs checks then applies clean_latex.py fixes, writing to `main_fixed.tex`.

## References

- Venue specs, project structure, packages, commands: `references/venue-templates.md`
- PRA class options, front matter order, citations, floats, length rules: `references/pra-notes.md` (from the official REVTeX 4.2 Author's Guide)
- PRA language and argument moves (abstract/intro wording, voice, hedging, equation/figure sentences): `references/pra-writing-style.md` (distilled from 15 PRA quantum papers 2021–2026 in `tmp-pra-style` + APS style guides)
- PRA figure placement (width planning, float rules, stuck floats): `references/pra-figures.md` (Author's Guide + APS contributor info; mechanics in `paper-figure-layout`)
- Communications Physics (Nature Portfolio) Article structure, statistical analyses, declarations and supplementary PDF: `references/commsphys-notes.md`
- Communications Physics multidisciplinary physics voice, Nature-style Abstract/Intro/Results/Discussion/Methods moves: `references/commsphys-writing-style.md`
- Communications Physics artwork, panel letters, legends and separate figure files: `references/commsphys-figures.md`

## Action: `setup`
Create `docs/paper/` and main.tex for the specified venue. Use the template
from `references/venue-templates.md`, adapting all example paths to the project
contract; create directories only when they are needed. Enable `hyperref`
(`colorlinks=true`, `bookmarksnumbered=true`; add `unicode=true` for XeLaTeX CJK
twins) in both English and Chinese main `.tex` files so citations,
cross-references, URLs, and PDF bookmarks are clickable. For the Chinese twin, ensure both OTFs
and the upstream LICENSE exist in `assets/fonts/noto-serif-cjk/` and compile
from `docs/paper/` with xelatex. Keep these file paths in generated templates.

## Action: `fix`
Fix common LaTeX issues: unescaped special chars, math mode errors, float placement, overfull/underfull boxes, cross-reference issues.

## Action: `check`
Run `latex_checker.py` for pre-submission validation. Check page count,
anonymization, required sections, TODO markers, figure links, and file-based
CJK font paths / LICENSE. Check `\includegraphics` and any `\graphicspath`
against the compilation directory and the existing figure products; remove obsolete
search paths and reconcile conflicting template examples. If figures were regenerated, also verify actual
plotting fonts and embedded PDF fonts; do not assume a silent fallback matches.

## Related Skills
- Writing: [paper-writing-section](../paper-writing-section/)
- Citations: [paper-gamma-hunter](../paper-gamma-hunter/)
- Figure placement: [paper-figure-layout](../paper-figure-layout/)
- Compile directly with the project's configured tools; no compilation skill is required.
