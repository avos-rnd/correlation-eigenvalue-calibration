# AAMLAD-2026 preparation: paper I

**Latest status:** see [named author metadata](#named-author-metadata-2-december-2026)
below, following the [provenance condensation](#provenance-condensation-2-december-2026).
Earlier anonymous stages, page counts and hashes are historical, not the current PDFs.
A local named submission-review package is prepared; final editorial/portal approval
and actual submission are not claimed.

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
and figure artwork are unchanged. Historical baseline main PDF SHA-256: 3b6fe983fdcd721d1158a637396ef1eb79f7e6a1d5d5e8cf1549a420911ab6a0.

## Anonymous minor revision, 2 December 2026

### Scope and status

Executed the scientific/editorial portions of the supplied revision plan against
`02a199d87a6f0525a29db87bc20f22aff8eed471`, on
`integration/aamlad-2026-revision`. At the initial edits-only stage the owner
confirmed an anonymous internal-review copy and excluded final packaging and push.
A subsequent direct instruction authorized publishing the reviewed source changes
to the existing repository, but not a final source ZIP, Authors' response,
camera-ready release or Meteor submission. No new simulations, constant refit or
real-data benchmark was run. The scientific package source is unchanged.

### Text and Figure 1

- Added the preprocessing example and two references; El Karoui's result is
  correctly limited to complex white Wishart matrices. Publisher-deposited
  metadata checked through [Crossref for El Karoui](https://api.crossref.org/works/10.1214%2F009117906000000502)
  and [Crossref for Johnstone–Paul](https://api.crossref.org/works/10.1109%2FJPROC.2018.2846730).
- Replaced criterion-only abstract wording with the first new-grid FPR range;
  Section 4 retains both original criteria and measured L/max errors, adds CPU
  and GPU FPR ranges, and states the absence of an independent version-control
  timestamp. Both bootstrap schemes and window-length transfer limits remain.
- Clarified the one-factor comparison and identical fixed-geometry ROC: the
  30.7-percentage-point nominal-level difference is not a size-matched advantage.
  The MC conclusion distinguishes 1%, 5% and the modeled far-tail budget.
- For the authorized source push, availability links the public implementation,
  revised manuscript source and unchanged evidence, while distinguishing this
  anonymous author-review copy from a final camera-ready release. The artifact
  ZIP is linked directly; the historical release's old private-access description
  is explicitly marked obsolete in the navigation documentation. Missing C1
  window arrays, selected R34 tails and the corrected augmentation caveat remain
  disclosed.
- Revised prose/caption and new reference titles use the same dark-blue `rev`
  macro. The truthful AI disclosure now includes December assistance with the
  manuscript, Figure 1 and verification; it does not claim new packaging or
  editorial/author approval.
- Replaced Figure 1's illustrative bars with a vector two-panel graphic. The
  script [build_graphical_abstract.py](figures/build_graphical_abstract.py) joins
  [CPU grid](evidence/CALIB_PAPER_CPU/grid.csv), column `FPR_johnstone`, with
  [R33 per-cell sensitivity](evidence/R33/c_sensitivity_r2_cells.csv), column
  `FPR`, filtered to `implementation=cpu`, `alpha=0.01`, `c=3.581`. Exactly 18
  unique matching `(K,w)` keys are required. Probability is converted to percent
  once. Unadjusted min/median/max: 0/0.0625/0.165%; calibrated:
  0.665/0.9625/1.170%. These are the same 20,000-window CPU cells, not Table 3's
  multimillion-window sample.
- All 18 points per method keep their true numeric x positions; deterministic
  collision-aware y-only separation and distinct marker shapes preserve print
  readability in greyscale. The zero-rate marker and first flow box are not
  clipped. Caption, LaTeX Description and the first accessible-description entry
  agree. Figure 2 and all other evidence artwork remain unchanged.

### Build and verification

The revised [main.pdf](main.pdf) is **14 pages**, with five figures and four
tables; all 14 pages were rendered and visually checked. SHA-256:
`5fab6e2ddacfd954c3925477bda8d594dc635e77a510211e8550514f7379c30b`.
It is an anonymous reading copy, not a final submission asset.

Tectonic 0.17.0 built the PDF with the existing LNCS class and fonts, including
BibTeX. The system TeX Live lacks the newtx packages, so the isolated Tectonic
binary was used rather than altering fonts or page geometry. Its official
[release asset](https://github.com/tectonic-typesetting/tectonic/releases/expanded_assets/tectonic%400.17.0)
SHA-256 was checked before execution. The final log has no overfull boxes,
undefined references or undefined citations; font-request diagnostics and
underfull vertical-box warnings remain. No margins, font sizes or line spacing
were changed. Both PDF and PNG Figure 1 previews were regenerated on CPU.

| Check | Observed result |
|---|---|
| `PYTHONPATH="$PWD/src" python3 -m pytest tests/test_graphical_abstract.py` | 15 passed; loader, filters, pairing, units, invalid data, print dodge, outputs and data-driven rendering checked. |
| `PYTHONPATH="$PWD/src" python3 -m pytest` | 155 passed, 1 pre-existing failure; not an all-green suite. |
| Same suite with `--deselect=tests/test_tracy_widom.py::test_cdf_is_a_distribution_function` | 155 passed, 1 deselected. |
| Evidence manifest audit | All 130 files match original sizes and SHA-256; [SOURCE_MANIFEST.tsv](SOURCE_MANIFEST.tsv) unchanged. |
| Metadata/accessibility checks | Abstract matches [METADATA.txt](../submission/METADATA.txt); Figure 1 descriptions agree; citation YAML parses. |
| Diff gate | `git diff --check` passed; no scientific package/evidence changes. |

The pre-existing failed endpoint assertion expects `CDF(6) > 0.999999`, whereas
this unchanged implementation returns `0.9999980672313877`. It failed before
revision as well (140 passed, 1 failed). It was not relaxed or fixed within this
manuscript task. Explicit local `PYTHONPATH` is necessary here: an existing global
editable install points to a different checkout.

### Remaining human decisions (not implementation claims)

The ordered author list, affiliations/countries, emails and corresponding author
are not confirmed. The letter's ban on AI-/machine-generated content conflicts
with the disclosed assistance and needs editorial clarification before any
submission; the disclosure must not be hidden. The accepted-with-minor-revision
decision is not proceedings publication. The 5 December deadline, registration
and payment remain author responsibilities. See [SUBMISSION_HANDOFF.md](../SUBMISSION_HANDOFF.md).

### Follow-up review before the authorized source push

The later instruction authorizes repository-source publication only, not final
packaging. A fresh scientific/spec check and a separate implementation/documentation
check re-examined the original revision baseline. The following is a verification
record, not an Authors' response or evidence that remaining scientific limits have
been eliminated.

| Review/plan topic | Verified result or retained limitation |
|---|---|
| Applied scope and modest contribution | Introduction supplies a preprocessing decision; the constant remains empirical. The [official workshop scope](https://antic.co.in/workshop.html#workshop-scope), checked 2 December 2026, invites AI/ML use cases and emerging methodologies. This positioning does not demonstrate downstream ML gains or guarantee the editor's scope decision. |
| Constant stability and moment argument | Sections 3–4 retain the moment/quantile distinction, both bootstrap schemes, later refits and window-length drift. No refit or new theory is claimed. |
| MC and practical cost | Sections 5 and 7 preserve the unresolved 1% comparison, MC advantage at 5%, qualified far-tail budget and fixed-geometry caching. |
| Real data and power | MTBLS1 remains a negative Pearson-calibration example; a positive known-structure real-data demonstration is still absent. The one-factor result is at equal nominal, not equal realized FPR; the fixed-statistic ROC explanation remains. |
| Held-out accuracy and protocol history | Both original broad criteria and errors are unchanged. The GPU/CPU ranges and longest-window maxima are supported by the nine-row CSVs; notebook declaration is not retroactively called an independently timestamped registration. |
| Figure 1, density and literature | All 18 paired rates per rule come from the saved CPU sample; no numeric x-jitter or false exact-median claim. Two references, shorter provenance and the same-statistic explanation are present. Caption/Description and PNG/PDF agree. |
| Reproducibility and public navigation | Revised source, figure builder and both CSVs are included in the source push. All 130 evidence files and the old tag are preserved. Current availability and documentation no longer call the revised source unpushed. Direct archive access is linked; stale private-access text in the October release body is explicitly marked historical without editing that release. |
| Final submission requirements | Confirmed author metadata, editorial AI-policy clarification, a versioned camera-ready release, final source ZIP, Authors' response, registration and Meteor upload remain deferred. They are not represented as completed by this source push. |

The publication follow-up also corrects maintainer staging instructions: use an
explicit reviewed-file list and audit the index; never stage private `papers/`,
review attachments or scratch files. The remote update is a non-forced fast-forward,
with a fresh ancestry check and remote-byte verification; no tags or assets are
rewritten. The final rebuilt PDF remains 14 pages with no overfull boxes or
undefined references/citations. The unchanged baseline test failure remains disclosed.

## Provenance condensation, 2 December 2026

A subsequent instruction approved **only recommendation 1**: shorten Sections 4–5
and relocate detailed run/protocol/artifact history to supplementary notes.
Baseline: `b8755283f7f5cacd1b896963714ef0c0ec14075b`. No new simulation, confidence
interval, constant refit or real-data analysis was performed; recommendation items
2–4 were not executed.

- [main.tex](main.tex) changes prose only in Sections 4–5. The abstract and Sections
  1–3, Sections 6–7, disclosures and bibliography invocation remain byte-identical.
  All five figures and four tables, including captions/Descriptions, are unchanged.
- The [Supplementary Notes](supplement.pdf) ([source](supplement.tex)) hold the exact
  exploratory grid and optimizer resolution, detailed sensitivity scores, comparison
  and pilot chronology, corrected-augmentation history, secondary tail diagnostics,
  and reference-machine/per-window timing details. They are a reading supplement,
  not a new simulation archive or final submission package.
- Main-text conditions/results retained include the fit loss and freeze, fresh draws
  versus overlapping geometries, both bootstrap intervals and their limits, refit
  instability/window drift, broad new-grid criteria and measured errors, missing
  independent notebook timestamp, inconclusive 1% MC comparison and 5% result,
  corrected/separate augmentation run, pilot-informed specification, far-tail sample
  sizes/budget uncertainty and discrete-null approximation, timing exclusions/caching.
  Every decimal datum removed from those sections survives in main or supplement.
- Using the same approximate English-token counter on extracted PDFs, Sections 4–5
  shrink **1379 → 1116 (−19.1%)**. Whole text before References shrinks
  **4003 → 3736 (−6.7%)**. These counts include captions/math labels and running
  headers, so they are reproducible indicators of reduction, not linguistic word counts.
- Main PDF: **14 → 13 pages**. Supplement: **2 pages**. Fonts, paper size, margins and
  line spacing are unchanged; first four main-PDF pages are pixel-identical.
- Both PDFs build with Tectonic 0.17.0 without overfull boxes or undefined citations/
  references. All 130 evidence hashes and the scientific source/figures/bibliography/
  tests remain unchanged. Newly condensed main prose keeps the existing dark-blue
  revision highlighting.

Current main PDF SHA-256:
`cd380cf1a34352899689691260e699c157dd94c50b26b8258618b09595f76707`.
Supplement PDF SHA-256:
`695f898c1460d184637fa15b6c5cbe7b453d6921daaba96e856692bf485aa7d1`.

The scientific limitations are not declared solved by this relocation. Author metadata,
editorial AI-policy clarification, final ZIP, Authors' response, new versioned release,
registration/payment and Meteor upload remain outside this change.

## Named author metadata, 2 December 2026

The owner supplied this exact paper-author order: Albert Nasybullin, Artem Tuzov,
Safina Mukhamedshina, Artem Mikhailin, Dmitrii Vizitei. All share Innopolis University,
Innopolis, Russian Federation. The misspelling `Fedearion` in one supplied affiliation
was normalized to `Federation`. All five supplied emails are printed in both documents
and recorded in the submission metadata. Albert Nasybullin and Artem Tuzov are both
marked with the corresponding-author asterisk; neither role is silently dropped.
No ORCID or software-contributor role was invented. The paper list is reflected in
preferred-citation; software contributors remain separately unconfirmed.

The named PDFs retain **13 main pages and 2 supplementary pages**. PDF Author metadata
and the running head now identify the supplied paper authors. The scientific main
body is byte-identical except removal of the now-false word `anonymous` in availability.
All five figures/four tables, numerical evidence, bibliography and scientific code are
unchanged. The supplement's last timing sentences were shortened without changing any
numbers or limitations to avoid an author-block-induced two-line third-page orphan;
fonts, margins and line spacing were not reduced.

Current main PDF SHA-256:
`746123edaac4ac78a90046651b453d3f4432e8c388c394c1358be78f9fb8b411`.
Current supplement PDF SHA-256:
`910667b1c7b82e4f74b0833ad26f3f09cc470e1a326318c6212dff9c6aac64c3`.
The earlier anonymous snapshot/package is retained separately; the local named
submission-review package and its location links/checksums are regenerated from this
revision. Author details are supplied, but final coauthor sign-off, editorial AI-policy
clarification, similarity checks, portal contact settings, registration and actual
submission are not claimed complete. No new public release or Meteor upload is made.
