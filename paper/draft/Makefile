.PHONY: all clean figures
PYTHON ?= python
all:
	latexmk -pdf -halt-on-error -interaction=nonstopmode main.tex
figures:
	$(PYTHON) ../sim/paper_figures.py --output-dir figures
clean:
	latexmk -c main.tex
