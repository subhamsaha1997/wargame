# Run from the toy-surveillance project root.
# Fish must be able to autoload gnuplot2luapdf (see PLOTTING.md).
DATA_DIR ?= results
FIGURE_DIR ?= results/figures
FISH ?= fish
PLOTS := $(sort $(notdir $(basename $(wildcard plots/*.gp))))
FIGURES := $(addprefix $(FIGURE_DIR)/,$(addsuffix .pdf,$(PLOTS)))

.PHONY: all list FORCE
all: $(FIGURES)

list:
	@printf '%s\n' $(FIGURES)

# The user's function uses fixed temp.tex names. Recipes are serialized and
# each runs in its own temporary directory to protect unrelated files.
.NOTPARALLEL:
$(FIGURE_DIR)/%.pdf: plots/%.gp FORCE
	@set -eu; \
	data='$(DATA-$*)'; \
	if [ -z "$$data" ]; then \
	  count=0; \
	  for candidate in "$(DATA_DIR)/$*.dat" "$(DATA_DIR)/$*-"*.dat; do \
	    if [ -f "$$candidate" ]; then count=$$((count + 1)); data="$$candidate"; fi; \
	  done; \
	  if [ "$$count" -ne 1 ]; then \
	    printf '%s\n' "Expected one dataset for $*; found $$count." "Specify DATA-$*=path/to/file.dat" >&2; exit 1; \
	  fi; \
	fi; \
	if [ ! -f "$$data" ]; then printf 'Dataset not found: %s\n' "$$data" >&2; exit 1; fi; \
	data_dir=$$(cd "$$(dirname "$$data")" && pwd); \
	data="$$data_dir/$$(basename "$$data")"; \
	mkdir -p "$(FIGURE_DIR)"; \
	figure_dir=$$(cd "$(FIGURE_DIR)" && pwd); \
	plot="$$(pwd)/plots/$*.gp"; \
	work=$$(mktemp -d); \
	trap 'rm -r -- "$$work"' EXIT HUP INT TERM; \
	cd "$$work"; \
	DATAFILE="$$data" $(FISH) -c 'gnuplot2luapdf "$$argv[1]" "$$argv[2]"' "$$plot" "$$work/figure.pdf"; \
	test -s "$$work/figure.pdf" || { printf 'PDF generation failed for %s\n' '$*' >&2; exit 1; }; \
	mv "$$work/figure.pdf" "$$figure_dir/$*.pdf"; \
	printf 'Wrote %s\n' "$$figure_dir/$*.pdf"

FORCE:
