# Wargame: generator–monitor experiments

A reproducible set of synthetic and historical-input experiments for the wind–storage reporting and surveillance game. Each numbered script addresses a specific model claim, writes an annotated whitespace-delimited `.dat` file, and can run independently. Start with [the claim map](docs/claims.md), which also identifies questions this repository does not yet answer.

## Layout

```text
simulation/
  core/                 Shared physical, economic and statistical models
  historical/           Historical-input preparation and adapters
  multi-generator/      Learning and fleet kernels; archived reference code
  experiments/          86 independent numbered Python entry points
  plots/                Numbered Gnuplot scripts and report composites
  legacy-manuscript/    Older numerical compatibility entry points
  run-all.py            Batch runner
manuscript/             Research manuscript, course report and proof sources/PDFs
results/
  figures/              All generated plots, including report/
  multi-generator/      Archived learning data and fleet summaries
  historical/           Prepared upstream inputs; tracked compact five-farm snapshot
  canonical-legacy/     Compatibility-run outputs (local, ignored)
  *.dat, *.json          Numbered experiment outputs and job sidecars
docs/                   Research notes, claims and protocols
tests/                  Regression and model tests
tools/                  Repository checks and plotting helpers
presentation/           Companion presentation
experiments.toml        Slurm-TUI configuration (project root)
Makefile                Plotting and manuscript builds (project root)
```

Use hyphens in script, document and result filenames. Importable Python modules
and unittest-discovered test modules retain underscores where Python requires
valid identifiers. Internal column names, JSON fields, and upstream input
paths are unchanged to preserve compatibility.

All commands below run from the repository root unless stated otherwise.
Existing root `results/` files and Slurm job-ID suffixes remain valid.
The reorganization moves tracked files with Git; ignored or untracked files
from older checkouts may remain in `manuscript/results/`,
`manuscript/figures/` or `multi_generator/results/`. Review and migrate these
local files without overwriting existing results; see
[the migration guide](docs/repository-layout.md).

## Install

Use Python 3.9 or later, NumPy and SciPy. All simulation experiments run in Python; experiments 64–78 require only the standard library. On a cluster where Miniforge is a module, run:

```sh
module load miniforge
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On a machine without environment modules, omit the `module load` line. Install requirements on a node with package access before submitting jobs.

## Run

From the repository root, run the 59 standalone synthetic experiments (01–28, 48–54, 56–62 and 64–80):

```sh
.venv/bin/python simulation/run-all.py
```

Or run one experiment, with an explicit output path to preserve previous runs:

```sh
.venv/bin/python simulation/experiments/15-cone-comparison.py --days 30 --runs 100 \
  --seed 42 --output results/cone-seed42.dat
