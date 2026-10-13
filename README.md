# Calibrating the largest eigenvalue of a sample correlation matrix — without simulation

> **Current submission draft (13 October 2026).** The AAMLAD-2026 version is in
> [`manuscript_aamlad/`](manuscript_aamlad/), with an anonymous LNCS PDF, source,
> a checksummed subset of the stored evidence, and preparation notes. It is prepared from
> the post-rejection journal revision at `49db899`; the original workshop manuscript and
> the larger journal draft are preserved. No submission or public release has been made.
> The sections below describe the historical release: their held-out-grid, preregistration,
> augmentation and single-run provenance statements are superseded by the corrections in
> [`manuscript_aamlad/PREPARATION_NOTES.md`](manuscript_aamlad/PREPARATION_NOTES.md).

**One substitution replaces thousands of Monte-Carlo replicates.** The Tracy–Widom threshold of
Johnstone (2001) is asymptotically exact for sample *covariance* matrices and is applied, unchanged, to
*correlation* matrices by most of applied practice. Its realized false-alarm rate then falls one
to two orders of magnitude below nominal. Feeding the same formulas an effective sample size
restores it:

```python
from corrcalib import TracyWidom1, neff_threshold, C_PAPER

tw  = TracyWidom1()
thr = neff_threshold(K=20, w=200, c=C_PAPER, crit=tw.ppf(0.99))   # nominal 1 %, zero simulations
```

| At nominal α = 0.01 | Simulations per use | Median log-error of the level |
|---|---|---|
| Johnstone threshold, unadjusted | none | **3.22** |
| Ma (2012) refinement, unadjusted | none | 2.81 |
| Moment matching (lookup tables) | none / *B* | 0.24–0.27 — **a plateau, not a rate** |
| Direct Monte Carlo = parallel analysis | 5 000, every time | 0.129 |
| **This work, constant frozen** | **none** | **0.109** |

Medians over nine strictly held-out grid cells, 20 000 replicates each. A paired bootstrap
makes the two statistically indistinguishable: median difference −0.031 log-error in the
formula's favour, 95 % CI [−0.082, +0.094] — covering zero in both directions — and closer to
nominal in six of nine cells. The formula's advantage is the cost, not the accuracy.

> **Status.** The manuscript is complete and compiles ([`manuscript/main.pdf`](manuscript/main.pdf)).
> The notebook has been executed: 45 of its 47 cells are byte-identical to the executed copy
> stored in `data/CALIB_PAPER_NOPOWER_RUN/`. The two that differ are a removed stub and the
> cell carrying the sorted-input defect described in [`docs/DATA.md`](docs/DATA.md), fixed after
> that run and not yet re-run. Start with `pytest` (seconds), then
> [`docs/REPRODUCING.md`](docs/REPRODUCING.md).

---

## 1. The problem

A recurring question in applied multivariate analysis: do these *K* measured series, observed
over a window of *w* points, share a common component — or is the structure in their correlation
matrix what independent noise produces anyway?

The standard statistic is the largest eigenvalue λ<sub>max</sub> of the sample correlation
matrix. The standard threshold is closed-form: random matrix theory says λ<sub>max</sub> follows
the Tracy–Widom law, and Johnstone supplied the finite-sample centering and scaling that make it
usable. No simulation, one line of arithmetic.

**That result is asymptotically exact for covariance matrices. Practice almost never uses one.** Standardizing
each variable — subtracting a mean and dividing by a standard deviation, or replacing values by
ranks — is the default in chemometrics, psychometrics, and any monitoring pipeline whose series
carry incomparable units. Standardization pins the matrix diagonal to exactly 1.

That pinning removes *K* degrees of freedom and shifts the law by an amount of order 1/*w*:
negligible in the body of the distribution, decisive in the far tail where a threshold lives.

<p align="center">
  <img src="docs/img/fig1_law.png" width="88%" alt="Null distribution of the largest eigenvalue under the classical centering and under the effective sample size, against the Tracy–Widom density">
</p>

<p align="center"><sub>
The same <b>20 000 measured</b> eigenvalues, centered two ways. Orange: the classical centering at
<i>n</i> = <i>w</i> — displaced left of the law, so the right tail is starved and the threshold
almost never fires. Green: the same values centered at <i>n</i><sub>eff</sub>. Drawn from stored
eigenvalues, not from a re-simulation.
</sub></p>

**Measured consequence:** over an 18-cell grid the realized level at a nominal 0.01 runs from
**zero to 1.65 × 10⁻³** — the test is 6 to more than 200 times too conservative, and
correspondingly blind: it forfeits **up to 31 percentage points of power** in the detection
transition region.

This is an *imperfect scientific model* in the precise sense. Not a wrong model — the limit
theorem is correct and the constants are right for the object they describe — but a model whose
idealisation no longer matches the object it is fed, with the mismatch concentrated exactly
where the decision is made.

**What practice does instead:** it reverts to simulation. Horn's parallel analysis (still the
psychometric default after sixty years) is direct Monte Carlo under precisely this null;
lookup tables and permutation estimators fit two moments to 10⁴ simulated replicates; the
parametric bootstrap resamples from a fitted model. All of them work. All of them pay a
simulation bill that recurs with every new (*K*, *w*) — which is why rolling-window monitoring,
where the geometry keeps changing, is where the cost bites hardest.

## 2. The pipeline

```mermaid
flowchart LR
    A["Window<br/>w × K"] --> B["Standardize<br/>ranks or z-scores"]
    B --> C["Correlation matrix R<br/>diag(R) = 1"]
    C --> D["λmax(R)"]
    D --> E{"λmax > t?"}
    E -->|yes| F["common component"]
    E -->|no| G["noise"]

    H["Johnstone μ, σ<br/>at n = w"] -.->|"level 5e-5 … 2e-3"| E
    I["n_eff = w(1 + 3.581/K)<br/>same formulas, one argument changed"] ==>|"level ≈ 0.01"| E

    style I fill:#e8f4ea,stroke:#2e7d32,stroke-width:2px
    style H fill:#fdecea,stroke:#c62828
```

The repair changes exactly one argument. Johnstone's formulas are untouched.

<p align="center">
  <img src="docs/img/fig2_calibration.png" width="96%" alt="Left: realized level of the unadjusted threshold against the covariance control. Right: accuracy against simulation budget">
</p>

<p align="center"><sub>
<b>(a)</b> The defect and its control. Orange: the unadjusted Johnstone threshold on correlation
matrices, one to two orders of magnitude below the nominal 0.01. Blue diamonds: an ordinary
covariance matrix, where the same formula is correct by construction — it stays honest. That
control accompanies every experiment here, because without it a broken pipeline is
indistinguishable from a broken method.
<b>(b)</b> Why more simulation does not help the moment-matching route: Monte Carlo converges,
moment matching <b>plateaus</b>, and the closed form costs nothing per application.
</sub></p>

## 3. Datasets

| Data | Role | Size | Where |
|---|---|---|---|
| **Simulated null windows** | primary evidence — all calibration numbers | 20 000 windows × 18 grid cells (+ 9 preregistered, + margins, + ladder) | generated; raw eigenvalues stored in `raw/lmax_grid.npz` |
| **Saccenti et al. (2011) supplementary tables** | adversarial: the competitor's *own published* numbers, not our reconstruction | 43 054 cells, *n* = 2…210, *p* = 2…207 | [`data/saccenti_si/`](data/saccenti_si/) |
| **MTBLS1** — NMR metabolomics, human type-2 diabetes | external validity, *p* > *n* | *n* = 132 retained of 134 assayed, *p* = 220 | MetaboLights, downloaded at run time with a SHA-256 |
| **Equity returns**, 2018–2020 | a case deliberately **outside** the envelope | 696 daily windows | vendor API; only derived statistics stored |

The extracted competitor tables passed three integrity checks before use — the two grids
coincide, monotonicity holds, and the row *n* = 2 satisfies the exact identity η = *p* in all
206 columns, which **proves** their scaling convention without needing an oracle.

## 4. The method

```
n_eff = w · (1 + c/K),        c = 3.581
t_α   = μ(n_eff, K) + σ(n_eff, K) · q_{1−α}      ← Johnstone's μ and σ, unchanged
```

Note the direction: n_eff **exceeds** *w*. Pinning the diagonal makes λ<sub>max</sub> behave
like that of a *larger* covariance sample, so the unadjusted threshold sits too high.

**Where the form comes from.** Under the null the expected squared Frobenius norm of a
correlation matrix is *K* + *K*(*K*−1)/(*w*−1), against *K* for the identity. The excess is the
energy that pinning injects into the spectrum; spread over *K* eigenvalues it is a relative
displacement of order 1/*K* in the sample size that would produce it. Measured against that
prediction, the regression of observed on predicted excess through the origin has slope
**1.0001**, identical in all three runs.

**Where the responsibility lies.** A four-rung ladder of statistics differing by exactly one
operation each — covariance → covariance with the diagonal pinned → Pearson correlation → rank
correlation — attributes **94 %** of the whole effect to the pinning step alone. Ranking
contributes almost nothing; neither does the choice of Pearson versus Spearman.

**Why one parameter cannot do more.** Matching the mean, the 0.99 quantile and the standard
deviation of the null law requires three different effective sizes — median 2.67, 3.66, 7.50 —
and the ordering holds in **18 of 18** cells. A single parameter cannot align the whole
distribution, so the formula deliberately targets the quantile a test actually uses. This is
also the structural reason the moment-matching competitors *plateau* instead of converging: they
aim at the body of a law whose tail is not an exact affine copy of Tracy–Widom.

**Discipline.** The constant was fitted once in an exploratory run on a 5 × 5 grid
(*K* ∈ {5, 10, 14, 20, 30}, *w* ∈ {50, 100, 200, 500, 1000}, α = 0.01) and then **frozen**. Everything below happened afterwards. No parameter was adjusted in
response to any of it.

## 5. Results

<p align="center">
  <img src="docs/img/fig5_evidence.png" width="98%" alt="The evidence chain: fit on anchors, freeze the constant, then five confirmatory experiments">
</p>

<p align="center"><sub>
The constant is fitted <b>once</b>, then frozen. Everything to the right of the freeze is
confirmatory — no parameter was adjusted in response to any of it.
</sub></p>

| Test | Result | Artifact |
|---|---|---|
| Held-out grid (9 cells never used in the fit) | log-error **0.109** frozen / 0.111 anchor-fit vs **0.129** for MC(5000) | `methods.csv` |
| Preregistered grid, criteria written before the run | **both met**: median log-error 0.054 vs 0.102 ± 0.080, max\|FPR−α\| 0.0029 vs ≤ 0.006 | `prereg.csv` |
| Competitor's published tables, 30 declared cells | theirs 0.0098–0.0146, ours 0.0071–0.0113; **ours no worse in 25/30** | `saccenti_source.csv` |
| MTBLS1, permutation threshold *B* = 2000 | 5.397 vs 5.493 — **within 1.73 %**, at zero cost | `case_metabolights.csv` |
| Distribution-freeness, rank pipeline | level 0.0104–0.0115 over normal, *t*₅, lognormal, uniform | `marginals.csv` |
| Aspect ratio | holds to *K*/*w* = 4 and *K* = 640, level 0.0083–0.0120 | `kgw.csv` |

