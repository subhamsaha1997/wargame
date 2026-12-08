# Wargame: generator–monitor experiments

A reproducible set of synthetic and historical-input experiments for the wind–storage reporting and surveillance game. Each numbered script addresses a specific model claim, writes an annotated whitespace-delimited `.dat` file, and can run independently. Start with [the claim map](docs/claims.md), which also identifies questions this repository does not yet answer.

## Layout

- `core/`: shared physical, economic, statistical, and monitoring functions.
- `experiments/`: one named Python script for each experiment.
- `results/`: generated data and example outputs included with this repository.
- `tests/`: physical, economic, statistical, optimization, and budget checks.
- `plots/`: gnuplot scripts for all 55 experiments; see [plot instructions](PLOTTING.md).
- `experiments.toml`: example Slurm job definitions for `slurm-tui`.
- `docs/`: claim map, implementation decisions, and known gaps.
- `historical/`: adapter for a separately pinned upstream dispatch repository.

## Install

Use Python 3.9 or later, NumPy and SciPy. On a cluster where Miniforge is a module, run:

```sh
module load miniforge
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On a machine without environment modules, omit the `module load` line. Install requirements on a node with package access before submitting jobs.

## Run

From the repository root, run the 36 standalone synthetic experiments (01–28 and 48–55):

```sh
.venv/bin/python run_all.py
```

Or run one experiment, with an explicit output path to preserve previous runs:

```sh
.venv/bin/python experiments/15-cone-comparison.py --days 30 --runs 100 \
  --seed 42 --output results/cone-seed42.dat
```

A quick execution check uses fewer samples:

```sh
.venv/bin/python run_all.py --days 1 --runs 2 --paper-runs 100 --output-dir results/quick
.venv/bin/python -m unittest discover -s tests -v
```

Arguments shared across the original synthetic scripts: `--days`, `--hours-per-day`, `--window-hours`, `--runs`, `--seed`, `--output`. The window size must divide the number of hours in a day. Some deterministic experiments accept these options for consistency but do not use random samples or window counts. Defaults are 30 days, 24 hours per day, four-hour windows, 100 replications, and seed 20261207. Output filenames default to `results/<experiment>.dat`, so running the default command **overwrites** those files. Use a different output path or directory to retain runs.

Each data file includes the script name, library versions, run settings, model-specific assumptions, and numbered column names. Included synthetic examples use the default settings except experiment 01, which uses one replication to keep its hourly trajectory compact. Experiments 01–28 and 48–55 are synthetic. Experiments 29–47 use modeled historical-input trajectories or scenario inputs, with synthetic reporting and reference noise where stated. Values have the units in the column name or are normalized synthetic units. In sampled results, a standard error of `nan` indicates a single replication.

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

For historical-input experiments 29–35, see [historical integration](docs/historical.md). Experiments 36–47 implement the reporting and monitoring games described in [generator–monitor experiments](docs/generator-monitor.md). Their Slurm jobs require `WARGAME_UPSTREAM`; planning or running all jobs includes the historical preparation step. To run all 55 locally, prepare the input and pass `--historical-input results/historical/baseline` to `run_all.py`.

## Manuscript numerical section (48–55)

The seven independent experiments follow the existing naming, Slurm, .dat
and Lua–TikZ workflows. See [the manuscript experiment guide](docs/manuscript-numerical.md)
for the five main figures, two appendix checks, assumptions and data blocks.

```sh
python run_all.py --paper-only --paper-runs 20000 --output-dir results
slurm-tui project plan predictable-weight-comparison
slurm-tui project run predictable-weight-comparison --yes
```

The first command runs experiments 48–55 locally; the last two show how to preview
and submit just experiment 50 on Slurm. Use either workflow as appropriate.
Experiments 48–54 accept `--runs`, `--seed` and `--output`. Here `--runs`
means raw Gaussian reference-noise draws where applicable (default 20,000;
minimum 100), not independent operating weeks or monthly replications.
The scenario dimensions are fixed. No historical input or Matplotlib is
required. Multi-panel datasets have two blank lines separating numeric
blocks and numbered column comments for each block; gnuplot selects them
with `index`. All eight are included in the default local runner.

Experiment 55 extends the four-hour example (52) to a configurable operational
horizon with daily SOC equality, time-varying synthetic wind, rivals and prices,
pre-scheduled charge/discharge modes, and independent operating trajectories.
Its `--runs` counts independent operating trajectories, not noise draws;
`--draws` counts Gaussian samples per window/model. Defaults: H=168 hours,
T=4 hours, 100 trajectories, 100 draws. See [operational benchmark](docs/operational-storage.md).

```sh
slurm-tui project plan operational-storage-masking
slurm-tui project run operational-storage-masking --yes
```

## Interpretation

The existing analytical-power experiments sometimes sample binomial counts from theoretical rejection probabilities. They illustrate sampling variation rather than independently validate the formulas. Experiments 09, 15, and 27 draw Gaussian residuals directly. The one-period plant model is a deliberately small numerical example, not a daily storage optimizer. The sequential example computes an operator response to a fixed policy, not a full equilibrium. No example establishes historical misconduct, legal liability, empirically optimal sanctions, or full model validation. See [scope and decisions](docs/decisions.md).
