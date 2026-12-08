# Coupled opponent learning and adaptive surveillance

This is the second synthetic study, following [the initial benchmark](README.md) and [its theoretical foundations](theory.md). It combines simultaneous opponent-belief updates with predictable audit-based screening weights. It is a controlled two-owner, two-hour model, not a calibrated electricity-market simulation.

## Reproduction

From the repository root, with Node.js 18+:

```sh
node multi_generator/coupled.cjs
node multi_generator/coupled_contrasts.cjs
node multi_generator/coupled_plot_data.cjs
cd multi_generator
gnuplot coupled_plots.gp
```

The scripts write results into `multi_generator/results/`; the first three accept an alternate output directory. The Gnuplot script uses the default results directory. No external packages are required for the computation. The computational function was executed twice (eight original arms, then ten including the guard); the original output was reproduced. Eight assertions passed in the expanded run. Independent SciPy enumeration verified the worst-case fine calculations to within 0.001 USD. Node filesystem wrappers and Gnuplot rendering were not executed locally; Gnuplot was unavailable. The earlier experiments and manuscript are unchanged.

## 1. Model and information

Each round is one two-hour reporting window. Two price-taking owners share K=30 MW, with margin 50 USD/MWh. Each privately observes a two-hour availability profile with entries 10 or 20 MW. A public context, sampled independently and equally each round, determines the high-availability probabilities: (0.8,0.2) or (0.2,0.8). Conditional on context, current availability draws are independent across owners and hours. Feasible report increments are (0,0), (0,10), (10,0), (10,10) MW. No withholding, battery, operating charge, or endogenous price in this extension.

At the start of a round the monitor announces a score weight for each owner, using only completed rounds in the matching public context. Each owner makes a simultaneous myopic expected-utility decision using its private availability, predicted rival report distribution and announced enforcement rule. A random exploration action is used with probability epsilon in specified arms; it is uniformly chosen from all four increments, including truth. The market clears using proportional scheduling and the physical export cap. The owners observe their own accepted schedules (not only delivered export). A curtailed positive schedule identifies the past aggregate rival report, whereas full acceptance supplies an upper bound. The code computes the observation category from the clearing rule; it does not pass hidden rival reports to the learner except when uniquely inferred from own schedule.

The monitor sees all submitted reports after clearing and obtains independent conditionally calibrated reference errors of SD 5 MW. Each owner has a single directional score with conditional honest-point level 0.025, giving a fleet Bonferroni bound of 0.05 per window. All alarms trigger audits; nonalarms are independently audited with probability 0.05. An audit verifies both hours' availability. For a deviation the owner pays exact disgorgement relative to truthful reporting with rival reports fixed, plus the specified fixed fine. Compliant audits are costless. Gaussian alarms and audits are simulated directly by independent Bernoulli draws with their derived conditional probabilities. This preserves the joint distribution needed here; reference magnitudes are not used by either learner.

## 2. Opponent learning

For each owner, context and hour, the rival marginal report distribution is modeled by nine hypotheses: probability of a 10 MW overstatement for each low/high availability type takes values in {0,0.5,1}. The known public availability probabilities map each hypothesis to a distribution on reports {10,20,30}. The belief is initially uniform. Before each likelihood update it is mixed with 2% uniform mass; exact feedback uses the probability of the identified report, and censored feedback uses the probability of the compatible set. The predictive decision uses the most recent posterior, prior to this regularization step. Thus this is a regularized Bayesian tracking heuristic, not an exact posterior for a stationary latent type, nor a correctly specified equilibrium model for the changing opponent. Only marginal distributions are needed for the additive expected gain in this myopic game. Both owners update simultaneously after clearing.

## 3. Monitor learning

The audit label is the vector of true local overstatement slopes at truthful availability with contemporaneous rivals held fixed. It is calculated only after the audit. For each context and owner the numerator and denominator of a running average are exponentially discounted at rate 0.02 per occurrence of that context. Naive estimation weights each audit equally; inverse-probability weighting (IPW) weights an audit by the reciprocal of its conditional inclusion probability. An audit reveals all quantities needed to reconstruct that probability. The online estimator is a stabilized, exponentially weighted ratio, not an exactly unbiased estimator; its Horvitz–Thompson numerator has the unbiasedness property described in [coupled theory](coupled_theory.md).

