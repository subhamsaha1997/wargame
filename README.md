# Generator–monitor wargame

A game-theoretic and numerical study of strategic availability reporting by wind-generation owners sharing a capacity-constrained grid connection.

Owners can influence their export allocations by misreporting private generation capabilities. A monitor uses noisy reference observations and scarce audits to detect profitable deviations, recover gains and deter violations. Both sides may adapt their strategies using feedback from completed surveillance windows.

The repository contains the analytical model, a reproducible Python testbed, 95 numbered experiments (01–96, excluding reserved experiment 55), Gnuplot figure recipes, and a companion Beamer presentation.

## Start here

| Document | PDF | Source and instructions |
| --- | --- | --- |
| Course report | [final-report.pdf](manuscript/final-report.pdf) | [LaTeX](manuscript/final-report.tex), [build guide](manuscript/README.md) |
| Research manuscript | [main.pdf](manuscript/main.pdf) | [LaTeX](manuscript/main.tex), [build guide](manuscript/README.md) |
| Course presentation | [wargame.pdf](presentation/wargame.pdf) | [Beamer](presentation/wargame.tex), [build guide](presentation/beamer-readme.md), [speaker guide](presentation/speaker-notes.md) |

The course report focuses on the game, statistical surveillance, strategic learning and resource-constrained enforcement. The longer research manuscript develops the underlying models and proofs in greater detail. The presentation has 29 main frames and 19 backup frames, including historical-input and surveillance-window extensions. Checked-in PDFs are snapshots; rebuild from source after editing.

## Model and main findings

The general game allows arbitrary numbers of owners, surveillance windows and operating intervals. Owners report their entire capability trajectories simultaneously in each window. The monitor faces three distinct problems:

- **Observation:** determine what evidence is available under a given observation structure.
- **Statistical surveillance:** aggregate that evidence into an economically meaningful score.
- **Enforcement:** select owners for costly verification subject to an audit budget.

An audit verifies a complete owner trajectory, rather than individual time slots. Optimizing the observation structure itself is outside the present scope.

The single-owner oracle benchmark fixes rival reports and assumes a known economic gain direction. Under the stated Gaussian, identification and feasibility assumptions, gain-aligned surveillance minimizes the maximum undetected linearized gain; an omnibus test incurs a fourth-root dimension penalty in the specified box benchmark.

The repeated fleet experiments specialize the game to a nominal ten-owner fleet, two one-hour intervals per window and nine report actions per owner. The learning controls extend the horizon to 200 windows, vary congestion and information, and distinguish three mechanisms: learning rival claims, learning enforcement risk and learning monitor weights.

Selected findings:

| Question | Evidence |
| --- | --- |
| What does owner learning change? | Rival tracking reveals profitable deviations; action-specific enforcement estimates can suppress their use. |
| Is learned compliance deterrence? | At known uniform audit risk 0.1, violations average 98.62%; exponential risk learning reduces them to 23.33% despite unchanged objective audit risk (90). |
| Does better prediction improve decisions? | At 175 MW with adaptive weighted auditing, Bayesian CRPS falls from 23.16 to 6.24 MW relative to empirical prediction, but greedy stage regret rises from 2.13 to 2.40 USD per owner-window (94–95). |
| Do learned weights always improve enforcement? | Continuous omnibus ranking is competitive with weighted ranking; controlled monitor-learning comparisons do not establish a consistent additional benefit (76, 88–89). |
| When is truth guaranteed? | A sufficient conditional audit-probability floor yields strict stagewise deterrence; it does not establish dynamic incentive compatibility. |
| What changes with longer windows? | Historical-input comparisons at 2–24 hours show changing feedback frequency, statistical dimension and gain-to-fine ratios. Scaling the fine can restore stagewise certification in some windows (85–87). |

These findings are conditional on their experimental protocols. See the report and the numerical guides below for assumptions, paired uncertainty intervals and counterfactual controls.

## Quick start

Run commands from the repository root.

