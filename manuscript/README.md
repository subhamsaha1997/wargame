# Generator–monitor manuscripts

The full research manuscript and the separate course report use the same simulation repository. The research manuscript now has immediate proofs and a thematic reading order; the course report keeps its complete proof appendix.


## Research manuscript reading order

`main.tex` is the full research manuscript, separate from the eight-page
course report (`final-report.tex`). It now develops the models and theory in
the main text rather than deferring proofs to appendices:

- `reporting-model.tex`: proportional allocation, directional gain lemma,
  general simultaneous reporting game, Bayesian stage equilibrium and audit commitment.
- `statistical-surveillance.tex`: conditional observation model, Gaussian blind
  sets, gain identification and minimax frontier, cone/tolerance/omnibus
  refinements, exact-payoff and weight-robustness bounds, with worked examples.
- `enforcement.tex`: scalar sanctions, sequential audit benchmark, shared-budget
  strict stagewise certificate and numerical sanction thresholds.
- `mixed-sign.tex`, `storage.tex`: cancellation and component observability.
- `controlled-numerics.tex`, `five-farm.tex`: fixed-rival protocols and historical-input case study.
- `multi-generator.tex`: two-owner game theory, opponent learning, audit-label
  learning and safe screens, followed by experiments 64--70.
- `fleet.tex`: general-game operational specialization, experiments 71--80,
  learner and audit-propensity formulas, disruption-specific gain bounds,
  calibration diagnostics, optional-audit tradeoffs and exploratory storage.
- `appendix.tex`: notation reference only; the research proofs now immediately
  follow their statements.

Use `make manuscript` from the repository root (or `latexmk -pdf main.tex`
inside manuscript/). Existing figure PDFs under `results/figures/` are read
directly. No course-report source, simulation code, or numerical data are
changed by this reorganization. The research manuscript has no eight-page
constraint.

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
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python simulation/run-all.py --paper-only --paper-runs 20000
```

The older simulation/legacy-manuscript/benchmark.py --seed 20261207 --draws 20000 command is a
compatibility wrapper around the same simulation/core/canonical.py functions. It writes
the previous twelve separate datasets and summary.json under results/canonical-legacy/.
There is no longer a duplicate numerical model. Experiments 48–54 are
supplementary; 55 is reserved for the pending operational extension (PR #2).

## Figure and data mapping

| Job | .dat block indices | Figure label |
|---|---|---|
| 56 canonical-directional-weights | 0: operating inputs and weights | fig:report-weights |
| 57 canonical-blind-geometry | 0: normalized common blind circle | fig:report-geometry |
| 58 canonical-monitor-comparison | 0: power; 1: dimension; 2: noise | fig:report-monitor |
| 59 canonical-weight-misspecification | 0: bounded evasion and missed floor | fig:report-weights-error |
| 60 canonical-enforcement | 0: fines; 1: conditional responses; 2: utility | fig:report-enforcement |
| 61 canonical-mixed-masking | 0: exact gain and powers | fig:report-masking |
| 62 canonical-hybrid-observability | 0: trajectory; 1: meter SD and feasibility | fig:report-hybrid |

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
make results/figures/58-canonical-monitor-comparison.pdf FIGURE_DIR=results/figures DATA-58-canonical-monitor-comparison=results/58-canonical-monitor-comparison-12345.dat
```

The figure environments load the matching PDFs only from
`results/figures/`. By default, `make paper` writes the seven canonical
plots directly there. If the PDFs already exist in `results/figures/`, no
copy is needed. To reuse canonical PDFs from a separate directory:

```sh
make paper-copy FIGURE_DIR=path/to/figures PAPER_FIGURE_DIR=results/figures
git add -f results/figures/*.pdf
git commit -m "Include simulation figures with manuscript"
```

The copy target checks that all required figures exist before copying.
Alternatively, generate them with `make paper` (or the existing portable
plotter override). Keep the exact experiment filenames and commit the
seven PDFs. Once they are present, the LaTeX manuscript builds from its own
directory together with the repository's results/figures directory.
A missing PDF produces a pending-file notice, not a generated plot.
Do not compare runs with different seeds as if they shared one operating
trajectory. Compile locally after generating or copying the figure PDFs.
Commit main.pdf manually if you want to update the tracked PDF.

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

## Historical-input five-farm application (experiment 63)

