# Communications Physics Writing Style (language, not formatting)

Sources: *Communications Physics* (`nature.com/commsphys`) editorial criteria,
Nature Portfolio writing guidelines, and structural conventions of published
*Communications Physics* research Articles (`10.1038/s42005-...`).
Formatting (class options, section order, declarations, lengths) lives in
`commsphys-notes.md` / `commsphys-figures.md`; this file covers **audience,
narrative structure, and prose moves only**.
Apply `../../paper-writing-section/references/writing-policy.md` when revising prose.

## Core readership & voice

- **Cross-subfield physics audience:** Unlike PRA (which addresses atomic,
  molecular, optical, and quantum specialists directly), *Communications Physics*
  publishes across all branches of physics and asks that the **Abstract,
  Introduction, and Discussion** be understandable to physicists outside your
  immediate sub-discipline.
- **Direct, active, evidence-led voice:** Prefer active verbs (`We demonstrate`,
  `We construct`, `Our simulations show`) over passive evasions. State the
  physical advance clearly without hype adjectives (`revolutionary`,
  `groundbreaking`, `unprecedented`).
- **Lead with the physics, defer heavy machinery to Methods:** Keep the main
  narrative (Introduction → Results → Discussion) focused on physical
  mechanisms, key equations, and quantitative findings; move lengthy
  derivations, numerical hyperparameters, and experimental protocols into
  **Methods** (or Supplementary Information).

## Abstract (150–250 words recommended, no citations)

Follow the classic Nature Portfolio four-beat narrative arc in one concise
paragraph with **zero citations** and minimal acronyms:

1. **Broad context (1–2 sentences):** Introduce the general physical phenomenon
   or challenge in terms accessible to any physicist.
2. **Specific gap (1–2 sentences):** Pinpoint what remains unknown, limited, or
   unresolved in current approaches.
3. **Core advance (1–2 sentences):** State the main result clearly (often
   anchored by `Here, we show / demonstrate / develop ...`) with key
   quantitative outcomes and regime/conditions.
4. **Broader impact (1 sentence):** Explain what new physics, capability, or
   cross-disciplinary insight this unlocks.

## Introduction

- Include an explicit Introduction heading after the abstract. Follow the
  [journal formatting guide](https://www.nature.com/commsphys/submit/formatting-guidelines).
- Keep focused (~500–800 words typical for a ~5,000-word Article): motivate the
  problem broadly, synthesize directly relevant prior literature by theme (no
  laundry-list citations), expose the exact physical bottleneck, and close with
  a clear final paragraph summarizing what this work accomplishes and why it
  matters.
- Define specialized subfield terms at first use rather than assuming niche
  jargon is universal across physics.

## Results (topical subheadings)

- Organize Results into logical stages with **short, informative subheadings
  (aim for about 60 characters where practical)** that guide a broad reader through the argument (e.g.,
  `Scaling of estimation error under realistic noise` rather than generic
  `Simulation 1`).
- Keep **what was observed** distinct from **speculative interpretation** (save
  broader speculation and cross-field implications for Discussion).
- Pair every quantitative claim with its metric, regime, baseline, and
  uncertainty (no naked numbers).
- Introduce figures by physical result first, then cite the panel
  (`The fidelity decays exponentially with circuit depth (Fig. 1a)` rather than
  chained `Fig. 1a shows... Fig. 1b shows...`).
- When referencing technical details deferred to **Methods**, add a concise
  forward pointer (`see Methods`) so the main text stays self-contained at the
  conceptual level.

## Discussion

- Synthesize how the findings advance physical understanding beyond the specific
  system studied; connect back to the broader physics questions posed in the
  Introduction.
- Compare explicitly with competing approaches or prior benchmarks.
- State physical assumptions, parameter regimes, and concrete limitations
  matter-of-factly (informative scope boundaries, not repetitive apologetic
  hedging).
- Close with concrete, testable next steps or implications for adjacent physics
  subfields.

## Methods

- Written in past tense for executed procedures/simulations and present tense
  for mathematical definitions and general model equations.
- Organize under clear subheadings mirroring the Results workflow (e.g.,
  `Model Hamiltonian`, `Numerical simulation details`, `Statistical Analyses`).
- Include a subsection headed Statistical Analyses when statistical analyses are used.
- Must contain enough detail (parameters, convergence criteria, error-bar
  definitions, software versions) for an independent group to reproduce the
  results without guessing.

## Special Collections / Focus Issues

- When submitting to a *Communications Physics* Collection (专题特刊), frame
  the Introduction's motivation and the Discussion's broader significance so the
  connection to the Collection's theme is unmistakable—while ensuring the paper
  still meets the journal's standard criteria for original physical advance and
  broad physics interest.

## Anti-patterns (reject)

- Writing the Introduction or Abstract in narrow subfield jargon opaque to
  physicists from neighboring domains.
- Putting citations, undefined acronyms, or raw implementation details in the
  Abstract.
- Interrupting the results with lengthy implementation details. Methods can follow
  Introduction or Discussion. A combined Results and Discussion is also possible.
- Omitting applicable `Data availability`, `Code availability`, `Author
  contributions`, or `Competing interests` statements.
- Using US spelling `Acknowledgments` inconsistently alongside UK-style Nature
  Portfolio conventions (standardize `Acknowledgements` and keep spelling
  consistent across the manuscript).
- Overclaiming with hype adjectives (`breakthrough`, `paradigm shift`,
  `unprecedented`) instead of concrete quantitative or conceptual positioning.

## Use

- `paper-latex-formatting`: load alongside `commsphys-notes.md` whenever
  drafting or revising *Communications Physics* prose, subheadings, or captions.
- `paper-writing-section`: combine with
  `../../paper-writing-section/references/section-tips.md` and
  `../../paper-writing-section/references/writing-policy.md` (common writing
  policy and scientific accuracy always take precedence over stylistic
  templates).