```sh
git clone https://github.com/subhamsaha1997/wargame.git
cd wargame
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Use Python 3.11 or later as a convenient common environment (including TOML-based repository checks). The simulation requirements are NumPy and SciPy; experiments 64–78 also support standard-library-only execution. No Node.js runtime is required. On a cluster using environment modules, load Miniforge before creating or activating the environment.

### Run one experiment

```sh
python simulation/experiments/15-cone-comparison.py \
  --days 30 --runs 100 --seed 42 \
  --output results/quick/15-cone-comparison.dat
```

### Run a focused experiment suite

```sh
python simulation/run-all.py --learning-ablation-only \
  --runs 2 --seed 42 --output-dir results/quick-ablation
```

The numbered scripts accept model-specific options; use `--help` on a script before changing its configuration. The batch runner preserves suite-specific default seeds and replication counts. For experiments 48–54 and 56–62, --paper-runs specifies Gaussian noise draws rather than episode replications (minimum 100).

By default, the runner writes to `results/` and can overwrite existing baseline outputs. Use a separate `--output-dir` for exploratory runs.

## Experiment suites

| Experiments | Topic | Runner option | Protocol |
| --- | --- | --- | --- |
| 01–28 | Physical constraints, reporting, screening, sanctions | Default runner | [Claim map](docs/claims.md) |
| 29–47 | Historical dispatch and generator–monitor diagnostics | --historical-input | [Historical preparation](docs/historical.md), [monitoring games](docs/generator-monitor.md) |
| 48–54 | Supplementary statistical examples | --supplementary-only | [Numerical guide](docs/manuscript-numerical.md) |
| 56–62 | Canonical single-owner surveillance | --paper-only | [Manuscript guide](manuscript/README.md) |
| 63 | Five-farm application | --historical-input | [Application protocol](docs/five-farm-application.md) |
| 64–70 | Stage games, censored feedback and coupled learning | --multi-only | [Initial learning benchmark](simulation/multi-generator/README.md) |
| 71–78 | Finite-horizon fleet and audit policies | --fleet-only | [Fleet protocol](docs/fleet.md) |
| 79–80 | Storage incentives and component observability | --storage-only | [Manuscript guide](manuscript/README.md) |
| 81–84 | Historical-input simultaneous fleet | --historical-fleet-only | [Historical fleet](docs/historical-fleet.md) |
| 85–87 | Surveillance-window scaling and certification | --historical-window-only | [Window scaling](docs/historical-window-scaling.md) |
| 88–89 | Factorial learning and midpoint activation | --learning-ablation-only | [Learning ablation](docs/fleet-learning-ablation.md) |
| 90–92 | Enforcement risk, prediction and decision quality | --extended-learning-only | [Extended learning](docs/extended-learning.md) |
| 93–96 | Information controls, targeted regret and population effects | --learning-followup-only | [Learning follow-up](docs/learning-followup.md) |

The default command runs the 59 synthetic scripts through experiment 80. Passing a prepared `--historical-input` directory additionally enables 29–47 and 63. Experiments 81–96 require their respective suite options, even when historical inputs are available. Runner suite options are mutually exclusive. Experiment 55 remains reserved for a separate operational extension.

For historical experiments 29–47 and 63, prepare the pinned upstream data as described in the historical guide. Experiments 81–87 instead use the checked-in five-farm snapshot at [results/historical/five-farm-input.csv](results/historical/five-farm-input.csv), with no upstream preparation job.

### Reproduce the recent learning campaigns

The 88–89 baseline uses 100 paired episodes of 200 windows, seed 20261210. Experiments 90–92 contain 85 treatments (seed 20261211); experiments 93–96 contain 116 treatments (seed 20261212). Each treatment uses 100 paired episode realizations, with horizon and policy details in the protocol files.

```sh
OPENBLAS_NUM_THREADS=1 python simulation/run-all.py --learning-ablation-only \
  --output-dir results/reproduction/ablation

OPENBLAS_NUM_THREADS=1 python simulation/run-all.py --extended-learning-only \
  --output-dir results/reproduction/extended
python tools/summarize-extended-learning.py \
  --input-dir results/reproduction/extended \
  --output-dir results/reproduction/compact-extended

OPENBLAS_NUM_THREADS=1 python simulation/run-all.py --learning-followup-only \
  --output-dir results/reproduction/followup \
  --checkpoint-dir results/reproduction/checkpoints