The canonical 56–62 experiments and their figures remain unchanged; the controlled numerical benchmark section describes only those controlled benchmarks. the five-farm case study section contains the distinct historical-input application and its six-panel figure. The five-farm application rotates the focal owner through the five historical-input Anchor trajectories, with fixed rival requests, the manuscript's proportional reporting payoff, and assumed independent reference errors. It evaluates exact and linear overstatement evasion, lagged and omitted weights, strategic two-tail suppression, and linear-surrogate deterrence bounds over 20 complete days. See [the application protocol and results](../docs/five-farm-application.md).

The checked-in dataset is an independent numerical evaluation of the pinned upstream records; the Python runner reproduces the continuous programs using SciPy. To rerun it against prepared historical inputs:

```sh
python simulation/experiments/63-five-farm-application.py --input-dir results/historical/baseline --output results/63-five-farm-application.dat
# Or through Slurm:
slurm-tui project run five-farm-application --yes
# Plot the checked-in or locally regenerated baseline:
make five-farm DATA-63-five-farm-application=results/63-five-farm-application.dat
```

The last command generates the revised six-panel application figure in `results/figures/`. The plot requires the extended blocks 2–6; the checked-in dataset already includes them. Re-run experiment 63 if using an older job-ID dataset. The six panels examine operating conditions, directional incentives, equal-budget screening, proxy-weight uncertainty, tail status and monetary fines. If you use a job-ID dataset instead, specify that exact path. The manuscript remains locally compiled.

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

Each job writes a job-ID-suffixed .dat and a matching .json sidecar containing the seed-level records, parameters and summary. Experiments 64–67 use seed 20261208 and 100 runs where applicable (66 uses 50 for its longer budget); experiments 68–70 use seed 20261209 and 60 runs per treatment. The 69/70 arms share the same random-number convention but are disjoint. Both numbered jobs also recompute their within-job paired seed-bootstrap contrasts (5000 resamples) and store them in the summary and JSON sidecar. The checked-in baseline data are formatted from the existing recorded runs; the new split scripts execute only the matching protocols.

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

The new PDFs are expected in results/figures/. The original make paper and make five-farm targets remain separate. The manuscript uses pending-file notices until you generate the new PDFs; compile main.tex locally as before. See [initial benchmark](../simulation/multi-generator/README.md) and [coupled experiments](../simulation/multi-generator/coupled.md) for the full protocols.

## Operational fleet extension

Experiments 71–78 use a shared ten-generator finite-horizon engine. Run `python simulation/run-all.py --fleet-only`, then `make fleet PLOTTER=tools/gnuplot2luapdf.sh` (or the default fish backend). `make final-report` builds the separate course-report source. The results in the text use the checked-in seed summaries, not an empirical calibration. See `docs/fleet.md`.

The course report targets at most eight main-body pages with natural pagination and a separate references section, with simulation figures (build with make report-figures). The baseline results use 100 seeds for 71--77 and 50 for 78. The full research manuscript remains separate. The project authors are Ziqi Wei, Nicolas Acevedo V, and Subham Saha. Verify Workshop 1 feedback before submission.

## Course report figures

The report uses the tracked canonical experiment 58 PDF plus six compact
two-panel Gnuplot/LuaTikZ figures in `simulation/plots/report/`. These accept baseline DAT files or Slurm job-ID-suffixed DAT files. From the project root:

```sh
make report-figures PLOTTER=tools/gnuplot2luapdf.sh
make final-report PLOTTER=tools/gnuplot2luapdf.sh
```

`make final-report` generates report figures before compilation. The default
Fish backend remains supported. `REPORT_DATA_DIR=results/extended` is supported
for a complete matching dataset, but regenerate the report's numerical prose
before using extended results; the committed prose refers to baseline runs.
The optional 01 plot script regenerates a compact detection panel if experiment
58 DAT is available; by default the report reuses its tracked three-panel PDF.
Each figure resolves only the datasets it requires. For each experiment, one
matching baseline or suffixed DAT is selected automatically; if there are zero
or multiple matches, the build prints the candidates and stops. Use the same
`DATA-<experiment-stem>` override as the regular plot targets, for example:

```sh
make results/figures/report/05-certified-adaptation.pdf \
    DATA-75-fleet-feasibility=results/75-fleet-feasibility-12345.dat \
    DATA-77-fleet-adaptation=results/77-fleet-adaptation-23456.dat
```

