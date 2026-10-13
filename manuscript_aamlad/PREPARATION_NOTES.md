# AAMLAD-2026 preparation: paper I

Prepared 13 October 2026 from `r23-development@49db899` on the separate branch
`codex/aamlad-2026`. Neither the submitted NeurIPS manuscript nor the journal draft
was overwritten. No simulation, local numerical experiment or pytest run was performed.
The PDFs are author-review drafts; no submission, push or public release was performed.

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
  figures and three tables are in the paper.
- `evidence/`: 130 unchanged CSV/JSON files from the stored runs, including labelled
  invalid historical columns. `SOURCE_MANIFEST.tsv` records their original relative
  project path, byte count and SHA-256. This subset is not the complete raw-data archive.

Build from this directory with `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`
and the same command for `anonymous.tex` if a duplicate build is wanted. The draft has 12 pages,
including references, comfortably within the conservative 6–15 page target. No margin,
font-size or line-spacing hacks were applied. The final build has no undefined citations,
undefined references or overfull boxes; a font-package `vec` warning does not affect any
equation used in the manuscript. All pages were rendered and visually inspected.
Figure descriptions accompany each of the four figures for accessible production.
The interests declaration is explicitly awaiting confirmation by the revised author group;
the existing journal declaration cannot be assumed to bind that as-yet unknown group.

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
The metabolomics Pearson test shows a material residual; the financial panel violates
the independence null. No downstream ML/anomaly benchmark was run for this adaptation.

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
instructions. Include those separately if code is requested. Full arrays and executed
notebooks remain in the project archive; the manifest provides their run linkage but
does not claim the smaller source archive reproduces the simulations by itself.

The historical repository README and `docs/DATA.md` still describe the old data release,
and the old main PDF still contains superseded claims. The introductory README status
points to this version; broad historical-document rewrites were kept outside this change.
