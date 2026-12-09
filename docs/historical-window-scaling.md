# Historical simultaneous-report window scaling (85--87)

The same pinned input as experiments 81--84 (April 11--30, 2025, 480 hourly HSL/price rows, five owners, K=156.95 MW) is regrouped into nonoverlapping windows T=2,4,6,8,12,24. Each owner sees its entire private HSL profile and the public price profile before submitting all T reports. No intra-window feedback, storage dispatch or endogenous prices. HSL and price are proxies; audits, reports and learning are simulated. The whole chronology is replayed from cold start in each replication. 100 paired hourly random tapes, seed 20261210; intervals quantify Monte Carlo variation conditional on this one trajectory.

## Common scalable policies

All six T use the same new algorithm, including the T=2 control. Do not compare absolute T=2 outcomes directly with experiments 81--84: the agent and score representations have changed. The belief learner tracks a 121-node aggregate grid (0,5,...,600 MW) separately for each clock hour, updates after clearing by exact curtailed-award inversion and linear interpolation or censored conditioning with 2% prior refresh (no information at zero report). A five-bin empirical audit model indexes the fraction of nonzero coordinates using ceil(4m/T), where m is the nonzero count; initial probability equals coverage, chosen-bin update rate 0.2. For each feasible hourly action in {0,+5,-5} MW, calculate its expected gain under the marginal. At a fixed m choose the best nonzero action in each hour, sort those gains, and take the m highest. The surrogate score is g-p_m(max(g,0)+fine) for m>0 and zero at truth. It is nondecreasing in g for fixed p_m in [0,1], so sorting maximizes the approximate score exactly in O(T log T), including negative gains if required. It is not a best response to the true audit law; the positive part of expected gain also approximates expected positive gain. 8% exploration per window selects independent uniform feasible actions per hour. Experiment 86 compares sorting to exhaustive enumeration for T=2,4,6,8 on 100 random surrogate problems each; max gap <1.2e-13.

The alternate factored action-value learner uses owner/clock-hour and a four-state local context (availability >=20 MW and negative price), and three feasible local actions; updates from observed hourly settlement minus equal share of window sanction, step size visits^(-1/2), 12% window exploration. Equal sanction allocation is heuristic credit assignment; no counterfactual or equilibrium claim. Report both hourly and window violations because window-level exploration/violation is dimension dependent.

The D0/continuous omnibus statistic is sum of squared standardized residuals, chi-square T threshold at owner alpha 0.01. D1 uses public price magnitude, D2/D3 prior audited gain-label ratios by clock hour; discount and inverse-inclusion weights as in 81--84. Clip normalized magnitudes before standardizing (.3/T to 1.7/T, D3 .72/T to 1.28/T). Two contrasts: all-positive weights and price-sign weights (alternating signs in same-sign windows), each two-sided; use Bonferroni owner alpha/4 threshold. This is a new predictable proxy score family extending the two-hour contrast, not an oracle minimax test or exhaustive 2^T contrast scan. D0 binary ranking, D1/D2 continuous severity with alarm bonus, D3 guarded uniform mixture. Uniform selection and randomized forced quotas use the original inclusion-probability logic. Three audits/window maximum. SD 5 MW iid Gaussian. All reports selected before any feedback in that window. Each audit verifies all T hours; fixed verified-hour cost compares 10% and 20% coverage (240 and 480 owner-hours across the same 2400 owner-hours); number of audit events decreases with T. No fixed per-event-cost comparison in this campaign. Gain bound 5 sum |M_t|, fine either 1200 or 600*T USD, and D3 certificate iff protected floor strictly exceeds bound/(bound+fine). This conservative certificate is about stage incentives, not learning or dynamic equilibrium.

## Results

85: 72 arms, 100 runs, comparing belief across uniform/D0/continuous omnibus/D1/D2 at 10%, unmonitored belief, factored action-value D0/D2, fixed overstatement, sign-aware no-audit Nash and truth controls. 87: 44 arms, 100 runs, D2/D3 at 10/20% and fixed/scaled fines (T=2 duplicate omitted). 86: 400 deterministic-seeded exhaustive checks, independent of replay runs. The DAT first block contains arm means and second block contains day means. JSON has paired exposure differences and normal-approximation 95% intervals.

At fixed fine and 10% coverage, D2 beats D0 at all six T with paired intervals excluding zero, but the relative reduction drops from 30.2% to 1.3%; mean exposure increases from 7985 to 43652 USD. Continuous omnibus is competitive (no universal economic-weight advantage). Factored action-value exposure is much lower at long T than belief exposure, even though window violations are frequent; this is algorithm-dependent, not equilibrium. D3 has greater exposure than D2 at every tested budget/fine/window arm, including scaled fines. At 20% coverage fixed fine, D3 certifies 64.6% of T=2 windows and none at T>=12. At T=24, a scaled fine of 14400 USD certifies 65% and reduces D2/D3 exposure from 34087/36937 to 93/109 USD. The changes in reporting horizon, feedback frequency, total gain/fine ratio, and score dimensions are jointly varied; the exposure curve is NOT a direct measurement of the theoretical T^(1/4) evasion frontier. Longer windows reveal the importance of enforcement economics, not an optimal T or real-world fine recommendation. No future capability observations outside the chosen window; public realized price profile assumes perfect information. Only 20 daily decisions for T=24; the 100 replications do not increase historical support.

## Reproduce

Run from repository root (NumPy, SciPy):

```
python simulation/experiments/85-historical-window-scaling.py --runs 100 --seed 20261210
python simulation/experiments/86-historical-window-optimizer.py --runs 100 --seed 20261210
python simulation/experiments/87-historical-window-certification.py --runs 100 --seed 20261210
python -m unittest discover -s tests -p test_window_scaling.py -v
```

All three 100-run/default campaigns and four regression tests completed locally. Gnuplot scripts supplied but native Gnuplot not available for rendering. Neither manuscript nor prior experiment data are modified.

The three jobs are registered in the root `experiments.toml`, using the same pinned input as 81--84 and no upstream preparation dependency. The original batch modes are unchanged. From the repository root:

```sh
python simulation/run-all.py --historical-window-only
slurm-tui project plan historical-window-scaling historical-window-optimizer historical-window-certification
slurm-tui project run historical-window-scaling historical-window-optimizer historical-window-certification --yes
make historical-window PLOTTER=tools/gnuplot2luapdf.sh
```

Use `--output-dir` for local sensitivity runs to avoid overwriting the supplied baselines. If multiple job-ID outputs exist, select the dataset with `DATA-<stem>=results/<chosen-file>.dat`. Experiment 86 always performs 100 optimizer checks per dimension (400 total), independently of `--runs`; its seed is configurable. Figures are generated in `results/figures/`. The numerical results and both manuscripts are otherwise unchanged.
