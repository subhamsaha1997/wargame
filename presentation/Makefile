LATEXMK ?= latexmk
.PHONY: all notes historical-preview learning-preview clean
all:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error wargame.tex
notes:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -jobname=wargame-notes -usepretex='\def\ShowNotes{1}' wargame.tex
historical-preview:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error historical-preview.tex
learning-preview:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error learning-preview.tex
clean:
	$(LATEXMK) -C wargame.tex
	$(LATEXMK) -C -jobname=wargame-notes wargame.tex
	$(LATEXMK) -C historical-preview.tex
	$(LATEXMK) -C learning-preview.tex
