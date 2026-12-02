# AAMLAD 2026 reviewer artifacts — calibration

## Two versions, two purposes

- [Current named revision](../manuscript_aamlad/main.pdf): December 2026 manuscript
  with five user-supplied authors, redrawn Figure 1 and unchanged tabular evidence.
  A local submission-review package/source ZIP/response draft is prepared for author
  review; this is not a new camera-ready release, policy approval or portal submission.
  The separate [Supplementary Notes](../manuscript_aamlad/supplement.pdf)
  ([source](../manuscript_aamlad/supplement.tex)) hold protocol and run-history details
  relocated from Sections 4–5; they are not a replacement experiment archive.
- [Historical reviewer release](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/tag/aamlad-2026-review-20261013):
  `paper1-calibration-artifacts.zip` contains the retained experiment archive.
  Its manuscript PDF/source snapshot predates the current revision. Preserve the
  old tag and use its versioned URL for those records, not as the revised PDF.

The repository and the [retained artifact ZIP](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/download/aamlad-2026-review-20261013/paper1-calibration-artifacts.zip)
are public. The October release body's private-access wording describes the old
access state and is obsolete; it is not a restriction on these downloads.
The retained reviewer archive extracts to `manuscript/`
and `repository/`; the latter contains executable source, notebooks, designs,
historical release data and `fullruns/`. Its manifest, rather than the moving
repository branch, identifies the exact archived files.

The package-level file manifest records original source paths, original and
packaged SHA-256, byte counts, and any sanitization or alias. Numerical CSV/NPZ
files are copied without modification. Personal machine paths may be redacted
in reviewer copies of logs/manifests; embedded HTML download links may be removed
from notebook outputs because their archives duplicate the supplied files.
Original scientific notebook cells and other measured outputs are retained.

## Canonical numerical sources

Paths below are relative to `repository/` in the reviewer archive.

| Result | Canonical source |
|---|---|
| Baseline grid, ladder, method comparisons, margins, extrapolation and corrected chi-square augmentation | `fullruns/R23_PAPER_COLAB/`; its raw records include `lmax_grid.npz`, `lmax_top2_grid.npz`, and sorted `chi2_draws.npz`. Historical `data/CALIB_PAPER_CPU/` still supplies specifically identified baseline values and reference inputs. |
| First new-grid measurement and published-table GPU measurements | `data/PAPER_GPU3/`; the later CPU grid is a replication. The new-grid criteria were recorded in a pre-run notebook, not independently timestamped in version control. |
| AR(1), prewhitening and process-boundary measurements | `fullruns/R24_PAPER_COLAB/` and the separately identified R23 AR(1) outputs. `r24_symbol_switch.npz` contains the saved paired windows. |
| Bootstrap, sensitivity, transfer and measured timing | `fullruns/R33_PAPER_COLAB/`, including `raw/c_bootstrap_draws.npz`. This is retrospective analysis of later reference arrays. |
| Far-tail rank results | `fullruns/R34_PAPER_COLAB/spearman/R34_spearman_merge_PAPER_20260930_025438/`, together with raw tails in its parts a, b, c1, c2a, c2b, c2c. |
| Far-tail Pearson results | `fullruns/R34_PAPER_COLAB/pearson/R34_pearson_merge_PAPER_20260930_005251/`, together with raw tails in parts a, b, c. |
| Bartlett length and prewhitening boundary | `fullruns/R35_PAPER_COLAB/R35_merge_PAPER_20260930_123732/`, with raw per-point records in R35 a and b. |

The manuscript's `SOURCE_MANIFEST.tsv` resolves individual summary files and
hashes. The fullrun names preserve the original provenance names. The package
omits smoke runs, failed attempts, redundant outer archives and local orchestration
logs. A failed scientific hypothesis in an accepted run is retained in the
hypotheses/scorecard files; excluding a failed infrastructure attempt does not
remove a measured scientific outcome.

## Fixed reference inputs

R33/R34 use the original `data/CALIB_PAPER_CPU/raw/lmax_grid.npz`, SHA-256
`71c0711fb7bc70a3dab38c8ba496232c84cc9293ae2dca7d90c0e8ff0194d0e0`.
The R23 array with the same basename has SHA-256
`f572c0c6ce0b0c1c1694d8a2e31993442210ce9e351e5035d19585397eaee07e`
and is not interchangeable. R33 also uses
`data/CALIB_PAPER1/raw/lmax_grid.npz`, SHA-256
`6e7db4a663f55cf2279e91d9af0a380c346fc7acb969b36ace841dda6019431a`.
R35's R24 input is `fullruns/R24_PAPER_COLAB/r24_symbol_switch.csv`, SHA-256
`886ba9b2b0e62a303bfbe4a976c2ada931d44019744ddae5fbd090e96cf81f9a`.

The original 3.581 fit used C1's 5 × 5 exploratory geometry grid. Its retained
source is `C1_vs_monte_carlo.ipynb`; its original run archive is
`C1_FULL_20260814_120709.zip`. These historical fit records are identified by the
reviewer package manifest. No original C1 per-window arrays survive in that
archive, so the original fit cannot be re-analyzed from those arrays. R33's
uncertainty intervals concern its later reference samples, not the original fit.

## Figures and execution records

The stored vector figures suffice to compile the PDF. The December Figure 1
is rebuilt by `manuscript_aamlad/figures/build_graphical_abstract.py` from
`manuscript_aamlad/evidence/CALIB_PAPER_CPU/grid.csv` (`FPR_johnstone`) and
`manuscript_aamlad/evidence/R33/c_sensitivity_r2_cells.csv` (`FPR`, filtered to
`implementation=cpu`, `alpha=0.01`, `c=3.581`). The script requires exactly 18
unique matching `(K,w)` keys and converts probabilities to percent once; it does
not regenerate windows. The corrected median on this sample is 0.9625%, not
exactly 1%. This is a different sample from the multimillion-window Table 3 run.

Original lineage of the other figures:

- `fig2_calibration.pdf`: `figures/make_figures.py`, historical CPU release.
- `fig_r33_sensitivity.pdf`, `fig_r34_far_tail.pdf`: the original revision recipe
  `manuscript_journal/make_figs.py`, reading R33/R34 saved summaries.
- `ar1_fig2_remedy.pdf`: the original AR(1) recipe
  `ar1-spectral-calibration/manuscript/make_figures.py`, function `fig2`, reading
  its frozen AR(1) tables. Package-level provenance identifies the copies of
  these recipes and input tables supplied with the reviewer archive.

Fullruns include the R23 and R24 executed notebooks, R33 executed notebook,
10 successful R34 phase/merge execution records and 3 R35 execution records.
The original interrupted Spearman phase-c record is not a completion record and
is omitted; its completed c1/c2a/c2b/c2c replacements are retained.
See [REPRODUCING.md](REPRODUCING.md) for current source notebook setup and input
path overrides. No simulations or statistical tests were run during packaging.

## Boundaries of reproducibility

These are complete retained records for the selected reported runs, rather than
all generated intermediate arrays. R34 saved selected upper tails; some earlier
blocks saved aggregate tables only. New raw questionnaire/market downloads can
change or fail; source URLs and frozen files/hashes identify the original input.
The correction remains empirical, has measured drift across window lengths, and
is not a general guarantee for dependent observations or arbitrary margins.
