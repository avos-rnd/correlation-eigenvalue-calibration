# Current AAMLAD manuscript

This directory contains the current anonymous 13-page paper, `main.pdf`, its `main.tex`
source, stored vector figures and a checksummed tabular evidence subset. The standalone
visual abstract is in `figures/fig_visual_abstract.pdf` with an editable SVG; it is not part
of the submission PDF because its labels are too small at LNCS text width. Start with
[SUBMISSION_HANDOFF.md](../SUBMISSION_HANDOFF.md) for the submission team's files and tasks,
and [submission/METADATA.txt](../submission/METADATA.txt) for copyable form metadata.

The private reviewer release `aamlad-2026-review-20261013` is frozen at
`c465c0e402c9f71c2255e8687fc697b8da00e39e`. Later handoff-document commits do not change its
source snapshot; its PDF predates the current proofread manuscript. Upload `main.pdf` from this directory. The private release was published after the initial preparation; the
preparation notes' earlier "no push" statement describes that earlier stage. Complete retained run records are in the release artifact ZIP, rather
than this directory. The historical `../manuscript/` and `../manuscript_journal/` versions
are preserved and are not the current submission PDF. Authors remain omitted by instruction;
no competing interests is confirmed and substantive AI use is disclosed.

Build from this directory with:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

See [PREPARATION_NOTES.md](PREPARATION_NOTES.md) for scientific changes and limitations.
No new experiment is required to upload the prepared PDF. If the form requires named
authors, use a newly identified PDF/source package and updated hashes; do not rewrite the
frozen release tag.
