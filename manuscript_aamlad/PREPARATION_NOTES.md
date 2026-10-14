# AAMLAD-2026 preparation: paper I

Prepared 13 October 2026 from `r23-development@49db899` on the separate branch
`codex/aamlad-2026`. Neither the submitted NeurIPS manuscript nor the journal draft
was overwritten. No simulation, local numerical experiment or pytest run was performed.
The PDFs are author-review drafts; no submission, push or public release was performed
by this manuscript preparation.

## Files and build

- `main.tex` / `main.pdf`: anonymous at the user's explicit request on 13 October,
  because the author composition has changed. The previous author list is absent
  from the new manuscript source. No author names, affiliation, email or ORCID are
  invented. A revised list and contact details are needed before any named version.
- `anonymous.tex`: a compatibility wrapper for the same source. `main.pdf` is the
  deliverable; a duplicate anonymous PDF is not needed.
- `llncs.cls` and `splncs04.bst`: Springer LNCS template v2.25, downloaded by the venue
  audit from Springer's current author instructions. Font choices follow `samplepaper.tex`.
- `refs.bib` and `figures/`: separate copies; original files remain unchanged. Four
  figures and four tables are in the paper.
- `evidence/`: 130 unchanged CSV/JSON files from the stored runs, including labelled
  invalid historical columns. `SOURCE_MANIFEST.tsv` records their original relative
  project path, byte count and SHA-256. This subset is not the complete raw-data archive.

Build from this directory with `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`
and the same command for `anonymous.tex` if a duplicate build is wanted. The draft has 13 pages,
including references, comfortably within the conservative 6–15 page target. No margin,
font-size or line-spacing hacks were applied. The final build has no undefined citations,
undefined references or overfull boxes; a font-package `vec` warning does not affect any
equation used in the manuscript. All pages were rendered and visually inspected.
Figure descriptions accompany each of the four figures for accessible production.
The owner confirmed on 13 October that the revised author group has no competing interests;
the manuscript now includes that declaration. Author names remain omitted by instruction.

## Content changes

The workshop version concentrates on the independent-observation correction and practical
calibration. The long covariance-transposition derivation of serial dependence is reserved
for the journal manuscript. The AAMLAD text retains the measured AR(1), Bartlett and
prewhitening boundaries. It frames the application as PCA and multivariate correlation
screening; it does not invent learned-detector experiments or anomaly benchmark results.

The following corrections address F-86/F-132/F-135 and the Sim2Sci reviews:

- The constant 3.581 was estimated on a 5 × 5 exploratory grid, not on K={8,20,45}.
  Four of nine subsequent evaluation geometries overlap that grid; eight of thirty
  published-table comparison geometries also overlap. Draws are fresh but those shapes
  are not all held out. The entirely new F-77 grid is identified separately.
- The true first preregistered-grid run is the GPU result 0.0998 / 0.00225. The CPU
  result 0.054 / 0.0029 is a replication. Its declaration was in the pre-run notebook,
  not a git registration. The weakness of the maximum-deviation criterion is explicit.
- The correction form is suggested by a moment identity and by prior Patterson moment
  matching. The fitted constant is not derived. Later bootstrap intervals are intervals
  on a later reference grid, not uncertainty from the original fit.
- R33 is retrospective. R34's post-pilot hypothesis change is disclosed. Sensitivity,
  drift over window lengths, and the small-K/worst-configuration error are visible.
- The Monte Carlo result is an unresolved difference, not superiority or proven
  statistical equivalence. Worst-configuration numbers use the same evaluation sample.
- Augmentation error 0.31 comes from the corrected R23 run; invalid historical columns
  and placeholder zeros were not overwritten. R23 output confirms the original recovery.
- MTBLS1 is a failure boundary for skewed Pearson data: the small threshold difference
  corresponds to about 0.04 rejection at nominal 0.01. It is not described as a passed
  real-data calibration test.
- The far-tail ranges are separated by pipeline. Equivalent simulation budgets have
  configuration spread and uncertainty. Timings are restricted to the measured cloud
  reference implementation, and cached/optimized baselines are acknowledged.
- Pair-specific effective correlation lengths do not prove that no scalar threshold
  adjustment could exist. That unsupported journal-draft inference was omitted.
- The exact Beta model assumes a continuous null law. Its use for the finite discrete
  rank spectrum is disclosed as an approximation. Overlapping-window error control
  is explicitly outside this single-window calibration.
- Generative-AI disclosure covers prior Claude assistance and substantive Codex/OpenAI
  assistance in October. It does not assert that the authors have already approved this
  version or that AI checks replace human review.

## Scientific limitations that remain

The constant has no completed derivation, and its later best fit differs from the frozen
value. The original fitting sample does not have a new uncertainty analysis; the reported
bootstrap uses later samples. The small benchmark grid overlaps fitting geometries. The
far-tail budget model for ranks treats discrete support as effectively continuous. No
multivariate-screening accuracy claim can be extended to arbitrary dependence, marginal
distributions, tie patterns, heterogeneous AR coefficients or automated filter selection.
The metabolomics Pearson test shows a material residual. No downstream ML/anomaly
benchmark was run for this adaptation.