python tools/summarize-learning-followup.py \
  --input-dir results/reproduction/followup \
  --output-dir results/reproduction/compact-followup
```

Checkpointing applies to independent follow-up arms (93–96). The summarizers require the complete registered treatment sets, not partial smoke-test runs. The compact committed inputs in results/learning-extension/ and results/learning-followup/ suffice for their corresponding baseline plots without rerunning these campaigns. Full per-episode data can be regenerated using the commands above.

## Exploratory research: learning pilots (PR #3)

The separately maintained [learning pilots](simulation/learning-pilots/README.md) preserve the collaborator's original generator-only, joint-monitor and robustness campaigns. These are exploratory extensions, not replacements for numbered experiments 01–96.

- [Revised findings and figures](simulation/learning-pilots/robustness/ANALYSIS.md)
- [Robustness reproduction instructions](simulation/learning-pilots/robustness/ROBUSTNESS_README.md)

The additional availability-based monitors estimate conditional capability distributions from reports, references and audited labels, then rank owners by expected recoverable gain. Fixed-model and frozen-report controls distinguish structural knowledge and targeting from parameter learning. The pilots also investigate discounted updating after rival policy changes, persistent weather and misspecified capability support.

The original pilots use 40 or 20 seeds per configuration (some controls overlap); the supplemental campaign uses 12 fresh paired seeds per arm. Their results remain separate from the main report and presentation. The standalone kernels, dependency files and archived outputs are preserved for reproducibility; they are not registered in the numbered batch runner or Slurm configuration.

Future common-protocol comparisons should isolate likelihood-family effects, availability-based versus continuous omnibus targeting, and discounted versus stationary learning under matched information, audit budgets and paired seeds. The proposed experiments 97–99 have not yet been implemented.

## Plot and build

### Presentation

The current Beamer presentation embeds existing vector PDFs and uses native PGFPlots for the newer learning, resilience and window-scaling plots. It uses the LeanMIT theme, with Cormorant Garamond when installed and Latin Modern as fallback. No simulation rerun or Gnuplot installation is required for the presentation when the tracked figure PDFs are present.

```sh
make -C presentation                  # presentation/wargame.pdf
make -C presentation notes            # presentation/wargame-notes.pdf
make -C presentation learning-preview # seven learning frames
make -C presentation historical-preview
```

Install latexmk and a LuaLaTeX distribution containing Beamer, PGFPlots, fontspec, tcolorbox and the other standard packages used in the deck. See the [presentation guide](presentation/beamer-readme.md) for the figure mapping and optional Flaticon assets.

### Research figures

Install Gnuplot with its Lua–TikZ terminal and LaTeX support files, LuaLaTeX, and GNU Make. The repository includes a portable plotting wrapper; the original Fish function workflow is also supported (see [PLOTTING.md](PLOTTING.md)).

```sh
make list
make extended-learning PLOTTER=tools/gnuplot2luapdf.sh
make learning-followup PLOTTER=tools/gnuplot2luapdf.sh
make historical-window PLOTTER=tools/gnuplot2luapdf.sh
```

Select individual plot targets to avoid requiring every experiment's data. When ordinary and Slurm-suffixed datasets coexist, use an explicit override, for example:

```sh
make results/figures/88-fleet-learning-factorial.pdf \
  DATA-88-fleet-learning-factorial=results/reproduction/ablation/88-fleet-learning-factorial.dat \
  PLOTTER=tools/gnuplot2luapdf.sh
```

For experiments 90–96 the overrides must point to compact summarized plot data, not raw simulation paths. The Makefile does not execute simulations.

### Manuscripts

```sh
make manuscript
```

The research manuscript uses existing figure PDFs. The course-report Makefile additionally regenerates its required composite figures and learning diagnostics. A fresh checkout has the compact new learning inputs and existing figure PDFs, but does not contain the fleet DAT files (71–78). Generate those first if rebuilding the course-report figures:

```sh
python simulation/run-all.py --fleet-only
make final-report-submission \
  PLOTTER=tools/gnuplot2luapdf.sh \
  DATA-90-fleet-enforcement-risk=results/learning-extension/90-fleet-enforcement-risk.dat
