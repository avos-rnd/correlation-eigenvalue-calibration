# Reproducing

## What runs in seconds

```bash
pip install -e .
pytest                      # contracts and directions, not levels
python figures/make_figures.py    # redraws every figure from the CSVs in data/
```

The figure script performs no simulation: it reads `data/CALIB_PAPER_CPU/` and the stored
eigenvalue array. Redrawing is the cheapest independent check that the figures match the data.

## What runs in about an hour

`notebooks/REPRODUCE_CALIBRATION.ipynb` regenerates every artifact. Measured wall times from
the manifests, not estimates:

| Mode | N per cell | Backend | Wall time |
|---|---|---|---|
| `PAPER` | 20 000 | CPU (x86-64) | 45 min |
| `PAPER` | 20 000 | A100, float64 | 18-22 min |
| `FULL` | 10 000 | CPU (x86-64) | 95 min |

No GPU is required for anything the manuscript reports. One block is the exception: the
`K = 590` cell of the published-tables comparison needs the GPU backend for memory, and on the
CPU path it is skipped. When it is skipped the registry must record `NaN`, not zero.

The notebook has been executed: 45 of its 47 cells are byte-identical to the executed copy
stored in `data/CALIB_PAPER_NOPOWER_RUN/RUN_PAPER_NOPOWER_executed.ipynb`. The two that differ
are cell 25 (a stub removed) and cell 41 (the sorted-input defect described in `DATA.md`,
fixed after that run). Re-running it is therefore a repetition, not a first execution.

## What cannot be reproduced from this repository

* The three GPU runs, without an A100 with unrestricted float64.
* The equity case study exactly: the vendor revises adjusted closes retroactively, so the
  stored series is the auditable record and a fresh download will differ.
* The chi-square head-to-head as an unmodified artifact: the shipped column is invalid and the
  corrected notebook has not yet been run.

## Determinism

Seeds are per cell, derived from `(seed, K, w)` with `seed = 20260815`. The consolidated run
and the half-budget control agree bit for bit on every false-positive-rate column across
different Python, NumPy and pandas versions.

That guarantee covers the **numbers**, not the **figure files**. The figures are set in
Helvetica, taken from the operating system. On a machine without it matplotlib falls back to
DejaVu Sans: the figures still carry the same data, but the text metrics change, the layout is
re-solved, and the PDFs are not byte-identical to the released ones -- in a measured fallback
run several labels collide. Byte-identical figure PDFs are claimed only for macOS with
Helvetica present and matplotlib 3.10.8; treat `make_figures.py` as reproducing the *content*
of each figure, and compare numbers rather than file hashes when redrawing elsewhere.
