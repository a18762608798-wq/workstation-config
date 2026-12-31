# Conference Venue Templates Reference

## Venue Specifications

| Venue | Pages | Columns | Style | Anonymous | Refs Extra |
|-------|-------|---------|-------|-----------|------------|
| NeurIPS | 9 | 1 | neurips_2025.sty | Yes | Yes |
| ICML | 8 | 2 | icml2025.sty | Yes | Yes |
| ICLR | 9 | 1 | iclr2025_conference.sty | Yes | Yes |
| AAAI | 7+1 | 2 | aaai25.sty | Yes | 1 extra |
| ACL/EMNLP | 8 | 2 | acl.sty | Yes | Yes |
| CVPR/ICCV | 8 | 2 | cvpr.sty | Yes | Yes |
| ICBINB | 4 | 2 | icbinb.sty | Yes | Yes |
| PRA | flexible | 2 (reprint default; preprint only for review drafts) | revtex4-2.cls | No | apsrev4-2.bst auto |
| CommsPhys | ~5,000 words excluding Methods, ~10 display items | 1 in local review template | article.cls + naturemag.bst (or sn-jnl.cls) | Optional (double-blind opt-in) | naturemag.bst / sn-nature.bst |
| arXiv | ∞ | 1 | article.cls | No | N/A |

## Shipped Templates

- `assets/templates/pra/main.tex` — PRA manuscript template derived from the
  official APS REVTeX 4.2 `apstemplate.tex` (default
  `\documentclass[aps,pra,reprint,groupedaddress]{revtex4-2}`).
  Copy to `docs/paper/main.tex`, pair with `docs/paper/references.bib`
  (`\bibliography{references}`); reuse the figure products in `figs/<feature>/`
  according to `docs/README.md`, without a manuscript-local figure copy.
- `assets/templates/pra/main-zh.tex` — Chinese twin of the above
  (REVTeX + xeCJK, file-based Noto Serif CJK SC). Copy to
  `docs/paper/main-zh.tex`, shares `references.bib` and the existing
  `figs/<feature>/` products with the English version. MUST compile with xelatex
  (`latexmk -xelatex -bibtex`); for archiving/reading, submission
  stays English-only. Compile from `docs/paper/`; the template loads
  `../../assets/fonts/noto-serif-cjk/NotoSerifCJKsc-Regular.otf` and
  `NotoSerifCJKsc-Bold.otf`. Keep the upstream SIL OFL `LICENSE` alongside
  the fonts. Do not depend on an installed CJK family name or root-level OTFs.
  The `revtex4-2.cls` class and `apsrev4-2.bst` style ship with TeX Live,
  no download needed (`kpsewhich revtex4-2.cls` to verify).
