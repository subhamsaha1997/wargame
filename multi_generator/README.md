# Synthetic multi-generator learning benchmark

This is a separate research extension of the generator–monitor game. It does not modify the existing single-generator manuscript, canonical experiments, historical application, or shared experiment numbering. The question is whether independently learning generators converge, cycle, coordinate, or respond to unintended features of monitoring.

All inputs are synthetic and the study assumes two risk-neutral price-taking generators. Each has 20 MW deliverable availability, a 30 MW shared connection and a 50 USD/MWh margin, in one-hour intervals. No storage, endogenous price, real-market bidding, or historical data is used. This is a controlled mechanism study, not evidence of actual market misconduct.

## Reproduce

Node.js 18+ is sufficient. No dependencies are required. Both programs use deterministic xorshift32 pseudorandom streams (base seed 20261208; per-replicate offsets in source). The normal CDF is approximated in JavaScript; independent SciPy calculations confirmed the displayed fine and audit comparisons.

```sh
node multi_generator/benchmark.cjs
node multi_generator/diagnostics.cjs
node multi_generator/plot_data.cjs
cd multi_generator
gnuplot plots.gp
```

The first two programs write per-replicate CSVs and JSON summaries to `results/` (or a supplied output directory). The third reads those results and writes `results/plot_summary.dat`. Gnuplot writes `results/synthetic-learning.pdf`. The scripts are standalone and do not depend on the upstream wind-storage project. The recorded optimization, exhaustive enumeration and Monte Carlo runs were executed using the same JavaScript functions; the Node filesystem wrappers and Gnuplot rendering have not been exercised in a local checkout. No PDF is checked in.

## 1. Stage games

Realized export is min(q_i, l_i, K l_i/(l_i+l_j)); the stage payoff is margin times realized export minus the explicitly specified charges. The free and overstatement-charge games use {20,25,30,35,40} MW. The congestion-charge game uses {10,15,20,25,30,35,40} MW (underreporting is an available action, not a claim of physically realized scarcity). All game matrices are enumerated exactly on these grids.

| Game | Charge | Pure Nash equilibria | Joint optimum |
| --- | --- | --- | --- |
| Free | None | (40,40) | 1500; every profile |
| Report charge | 12 USD per MW overstatement | (30,30) | 1500 at (20,20) |
| Congestion charge | 100 USD per MW aggregate overflow, split equally | (10,20), (15,15), (20,10) | 1500 at the same three profiles |

The report charge is a stipulated, verifiable cost of excess reporting, not an assumption that an actual monitor automatically knows true availability. It is separate from statistical enforcement in experiment 4. In the report-charge game, 30 MW is strictly dominant on the grid; both earn 630 at Nash, versus 750 at truthful joint optimum. The 240 USD gap is wasted report charges, not a price increase.

In the congestion game the best response is clip(30 - rival report, 10, 20). Exhaustively evaluating all 49 starting profiles, simultaneous exact best response reaches a fixed point from 11 and a two-cycle from 38; sequential best response (owner 1 then 2) reaches a fixed point from all 49. These are deterministic counts of initial states, not random-seed proportions. The stage game and update rule both matter.

## 2. Censored Bayesian learning

Use the congestion-charge game with a fixed stochastic opponent, independent over rounds. True type H0 reports 10 MW with probability 0.9 and 20 MW with probability 0.1. H1 reverses the probabilities. The learner initially assigns 0.95 probability to H1, chooses the best response to its predictive mixture, and observes its own accepted schedule, not the rival's action. An exact cut identifies the rival request; full acceptance supplies an upper bound. Posterior likelihood is the probability of the actual observation under each hypothesis.

| Random exploration probability | Correct posterior after 2000 rounds (out of 100) | Mean regret (USD/round) | Final greedy-policy regret |
| --- | ---: | ---: | ---: |
| 0 | 0 | 425.00 | 425.00 |
| 0.02 | 100 | 25.67 | 0 |
| 0.10 | 100 | 47.67 | 0 |

A correct posterior means probability on the wrong type below 0.05; floating-point probabilities can saturate at zero. Exploration chooses uniformly from the entire seven-action grid; policy regret is evaluated against the true expected best action, not against a clairvoyant agent that knows each realized rival draw. Mean regret includes exploration. The two positive exploration rates are not an optimized schedule. This example isolates a self-confirming wrong belief and a trade-off between information and action quality, not learning against an adaptive opponent.

## 3. Independent repeated-game learning

Return to the report-charge game. Two independently updated tabular Q learners act simultaneously with realized stage profit as reward (scaled by 1000 for training). Memoryless or memory-one state; for the latter, previous actions are inferable from own accepted schedule since all reports are strictly congested. No contemporaneous rival information, policy communication, or centralized learner. Initial Q values zero, deterministic lowest-index tie break, learning rate 0.1, exploration 0.02 + 0.98 exp(-t/(T/5)), discount 0 or 0.95. Freeze greedy policies after training and evaluate the exact deterministic recurrent orbit starting from previous reports (20,20). The same full previous-profile state is used for unilateral policy-deviation diagnostics. The diagnostic script also adds a myopic memoryless sample-average baseline.

| Algorithm | Rounds | Runs | Fixed recurrent orbit | Nash orbit | Both above Nash | Above Nash and on-path gap <= 1 USD | Above Nash and all-state gap <= 1 USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Memoryless, gamma=.95 | 50000 | 100 | 100 | 0 | 96 | 0 | 0 |
| Memory-one, gamma=0 | 50000 | 100 | 32 | 0 | 96 | 0 | 0 |
| Memory-one, gamma=.95 | 50000 | 100 | 38 | 1 | 62 | 3 | 0 |
| Memory-one, gamma=.95 | 200000 | 50 | 38 | 0 | 49 | 21 | 0 |
| Memoryless, gamma=0, sample average | 50000 | 100 | 100 | 96 | 0 | 0 | 0 |