<p align="center">
  <img src="docs/img/fig3_saccenti.png" width="46%" alt="Realized level of the competitor's published thresholds against ours, on their own supplementary tables">
</p>

<p align="center"><sub>
The adversarial test, cell by cell. Each point is one of 30 declared cells of the competitor's
<b>own published</b> supplementary tables: their realized level on the horizontal axis, ours on
the vertical. The dotted lines are nominal. Their thresholds land systematically above nominal —
the direction our plateau analysis predicted <i>before</i> the tables were obtained.
</sub></p>

### Where it breaks — measured, not hedged

| Boundary | What happens | Artifact |
|---|---|---|
| **Autocorrelation** (binding limitation) | AR(1) φ = 0.5, *K* = 30, *w* = 400 → level **0.92**. The classical *w*(1−φ)/(1+φ) heuristic overcorrects to **zero** alarms in 20 000. Prewhitening is the recommendation; we do not claim a fix | `ar1_boundary.csv` |
| **Ties** | binary data → rank pipeline reaches 1.00. A different failure mode entirely; treated in the companion repository | `marginals.csv` |
| **Pearson on skewed margins** | lognormal → level 0.054 (deviation 0.044). The rank constant is shape-free, the Pearson constant is not | `marginals.csv` |
| **Not-a-hypothesis-test data** | raw asset returns exceed every threshold on all 696 days: there λmax monitors factor strength | `case_market.csv` |

<p align="center">
  <img src="docs/img/fig4_ar1.png" width="52%" alt="Realized level against the AR(1) coefficient, with and without the classical effective-sample-size heuristic">
</p>

<p align="center"><sub>
The binding limitation, published rather than hedged. Solid: our level inflates with serial
correlation, to <b>0.92</b> at φ = 0.5. Dashed: the classical <i>w</i>(1−φ)/(1+φ) heuristic fails
in the <b>opposite</b> direction, reaching zero alarms in 20 000 windows — it was derived for the
variance of a mean, not for a spectral edge.
</sub></p>

### What we do **not** claim