Overrides also work with `make final-report`. Selected datasets are logged and
temporarily symlinked under canonical names; no result files are renamed,
copied, or overwritten. The existing plots read those aliases. If the chosen
runs differ from the baseline, check the numerical prose and captions before
submitting. No time-series confidence bands are fabricated: the committed time
paths contain means only.

## Proof appendix

The default `make final-report` builds the naturally paginated main body, references, and proof appendices A–D in a single PDF. Appendices A–D contain the five numbered formal results and their expanded, step-by-step proofs; the main body discusses their mathematical conclusions. Appendix E preserves the detailed learning experiment setups and diagnostics. Appendix F contains the storage extension; Appendix G collects supplementary experimental and implementation details. It explains the active allocation constraints, statistical identification, least-favorable alternatives, asymptotic dimension scaling, weight assumptions and conditional audit coverage. The expanded proofs are not constrained to the main-body page limit.

If appendices count toward the course's eight-page limit, use `make final-report-main-only` instead; this produces `manuscript/final-report-main-only.pdf` with the main body and references, omitting the formal statements, proofs, and detailed learning appendix. Check the main-body page count after generating the final figures. Verify the instructor's appendix policy before submission.

The multi-generator and fleet simulations now run entirely in Python; the original Node kernels are retained for historical comparison.

## General game and running example

The course report formulates the game for arbitrary $N$ owners, $H$ surveillance windows, $T$ one-hour intervals, admissible reporting sets, and an audit cap. The ten-generator, two-interval setup is a labelled running example for experiments 71–78; fixed-rival and two-owner experiments isolate mechanisms. The theoretical statements and appendix proofs are unchanged. The core fleet simulation parameters and results are unchanged.

## Exploratory storage figure

The storage-extension figure in Appendix F combines experiments 79 and 80. It is built automatically by
`make report-figures` or `make final-report`. To regenerate only this figure:

```sh
make results/figures/report/07-storage-extension.pdf
```

If multiple runs are present, specify `DATA-79-storage-incentives` and
`DATA-80-storage-observability` as needed, using the same selection convention
as other report figures. The individual storage plots remain available via
`make storage`. The storage benchmarks do not alter the fleet-learning model.

## Controlled learning experiments (88–89)

Run `python simulation/run-all.py --learning-ablation-only` or select the `fleet-learning-factorial` and `fleet-learning-switch` Slurm-TUI jobs. Generate standalone PDFs with `make learning-ablation` and the report with `make final-report` (the default fish backend is preserved; `PLOTTER=tools/gnuplot2luapdf.sh` remains optional). The main learning figure now uses 88 and 90, the strategy-comparison appendix figure uses 71 and 88, and the activation figure uses 89. When multiple Slurm output files exist, select one with `DATA-88-fleet-learning-factorial=...` and `DATA-89-fleet-learning-switch=...`. Use `make final-report-submission` to enforce the eight-page main-body limit; `make final-report` remains available for pagination inspection. See `docs/fleet-learning-ablation.md` for the design and paired comparisons.

### Extended owner-learning controls (90--92)

Run `python simulation/run-all.py --extended-learning-only` and `python tools/summarize-extended-learning.py`, then `make extended-learning` or `make final-report-submission`. The pinned compact plot inputs are under `results/learning-extension/`; see `docs/extended-learning.md` for configurations, units and verification. Appendix E documents the additional owner-learning results without introducing a new principal monitor policy.

### Manuscript policy names

The manuscript and plots use descriptive monitor policy names. Internal simulator identifiers and existing result schemas are unchanged:

| Manuscript and plot label | Internal policy ID |
| --- | --- |
| Binary omnibus | `D0` |
| Fixed weighted | `D1` |
| Adaptive weighted | `D2` |
| Protected weighted | `D3` |
| Continuous omnibus | `omnibus-risk` |
| Weighted uniform | `weighted-uniform` |
| Optional omnibus | `optional-omnibus` |
| Optional weighted | `optional-economic` |

Nominal learning and surveillance parameters are collected in Appendix E; the original experiment filenames and commands remain the reproducibility identifiers.

### Confirmatory Bayesian learning controls (93--96)

Run `OPENBLAS_NUM_THREADS=1 python simulation/run-all.py --learning-followup-only --checkpoint-dir results/followup-checkpoints`, then `python tools/summarize-learning-followup.py` and `make learning-followup`. Appendix E documents the four comparisons; the main learning figure prioritizes the factorial and uniform-risk controls. The compact plot and paired comparison datasets are under `results/learning-followup/`. See `docs/learning-followup.md` for details.
