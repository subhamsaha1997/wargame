# Repository layout and local result migration

The root Makefile and experiments.toml are still the entry points. Numbered
experiment IDs, job names, run counts, seeds, DAT columns and JSON keys are
unchanged. Importable Python modules and unittest test files retain underscores.

| Previous path | Current path |
| --- | --- |
| experiments/ | simulation/experiments/ |
| plots/ | simulation/plots/ |
| core/ | simulation/core/ |
| historical/ | simulation/historical/ |
| multi_generator/ | simulation/multi-generator/ |
| run_all.py | simulation/run-all.py |
| manuscript/benchmark.py | simulation/legacy-manuscript/benchmark.py |
| manuscript/exact_settlement.py | simulation/legacy-manuscript/exact_settlement.py |
| manuscript/final_report.tex | manuscript/final-report.tex |
| manuscript/final_report.pdf | manuscript/final-report.pdf |
| manuscript/figures/ | results/figures/ |
| manuscript/results/ | results/canonical-legacy/ |
| multi_generator/results/ | results/multi-generator/ |
| docs/five-farm-summary.json | results/five-farm-summary.json |

The root results directory and numbered, job-ID-suffixed data names have not
changed. Tracked files move with Git; ignored/untracked artifacts in an older
checkout do not. Review old directories after pulling. Copy files only if
needed, preserving both versions when names collide. For example, on a system
with rsync, from the repository root:

```sh
mkdir -p results/figures results/canonical-legacy results/multi-generator
rsync -av --ignore-existing manuscript/figures/ results/figures/
rsync -av --ignore-existing manuscript/results/ results/canonical-legacy/
rsync -av --ignore-existing multi_generator/results/ results/multi-generator/
```

Run each rsync only if its source exists. For legacy multi-generator output
names containing underscores, use the hyphenated destination names shown in
results/multi-generator; compare contents before copying over anything.
Keep the old local directories until you verify the copies, then remove them
only if no longer needed. No migration command deletes results.

## Commands from the repository root

```sh
python tools/check-repository.py
python -m unittest discover -s tests -v
python simulation/run-all.py --fleet-only --output-dir results/new-fleet
python simulation/multi-generator/check-report-numbers.py
make report-figures
make final-report
make final-report-proofs
```

Slurm-TUI still reads the root experiments.toml. Refresh or re-register your
local project configuration if it cached old script paths. Existing jobs that
have already started should be allowed to finish in their original checkout.

The report can be rebuilt from the already tracked figure PDFs without
regenerating plots: from manuscript/, run latexmk -pdf final-report.tex.
To rebuild plots, use the root Makefile and provide DATA-<stem> overrides if
there are multiple matching job outputs. Compiled manuscript PDFs stay with
their source; all simulation outputs, including plot PDFs, live under results/.
