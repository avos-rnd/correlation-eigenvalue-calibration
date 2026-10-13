# Reproducing the AAMLAD paper

Use the self-contained reviewer archive described in
[AAMLAD_ARTIFACTS.md](AAMLAD_ARTIFACTS.md). Extract the complete archive and start
from its `repository/` directory. The private GitHub repository is not required.
The archive contains the code, saved evidence, full canonical run records, and
manuscript sources. The AAMLAD adaptation did not rerun scientific experiments.


The local archive takes priority over optional clone settings. `RCCADS_REPO_REF`
is a branch or tag passed to `git clone --branch` only when a fresh clone is
needed. An invalid explicit `RCCADS_REPO_ROOT` fails clearly; an existing clone
destination is not silently reused for a requested URL/ref. To reuse a reviewed
checkout, point `RCCADS_REPO_ROOT` to it explicitly.


The notebooks preserve the original Colab output configuration (`/content/results`).
On another runtime, choose a writable `OUTPUT_DIR_OVERRIDE` or `RESULTS_ROOT` in
the configuration cell before running. This setup change does not alter the
scientific parameters; a staged merge must point to the stored part directories.

## Inspecting the evidence

`../manuscript/SOURCE_MANIFEST.tsv` in the extracted archive (`manuscript_aamlad/SOURCE_MANIFEST.tsv` in the source checkout) maps each summary file to its original
source and SHA-256. The corrected chi-square result comes from
`fullruns/R23_PAPER_COLAB/`, not the invalid column in the historical release.
R33 uses the original CPU reference array and the separately packaged A100
reference array; their hashes are recorded in its manifest.

Compiling `../manuscript/main.tex` from the extracted repository uses the stored figure PDFs and requires
no scientific computation:

```bash
cd ../manuscript
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

`figures/make_figures.py` is the legacy figure recipe. It reads the historical
release and is not the command that rebuilds all four AAMLAD figures. Figure
lineage and current numerical sources are documented in AAMLAD_ARTIFACTS.md.

## Running the source notebooks

Install the package from the extracted repository and open the relevant
notebook. The source notebook bootstrap finds the nearest parent directory
containing `src/corrcalib`, adds that source tree to the import path, and changes
into the repository root. Thus opening a notebook from `notebooks/` also resolves
relative `data/` and `fullruns/` paths correctly. If the runtime starts elsewhere,
set `RCCADS_REPO_ROOT` to the extracted `repository/` directory before its first
code cell. No default GitHub owner or private URL is assumed.

An optional fresh clone can be requested with `RCCADS_REPO_URL` and
`RCCADS_REPO_REF`; the chosen URL must actually be accessible, and the selected
ref must contain the intended version. Uploading/extracting the reviewer archive
is the documented route for anonymous review.

| Notebook or record | Purpose and saved run |
|---|---|
| `notebooks/REPRODUCE_CALIBRATION.ipynb` | Consolidated calibration source, including corrected chi-square and subsequent R23/R24 blocks. Historical execution records are in `fullruns/R23_PAPER_COLAB/` and `fullruns/R24_PAPER_COLAB/`. |
| `notebooks/RUN_R33_PAPER.ipynb` | Retrospective bootstrap, sensitivity, transfer, and timings; input GPU NPZ defaults to `data/CALIB_PAPER1/raw/lmax_grid.npz`, with `R33_GPU_NPZ` override. |
| `notebooks/RUN_R34_PAPER.ipynb` | Far tails. `R34_MODE`, `R34_PIPE`, and `R34_PHASE` select mode/pipeline/phase. PAPER simulation uses an A100 with float64; the merge phase uses saved part records. |
| `notebooks/RUN_R35_PAPER.ipynb` | Bartlett and prewhitening boundary; `R35_MODE` and `R35_PHASE` select scale/phase. `R35_REF_R24` overrides the saved R24 CSV path. |

The saved R34 Spearman run was completed as phases a, b, c1, c2a, c2b, c2c,
followed by merge; Pearson used a, b, c, and merge. See their original manifests
and executed notebooks for the realized configurations. Use the supplied phase
layout under `fullruns/R34_PAPER_COLAB/` when reading stored results. New full
runs can use phase `all`; a staged merge requires its part directories under
the notebook's configured results root.

The original executed records retain their scientific cells and measured
outputs. Any reviewer-only removal of embedded download archives or personal
paths is separately disclosed in the package manifest. They are records of the
old run, not evidence that the modified bootstrap has been executed.

## Reproduction limits

Modes such as SMOKE exercise a smaller budget and do not reproduce the paper's
precision. Determinism of a source version on one library/sort kernel does not
promise identical numbers on every backend, library version, or configuration.
R34's saved raw records retain the selected upper tails rather than every null
sample. The frozen constant's original C1 fit has no saved per-window arrays;
its original source notebook and retained summary records establish its
procedure, while R33 analyzes later reference samples.

The equity vendor may revise adjusted closes; stored prices are the audit
record, and a new download can differ. The metabolomics result is an
applicability boundary, not a passed calibration case. Overlapping-window error
control and downstream ML accuracy were not established by these runs.

The historical chi-square defect has been resolved by the full-volume R23
execution. Its legacy INVALID sidecars remain in the historical data directories
for provenance and must not be read as unresolved defects in the corrected R23
result. See [DATA.md](DATA.md).
