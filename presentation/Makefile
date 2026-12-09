LATEXMK ?= latexmk
.PHONY: all notes clean
all:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error wargame.tex
notes:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -jobname=wargame-notes -usepretex='\def\ShowNotes{1}' wargame.tex
clean:
	$(LATEXMK) -C wargame.tex
	$(LATEXMK) -C -jobname=wargame-notes wargame.tex