```

A quick execution check uses fewer samples:

```sh
.venv/bin/python simulation/run-all.py --days 1 --runs 2 --paper-runs 100 --output-dir results/quick
.venv/bin/python -m unittest discover -s tests -v
```

Arguments shared across the original synthetic scripts: `--days`, `--hours-per-day`, `--window-hours`, `--runs`, `--seed`, `--output`. The window size must divide the number of hours in a day. Some deterministic experiments accept these options for consistency but do not use random samples or window counts. Defaults are 30 days, 24 hours per day, four-hour windows, 100 replications, and seed 20261207. Output filenames default to `results/<experiment>.dat`, so running the default command **overwrites** those files. Use a different output path or directory to retain runs.

Each data file includes the script name, library versions, run settings, model-specific assumptions, and numbered column names. Included synthetic examples use the default settings except experiment 01, which uses one replication to keep its hourly trajectory compact. Experiments 01–28, 48–54, 56–62 and 64–70 are synthetic. Experiments 29–47 use modeled historical-input trajectories or scenario inputs, with synthetic reporting and reference noise where stated. Values have the units in the column name or are normalized synthetic units. In sampled results, a standard error of `nan` indicates a single replication.

## Cluster execution

The `experiments.toml` file follows the [slurm-tui](https://github.com/subhamsaha1997/slurm-tui) project format and defines one job for each experiment. Edit its partition, account, QoS, memory and time for your site. It loads `miniforge` on the compute node and runs `python`; jobs do not activate the `.venv` created above or install dependencies.

Before submission, check that the Python supplied by the module can import the required packages. On a suitable node:

```sh
module load miniforge
python -c 'import sys, numpy, scipy; print(sys.executable, numpy.__version__, scipy.__version__)'
```

If imports fail, arrange NumPy and SciPy in that module-provided Python using your site's supported installation method, or configure a separate environment in `experiments.toml`. For the project `.venv` described above, set `env_type = "venv"`, add `env_target = "./.venv"`, and retain `env_module = "miniforge"`; the commands can still use `python` because slurm-tui activates the environment. Verify the environment is available on compute nodes.

From the project root, with slurm-tui installed:

```sh
slurm-tui project register .
slurm-tui project plan evasion-frontier
slurm-tui project run evasion-frontier --yes
slurm-tui project status --refresh
```

The plan command previews without submitting; the run command submits. The standalone experiments are independent; historical experiments depend on a cached-data preparation job. Jobs can be previewed together with `slurm-tui project plan`. The names follow the descriptive script names without their numeric prefixes; for example, `03-evasion-frontier.py` is registered as `evasion-frontier`. This replaces the older numbered experiment names. The job-ID suffix in each output name avoids overwriting results from a different Slurm job.

For historical-input experiments 29–35, see [historical integration](docs/historical.md). Experiments 36–47 implement the reporting and monitoring games described in [generator–monitor experiments](docs/generator-monitor.md). Their Slurm jobs require `WARGAME_UPSTREAM`; planning or running all jobs includes the historical preparation step. To run the original 79 locally, prepare the input and pass `--historical-input results/historical/baseline` to `simulation/run-all.py`.

## Supplementary numerical experiments (48–54)

These seven earlier, independent demonstrations follow the existing naming, Slurm, .dat
and Lua–TikZ workflows. See [the manuscript experiment guide](docs/manuscript-numerical.md)
for their assumptions and data blocks. They are supplementary, not the current manuscript figures.

```sh
python simulation/run-all.py --supplementary-only --paper-runs 20000 --output-dir results
slurm-tui project plan predictable-weight-comparison
slurm-tui project run predictable-weight-comparison --yes
```

The first command runs all seven locally; the last two show how to preview
and submit just experiment 50 on Slurm. Use either workflow as appropriate.
Each new script accepts `--runs`, `--seed` and `--output`. Here `--runs`
means raw Gaussian reference-noise draws where applicable (default 20,000;
minimum 100), not independent operating weeks or monthly replications.
The scenario dimensions are fixed. No historical input or Matplotlib is
required. Multi-panel datasets have two blank lines separating numeric
blocks and numbered column comments for each block; gnuplot selects them
with `index`. All seven are included in the default local runner.

## Canonical manuscript experiments (56–62)

The current manuscript is in [manuscript/](manuscript/README.md). Its
seven figures use the canonical 168-hour window, AR(1) covariance
(SD 5 MW, correlation 0.7), and a separate 24-hour hybrid case. The
jobs are independent, use a common seed, and do not need upstream data.
Experiment 55 is reserved for the separate long-horizon operational extension
on PR #2; it is not part of this checkout.

```sh
python simulation/run-all.py --paper-only --paper-runs 20000
slurm-tui project plan canonical-directional-weights canonical-blind-geometry canonical-monitor-comparison canonical-weight-misspecification canonical-enforcement canonical-mixed-masking canonical-hybrid-observability
slurm-tui project run canonical-directional-weights canonical-blind-geometry canonical-monitor-comparison canonical-weight-misspecification canonical-enforcement canonical-mixed-masking canonical-hybrid-observability --yes
make paper
make manuscript
```

Use either the local or Slurm workflow; do not run both unless you want
separate data files. See [manuscript/README.md](manuscript/README.md) for
figure mapping, selecting job-ID outputs, and PDF publication.

`python tools/check-repository.py` checks the job/script/plot/output mapping
(Python 3.11+ for TOML parsing).


## Multi-generator learning extension (experiments 64–70)

The seven jobs are independent of each other and of historical preparation. They now use native Python kernels (standard library only), as do experiments 71–78. No Node.js runtime is required. The archived `.cjs` files are retained solely as historical numerical references; the numbered Python entry points are the supported workflow.

```sh
slurm-tui project plan multi-stage-games multi-censored-learning multi-repeated-learning multi-monitor-coverage multi-audit-selection multi-coupled-learning multi-safe-screen
slurm-tui project run multi-stage-games multi-censored-learning multi-repeated-learning multi-monitor-coverage multi-audit-selection multi-coupled-learning multi-safe-screen --yes
# Local alternative, reproducing the manuscript's per-experiment seeds and run counts:
python simulation/run-all.py --multi-only
# Quick smoke check:
python simulation/run-all.py --multi-only --runs 1 --seed 42 --output-dir results/quick-multi
```

Each job writes a job-ID-suffixed .dat and a matching .json sidecar containing the seed-level records, parameters and summary. Experiments 64–67 use seed 20261208 and 100 runs where applicable (66 uses 50 for its longer budget); experiments 68–70 use seed 20261209 and 60 runs per treatment. The 69/70 arms share the same random-number convention but are disjoint. The checked-in baseline data are formatted from the existing recorded runs; the new split scripts execute only the matching protocols.

| Job | Figure label | Data blocks |
| --- | --- | --- |
| 64-multi-stage-games | fig:multi-stage | 0: update counts; 1: best response |
| 65-multi-censored-learning | fig:multi-censored | 0: regret and posterior success |
| 66-multi-repeated-learning | fig:multi-repeated | 0: frozen-policy outcomes and gaps |
| 67-multi-monitor-coverage | fig:multi-coverage | 0: coverage and gain |
| 68-multi-audit-selection | fig:multi-audit | 0: audit estimator comparison |
| 69-multi-coupled-learning | fig:multi-coupled | 0: moderate-fine adaptive learning |
| 70-multi-safe-screen | fig:multi-safe | 0: high-fine policies; 1: fine certificates |

```sh
# Uses the committed data unless you have other matching job files:
make multi-generator
# Choose a particular output when both baseline and job-ID files exist:
make results/figures/70-multi-safe-screen.pdf FIGURE_DIR=results/figures DATA-70-multi-safe-screen=results/70-multi-safe-screen-12345.dat
```

The new PDFs are expected in results/figures/. The original make paper and make five-farm targets remain separate. The manuscript uses pending-file notices until you generate the new PDFs; compile main.tex locally as before. See [initial benchmark](simulation/multi-generator/README.md) and [coupled experiments](simulation/multi-generator/coupled.md) for the full protocols.

## Interpretation

The existing analytical-power experiments sometimes sample binomial counts from theoretical rejection probabilities. They illustrate sampling variation rather than independently validate the formulas. Experiments 09, 15, and 27 draw Gaussian residuals directly. The one-period plant model is a deliberately small numerical example, not a daily storage optimizer. The sequential example computes an operator response to a fixed policy, not a full equilibrium. No example establishes historical misconduct, legal liability, empirically optimal sanctions, or full model validation. See [scope and decisions](docs/decisions.md).

## Finite-horizon fleet testbed (71–78)

See [fleet design and limits](docs/fleet.md). Run `python simulation/run-all.py --fleet-only` (add `--runs 1000` for extended Monte Carlo) or any individual Python entry point with `--runs 100 --seed 20261210`. The simulation kernel is native Python and requires no additional packages. Use `make fleet PLOTTER=tools/gnuplot2luapdf.sh` for the manuscript figures. The eight jobs are independent and use Slurm job-ID suffixes. `make final-report` compiles the separate course report source.

### Figure-driven course report

Run `make final-report PLOTTER=tools/gnuplot2luapdf.sh` to generate the six composite LuaTikZ plots and compile the course report with the tracked detection figure. `make report-figures` regenerates just the report plots. See [manuscript instructions](manuscript/README.md).

### Python-only learning validation

Run `python simulation/multi-generator/python_checks.py` to check the archived-kernel numerical fingerprints of all 15 numbered learning experiments (one run, seed 42), and audit-propensity Monte Carlo invariants. The port preserves the xorshift32 stream, decision and observation models, hyperparameters, DAT column order, JSON fields and Slurm job settings. For extended runs, write to a separate output directory to avoid overwriting the checked-in baselines. No Node.js executable is needed.


To reproduce and compare every numeric row of the original default-run
datasets (including the fleet's per-window paths), keep the original seed and
run counts:

```sh
python simulation/run-all.py --multi-only --output-dir results/python-baseline
python simulation/run-all.py --fleet-only --output-dir results/python-baseline
python simulation/multi-generator/check-baselines.py results/python-baseline
```

The comparison fingerprints numeric rows after rounding to 1e-5; it ignores
comments and text formatting. A comparison failure should be investigated
before replacing baseline figures. The long learning jobs retain their original
round counts; native Python execution may take longer than the archived kernels.

Report figure builds accept Slurm-suffixed data files automatically when exactly one matching DAT exists per experiment. For ambiguous runs, use `DATA-<experiment-stem>=path/to/file.dat` (see manuscript README).

### Exploratory storage benchmarks (79--80)

These are independent synthetic diagnostics, not part of the fleet-learning game. Experiment 79 enumerates one owner's lossless two-hour storage dispatch and report actions with known fixed rival claims, no audits, and zero initial/terminal SOC. Wind is independently sampled from {10,15,20,25} MW and rival claims from {85,90,...,150} MW in both hours. It compares optimal strategic settlement with optimal truthful settlement at the same storage capacity, using paired draws. Experiment 80 compares the Gaussian power of oracle known-direction tests for feasible component claims with identical net capability and terminal SOC. A component discrepancy is not assigned a monetary gain. The score draws are paired across observation models; this is not a learned or unknown-direction detector.

```sh
python simulation/run-all.py --storage-only
make storage
```

Both jobs appear in Slurm-TUI, use native Python, and write job-ID-suffixed DAT and JSON files. The baseline report paragraph uses the committed 1,000 and 10,000 draws with seed 20261210, respectively. The main report includes one compact two-panel storage figure, generated by the usual report build. The individual plots remain optional diagnostics.

### Historical-input simultaneous fleet (81--84)

The [five-farm replay](docs/historical-fleet.md) uses 20 chronological days of pinned historical HSL and price inputs, 240 two-hour windows, five strategic owners, and 100 paired replications. Run `python simulation/run-all.py --historical-fleet-only` to reproduce the four independent jobs, and `make historical-fleet` to regenerate the plots with Gnuplot. The original batch commands retain their scope. The compact source snapshot, full DAT/JSON results and four figures are under `results/`. This is a presentation-only extension; the course report and research manuscript are unchanged.

## Historical simultaneous-report window scaling (85--87)

See [the window-scaling protocol](docs/historical-window-scaling.md). The same pinned five-farm inputs as 81--84 are regrouped into windows of 2, 4, 6, 8, 12 and 24 hours. A count-conditioned reporting optimizer and factored action-value learner avoid explicit enumeration of the full $3^T$ action space. The T=2 control uses the new algorithms; it is not identical to 81--84. The replay compares verified-hour coverage, fixed and scaled fines, and stagewise audit-floor certificates. These are historical-input simulations, not empirical detection or dynamic-equilibrium results. The manuscripts are unchanged.

```sh
python simulation/run-all.py --historical-window-only
# Preserve canonical baseline results in a smoke test:
python simulation/run-all.py --historical-window-only --runs 1 --seed 42 --output-dir results/quick-window
slurm-tui project plan historical-window-scaling historical-window-optimizer historical-window-certification
slurm-tui project run historical-window-scaling historical-window-optimizer historical-window-certification --yes
make historical-window PLOTTER=tools/gnuplot2luapdf.sh
```

The baseline DAT/JSON files contain the supplied 100-replication campaigns and 400 exhaustive optimizer checks. The three jobs are independent and require only NumPy, SciPy and the tracked snapshot, with no historical preparation job. The original runner modes retain their scope. Select explicit output paths for reruns.