```

The explicit experiment 90 override also supplies the nested compact file to the report-composite data staging step. If multiple candidate DAT files exist for another experiment, select the desired run with its DATA-<stem> override.

Use `make final-report` for normal pagination inspection, `make final-report-submission` to enforce the eight-page main-body limit, and `make final-report-main-only` to omit appendices. The same plotting options and data overrides apply to all three targets. Bibliography and proofs are excluded from the submission target's main-body limit; verify the resulting PDF before submission. See the [manuscript guide](manuscript/README.md) for detailed build options.

## Cluster execution

[Slurm-TUI](https://github.com/subhamsaha1997/slurm-tui) jobs are registered in [experiments.toml](experiments.toml). Adjust the partition, account, QoS, CPUs, memory, time and environment for your cluster. The defaults load Miniforge and use module-provided Python; jobs do not automatically use the local .venv or install packages.

```sh
module load miniforge
python -c 'import sys, numpy, scipy; print(sys.executable, numpy.__version__, scipy.__version__)'

slurm-tui project register .
slurm-tui project plan evasion-frontier
slurm-tui project run evasion-frontier --yes
slurm-tui project status --refresh
```

Job names are descriptive script stems without numeric prefixes. The plan command previews execution; run submits jobs. Historical preparation is a dependency for the older upstream-data jobs. Configure WARGAME_UPSTREAM as described in [docs/historical.md](docs/historical.md) before submitting them.

To use the project virtual environment instead, configure env_type = "venv", env_target = "./.venv", and retain env_module = "miniforge" if required by your site. Ensure dependencies and the project path are accessible from compute nodes. Slurm job-ID suffixes prevent different jobs from overwriting one another's outputs.

## Repository layout

```text
simulation/
  core/                 Physical, economic and statistical models
  historical/           Historical input preparation and adapters
  multi-generator/      Fleet kernels, owner/monitor learning
  experiments/          95 numbered Python entry points
  plots/                Gnuplot scripts and report composites
  legacy-manuscript/    Compatibility entry points
  run-all.py            Suite runner
manuscript/             Research manuscript, course report, shared theory
presentation/           Beamer deck, figures, speaker notes and theme
results/
  figures/              Vector PDFs and report composites
  historical/           Pinned five-farm inputs and prepared historical data
  multi-generator/      Baseline learning summaries and archived data
  learning-extension/   Compact inputs and contrasts for 90–92
  learning-followup/    Compact inputs and contrasts for 93–96
  *.dat, *.json         Experiment results and job sidecars
docs/                   Claims, assumptions and experimental protocols
tests/                  Regression and model tests
tools/                  Plotting, validation and summarization helpers
experiments.toml        Slurm-TUI configuration
Makefile                Research-figure and manuscript builds
```

The older JavaScript kernels are archived numerical references. Supported simulation entry points use Python. Use hyphens in script, document and result filenames; importable Python and unittest modules retain underscores. See the [migration guide](docs/repository-layout.md) for older local result directories.

## Reproducibility checks

```sh
python -m unittest discover -s tests -v
python tools/check-repository.py
python simulation/multi-generator/python_checks.py
```

The tests cover model and numerical invariants; the archived-kernel checks compare original learning fingerprints and conditional audit propensities. Paired comparisons in the newer campaigns use episode-level differences rather than treating correlated owner-window observations as independent. Review each DAT header and protocol before comparing results across experiments: monetary quantities may be episode totals, fleet-window means or per-owner quantities.

## Scope and limitations

The theoretical results rely on explicitly stated observation, payoff and feasibility assumptions. The learning algorithms are myopic or contextual; empirical adaptation, cycling and above-Nash payoffs do not establish dynamic equilibrium or collusion. The historical-input studies replay a fixed 20-day trajectory of five wind farms; reports, strategic actions, reference noise and audits are simulated. They do not establish observed misconduct, empirical detection rates, optimal fines or social-welfare effects.

The main unresolved problem is optimal dynamic audit commitment against forward-looking owners. See [scope and decisions](docs/decisions.md) and the [claim map](docs/claims.md) for further qualifications.
