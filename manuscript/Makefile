# Reproducible build of the manuscript.
#
# SOURCE_DATE_EPOCH (honoured by TeX Live) pins the timestamps pdfTeX embeds, so
# rebuilding from the same sources yields a byte-identical PDF instead of one that
# differs on every run -- which keeps the tracked PDF out of every diff.
#
#   make          build main.pdf (5 passes: pdflatex, bibtex, pdflatex x3 -- cross-references
#                 need the third post-bibtex pass to converge)
#   make clean    remove build products, keep main.pdf
#   make check    build and report page count and any LaTeX errors

export SOURCE_DATE_EPOCH := 1756000000
export FORCE_SOURCE_DATE := 1

LATEX  := pdflatex -interaction=nonstopmode -halt-on-error
BIBTEX := bibtex

main.pdf: main.tex refs.bib neurips_2026.sty $(wildcard figures/*.pdf)
	$(LATEX) main.tex
	$(BIBTEX) main
	$(LATEX) main.tex
	$(LATEX) main.tex
	$(LATEX) main.tex

.PHONY: clean check
clean:
	rm -f main.aux main.log main.out main.bbl main.blg main.toc

check: main.pdf
	@echo "pages:  $$(pdfinfo main.pdf | awk '/Pages/{print $$2}')"
	@echo "errors: $$(grep -c '^!' main.log)"
	@echo "undefined refs/cites: $$(grep -cE 'LaTeX Warning: (Reference|Citation).*undefined' main.log)"
