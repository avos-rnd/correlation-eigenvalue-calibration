# AAMLAD 2026 reviewer artifacts — calibration

The complete reviewer archive is an extracted local package with `manuscript/`
and `repository/`. The repository directory contains executable source,
notebooks, designs, historical release data, and `fullruns/`. The selected PDF
and summary evidence identify the scientific version; an older private GitHub
main branch is not a substitute for this archive. No permanent public deposit
is claimed, and access to a private GitHub organization is not required.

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
| First preregistered-grid measurement and published-table GPU measurements | `data/PAPER_GPU3/`; the later CPU grid is a replication. |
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

The stored vector figures suffice to compile the PDF. Original figure lineage:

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