The screen is the estimated gain vector normalized to sum to one, with first-hour weight clipped to [0.2,0.8] (equal weights if the estimate is zero). In the guard arm the interval is [0.36,0.64]. Equal-screen arms fix weights at (0.5,0.5) while running the IPW estimator in the background only for diagnostic comparison. All actual weights are fixed before the current reports and verification errors. Report-conditioned weights would be a different model.

The separate fixed-population validation uses 60 seeds, 10,000 windows per seed. In context 0 the first hour is overstated only when own availability is high; rivals report truth. The true population target is (12,0.75) USD/MW. Across all runs:

| Estimator | First-hour slope | Second-hour slope |
| --- | ---: | ---: |
| Full-population sample | 11.994 | 0.748 |
| Naive audited sample | 14.222 | 0.741 |
| Stabilized IPW | 12.045 | 0.746 |
| Horvitz–Thompson | 11.973 | 0.742 |

This illustrates selection bias in the naive estimator; it does not prove that IPW improves closed-loop economic performance.

## 4. Coupled experiment results

60 paired pseudo-random seeds per arm, 4,000 rounds per seed; metrics are calculated over the last 1,000 rounds, not over training transients. Random draws are aligned across arms (base seed 20261209, offset 1973 per seed). There are 2.4 million joint simulation windows and 600 run summaries in the expanded experiment. Frozen greedy policies are assessed every 50 rounds during the final 1,000. The two contexts and both owners are evaluated separately against the true conditional distribution induced by the other frozen greedy policy. The maximum of the four expected unilateral stage gaps is reported at each snapshot. This diagnostic excludes exploration and future continuation; it is not a dynamic equilibrium gap. Actual decision regret uses the other owner's exploration mixture.

| Screen | Fine (USD) | Exploration | Actual violating owner-windows | Greedy violating owner-windows | Raw gain (USD/fleet-window) | Unrecovered gain (USD/fleet-window) | Final both truthful runs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| equal | 250 | 3% | 58.68% | 57.89% | 139.64 | 93.32 | 0/60 |
| equal | 600 | 3% | 2.18% | 0.00% | 2.94 | 1.26 | 60/60 |
| naive | 250 | 3% | 14.93% | 13.27% | 13.90 | 10.05 | 0/60 |
| naive | 600 | 3% | 3.28% | 1.14% | 3.70 | 1.80 | 54/60 |
| ipw | 250 | 3% | 16.78% | 15.25% | 18.30 | 13.24 | 1/60 |
| ipw | 600 | 3% | 3.31% | 1.20% | 3.75 | 1.84 | 54/60 |
| ipw | 1400 | 3% | 2.18% | 0.00% | 2.94 | 1.15 | 60/60 |
| ipw | 250 | 0% | 14.75% | 15.01% | 14.62 | 11.68 | 1/60 |
| guard | 600 | 3% | 2.18% | 0.00% | 2.94 | 1.11 | 60/60 |
| guard | 600 | 0% | 0.00% | 0.00% | 0.00 | 0.00 | 60/60 |

Raw and unrecovered gains sum individual unilateral counterfactual gains holding contemporaneous rival reports fixed; neither is social loss. Unrecovered gain excludes fixed fine transfers. The simulation holds the allocation and audit rules fixed when comparing arms, except for the expressly stated treatments. Honest conditional alarms remain near the nominal 2.5% across arms. With the 3% exploration policy, truthful greedy behavior still generates a theoretical 2.25% random violation rate; this is not strategic failure.

### Finding 1: Adaptive screening is useful at moderate sanctions, but not uniformly

