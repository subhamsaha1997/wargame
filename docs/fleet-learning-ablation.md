# Controlled fleet learning experiments (88–89)

Run `python simulation/run-all.py --learning-ablation-only` or select the two new independent Slurm-TUI jobs. Default: 100 paired seeds, 200 windows, exactly one audit per window. The nine reporting actions, exploration (8%), capability process, RNG draws, gain and sanction, weighted ranking, clipping and 10% uniform mixture are the same as Experiment 72. The new controlled kernel shares the fleet primitives and RNG, and the all-on treatment has a regression test against the existing engine. No existing experiments are changed.

Arm IDs are binary R/E/M (rival, enforcement, monitor), with 1 denoting enabled. In 88, disabled mechanisms retain their initial estimates (uniform 55-point rival beliefs, audit probabilities 0.1, equal screening weights). In 89 the M=1 arm starts monitor updates after observing window 101 (zero-based index 100); the first affected audit ranking is window 102. M=0 never updates; paired outcomes agree before the switch. This isolates activation of weight learning, not a change of ranking rule. Both experiments keep the same draw schedule across arms. Note that freezing a uniform rival belief is a specific cold-start benchmark, not an oracle or representative fixed forecast.

DAT columns: arm ID, window, mean violation fraction, raw positive gain, unrecovered positive gain, unilateral net gain, action-change fraction, mean pre-update chosen-action audit estimate, mean actual inclusion propensity, mean squared difference between chosen-action estimate and ranking-conditional inclusion propensity, audit count. Monetary paths are fleet USD/window. The JSON sidecar contains episode and half-episode means and normal-approximation paired 95% Monte Carlo intervals, all 12 one-factor comparisons and three averaged main effects. Action changes count realized actions, not policy convergence. The propensity comparison uses a richer information set than the agent has, and is not a direct calibration test. Do not infer equilibrium convergence from the plots.

Build the standalone plots with `make results/figures/88-fleet-learning-factorial.pdf results/figures/89-fleet-learning-switch.pdf PLOTTER=tools/gnuplot2luapdf.sh` after generating data. The report now uses the 88 data for Figure 2(b) and the standalone 89 plot for the monitor activation comparison. Generate both DAT inputs before building the report. The eight-page guard is opt-in during the expanded draft.

## Results (100 paired seeds, 20261210, 200 windows)

Experiment 88, fleet totals per episode (rounded):

| R/E/M | Violations (%) | Raw positive gain (USD) | Unrecovered gain (USD) |
|---|---:|---:|---:|
| 000 | 7.07 | 8764 | 6733 |
| 001 | 7.07 | 8764 | 6872 |
| 010 | 8.90 | 15137 | 11675 |
| 011 | 9.04 | 15433 | 12059 |
| 100 | 98.64 | 377472 | 339034 |
| 101 | 98.64 | 377472 | 339093 |
| 110 | 17.90 | 42656 | 36000 |
| 111 | 17.68 | 41931 | 35382 |

With monitor learning enabled, adding enforcement learning to rival learning (101 to 111) changes violations by -80.96 percentage points (paired 95% interval [-81.21,-80.71]) and unrecovered gain by -303711 USD ([-304484,-302938]).
With both generator updates enabled, adding monitor learning (110 to 111) changes unrecovered gain by -618 USD ([-1272,37]).
The frozen uniform rival prior is conservative; the comparison is not a general statement that information is harmful.

Experiment 89, the 110 to 111 comparison after the midpoint changes violations by +0.07 percentage points ([-0.13,+0.28]) and exposure by +167 USD ([-111,+444]); the preperiod is identical by construction. Learning weights has no clear incremental deterrence effect in this setting. These are Monte Carlo intervals, not general equilibrium claims.

The locally executed kernel reproduced the checked-in Experiment 72 all-learning results at H=20,50,100 to floating-point precision (violation 0.7383, 0.4172, 0.2613; exposure 20734.67, 26277.55, 29626.44 USD). The isolated execution used reconstructed fleet primitives because direct checkout was unavailable. The committed ablation module was verified byte-identical to the executed module; the complete repository test suite and gnuplot builds have not been executed locally.
