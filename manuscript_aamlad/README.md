# AAMLAD manuscript — named revision for author review

[main.pdf](main.pdf) is the current 13-page named reading copy, revised on 2 December
2026, with changed prose and the new Figure 1 caption highlighted in dark blue.
The detailed run/protocol history from Sections 4–5 is now in the separate
2-page [Supplementary Notes](supplement.pdf) ([source](supplement.tex)); key conditions,
results and validity caveats remain in the main paper. This is an editorial relocation,
not a new experiment or final submission package.
The revised [source](main.tex), Figure 1 builder and unchanged tabular evidence
are provided in this public repository; this is not a final camera-ready release.
An optional clean reading build can override `\rev` as described in its preamble.
The five manuscript authors, their order/emails and common affiliation were supplied
by the owner on 2 December 2026. Albert Nasybullin and Artem Tuzov are both marked
as corresponding authors. A local named submission-review package is prepared for
checking; no final policy approval, public release or Meteor submission is claimed.

## What changed

- Introduction: preprocessing example, restrained one-factor detection claim and
  two added references (El Karoui 2006; Johnstone and Paul 2018).
- Abstract and Section 4: actual new-grid FPR ranges, unchanged declared criteria,
  and the notebook/no independent timestamp caveat; refit/uncertainty/transfer
  limits retained. Sections 4–5 are now condensed: the exact exploratory grid,
  detailed sensitivity scores, comparison/pilot chronology and machine timings
  are in the Supplementary Notes rather than the main narrative.
- Section 3: same statistic and same ROC at fixed geometry; the nominal-level
  operating-point difference is not a size-matched power advantage.
- Section 7: unresolved MC comparison at 1%, MC advantage at 5%, and the qualified
  far-tail simulation-budget estimate with caching acknowledged.
- Availability: public repository and historical retained-run archive distinguished
  from a camera-ready release that does not yet exist. Truthful AI disclosure kept
  and updated; final coauthor sign-off and editorial AI-policy clarification remain pending.

Figure 1 is [figures/fig_graphical_abstract.pdf](figures/fig_graphical_abstract.pdf),
with [PNG preview](figures/fig_graphical_abstract.png) and
[editable script](figures/build_graphical_abstract.py). It shows the screening
pipeline and all 18 CPU false-alarm rates per method on the same linear percent
axis, with y-only separation of overlapping rates. The calibrated median is
0.9625%, not exactly 1%. Rebuild without new simulation or a GPU:

```bash
python3 figures/build_graphical_abstract.py
```

The script uses the unchanged CSVs under [evidence/](evidence/):
[CALIB_PAPER_CPU/grid.csv](evidence/CALIB_PAPER_CPU/grid.csv) and
[R33/c_sensitivity_r2_cells.csv](evidence/R33/c_sensitivity_r2_cells.csv).
The old wide visual abstract remains outreach-only and is not in the paper.

## Build

With a complete TeX Live installation:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error supplement.tex
```

Alternatively, the checked December build uses Tectonic 0.17.0:

```bash
tectonic --keep-logs main.tex
tectonic --keep-logs supplement.tex
```

See [PREPARATION_NOTES.md](PREPARATION_NOTES.md) for the actual revision/build
record and [SUBMISSION_HANDOFF.md](../SUBMISSION_HANDOFF.md) for the remaining
human decisions. Paper author order, affiliation/country, five emails and both
corresponding authors have now been supplied by the owner. Coauthor sign-off and
portal contact settings still need human review; the AI-content restriction must
be clarified without concealing the disclosed assistance.

The public [October release](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/tag/aamlad-2026-review-20261013)
at `c465c0e402c9f71c2255e8687fc697b8da00e39e` contains retained experiments, not
this revision's PDF/source snapshot. Preserve its tag. The historical baseline
before the December edits was 13 pages, SHA-256
`3b6fe983fdcd721d1158a637396ef1eb79f7e6a1d5d5e8cf1549a420911ab6a0`.
[manuscript/](../manuscript/) and [manuscript_journal/](../manuscript_journal/)
remain separate historical versions.
