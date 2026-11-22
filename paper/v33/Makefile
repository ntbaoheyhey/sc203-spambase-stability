.PHONY: all clean
.DELETE_ON_ERROR:
# Optional project-local TeX dependencies; a full TeX installation needs none.
ifneq ($(wildcard ../../.qa/v33-texmf/tlpkg/texlive.tlpdb),)
export TEXMFHOME := $(abspath ../../.qa/v33-texmf)
export TEXMFCONFIG := $(abspath ../../.qa/v33-texconfig)
export TEXMFVAR := $(abspath ../../.qa/v33-texvar)
endif
all: main.pdf

main.pdf: main.tex e2_pilot_table.tex frozen_matched_blend.pdf references.bib ismir.sty cite.sty IEEEtran.bst cc_by.pdf
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	bibtex main
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	pdflatex -interaction=nonstopmode -halt-on-error main.tex

clean:
	rm -f main.aux main.bbl main.blg main.log main.out