## Before an author submits

The authors need to review the revised scientific claims, disclosure, interests statement
and workshop scope; supply the updated author list, affiliations and contact details
if a named submission is required by the organizers;
and choose who will present. The workshop conditions, deadline and potential journal
overlap should be handled using the venue audit. Rejected workshop versions were
nonarchival, but this draft is not simultaneously submitted to a journal.

For sharing, send only the chosen PDF initially. A source archive should contain this
directory's TeX, template, bibliography, used figure PDFs, notes, evidence and manifest,
excluding transient `.aux/.log/.bbl/.blg/.fls/.fdb_latexmk/.out` products. The executable
`corrcalib` package is at `../src/`, with `../pyproject.toml`, dependency and reproducibility
instructions. The final reviewer source supplement includes the complete frozen run records,
raw arrays and executed notebooks supporting the reported results, separately from this
manuscript's 130-file tabular subset. Its package layout and provenance are documented in
`../docs/AAMLAD_ARTIFACTS.md`. The smaller tabular subset does not by itself reproduce all
simulations, and no permanent public code archive is claimed.

The repository README now summarizes the current AAMLAD version and distinguishes it from
historical material. The original workshop PDF still contains superseded claims and remains
preserved. Reviewer artifact instructions distinguish the historical release from later runs.

## PCA framing revision, 13 October 2026

The title, abstract and introduction now foreground the decision supported by the evidence:
whether a leading principal component exceeds what independent noise would produce. The
existing one-factor result (up to 30.7 percentage points) is prominent, with an explicit
warning that nominal levels are equal but realized false-alarm rates are not. No learned
model, anomaly benchmark or estimate of the complete number of components is claimed.

A fourth table summarizes supported input conditions and the checks required for ranks,
Pearson correlations, rare alarms, serial dependence and repeated windows. The conclusion
connects calibration to that decision and acknowledges reuse of cached Monte Carlo thresholds
at a fixed geometry. The rewritten README removes superseded held-out-grid, derivation,
MetaboLights-success, augmentation and literally zero-cost statements. No scientific input,
constant, experiment, code, figure or evidence file was changed in this revision.


## Build and verification of the framing revision

The final manuscript is 13 pages, including references, with four figures and four tables.
On 14 October 2026, proofreading improved the flow without changing results. A standalone
visual abstract was also added (`figures/fig_visual_abstract.pdf`, editable
`figures/fig_visual_abstract.svg`) for presentations and outreach. It is excluded from the
submission manuscript because its lettering would be below Springer's 6 pt minimum at LNCS
text width. The paper retains four figures and 13 pages.
The anonymous affiliation placeholder now matches the companion paper.
It uses the LNCS class's native numbered bibliography and citations; the previous `natbib`
package chose a chapter-style bibliography because LNCS defines a chapter command. Removing
that package restores standard LNCS references without changing margins, fonts or spacing.
The 14 October Tectonic rebuild has no undefined citations, references or overfull
boxes; it reports two harmless underfull vertical boxes. The font-package `vec` warning
remains. The final PDF has 13 pages; its title page and revised text page were visually
checked. The 130 evidence files match every original size and SHA-256 in
`SOURCE_MANIFEST.tsv`. The promoted 30.7 percentage-point result is the stored 30.715 at
K=10, w=100, factor strength 0.08; the explicit equal-nominal-rate caveat remains.

## Graphical abstract integration, 14 October 2026

The compact vector graphical abstract `figures/fig_graphical_abstract.pdf` was added
as Fig. 1 after the abstract. Tectonic rebuilt `main.pdf`: 13 pages, with the figure
at the top of page 2. The wide outreach graphic mentioned above remains excluded.
That graphical-abstract build had SHA-256
`4ce04a23a4a102d81679bb593898b53defcae00b688e82745baf483fc5d9e65e`.

## Narrative revision, 14 October 2026

The opening now leads with the conservative null result; the abstract states the
correction, empirical constant, new-grid check and application limits without the
full experiment inventory. Redundant downstream-model caveats and the stray
financial-panel sentence were removed. Figures and numerical evidence did not
change. Tectonic built a 12-page anonymous `main.pdf`; the opening, graphical
abstract and final pages were visually inspected. That editorial build SHA-256: f8eaaf6c11ea640f377d2b037bb50fbfee1bbbf3a82f07c730e64fd2594e718c.

## Layout repair, 14 October 2026

The 13-page anonymous PDF was rebuilt after fixing figure and table placement.
All pages were rendered and visually inspected; the first-page introduction is
complete before the graphical overview on page 2. The measured results, tables
and figure artwork are unchanged. Current main PDF SHA-256: 3b6fe983fdcd721d1158a637396ef1eb79f7e6a1d5d5e8cf1549a420911ab6a0.