- `assets/templates/commsphys/main.tex` — *Communications Physics* (Nature Portfolio)
  manuscript template using standard TeX Live `article.cls` + `authblk` +
  `natbib` (`[numbers,square,sort&compress]`) + `naturemag.bst` (compiles out of the box
  with zero external proprietary downloads; see `references/commsphys-notes.md`
  if a project opts into Springer Nature's downloadable `sn-jnl.cls`).
  Copy to `docs/paper/main.tex`, pair with `docs/paper/references.bib` and
  `../../figs/<feature>/...`; uses the local 12 pt line-numbered review layout
  (Abstract → Introduction → Results → Discussion → Methods →
  Data/Code availability → References → Acknowledgements → Author contributions
  → Competing interests). Methods may also follow Introduction. See the
  [journal guide](https://www.nature.com/commsphys/submit/formatting-guidelines)
  for alternatives and use the supplementary templates for a separate PDF.
- `assets/templates/commsphys/main-zh.tex` — Chinese twin of the above
  (`article` + `xeCJK`, file-based Noto Serif CJK SC in
  `assets/fonts/noto-serif-cjk/`). Copy to `docs/paper/main-zh.tex`, shares
  `references.bib` and `figs/<feature>/` with the English version; compile from
  `docs/paper/` with `latexmk -xelatex -bibtex main-zh.tex`.
- Other venues above are spec rows only (page/column/style checklist);
  their `.sty` files are NOT bundled — supply the venue file yourself.

## Standard Project Structure

Read `docs/README.md` for the project path contract. Keep template defaults,
directory examples, and generated files consistent with that contract; correct
conflicting examples instead of creating another figure directory, copying
figure assets, or asking permission for routine template fixes. Figure products
stay in `figs/<feature>/` and both manuscript languages reference the same
files; resolve image paths from the actual compilation directory (from
`docs/paper/`, write `\includegraphics{../../figs/<feature>/<figure>.pdf}`).
Set `\graphicspath` only for real, needed directories confirmed by that
contract. The manuscript belongs in `docs/paper/`, planning files in
`docs/planning/`, and bundled CJK fonts with LICENSE in
`assets/fonts/noto-serif-cjk/`. Do not create duplicate planning files, HTML
pages, or root-level font copies. The Chinese template loads fonts by file path
from `docs/paper/`. For a new Chinese template, install the two OTFs and LICENSE
with `bash /opt/workstation-config/scientific/install-fonts.sh <project-root> paper`.
The `plot` option (`... install-fonts.sh <project-root> plot`) copies the
four Times New Roman faces into `assets/fonts/times-new-roman/` for the plotting
helper. From the public checkout, set `WORKSTATION_TIMES_FONT_DIR` to a directory
with the four licensed TTF files. Keep their original licensing notes with the
files. Use `all` when setting up both Chinese typesetting and
figure generation. Existing embedded-font PDFs do not require plotting fonts
just to compile the paper.

```
project-root/
├── docs/paper/
│   ├── main.tex
│   ├── main-zh.tex
│   ├── references.bib
│   ├── sections/
│   ├── tables/
│   └── appendix/
└── figs/
    └── <feature>/
        ├── <figure>.pdf
        └── <figure>.png
```

## Essential Packages (always include)

```latex
\usepackage{amsmath,amssymb,amsthm}  % Math
\usepackage{graphicx}                 % Figures
\usepackage{booktabs}                 % Professional tables
\usepackage{xcolor}                   % Colors (load before hyperref)
\usepackage[
  colorlinks=true,
  linkcolor=blue,
  citecolor=blue,
  urlcolor=blue,
  bookmarksnumbered=true
]{hyperref}                           % Clickable references & bookmarks (add unicode=true for XeLaTeX/CJK)
\providecommand{\doi}[1]{}
\renewcommand{\doi}[1]{\href{https://doi.org/#1}{doi:\nolinkurl{#1}}} % Override revtex4-2's hardcoded Border [0 0 1] on \doi
\usepackage{algorithm,algpseudocode}  % Algorithms
\usepackage{subcaption}               % Subfigures
\usepackage{enumitem}                 % List customization
\usepackage{multirow}                 % Table multi-row
\usepackage{cleveref}                 % Smart references
\usepackage{microtype}                % Better typography
```

## Common Custom Commands

```latex
\DeclareMathOperator*{\argmin}{arg\,min}
\DeclareMathOperator*{\argmax}{arg\,max}
\newcommand{\norm}[1]{\left\| #1 \right\|}
\newcommand{\abs}[1]{\left| #1 \right|}
\newcommand{\ie}{\textit{i.e.}}
\newcommand{\eg}{\textit{e.g.}}
\newcommand{\etal}{\textit{et al.}}

% Remove before submission:
\newcommand{\todo}[1]{\textcolor{red}{[TODO: #1]}}
```

## Anonymization Checklist

- [ ] No author names in `\author{}`
- [ ] No "our previous work [X]" or "we previously showed"
- [ ] No GitHub/institutional URLs
- [ ] No acknowledgments section
- [ ] No grant numbers or funding info
- [ ] Supplementary material is anonymous too
