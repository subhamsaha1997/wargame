# Run from the wargame project root.
# Fish must be able to autoload gnuplot2luapdf (see PLOTTING.md).
DATA_DIR ?= results
FIGURE_DIR ?= results/figures
PAPER_FIGURE_DIR ?= $(FIGURE_DIR)
FISH ?= fish
# Optional portable plotter; default preserves the user's fish function.
PLOTTER ?=
LATEXMK ?= latexmk
PLOTS := $(sort $(notdir $(basename $(wildcard simulation/plots/*.gp))))
FIGURES := $(addprefix $(FIGURE_DIR)/,$(addsuffix .pdf,$(PLOTS)))
MULTI_PLOTS := $(filter 64-% 65-% 66-% 67-% 68-% 69-% 70-%,$(PLOTS))
PAPER_PLOTS := $(filter 56-% 57-% 58-% 59-% 60-% 61-% 62-%,$(PLOTS))

.PHONY: all list paper paper-copy five-farm multi-generator supplementary manuscript FORCE
all: $(FIGURES)

# Only require data for the requested suite.
paper:
	$(MAKE) FIGURE_DIR="$(PAPER_FIGURE_DIR)" $(addprefix $(PAPER_FIGURE_DIR)/,$(addsuffix .pdf,$(PAPER_PLOTS)))

five-farm:
	$(MAKE) FIGURE_DIR="$(PAPER_FIGURE_DIR)" $(PAPER_FIGURE_DIR)/63-five-farm-application.pdf

multi-generator:
	$(MAKE) FIGURE_DIR="$(PAPER_FIGURE_DIR)" $(addprefix $(PAPER_FIGURE_DIR)/,$(addsuffix .pdf,$(MULTI_PLOTS)))

# Reuse existing simulation PDFs without rerunning simulations or gnuplot.
paper-copy:
	@set -eu; \
	for stem in $(PAPER_PLOTS); do \
	  test -s "$(FIGURE_DIR)/$$stem.pdf" || { printf 'Missing figure: %s\n' "$(FIGURE_DIR)/$$stem.pdf" >&2; exit 1; }; \
	done; \
	mkdir -p "$(PAPER_FIGURE_DIR)"; \
	if [ "$$(cd "$(FIGURE_DIR)" && pwd)" != "$$(cd "$(PAPER_FIGURE_DIR)" && pwd)" ]; then \
	  for stem in $(PAPER_PLOTS); do cp "$(FIGURE_DIR)/$$stem.pdf" "$(PAPER_FIGURE_DIR)/$$stem.pdf"; done; \
	fi
supplementary: $(filter $(FIGURE_DIR)/48-% $(FIGURE_DIR)/49-% $(FIGURE_DIR)/50-% $(FIGURE_DIR)/51-% $(FIGURE_DIR)/52-% $(FIGURE_DIR)/53-% $(FIGURE_DIR)/54-%, $(FIGURES))
manuscript:
	cd manuscript && $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error main.tex

list:
	@printf '%s\n' $(FIGURES)

# The user's function uses fixed temp.tex names. Recipes are serialized and
# each runs in its own temporary directory to protect unrelated files.
.NOTPARALLEL:
$(FIGURE_DIR)/%.pdf: simulation/plots/%.gp FORCE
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
	plot="$$(pwd)/simulation/plots/$*.gp"; \
	work=$$(mktemp -d); \
	trap 'rm -r -- "$$work"' EXIT HUP INT TERM; \
	cd "$$work"; \
	if [ -n "$(PLOTTER)" ]; then \
	  DATAFILE="$$data" "$(abspath $(PLOTTER))" "$$plot" "$$work/figure.pdf"; \
	else \
	  DATAFILE="$$data" $(FISH) -c 'gnuplot2luapdf "$$argv[1]" "$$argv[2]"' "$$plot" "$$work/figure.pdf"; \
	fi; \
	test -s "$$work/figure.pdf" || { printf 'PDF generation failed for %s\n' '$*' >&2; exit 1; }; \
	mv "$$work/figure.pdf" "$$figure_dir/$*.pdf"; \
	printf 'Wrote %s\n' "$$figure_dir/$*.pdf"

FORCE:

FLEET_PLOTS := $(filter 71-% 72-% 73-% 74-% 75-% 76-% 77-% 78-%,$(PLOTS))
.PHONY: fleet final-report
fleet:
	$(MAKE) FIGURE_DIR="$(PAPER_FIGURE_DIR)" $(addprefix $(PAPER_FIGURE_DIR)/,$(addsuffix .pdf,$(FLEET_PLOTS)))
final-report: report-figures
	cd manuscript && $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error final-report.tex

# Resolve report inputs with the same explicit-selection policy as regular plots.
# A temporary directory supplies canonical aliases to the existing plot scripts.
REPORT_DATA_DIR ?= $(DATA_DIR)
PYTHON ?= python3
REPORT_INPUTS_01-detection-frontier := 58-canonical-monitor-comparison
REPORT_INPUTS_02-strategic-learning := 71-fleet-strategies 88-fleet-learning-factorial
REPORT_INPUTS_03-emergent-behavior := 64-multi-stage-games 66-multi-repeated-learning
REPORT_INPUTS_04-resource-allocation := 73-fleet-audit-budget 76-fleet-ablation
REPORT_INPUTS_05-certified-adaptation := 75-fleet-feasibility 77-fleet-adaptation
REPORT_INPUTS_06-resilience-tradeoff := 74-fleet-resilience 78-fleet-tradeoff
REPORT_INPUTS_07-storage-extension := 79-storage-incentives 80-storage-observability
REPORT_INPUTS_08-learning-controls := 88-fleet-learning-factorial 90-fleet-enforcement-risk
REPORT_STEMS := 02-strategic-learning 03-emergent-behavior 04-resource-allocation 05-certified-adaptation 06-resilience-tradeoff 07-storage-extension 08-learning-controls
REPORT_PDFS := $(addprefix $(FIGURE_DIR)/report/,$(addsuffix .pdf,$(REPORT_STEMS)))
.PHONY: report-figures
report-figures: $(REPORT_PDFS) $(FIGURE_DIR)/89-fleet-learning-switch.pdf

$(FIGURE_DIR)/report/%.pdf: simulation/plots/report/%.gp FORCE
	@set -eu; \
	root="$(abspath $(REPORT_DATA_DIR))"; \
	plot="$(abspath simulation/plots/report/$*.gp)"; \
	mkdir -p "$(FIGURE_DIR)/report"; \
	out="$(abspath $(FIGURE_DIR)/report/$*.pdf)"; \
	work=$$(mktemp -d); \
	trap 'rm -r -- "$$work"' EXIT HUP INT TERM; \
	$(PYTHON) tools/stage-report-data.py "$$root" "$$work/data" $(foreach stem,$(REPORT_INPUTS_$*),--dataset "$(stem)" "$(DATA-$(stem))"); \
	data="$$work/data/$(firstword $(REPORT_INPUTS_$*)).dat"; \
	cd "$$work"; \
	if [ -n "$(PLOTTER)" ]; then \
	  DATAFILE="$$data" REPORT_DATA_DIR="$$work/data" "$(abspath $(PLOTTER))" "$$plot" "$$work/figure.pdf"; \
	else \
	  DATAFILE="$$data" REPORT_DATA_DIR="$$work/data" $(FISH) -c 'gnuplot2luapdf "$$argv[1]" "$$argv[2]"' "$$plot" "$$work/figure.pdf"; \
	fi; \
	test -s "$$work/figure.pdf"; \
	mv "$$work/figure.pdf" "$$out"; \
	printf 'Wrote %s\n' "$$out"

# Optional main-body-only build.
.PHONY: final-report-main-only
final-report-main-only: report-figures
	cd manuscript && $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -jobname=final-report-main-only -usepretex='\def\CourseReportMainOnly{1}' final-report.tex

.PHONY: storage
storage:
	$(MAKE) FIGURE_DIR="$(PAPER_FIGURE_DIR)" $(PAPER_FIGURE_DIR)/79-storage-incentives.pdf $(PAPER_FIGURE_DIR)/80-storage-observability.pdf

# Historical-input fleet experiments (presentation-only extension).
HISTORICAL_FLEET_PLOTS := $(filter 81-% 82-% 83-% 84-%,$(PLOTS))
.PHONY: historical-fleet
historical-fleet: $(addprefix $(FIGURE_DIR)/,$(addsuffix .pdf,$(HISTORICAL_FLEET_PLOTS)))

# Historical simultaneous-report window scaling (presentation-only extension).
HISTORICAL_WINDOW_PLOTS := $(filter 85-% 86-% 87-%,$(PLOTS))
.PHONY: historical-window
historical-window: $(addprefix $(FIGURE_DIR)/,$(addsuffix .pdf,$(HISTORICAL_WINDOW_PLOTS)))

# Controlled learning ablation and midpoint activation.
LEARNING_ABLATION_PLOTS := $(filter 88-% 89-%,$(PLOTS))
.PHONY: learning-ablation
learning-ablation: $(addprefix $(FIGURE_DIR)/,$(addsuffix .pdf,$(LEARNING_ABLATION_PLOTS)))


.PHONY: final-report-submission
final-report-submission: report-figures
	cd manuscript && $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -jobname=final-report-submission -usepretex='\def\CourseReportEnforcePageLimit{1}' final-report.tex

# Pinned compact plot inputs from the independent 100-pair campaigns.
DATA-90-fleet-enforcement-risk ?= results/learning-extension/90-fleet-enforcement-risk.dat
DATA-91-fleet-rival-prediction ?= results/learning-extension/91-fleet-rival-prediction.dat
DATA-92-fleet-decision-quality ?= results/learning-extension/92-fleet-decision-quality.dat
EXTENDED_LEARNING_PLOTS := $(filter 90-% 91-% 92-%,$(PLOTS))
EXTENDED_LEARNING_PDFS := $(addprefix $(FIGURE_DIR)/,$(addsuffix .pdf,$(EXTENDED_LEARNING_PLOTS)))
.PHONY: extended-learning
extended-learning: $(EXTENDED_LEARNING_PDFS)
report-figures: $(EXTENDED_LEARNING_PDFS)

# Confirmatory Bayesian learning controls, with pinned compact data.
DATA-93-fleet-information ?= results/learning-followup/93-fleet-information.dat
DATA-94-fleet-targeted-learning ?= results/learning-followup/94-fleet-targeted-learning.dat
DATA-95-fleet-counterfactual-regret ?= results/learning-followup/95-fleet-counterfactual-regret.dat
DATA-96-fleet-learning-population ?= results/learning-followup/96-fleet-learning-population.dat
LEARNING_FOLLOWUP_PLOTS := $(filter 93-% 94-% 95-% 96-%,$(PLOTS))
LEARNING_FOLLOWUP_PDFS := $(addprefix $(FIGURE_DIR)/,$(addsuffix .pdf,$(LEARNING_FOLLOWUP_PLOTS)))
.PHONY: learning-followup
learning-followup: $(LEARNING_FOLLOWUP_PDFS)
report-figures: $(LEARNING_FOLLOWUP_PDFS)
