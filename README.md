# Calibrating common-structure detection in correlation-based PCA

> **Правки от 2 декабря 2026:** [именная статья с выделенными изменениями](manuscript_aamlad/main.pdf),
> [исходник](manuscript_aamlad/main.tex) и [новая Figure 1](manuscript_aamlad/figures/fig_graphical_abstract.pdf).
> §4–5 сокращены; подробный протокол и история прогонов перенесены в
> [Supplementary Notes](manuscript_aamlad/supplement.pdf) ([исходник](manuscript_aamlad/supplement.tex)).
> Именная версия для авторской проверки: пять авторов, предоставленных пользователем;
> Albert Nasybullin и Artem Tuzov — corresponding authors.
> Локальный submission-review package и ответы подготовлены для проверки; это не подача,
> согласование AI-policy или новый публичный релиз;
> см. [SUBMISSION_HANDOFF.md](SUBMISSION_HANDOFF.md).

This repository studies a statistical decision that can precede dimensionality reduction:
does the leading principal component contain evidence of structure beyond independent noise?
Applying a covariance-derived Tracy–Widom threshold unchanged to a correlation matrix can
make that decision markedly conservative at finite sample sizes. The proposed correction
evaluates the same threshold formulas at an effective length

`n_eff = w(1 + 3.581/K)`

where `w` is the number of observations and `K` the number of variables. The constant is
empirical. Evaluating the threshold requires no new null simulations; constructing the
correlation matrix and computing its largest eigenvalue still cost time.

## Current manuscript and version history

The current AAMLAD-2026 named revision for author review is
[`manuscript_aamlad/main.pdf`](manuscript_aamlad/main.pdf), with
[LaTeX source](manuscript_aamlad/main.tex), unchanged stored evidence,
checksums in [`SOURCE_MANIFEST.tsv`](manuscript_aamlad/SOURCE_MANIFEST.tsv), and
[`PREPARATION_NOTES.md`](manuscript_aamlad/PREPARATION_NOTES.md).
It uses the Springer LNCS template and has 13 pages including references, plus
2-page [Supplementary Notes](manuscript_aamlad/supplement.pdf). Changed prose is dark blue;
Figure 1 displays paired CPU-grid rates rather than illustrative summary bars.
The owner supplied Albert Nasybullin, Artem Tuzov, Safina Mukhamedshina, Artem Mikhailin
and Dmitrii Vizitei in that order, all at Innopolis University, Innopolis, Russian
Federation. All five emails are included; Albert Nasybullin and Artem Tuzov are both
corresponding authors. The no-competing-interests declaration remains unchanged.
Final coauthor review, editorial AI-policy clarification and portal checks are still
required; neither submission nor proceedings publication is implied.

The AAMLAD version was prepared from the post-rejection journal revision at `49db899` and
subsequently revised to foreground the PCA decision and practical conditions for use.
It includes the stored R33 sensitivity analysis, R34 far-tail experiments, and R35 serial-
dependence results. The October adaptation did not rerun simulations or package tests.
The December revision checks saved data and runs cheap contract tests only; it does not
rerun the scientific experiments. The original NeurIPS workshop version in [`manuscript/`](manuscript/)
and the larger journal draft in [`manuscript_journal/`](manuscript_journal/) are preserved.
The original workshop submission was rejected; its wording and numbers are superseded
where the preparation notes identify corrections.

The GitHub repository is public. The historical
[reviewer release](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/tag/aamlad-2026-review-20261013)
is tagged `aamlad-2026-review-20261013` at source snapshot `c465c0e402c9f71c2255e8687fc697b8da00e39e`.
Its retained experiment archive remains the source of full run records, but its PDF and
source package predate the current manuscript; do not substitute them for this revision.
[SUBMISSION_HANDOFF.md](SUBMISSION_HANDOFF.md) is the team entry point;
[GITHUB_RELEASE.md](docs/GITHUB_RELEASE.md) distinguishes the versions. No new camera-ready
release has been created. Future publication requires author approval and clarification of
the venue's AI-content restriction; the truthful disclosure remains in the manuscript.

## Main evidence

| Question | Stored result | Source in `manuscript_aamlad/evidence/` |
|---|---|---|
| How conservative is the unadjusted rank threshold? | At nominal 0.01, observed levels were 0–0.00165 over 18 configurations | `CALIB_PAPER_CPU/grid.csv` |
| Does the decision change under a common factor? | Detection probability increased by up to 30.7 percentage points at equal **nominal** 0.01; this is not a comparison at equal realized false-alarm rates | `CALIB_PAPER_CPU/power.csv` |
| How does the correction compare with Monte Carlo? | Median log-errors 0.109 for the frozen correction and 0.129 for MC(5000); paired interval [-0.082, 0.094] does not resolve a difference or prove equivalence | `CALIB_PAPER_CPU/methods.csv`, `paired_frozen_vs_mc.json` |
| Does it transfer to new geometries? | At nominal 1%, observed levels were 0.905–1.225% on the first GPU run and 0.900–1.290% on the CPU replication; the original broad criteria are retained | `PAPER_GPU3/prereg.csv`, `CALIB_PAPER_CPU/prereg.csv` |
| How does it compare with published calibration tables? | Closer to nominal or tied in 25/30 cells, and 18/21 within the tables' stated domain | `CALIB_PAPER_CPU/saccenti_source.csv` |
| How accurate is the far tail? | At nominal 10⁻⁴, rank levels were 0.70–1.13 times nominal and Gaussian Pearson levels 0.63–1.16; the median rank error corresponds to about 4×10⁵ MC draws under the stated budget model | `R34_rank/`, `R34_pearson/` |
| Is one constant exact? | No. Later fitted values drift with window length; sensitivity, bootstrap uncertainty and transfer errors are reported | `R33/` |

The nine main comparison geometries use fresh draws, but **four geometries overlap the
original fitting grid**. The new-grid experiment has no such overlap. Its criteria were
written in a pre-run notebook rather than registered in version control; the maximum-error
criterion is permissive. The original 3.581 fit used a 5×5 exploratory grid. An exact
spectral-moment identity and prior moment matching suggest the `1/K` form, but neither
derives 3.581. Bootstrap intervals in the manuscript concern later reference-grid samples,
not uncertainty estimated from the original fit.

## Conditions and measured failures

- **Independent continuous ranks:** the null is independent of marginal distributions.
  Wider tests at nominal 0.005–0.05 support `K ≥ 8` and `w` up to about 640. Far-tail
  evidence is limited to `5 ≤ K ≤ 45` and `100 ≤ w ≤ 400`. These are sampled configurations,
  not a uniform guarantee.
- **Pearson correlations:** Gaussian data were calibrated on the tested grids. Skewed
  margins can fail: lognormal data reached 0.054 at nominal 0.01.
- **Metabolomics:** MTBLS1 is a calibration boundary, not a successful downstream ML
  benchmark. The formula threshold 5.397 differs from the permutation threshold 5.493 by
  only 1.7%, yet it rejects about 0.04 of permutation-null matrices at nominal 0.01.
- **Serial dependence:** independent AR(1) columns with coefficient 0.5 reached level 0.92
  at `(K,w)=(30,400)`. Matched AR(1) prewhitening restored 0.83–1.21 times nominal in the
  later experiment. A mismatched AR(1) filter on MA(1) or AR(2) data did not calibrate them.
  Filter selection and heterogeneous dependence are not validated here.
- **Ties:** use average ranks and remove constant columns. Double sorting can introduce
  a shared component across columns; average ranks remove that implementation defect but
  do not establish calibration for arbitrary discrete margins.
- **Repeated windows:** a single-window level does not control errors across overlapping
  windows. Multiple testing and temporal overlap need a separate monitoring policy.

This work evaluates the presence of common structure. It does not estimate the number of
all meaningful components, define an anomalous observation, or demonstrate improved
performance of a learned model. Cached Monte Carlo thresholds remain useful for a fixed
geometry. The measured threshold formula took about 9 μs; its cost is not literally zero.

## Reproduction and files

| Path | Purpose |
|---|---|
| [`manuscript_aamlad/`](manuscript_aamlad/) | Current conference PDF, source, figures, evidence subset and provenance manifest |
| [`src/corrcalib/`](src/corrcalib/) | Thresholds, pipelines, competitors, metrics and boundary checks |
| [`notebooks/`](notebooks/) | Historical reproduction notebooks; their recorded state is described in the reproduction notes |
| [`data/`](data/) | Historical release artifacts; the current manuscript also uses later outputs in its evidence subset |
| [`figures/make_figures.py`](figures/make_figures.py) | Figures for the original manuscript, rendered from stored data |
| [`tests/`](tests/) | Package contract tests |
| [`docs/REPRODUCING.md`](docs/REPRODUCING.md) | Reproduction instructions and limitations |
| [`docs/DATA.md`](docs/DATA.md) | Historical artifact layout and known defects; see the current preparation notes for superseding results |

Install the package in an appropriate environment:

```bash
pip install -e ".[dev]"
```

Example threshold evaluation:

```python
from corrcalib import TracyWidom1, neff_threshold, C_PAPER

tw = TracyWidom1()
threshold = neff_threshold(K=20, w=200, c=C_PAPER, crit=tw.ppf(0.99))
```

Build the current PDF from its directory:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The tabular evidence subset contains unchanged outputs and manifests; it does not by itself
reproduce all simulations. The historical reviewer artifact ZIP contains retained run records,
selected raw arrays and executed notebooks, not every generated window: original C1 arrays
were not retained and R34 saved selected upper tails. See
[`docs/AAMLAD_ARTIFACTS.md`](docs/AAMLAD_ARTIFACTS.md) for package layout and provenance.
Historical invalid augmentation columns remain labelled; the manuscript uses the corrected
R23 error 0.31 rather than treating the old column as valid.

Rebuild Figure 1 from its two saved CPU CSV inputs without new simulations or a GPU:

```bash
python3 manuscript_aamlad/figures/build_graphical_abstract.py
```

For local package tests, use `PYTHONPATH="$PWD/src" python3 -m pytest` to avoid importing
another editable checkout. The pre-revision baseline has one failing endpoint assertion in
`test_tracy_widom.py::test_cdf_is_a_distribution_function` (CDF(6) = 0.9999980672 versus
>0.999999). The manuscript revision does not change that scientific code or hide the failure.

## Companion paper and licence

[`argsort-ties-spectral`](https://github.com/avos-rnd/argsort-ties-spectral) studies how double sorting within ties
changes spectral statistics across sorting implementations. Its own AAMLAD manuscript is
separate. See [`CITATION.cff`](CITATION.cff) for citation metadata; the revised author list
must be confirmed before a named release.

The code uses Apache-2.0 ([`LICENSE`](LICENSE)). Source datasets retain their own conditions.
In particular, archived equity-series copies do not have an established redistribution
licence and must be excluded from a public release unless permission is established.