The constant 3.581 is **measured**, not derived. The 1/*K* form is derived, the scale component
of the magnitude is derived, and *c* = 2 is the exact γ → 0 limit of the location component;
the residual is an open problem, stated as one.

The head-to-head against the closest prior art — the χ² augmentation of Marino & Li (2017),
which repairs the same defect by *randomizing the matrix* instead of moving the threshold —
has been run, and it is in the paper. The augmentation lands at 0.76–0.80 of nominal against
0.96–1.02 for the formula, and a median 89 % of its alarming verdicts flip when only the
auxiliary draws are redrawn. One caveat is recorded in [`docs/DATA.md`](docs/DATA.md): the
level column of that experiment is invalid in the shipped artifact and the published numbers
are recovered from the flip columns by an exact identity.

## 6. Why it matters practically

**It removes a recurring cost.** Parallel analysis costs *B* simulations *per configuration*. A
rolling-window monitor whose (*K*, *w*) changes as series enter and leave pays that bill again
every time. The closed form costs one arithmetic expression, forever.

**It removes a silent failure.** The unadjusted threshold does not announce itself: it produces
plausible, quiet output and simply never fires. A 5-to-200-fold conservatism is invisible
without a calibration study, and the power it costs — up to 30 pp — is spent precisely in the
regime where a test is worth running.

**It is auditable.** Every number in the paper is recomputable from a CSV in this repository,
with one stated exception (the constant 3.581 is an *input* to these runs, not an output). The
notebook is a regression test: each claim carries a recorded value and a declared tolerance, and
the run prints MATCH / MISMATCH per claim.

**Cheap self-check for any pipeline.** Run yours once on pure noise of the same shape and count
the alarms. At α = 0.01 and 20 000 windows a correct pipeline gives about 200; the unadjusted
threshold gives one to forty; the tie defect gives 20 000. One check separates all three.

---

## Candidate venues

The manuscript is written as a **detailed, self-contained version** because the venue is not
fixed. Candidate NeurIPS 2026 workshops, all verified on 27 August 2026:

The venue is chosen at submission time; the template hook is `\workshoptitle` in
`manuscript/main.tex`.

---

## What is in here

| Path | What it is |
|---|---|
| [`manuscript/`](manuscript/) | The paper (`main.tex`, `main.pdf`), bibliography, figures |
| [`src/corrcalib/`](src/corrcalib/) | The package: the law, the correction, the pipelines, the competitors, the metrics, the boundaries — numpy-style docstrings throughout |
| [`notebooks/`](notebooks/) | Full reproduction, built as a regression test with recorded values and derived tolerances |
| [`data/`](data/) | Run artifacts; `CALIB_PAPER_CPU/` is the one the paper uses ([`docs/DATA.md`](docs/DATA.md)) |
| [`figures/make_figures.py`](figures/make_figures.py) | Renders every manuscript figure from the CSVs in `data/` — no simulation at figure time |
| [`tests/`](tests/) | `pytest` suite: contracts and directions, seconds to run |
| [`tools/check_notebook.py`](tools/check_notebook.py) | Static checks on the notebook; every check exists because that defect already happened here |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | What would help most, and how to send it |

### Documentation

| Document | What it answers |
|---|---|
| [`docs/REPRODUCING.md`](docs/REPRODUCING.md) | What can be reproduced, at what cost, and what cannot |
| [`docs/DATA.md`](docs/DATA.md) | Which run feeds the paper, what every artifact is, and the two known defects |

## Quick start

```bash
git clone <this repository>
cd correlation-eigenvalue-calibration
pip install -e ".[dev]"
pytest                                # seconds — do this before anything expensive
```

```python
from corrcalib import (TracyWidom1, neff_threshold, johnstone_threshold, C_PAPER,
                       validate_against_johnstone, validate_against_chiani)

tw = TracyWidom1()                    # integrates Painlevé II; validation is a separate step
validate_against_johnstone(tw)        # raises unless the nine published percentiles match
validate_against_chiani(tw)           # raises unless the independent gamma fit matches

K, w, crit = 20, 200, tw.ppf(0.99)
print(johnstone_threshold(w, K, crit))          # the unadjusted threshold — sits too high
print(neff_threshold(K, w, C_PAPER, crit))      # 1.77408 — nominal 1 %
```

That `1.77408` is cross-checkable without running anything: the companion repository computes
the same expression for the same cell and stores it, so `data/TIES_X86_2/tie_map.csv` carries it
at *K* = 20, *w* = 200. The corrected threshold is **lower** than the unadjusted one, which is
the direction the whole paper is about.

Reproduce the figures and the PDF, from stored CSVs only:

```bash
python figures/make_figures.py        # -> manuscript/figures/*.pdf
make -C manuscript                    # -> manuscript/main.pdf
```

Both steps are byte-deterministic.

## Companion repository

`argsort-ties-spectral` measures what happens to this same test when the data contain **ties**,
where the calibration above stops being distribution-free. The two repositories are
independent — each reproduces its own paper from a single clone. What they share is **copied
rather than imported**: the Tracy–Widom law, the metrics, the claim registry, Johnstone's
constants, and the constant 3.581 (`C_PAPER` here, `C_CALIBRATED` there — the same number).

## Citing

See [`CITATION.cff`](CITATION.cff). The manuscript is under double-blind review; author
information will be added on acceptance.

## License

Apache-2.0 for the code ([`LICENSE`](LICENSE)); the run artifacts under `data/` are released
under the same terms. Both source datasets are fetched at run time and the retrieved copies
are stored with the run so the analysis can be audited without a second download: the
MetaboLights assay file (open data, cited) and the equity series. Redistribution of the latter
is not covered by an explicit licence and it should be removed before any public release.
