# Data

The AAMLAD version uses several stored runs. Its numerical source map is
[`AAMLAD_ARTIFACTS.md`](AAMLAD_ARTIFACTS.md), together with
`../manuscript/SOURCE_MANIFEST.tsv` in the extracted archive (`manuscript_aamlad/SOURCE_MANIFEST.tsv` in the source checkout). Summary evidence is copied into
`../manuscript/evidence/` in the extracted archive; the complete reviewer archive adds the canonical
run records under `fullruns/`. The original private repository alone is not that
complete archive.

The current chi-square comparison uses the corrected full-volume **R23** run,
including `chi2_augmentation.csv`, `chi2_augmentation_summary.json`, and the
sorted arrays in `raw/chi2_draws.npz`. Its reported log-error is approximately
0.31. Historical invalid columns and their sidecars remain untouched; they are
not alternative estimates to use for the AAMLAD result.

The CPU reference arrays used by R33/R34 are specifically
`data/CALIB_PAPER_CPU/raw/lmax_grid.npz` (SHA-256 `71c0711fb7bc70a3dab38c8ba496232c84cc9293ae2dca7d90c0e8ff0194d0e0`).
The similarly named R23 array is a different saved array and must not replace
that input. The saved A100 reference used by R33 is packaged separately as
`data/CALIB_PAPER1/raw/lmax_grid.npz`; including it does not revive superseded
CALIB_PAPER1 conclusions.

## Historical release below

The following describes the earlier NeurIPS release and its legacy figure
script, rather than the current AAMLAD manuscript. That release primarily used
`data/CALIB_PAPER_CPU/`; GPU records supplied explicitly identified earlier
measurements. Its known defects and the later resolutions are retained for
provenance. Current numerical sources take precedence as mapped above.

## Runs

| Directory | Mode | Backend | N per cell | Wall time | Scorecard |
|---|---|---|---|---|---|
| `CALIB_PAPER_CPU` | PAPER | cpu | 20000 | 45 min | ok 29 / mismatch 0 |
| `CALIB_PAPER_NOPOWER_RUN` | PAPER | cpu | 20000 | 40 min | ok 29 / mismatch 0 |
| `PAPER_GPU3` | PAPER | gpu NVIDIA A100-SXM4-80GB | 20000 | 22 min | ok 30 / mismatch 0 |
| `saccenti_si` | — | — | — | — | extracted competitor tables |

`CALIB_PAPER_CPU` was called `CALIB_PAPER_GPU` until 2026-09-02. The name was wrong: its
manifest records `backend.mode = cpu`, and the run log calls the CPU path "the provenance
reference path". It has been renamed to match what it is.

`CALIB_PAPER_NOPOWER_RUN` is the same experiment under a different Python and NumPy
(3.13.5 / 2.1.3 against 3.12.3 / 2.5.2). Every false-positive-rate column agrees with
`CALIB_PAPER_CPU` bit for bit; only root-finding constants differ in their last places. That
is a stronger determinism statement than three runs on one backend under one seed, and it is
the reason the directory is kept.

`PAPER_GPU3` is kept as the one surviving GPU run: it carries the two `R14` values that the
CPU run could not measure. Three further runs (`CALIB_PAPER1`, `CALIB_PAPER2`, `CALIB_FULL`)
were cross-checks during development, are superseded by `CALIB_PAPER_CPU`, and were removed
from this repository; nothing in the manuscript depended on them.

## Known defect in a shipped artifact

`chi2_augmentation.csv` and `chi2_augmentation_summary.json` in **every** shipped run contain
an invalid column. The level of the chi-square-augmented statistic, `FPR chi2_aug a=*`, was
computed by a threshold search that requires a sorted input and was given an unsorted one.
The signature is visible in the values themselves: at alpha = 0.05 the column contains 0.5,
0.0625 = 1/16 and 0.03125 = 1/32, which no fraction of 20 000 draws can be. A divisibility
check does not catch these (0.5 x 20 000 is an integer); the give-away is that the column
differs between two runs whose every other column agrees bit for bit.

