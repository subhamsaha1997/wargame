# Wargame: generator–monitor experiments

A reproducible set of synthetic experiments for the wind–storage reporting and surveillance game. Each numbered script addresses a specific model claim, writes an annotated whitespace-delimited `.dat` file, and can run independently. Start with [the claim map](docs/claims.md), which also identifies questions this repository does not yet answer.

## Layout

- `core/`: shared physical, economic, statistical, and monitoring functions.
- `experiments/`: one named Python script for each experiment.
- `results/`: generated data and example outputs included with this repository.
- `tests/`: physical, economic, statistical, optimization, and budget checks.
- `plots/`: existing gnuplot scripts for experiments 01–15; see [plot instructions](PLOTTING.md).
- `experiments.toml`: example Slurm job definitions for `slurm-tui`.
- `docs/`: claim map, implementation decisions, and known gaps.

## Install

Use Python 3.9 or later, NumPy and SciPy. On a cluster where Miniforge is a module, run:

```sh
module load miniforge
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On a machine without environment modules, omit the `module load` line. Install requirements on a node with package access before submitting jobs.

## Run

From the repository root, run every experiment:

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
.venv/bin/python run_all.py --days 1 --runs 2 --output-dir results/quick
.venv/bin/python -m unittest discover -s tests -v
```

Arguments shared across scripts: `--days`, `--hours-per-day`, `--window-hours`, `--runs`, `--seed`, `--output`. The window size must divide the number of hours in a day. Some deterministic experiments accept these options for consistency but do not use random samples or window counts. Defaults are 30 days, 24 hours per day, four-hour windows, 100 replications, and seed 20261207. Output filenames default to `results/<experiment>.dat`, so running the default command **overwrites** those files. Use a different output path or directory to retain runs.

Each data file includes the script name, library versions, run settings, model-specific assumptions, and numbered column names. Included examples use the default settings except experiment 01, which uses one replication to keep its hourly trajectory compact. All numeric results are synthetic unless expressly stated otherwise. Values have the units in the column name or are normalized synthetic units. In sampled results, a standard error of `nan` indicates a single replication.

## Cluster execution

Edit `experiments.toml` for your site's partition, account, QoS, memory, and time. Its examples load the `miniforge` module and activate the existing `.venv`; the jobs do not install packages. The paths and output directory assume commands are run from the repository root. With `slurm-tui` installed:

```sh
slurm-tui project register .
slurm-tui project plan 03-evasion-frontier
slurm-tui project run 03-evasion-frontier --yes
slurm-tui project status --refresh
```

The plan command previews a job; the run command submits it. Slurm jobs write job-ID-suffixed data files to avoid overwriting a different job's results.

## Interpretation

The existing analytical-power experiments sometimes sample binomial counts from theoretical rejection probabilities. They illustrate sampling variation rather than independently validate the formulas. Experiments 09, 15, and 27 draw Gaussian residuals directly. The one-period plant model is a deliberately small numerical example, not a daily storage optimizer. The sequential example computes an operator response to a fixed policy, not a full equilibrium. No example establishes historical misconduct, legal liability, empirically optimal sanctions, or full model validation. See [scope and decisions](docs/decisions.md).