At fine 250 USD and 3% exploration, IPW reduces aggregate raw gain from 139.64 to 18.30 USD/window relative to equal weights, and unrecovered gain from 93.32 to 13.24. The paired seed-bootstrap raw-gain difference is -121.34 [−123.49, −118.99]; unrecovered difference -80.08 [−81.78, −78.33] (5000 resamples of the 60 paired seed differences; descriptive Monte Carlo intervals conditional on this synthetic design). Naive learning yields even smaller gains than IPW in this experiment. IPW improves calibration in the fixed-population validation but has higher online estimation variance and does not dominate the naive rule economically. Equal-weight 250 has a unique deterministic pure Bayesian stage equilibrium at truth in each public context, found by exhaustive enumeration of all 256 policies per owner. Yet the learning trajectories continue to have about 58% greedy violations and small but nonzero stage gaps. This is not evidence of a new equilibrium or a proved cycle.

### Finding 2: Adaptation can weaken a previously sufficient deterrent

At fine 600, equal weights make truth uniformly optimal; all 60 runs have truthful frozen greedy policies throughout the assessed tail. Unrestricted IPW weights yield 1.20% greedy violations on average and only 54/60 truthful final policies. The fine that certifies truth for *every* screen in the allowed weight interval [0.2,0.8] is 1136.29 USD on the finite report domain, compared with 307.33 USD for equal weights. The difference arises from imbalanced statistical sensitivity rather than loss of honest-point false-alarm calibration.

### Finding 3: Safety-constrained screening preserves the guarantee

At fine 600, projecting learned weights into [0.36,0.64] gives a uniform exact stage deterrence certificate of 579.94 USD. The largest permitted asymmetric interval would start at approximately 0.352666 (independently computed using SciPy); the implemented 0.36 gives a safety margin. Both guarded runs (with and without exploration) have truth as the greedy policy in every assessed snapshot, zero stage gap, and no observed changes of the greedy policy. With exploration switched off, no violations occur in any of the 60 runs. With exploration, the paired difference in unrecovered gain versus unguarded IPW at 600 is −0.73 USD/window [−0.87, −0.60]. Versus equal weights at 600, the guarded rule has identical raw gain and slightly lower unrecovered gain (−0.15 [−0.19, −0.10]); this difference is entirely among exploratory deviations. No claim is made that adaptive screening beats a fixed robust equal-weight rule for strategic deterrence in this symmetric benchmark.

### Finding 4: Learning and equilibrium need separate diagnostics

All ten arms are myopic with no strategic continuation model, so the study does not test repeated-game collusion. In low-fine arms the learned greedy policy frequently switches during the last 1,000 rounds; the number of distinct policies and transitions between sampled snapshots are saved. This is policy nonstationarity, not proof of a deterministic cycle in a stochastic environment. A frozen-policy stage equilibrium diagnostic is distinct from the earlier memory-one repeated-game diagnostic. In particular, the constant forgetting rate, random availability and changing opponents preclude invoking stationary Bayesian consistency.

## 5. Outputs and next research step

- `coupled.cjs`: complete simultaneous decision, observation, inference, audit and certificate computation.
- `results/coupled_runs.csv`: 600 paired run summaries.
- `results/coupled_trace.csv`: 20 tail snapshots for seed 0 in each of ten arms (policy signature, max gap, error and greedy violations).
- `results/coupled_summary.json`: all treatment means, exact finite-policy equilibrium counts, and fine thresholds.
- `results/audit_validation.csv`: 60 fixed-population selection-bias replications.
- `coupled_contrasts.cjs` and `results/coupled_contrasts.csv`: paired seed-bootstrap contrasts.
- `coupled_plot_data.cjs`, `results/coupled_plot.dat`, `coupled_plots.gp`: figure recipe.
- [Coupled theory](coupled_theory.md): formal results and proofs, with explicit assumptions.

The next theoretical challenge is to characterize the feasible set of learned screens for general correlated multi-hour residuals and owner-specific budgets, then extend the pointwise guarantee to dynamic reporting incentives. Further numerical work should vary asymmetry, availability distributions, observation precision and learning rates, assess memory-based opponents with frozen-policy equilibrium diagnostics, and add audit budget state. These are open, not established results.

The independent numbered experiments 68, 69 and 70 are now the manuscript workflow: see [manuscript/README.md](../manuscript/README.md). Jobs 69 and 70 each regenerate their own paired seed-bootstrap contrasts in their summary and matching JSON sidecar; the older combined script remains a compatibility entry point.