The discounted best-response gap is (1-gamma) times the difference between the optimal unilateral discounted value against the other frozen policy and the value under the learned policy. Compute via Bellman iteration on all 25 previous-profile states; report the maximum across both players and recurrent states, and separately across all states. The threshold of 1 USD is an illustrative approximate-equilibrium diagnostic, not a convergence theorem. With gamma=0, it is a stage-game gap. The above-Nash criterion requires both individual recurrent-average profits to exceed 630. It does not show collusion; the longer runs show some on-path stability, but no high-payoff policy passes the all-state diagnostic. The samples of 50 long runs and first 50 short runs share seeds; do not treat them as independent.

This is a frozen-policy analysis, not a claim that continually exploring or updating agents have converged. Persistent training exploration, finite sample budgets, zero initialization, tie-breaking, and fixed step sizes can affect the outcomes. The sample-average control changes both the discount and learning rate relative to the memoryless discounted learner; it is a sanity baseline, not a clean single-factor ablation. In the price-taking model, joint-profit improvements can simply reduce wasteful report charges; they are not evidence of supracompetitive pricing or anticompetitive conduct.

## 4. Surveillance ablation

Two-hour reporting profiles are (20,20), (20,30), (30,20), (30,30) MW per owner. No report surcharge or congestion charge in this separate treatment. Each hour uses the same allocation rule. Independent Gaussian reference errors of SD 5 MW, owner alarm level 0.025 (fleet Bonferroni bound 0.05), audit on every alarm, costless compliant audits, perfect verification. A verified violation disgorges its exact incremental gain relative to truth holding the realized rival profile fixed and pays a 600 USD fixed fine. The full screen uses both hours; the deliberately misspecified screen uses the first hour only, while an audit still verifies the whole window. Both tests use the same honest-point alarm level.

Expected payoff matrices are evaluated before learning. Truth is strictly dominant under full coverage (largest gain net of expected sanctions across all deviations and rival profiles = -69.46 USD). Second-hour overstatement is strictly dominant in the omitted-hour stress test (+131.25 USD net incremental utility for that profile). Independent myopic action-value learners use sampled Bernoulli audits and diminishing step sizes, 30000 rounds per seed, 100 seeds per arm. Frozen greedy policies recover the corresponding unique Nash outcome in all runs.

| Screen | Both truthful | Both overstate second hour | Mean aggregate raw incremental gain | Mean aggregate unrecovered gain before fixed fines | Mean per-owner alarm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both hours | 100/100 | 0/100 | 0 | 0 | 2.5% |
| First hour only | 0/100 | 100/100 | 300 USD/window | 292.50 USD/window | 2.5% |

The omitted hour is an intentional vulnerability ablation, not an undiscovered market vulnerability or a simulator bug. It demonstrates why alarm rate is not a sufficient measure of regulatory effectiveness and why the original gain-weight misspecification mechanism matters when all owners adapt. These gains are unilateral counterfactual gains holding rivals fixed, not aggregate welfare or net illegal profit. They must not be summed and interpreted as social loss. Fixed fines are transfers and are excluded from unrecovered gain.

## 5. Theory

See [theory.md](theory.md) for proved benchmark statements and the proposed extension of the single-generator monitor guarantee to adaptive multiple owners. The discrete uniform one-hour fixed fine is 411.12 USD; the continuous linear-envelope sufficient fine is 603.06 USD, without the report surcharge. These are model parameters, not regulatory recommendations.

## Outputs and limitations

- `results/summary.json`: game matrices, exact pure equilibria, joint optima, learning summaries and enforcement calculation.
- `results/best_response.csv`: all initial profiles and recurrent cycles for both update schedules.
- `results/censored_learning.csv`: 300 individual runs, posterior, information and regret metrics.
- `results/repeated_learning.csv`: 350 runs with frozen orbit and discounted on-path deviations.
- `results/policy_diagnostics.csv`: 450 runs, all-state gaps, single-deviation checks and state-action coverage.
- `results/monitor_learning.csv`: 200 independent-learning runs (100 per screen).
- `results/policy_diagnostics.json`: summarized stronger equilibrium checks.
- `plot_data.cjs` and `plots.gp`: separate reproducible figure recipe.

The experiments are intentionally small and symmetric. They do not establish a general convergence theorem for Bayesian learning against adapting opponents, causal coordination in actual markets, or an equilibrium of the full repeated generator–monitor game. Further work should test heterogeneous availability, stochastic prices, partial feedback in the repeated game, report-dependent future rival behavior, and joint adaptive monitoring; subsequently add storage. Train/test periods and forecast information must be reconsidered before using historical data.

## Follow-up: coupled opponent learning and adaptive surveillance

See [coupled.md](coupled.md) for the ten-arm synthetic study and reproducible commands, and [coupled_theory.md](coupled_theory.md) for conditional calibration, audit-selection correction, decision regret and safety-constrained screen design. This follow-up keeps the original benchmark and its results intact.

## Numbered experiments and manuscript integration

The original standalone commands above remain available. The same kernels are now exposed as seven independent Python/Slurm jobs (64–70) with `.dat` and JSON sidecar output. See [manuscript/README.md](../manuscript/README.md#multi-generator-learning-extension-experiments-6470) for the exact commands, plot mapping and environment requirements. Appendices M–N contain the formal multi-generator results and numerical analysis. No historical inputs are required.
