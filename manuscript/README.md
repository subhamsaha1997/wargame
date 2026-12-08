# Generator–monitor manuscript

The main text uses a running wind-generator example and a co-located battery
extension. The original formal model, theorem statements, proofs, numerical
protocol, sequential audit game and notation are retained in appendix.tex.
No generated plots are included in the text. A dedicated GitHub Actions
workflow builds and, on main when the source revision is current, publishes
main.pdf alongside the source. LaTeX auxiliaries and local plot outputs are ignored.

## Build

From the repository root:

```sh
make manuscript
# or: cd manuscript && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

## Run simulations with slurm-tui

From the repository root, after registering the project (and setting your
partition/environment in experiments.toml if necessary):

```sh
slurm-tui project register .
slurm-tui project plan canonical-directional-weights canonical-blind-geometry canonical-monitor-comparison canonical-weight-misspecification canonical-enforcement canonical-mixed-masking canonical-hybrid-observability
slurm-tui project run canonical-directional-weights canonical-blind-geometry canonical-monitor-comparison canonical-weight-misspecification canonical-enforcement canonical-mixed-masking canonical-hybrid-observability --yes
```

All seven jobs are independent and use the same canonical seed (20261207)
and 20,000 reference-noise draws where applicable. They inherit the existing
Miniforge and resource defaults. The operating horizon and main monitoring
window are both 168 hours; the hybrid benchmark has 24 intervals. These jobs
do not need historical preparation or gnuplot on the compute node.
Job-ID output suffixes preserve independent reruns.

## Local alternative

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_all.py --paper-only --paper-runs 20000
```

The older manuscript/benchmark.py --seed 20261207 --draws 20000 command is a
compatibility wrapper around the same core/canonical.py functions. It writes
the previous twelve separate datasets and summary.json under manuscript/results/.
There is no longer a duplicate numerical model. Experiments 48–54 are
supplementary; 55 is reserved for the pending operational extension (PR #2).

## Figure and data mapping

| Job | .dat block indices | Figure slot |
|---|---|---|
| 56 canonical-directional-weights | 0: operating inputs and weights | fig:sim-weights |
| 57 canonical-blind-geometry | 0: normalized common blind circle | fig:sim-geometry |
| 58 canonical-monitor-comparison | 0: power; 1: dimension; 2: noise | fig:sim-monitor |
| 59 canonical-weight-misspecification | 0: bounded evasion and missed floor | fig:sim-misspec |
| 60 canonical-enforcement | 0: fines; 1: conditional responses; 2: utility | fig:sim-enforcement |
| 61 canonical-mixed-masking | 0: exact gain and powers | fig:sim-masking |
| 62 canonical-hybrid-observability | 0: trajectory; 1: meter SD and feasibility | fig:sim-hybrid |

Each job writes results/NN-name[-SLURM_JOB_ID].dat, with numbered columns,
seed, draws, library versions, case-specific settings, and a JSON summary comment. For deterministic
jobs the runs flag is accepted for consistency but no Gaussian draws are
needed. The 20,000-draw comparison uses the original random stream, seed+1.
The six enforcement-policy bars in figure 60 follow the six rows of block 0,
ordered as (p_A,p_N,theta): (1,0,0), (0.6,0,0), (0.6,0.1,0),
(0.6,0,1), (0.6,0.1,1), (1,0,19).

```sh
make paper
# If not using the fish gnuplot2luapdf function:
make paper PLOTTER=tools/gnuplot2luapdf.sh
# Select a particular Slurm output when several runs exist:
make results/figures/58-canonical-monitor-comparison.pdf DATA-58-canonical-monitor-comparison=results/58-canonical-monitor-comparison-12345.dat
```

Use FIGURE_DIR=manuscript/figures if you want the generated PDFs beside the
manuscript, then insert the selected plots at the commented FIGURE SLOT
markers. Do not compare runs with different seeds as if they shared one
operating trajectory. The PDF in Git intentionally contains no figures.

## Interpretation and validation

The benchmark evaluates the realized-law worst-case bounds and
complete-information scalar enforcement benchmark. The private-covariance
extension remains analytical, not a simulated Bayesian game. Full-window
AR(1) noise is used, with marginal SD 5 MW and correlation 0.7. The hybrid
case uses independent observation errors and terminal-neutral feasibility.
The original default twelve datasets were reproduced exactly by the refactor
and all eight local canonical/supplementary unit tests passed. CI checks
the full repository regression suite, job configuration, and gnuplot builds.
Actual Slurm execution is not tested on GitHub runners.
