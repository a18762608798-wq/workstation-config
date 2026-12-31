# Communications Physics Article formatting

Use the journal’s [Formatting Guidelines](https://www.nature.com/commsphys/submit/formatting-guidelines)
for article structure, style, figures and supplementary files. The following
summarises that guide for research Articles. Check the live submission system
for current file and review options. Do not infer review defaults from published PDFs.

## Manuscript

- Start with a title page including all authors, affiliations, a corresponding
  author marked with an asterisk and their email. Mark equal contributions only
  when confirmed. Adapt identifying details if double-anonymous review is selected.
- Aim for a descriptive title of at most 15 words. Keep the abstract accessible,
  free of citations and within the recommended 150–250 words.
- Label the opening section Introduction and close it with the main findings.
  The journal accepts Methods after Introduction or after Discussion. Results
  and Discussion can be combined with topical subheadings. End the Discussion
  with a summary or add a separate Conclusions section without subheadings.
- Include Methods for experimental or computational work. Purely theoretical
  papers may omit it. If the work uses statistical analyses, include a Methods
  subsection headed **Statistical Analyses**. State sampling, independent units,
  uncertainty definitions and analysis details.
- Use no more than three heading levels. Around 5,000 words of main text excluding
  Methods, 10 main figures and tables combined and about 70 references are planning
  recommendations. Keep supplements outside the main count.
- Prepare data availability, code availability when applicable, acknowledgements
  and funding, author contributions and competing interests. Verify access terms,
  roles and declarations with the authors. Leave unconfirmed details clearly
  flagged in a draft. The local templates use a conventional order for end matter.

## Local LaTeX workflow

The journal recommends Springer Nature’s LaTeX template. This workstation provides
a portable review layout using the standard article class, 12 pt text, one column,
line numbers, square numeric natbib citations in appearance order and naturemag
with BibTeX. These are local build choices following the journal’s style suggestions.
Keep equations editable. Number cited equations and use parenthesised references.
Check bibliographic metadata and preprint identifiers in the compiled PDF.

Copy the applicable files from assets/templates/commsphys/ into docs/paper/. Build there
with `latexmk -pdf -bibtex main.tex` and `latexmk -xelatex -bibtex main-zh.tex`.
The Chinese reading copy uses project fonts in assets/fonts/noto-serif-cjk/.
Keep figure paths and the shared references.bib relative to the paper directory.
Use `latex_checker.py --venue commsphys` on the main manuscript. Check conditional
requirements, author statements and actual PDF layout manually.

## Submission files

- Prepare a ZIP with editable LaTeX, bibliography inputs and figure files.
  Test compilation in a clean directory with no external file dependencies.
  Follow the portal for any request to inline the generated bibliography.
- Embed figures near their first mention and supply each as a separate file.
  See [artwork notes](commsphys-figures.md).
- Use supplementary.tex or supplementary-zh.tex for a separate combined PDF.
  Repeat the article title and full author list on its first page. Group
  supplementary figures, small tables and text in that order where possible.
  Refer to supplementary material explicitly in the main article and check all
  cross-file numbers after any edit. Proofread this PDF before upload.