The manuscript does **not** use that column. The level is recovered from the two flip columns
by an exact identity, `p = U - F/2` where `U = flip / flip|alarm` is the union of the two
redraws' alarms and `F` the symmetric difference; the recovered medians are 0.0038 / 0.0080 /
0.0401 at alpha = 0.005 / 0.01 / 0.05. `chi2_augmentation.INVALID.json` next to the CSV
states this in machine-readable form. The notebook cell has been fixed; the artifact will be
replaced by the next run.

**Resolution (2026-09-04).** The fixed cell has now been rerun at full PAPER volume
(N = 20 000, same seed stream; run kept in the project's analysis store as
`R23_PAPER_COLAB`). The measured level agrees with the recovery identity in all 27
cell-alpha combinations (max 2.3 SE, 24/27 below 1.3 SE), the flip and `n_eff` columns are
bit-identical to this release, and `raw/chi2_draws.npz` stores every array sorted. The
released CSV keeps its sidecar until the data directory is refreshed; the identity-recovered
numbers used by the manuscript are confirmed by direct measurement.

The same run also records `obtained = 0.0` for scorecard rows R14.2 and R14.3. Those are
**not** measurements: the block needs a GPU and was skipped (`run_log.txt`, "block skipped"),
and the registry wrote a zero instead of declining to answer. Run artifacts are never edited
after the fact, so those zeros stay in `scorecard.csv`; the sidecar `scorecard.INVALID.json`
marks them, and the real values exist in the three GPU runs (1.007 and 0.0242).

Scorecard row **R22.1** is a third product of the same unsorted column. Its `obtained`
value, 9.2103, is `ln(10^4)` -- the degenerate log-error you get when the median level is
zero -- and not a measurement. It appears both in `scorecard.csv` and in `scorecard.json`
at `/claims/R22.1/obtained`, and `scorecard.INVALID.json` now marks it alongside R14.2 and
R14.3. The manuscript does not use it: Table 1 reports 0.22, the value recovered by the
identity above (log-error 0.2231). An auditor comparing 9.21 against the paper's 0.22 is
looking at the defect, not at a discrepancy. (Resolved 2026-09-04: the rerun above measures
R22.1 = 0.3147 as a first-run REFERENCE row; the gap to 0.2231 is one MC SE of a single
median cell, not a systematic effect. R14.2/R14.3 were resolved on 2026-09-04 by a targeted
A100 run -- values 1.0070225 and 0.0242, bit-identical to the three GPU runs -- and the
full-volume CPU rerun now declines the block honestly: `obtained = null`, status
`not checked`.)

## Files in the consolidated run

| `ar1_boundary.csv` |
| `case_market.csv` |
| `case_metabolights.csv` |
| `chi2_augmentation.csv` |
| `drift_w.csv` |
| `extrapolation.csv` |
| `forkman.csv` |
| `forms.csv` |
| `grid.csv` |
| `kgw.csv` |
| `ladder.csv` |
| `location_scale.csv` |
| `long_windows.csv` |
| `marginals.csv` |
| `methods.csv` |
| `mp_edge.csv` |
| `power.csv` |
| `prereg.csv` |
| `saccenti_source.csv` |
| `scorecard.csv` |
| `raw/lmax_grid.npz` |
| `raw/mtbls1_maf.tsv` |
| `raw/market_prices.csv` |
| `raw/pip_freeze.txt` |
| `manifest.json`, `run_log.txt`, `scorecard.csv`, `scorecard.json` |

Column names are English throughout the consolidated run. The three GPU runs were written by
an earlier notebook with Russian column names; `corrcalib.artifacts.load` translates the
schema on read, and the free text of their logs is left as written.

## Provenance rule

A number that cannot be recomputed from a file in this directory does not appear in the
manuscript. The two exceptions are stated where they occur: the chi-square level above, which
is recovered by identity rather than read, and the paired bootstrap against the reconstructed
competitor method, which exists only as a line in `run_log.txt`.
