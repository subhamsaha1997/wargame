# Learning and Deterrence under Curtailment Compensation

This directory is self-contained. Copy it anywhere and run from its root. It includes the original simulation inputs, code and reference results. The [British market experiments 113–126](gb/README.md) have their own runner, Slurm configuration, plots and data instructions. The GitHub checkout requires one preparation step for unit-level market records. The offline GB bundle includes those panels. The original project, the upstream optimizer, a Git checkout and TeX are unnecessary for running the simulations.

## Manuscript figures

Run `python paper_figures.py --output-dir ../draft/figures` here to refresh the four paper PDFs, or run `make figures` in the draft directory. This uses [the shared report style](plots/style.gp) and one gnuplot script per figure. The builder uses the Python standard library, gnuplot with Lua TikZ and pdfLaTeX with TikZ, preview, ucs and Latin Modern. It selects the archived rows and writes temporary plot tables. It preserves the experiment estimates, interval endpoints and time grid.

For a separate rendering from a new run, supply `--results results/replication --gb-results gb/results --output-dir figures`. The manuscript defaults use `results/paper` and `gb/results`. No individual market records are needed for plotting. The Matplotlib commands below generate exploratory plots in the results directory.

## Local runs

Use Python 3.12. The version pins match the tested numerical environment.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_all.py
python plot.py
```

The default writes diagnostic results under `results/short/`. Figures are in its `figures/` subdirectory. The committed summaries and episode samples under `results/paper/` correspond to the manuscript. Regenerate the plots directly from those files, or rerun the full reference configuration in a fresh directory.

```sh
python plot.py --results results/paper
python run_all.py --profile paper --output-dir results/replication
python plot.py --results results/replication
python run_all.py --profile long
python experiments/97-memory.py --runs 200 --horizon 1200 --seed 42 --output-dir results/memory-1200
```

| Profile | Paired episodes per treatment | 65 rounds | 83, 103, 110 windows | 101, 102, 111 windows | Other stochastic windows |
|---|---:|---:|---:|---:|---:|
| short | 5 | 100 | 24 | 50 | 20 |
| paper | 100 | 2000 | 240 | 2000 | 200 |
| long | 500 | 10000 | 240 | 10000 | 1000 |

Experiment 112 uses 20, 2000 and 10000 independent two-hour samples per episode across the three profiles. Experiment 107 uses one-hour rounds. The fleet experiments use two-hour windows. Experiments 99, 100, 104–106, 108 and 109 enumerate fixed grids. They only accept `--profile` and `--output-dir`, and the profile selects the output directory. The batch runner forwards stochastic options only to the other scripts.

Each stochastic experiment accepts `--profile`, `--runs`, `--horizon`, `--seed` and `--output-dir`. Without an output override, exact profiles write under their profile name. Custom settings get separate directories by experiment, seed, runs and horizon. Specify one output directory to collect custom runs for plotting. Existing files in the chosen directory with the same experiment name are replaced. The historical input has 240 windows and requires an even horizon for the integer half-window audit budget. To extend only synthetic horizons, invoke individual scripts or select the long profile. Long runs are sensitivity checks and use more memory. Changing batch size can change the random draws. Pair policies within a given experiment and run configuration.

## Compensation experiments in the draft

| Script | Question | Primary outputs |
|---|---|---|
| 104-compensation | What is the value of an inflated request? | Awards, delivery, eligibility, cash and best reports |
| 105-utilization | Can a cut earn money while capacity goes unused? | Excess eligibility and lost MWh |
| 106-ambiguity | Which limits hide a profitable deviation? | Gain ranges, minimax error and decision flags |
| 107-exploration | What does a larger report teach? | Probe counts, errors and regret in two rival laws |
| 108-budget | What quotas identify or deter? | Individual probabilities, sums, ceilings and uniform-policy flags |
| 109-settlement | How often are gains and decisions unknown? | Signal counts and probability-weighted ambiguity |
| 110-paid-replay | Do deviations and exposure move together? | Five-farm paired outcomes under four settlements |
| 111-paid-learning | How does adaptive monitoring change reporting? | Trajectories and paired outcomes by quota and rate |
| 112-validation | Can direct draws reproduce 109? | Independent Monte Carlo estimates under the reported baseline |

Theorem 1 uses 106 and 109. Theorems 2–3 and Proposition 1 use 104–106. Proposition 2 uses 104 and 109. Theorem 4 uses 107 and Theorem 5 uses 108. The simulations illustrate the statements and cannot replace proofs.

`core/settlement.py` implements cash and inspection incentives. The reported baseline pays on report minus award. Verified eligibility caps the report at capability before deducting the award and flooring at zero. `core/observations.py` computes rational gain bounds and interval unions, weighting weather by quadrature. `core/paid_learning.py` updates chosen reports from own cash and monitor priorities from inspected gains only. In 110 and 111 the rate of overstatement counts a positive change in either hour, even if the other hour is negative. Deviation counts any nonzero change. The late rate covers the final tenth of windows. Exposure sums positive unilateral gains that escaped inspection. The plots in `paid_plots.py` use 104/106, 108/109 and 111, respectively. The other new experiments supply numerical examples, checks and tables.

## Earlier benchmarks retained for comparison

| Script | Question | Primary outputs |
|---|---|---|
| 65-discovery | Does exploration resolve the stationary trap? | Wrong posterior mass, identification frequency, USD regret |
| 93-information | How much is learned beyond the structured prior? | CRPS and fraction of censored awards |
| 92-decisions | Do forecasts improve reporting decisions? | CRPS, greedy regret and settlement under known risk |
| 90-enforcement | What changes when owners estimate constant risk? | Deviations, selected and avoided risk estimates, exposure |
| 97-memory | How much does retention of unused estimates matter? | Same metrics with controlled idle shrinkage |
| 88-factorial | Which updates matter under ranked audits? | Eight combinations of rival, enforcement and monitor updates |
| 83-replay | Do learned weights outperform simpler rankings? | Five policies on a common five-farm chronology |
| 98-truthful-learning | Can owners reconstruct gains from truthful awards? | Reconstruction error and full acceptance rate |
| 99-mechanisms | Which allocation rules leave gains ambiguous? | Largest gain diameter and minimax error on a finite grid |
| 100-deterrence | How much monitoring guarantees truthful incentives? | Minimum expected audits, integer quota and guaranteed margins |
| 101-compliance | How does truthful sampling affect learning? | Deviation frequency and regret against truth at three quotas |
| 102-below-threshold | How persistent are differences below the threshold? | Late deviation rates by risk estimator |
| 103-adaptive-budget | Does learning weights help at different budgets? | Paired exposure under four rankings on one historical path |

Experiments 65, 83, 88, 90, 92 and 93 adapt the corresponding numbered experiments from `subhamsaha1997/wargame` at revision `15c40ecb803f998de7ca4878ddd3f82d28f55a0f`. Experiments 97–103 are new to this package. `core/identification.py` implements award reconstruction and allocation rules. `core/frontier.py` computes attainable gain bounds and audit margins. `core/grids.py` handles exact grid output. `core/fleet.py` contains the allocation, gain and original random stream. `core/factorial.py` and `core/history.py` retain the original paired draw order. `core/owners.py` implements the uniform-audit game, action scores and memory intervention. `core/prediction.py` implements the exogenous information controls. `core/runner.py` centralizes profiles, output and paired intervals.

## Data and uncertainty

Each script produces an annotated whitespace-delimited DAT summary. The deterministic grids listed above have experiment-specific column headers and no Monte Carlo intervals or NPZ files. For stochastic experiments the columns are arm, baseline, metric, estimate, lower and upper. A dash denotes the arm mean. Other rows subtract the named baseline within each episode before forming the mean and normal 95% Monte Carlo interval. Fractions are in [0,1]. The normal approximation can extend beyond these limits, especially in diagnostic runs. Use the short profile to check execution only. All monetary values are USD. Exposure is unrecovered positive unilateral gain. The NPZ archive contains the underlying episode vectors keyed by `arm__metric`. Trace DAT files record across-episode means for each step in 65, 88, 90 and 97. In 101, 102 and 111 the trace reports block means for up to 50 consecutive blocks, indexed by the final window of each block. No observations are pooled as independent across owners or time. Variation in 83, 103 and 110 is conditional on one historical input path.

The input `data/five-farm-input.csv` is the original project's compact snapshot derived from the 2400 complete, converged compliant rows of [hourly.csv](https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame/blob/2c542f3d733c2d76a79e57013b801dced9c2a47c/results/strategic_violations/hourly.csv). The snapshot covers ANCHOR_WIND1 through ANCHOR_WIND5 from April 11 through April 30, 2025. The loader checks SHA-256 `32307a001b8fd502b1f23eaeb369143630e3f501fff5b4a6d822c4f59aae36bb`. Wind HSL and ex post prices are proxies. All reports, noisy references and audits are generated within the simulation.

## Slurm

Open `experiments.toml` from this directory in slurm-tui. It defines 22 independent jobs using the long profile with the project's mit_normal partition and miniforge module. Make the pinned dependencies available in the job's Python environment. Each job stores its files under `results/jobs/${SLURM_JOB_ID}/`. Collect the DAT files from one job per experiment in a common folder and point `plot.py --results` at that folder. The job commands have been tested locally with reduced arguments. Resource requests are starting values for the cluster.
