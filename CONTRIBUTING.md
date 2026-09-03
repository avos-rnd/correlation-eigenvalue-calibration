# Contributing

## The most useful contribution

**Re-run the head-to-head against the χ² augmentation on the corrected cell.**

Marino & Li (2017) repair the same defect this paper repairs, from the opposite direction:
rather than moving the threshold, they rescale each standardized column by an independent
χ_{w−1} length so that the covariance law applies again and the unchanged Johnstone constants
can be used. Where they measured it, it holds the level (0.02–0.03 realized against a
first-stage nominal 0.025). Two things nobody has measured:

1. whether it still holds at α ≤ 0.01, the tail this paper targets;
2. what the auxiliary randomness costs — the augmented test is randomized, so the same window
   can be called both ways.

R22 of `notebooks/REPRODUCE_CALIBRATION.ipynb` measures both, and has been run three times.
Its two claims stay registered as `REFERENCE` because no reference value exists in the
literature at these levels. What is still open is a clean re-run: the level column of the
shipped artifact is invalid (a sorted-input threshold search given an unsorted array — see
[`docs/DATA.md`](docs/DATA.md)), the published numbers are recovered from the flip columns by
an exact identity, and the fixed cell has not been executed yet. A re-run that reproduces
0.0038 / 0.0080 / 0.0401 directly would close it.

Also open, and untouched by any run: what the auxiliary randomness costs in *power* at a
matched level.

The competitor is implemented as `corrcalib.competitors.chi2_augmented_lmax` if you would rather
run it outside the notebook. Note the scale: it returns eigenvalues of X̃ᵀX̃/(w−1), which is the
scale `mu_johnstone` lives on, and it takes the *unchanged* constants at n = w−1. Comparing it
against `neff_threshold` would be comparing a repair against the wrong control.

## The second most useful

A cell of the grid where the frozen constant fails. The validated envelope is α ∈ [0.005, 0.05],
w ≥ 40, K/w ≤ 4, observations independent in time. Outside it we have measured two boundaries
and published both: autocorrelation (φ = 0.5 drives the level to 0.92) and tied data (the
companion repository). A third boundary would be a finding.

## Before you send anything

```bash
git clone <this repository> && cd correlation-eigenvalue-calibration
pip install -e ".[dev]"
pytest                                    # seconds
```

Then see [`docs/REPRODUCING.md`](docs/REPRODUCING.md). Send the **whole run
directory**: `manifest.json` carries the seeds, versions, timings and the two mandatory backend
validations, and by this project's rules a number that cannot be traced to an artifact does not
get used.

## Reporting a problem

If a number in the manuscript and a number in a CSV disagree, the CSV wins and it is a bug on
our side. Please include the file and the row.

For the code: `pytest` must pass, and new behavior needs a test that fails without it. The
suite asserts contracts and directions rather than levels — levels belong to the notebook, where
they come with a replicate count and a backend.

## Anonymity

This work is under double-blind review. Please do not add author names, affiliations, funding
acknowledgements or institutional identifiers to anything in this repository, and avoid
attaching the repository to a public identity until review concludes.

## Licence

Contributions are accepted under Apache-2.0, the licence of this repository.
