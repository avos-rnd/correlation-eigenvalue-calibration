# Contributing

## Current scientific questions

The AAMLAD version studies calibration of a PCA screening decision. Useful contributions
would establish where the empirical correction transfers, explain the constant, or provide
an independent implementation of the reported comparisons. Start with
[`README.md`](README.md), the current manuscript in
[`manuscript_aamlad/`](manuscript_aamlad/), and
[`docs/AAMLAD_ARTIFACTS.md`](docs/AAMLAD_ARTIFACTS.md).

The earlier request for a clean chi-square-augmentation rerun has been completed. The
full-volume R23 run directly measured the corrected result; its median log-error is about
0.31. Invalid historical columns remain labelled for provenance and are not the source of
that result. Repeating that already completed fix is no longer the primary open task.

The remaining questions include:

- Explain the measured constant 3.581 and its drift across window lengths. The moment
  identity suggests the `1/K` form but does not derive this constant.
- Test new geometries and input models with declared criteria and separate fitting and
  evaluation samples. A failed calibration check is useful evidence and should be retained.
- Compare power at equal realized false-alarm rates, rather than treating the stored
  equal-nominal-level gain as a matched-level power advantage.
- Extend dependence handling beyond the tested matched AR(1) filter, including filter
  selection and heterogeneous dependence, with explicit null calibration checks.

## Measured scope

The existing evidence concerns sampled configurations, not a uniformly validated domain.
For independent continuous ranks, wider tests at nominal levels 0.005–0.05 support `K ≥ 8`
and window lengths up to about 640. Far-tail evidence at nominal 10⁻⁴ is restricted to
`5 ≤ K ≤ 45` and `100 ≤ w ≤ 400`. Very small `K` and longer windows show systematic
residuals. Pearson calibration concerns the tested Gaussian inputs; skewed margins can fail.

Average ranks remove the positional tie-breaking defect, but do not establish calibration
for every discrete distribution. Matched AR(1) prewhitening worked in the measured AR(1)
settings; a mismatched AR(1) filter did not calibrate MA(1) or AR(2) inputs. Repeated or
overlapping windows require an additional error-control policy. No downstream predictive
benchmark was run for this adaptation.

## Reproduction and evidence

The repository contains the package and a tabular evidence subset. The full reviewer
artifact package contains complete retained records for selected runs, with the limits
described in [`docs/AAMLAD_ARTIFACTS.md`](docs/AAMLAD_ARTIFACTS.md). Private GitHub access
is not required to inspect an extracted package. See
[`docs/REPRODUCING.md`](docs/REPRODUCING.md) for setup, runtime configuration and provenance.
The revised notebook bootstrap was checked statically; it has not been presented as a new
execution of the scientific experiments.

For a new result, preserve the complete run directory, input hashes, software versions,
seeds, configured budgets, executed notebook, and declared criteria. Report failed
scientific hypotheses as well as successful ones. Do not overwrite frozen numerical records;
add a new, identified run and document how it differs from the original. Regenerating figures
from saved tables does not constitute a simulation rerun.

## Reporting a problem

When a manuscript number and its cited artifact disagree, include the manuscript version,
source file, row and column. A historical invalid column or a differently configured run is
not an interchangeable reference. State which package commit and source manifest you used.
For software changes, describe the expected behavior and relevant validation; a package
contract check does not establish statistical calibration. New simulation results require
their own provenance and an appropriate runtime.

## Author metadata and privacy

The owner supplied the current paper author order, affiliation/country, five emails and
two corresponding authors on 2 December 2026; use the current manuscript and submission
metadata, not an obsolete anonymous placeholder or older author list. Paper authorship
does not independently establish software-contributor roles. Do not add unrelated personal
data, private correspondence, personal machine paths or credentials to release materials.
Preserve the repository's current visibility and historical branches unless the owner
requests a separate change. Historical executed notebooks remain
records of their original runs, including obsolete setup placeholders; current source
notebooks and current documentation take precedence for setup.

## Licence

Code contributions are accepted under Apache-2.0. Source datasets retain their own terms;
repository or release access does not establish a new redistribution licence for them.
