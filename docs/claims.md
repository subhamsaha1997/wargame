# Claims and experiments

This map uses the 7 December 2026 synthesis, *Wind, storage, and shared transmission: from operational evidence to the Generator–Monitor game*, sections 3–8. The claim wording here describes **model behavior under stated assumptions**. See each `.dat` header for parameters and scope. Every row names one script and its same-stem result file. Numerical examples illustrate mathematical claims; they are not proofs.

| Script in `simulation/experiments/` | Model claim or experiment | Synthesis |
|---|---|---|
| `01-physical-capability.py` | Power, energy, and line headroom can each limit capability. | §5.1 |
| `02-proportional-allocation.py` | Compare exact reporting gains and one-sided local slopes across congestion regimes. | §5.4 |
| `03-evasion-frontier.py` | The aligned screen has the stated frontier along a feasible least-favorable ray. | §6.2 |
| `04-cone-frontier.py` | Nonnegative report constraints alter the least-favorable direction. | §6.3 |
| `05-tolerance-safe-harbor.py` | Tolerance shifts the threshold and the honest-point alarm rate. | §6.4 |
| `06-omnibus-comparison.py` | Compare omnibus and aligned frontiers as dimension changes. | §6.4 |
| `07-penalty-design.py` | A fixed fine can deter a range of deviations; compute a numerical threshold. | §7.1 |
| `08-stealth-substitution.py` | Conditional violating best response can move toward smaller deviations under stronger auditing. | §7.1 |
| `09-mixed-sign-masking.py` | Opposite reporting deviations can mask profitable withholding under one-sided screens. | §6.4 |
| `10-gain-calibration-error.py` | Illustrate a uniform additive gain-error bound. | §6.4 |
| `11-audit-budget.py` | A fixed audit policy can exhaust a finite audit budget. | §7.4 |
| `12-signed-aligned.py` | The signed-linear screen illustrates the signed gain frontier. | §6.4 |
| `13-reserve-report.py` | Reserve-report incentives depend on payment and independently assessed deficiency charges. | §5.4 |
| `14-score-calibration.py` | Reference-score bias and mis-scaling can alter false-alarm rates. | §6.4 |
| `15-cone-comparison.py` | Compare aligned and cone-aligned tests for the same feasible deviations and reference errors. | §6.3 |
| `16-compliance-opportunity.py` | In a fixed-award example relaxing compliance can increase profit without relaxing physical limits. | §3.1 |
| `17-participation.py` | Flexible compliant participation includes both no offer and a fixed-block choice. | §3.2 |
| `18-award-stage.py` | Compare automatic charges before an offer and after an award is binding. | §3.2 |
| `19-shared-control.py` | Liability and compensation can change wind's allocation and storage's offer. | §3.3 |
| `20-unavoidable-deficiency.py` | Separate the minimum physically unavoidable shortfall from additional shortage. | §3.1, §5.3 |
| `21-report-delivery.py` | Truthful reporting, actual capability, committed reserve, and actual response are distinct. | §5.2 |
| `22-exact-gain.py` | A local gain slope can deviate from an exact finite-perturbation gain. | §5.4–5.5 |
| `23-closest-means.py` | Find closest points between convex null and alternative mean sets and compute Gaussian minimum power. | §6.3 |
| `24-audit-policy.py` | Solve a finite-grid least-cost deterrence LP and numerically check between grid points. | §7.2 |
| `25-sequential-budget.py` | Backward induction finds operator responses to fixed policies with a hard remaining-audit budget. | §7.4 |
| `26-commitment.py` | Contrast committed auditing with the incentive to stop costly audits when compliance is certain. | §7.4 |
| `27-integrated-pipeline.py` | Connect report, physical capability, exact one-period gain, noisy reference, screening and audit. | §8.2 |
| `28-scarcity.py` | Illustrate the effect of the shared-line limit under constant one-period prices. | §3.1 |
| `29-historical-reserve-economics.py` | Paired focal, peer, fleet settlement and SOC shortfall in the upstream reserve-floor counterfactual. | Upstream strategic violations |
| `30-historical-soc-screen.py` | Screen simulated honest and concealment reports on matched upstream SOC trajectories. | Upstream reserve trajectories; modeled reference |
| `31-historical-reference-sensitivity.py` | Sensitivity to simulated SOC reference error; compare Monte Carlo with conditional Gaussian power. | Upstream reserve trajectories; modeled reference |
| `32-historical-audit-budget.py` | Fixed daily budgets and hypothetical sanctions on the same simulated reports. | Upstream reserve trajectories; fixed policy |
| `33-historical-coordination.py` | Compare central and decentralized operating margin using upstream matched historical-input days. | Upstream coordination study |
| `34-historical-rival-information.py` | Compare upstream rival-information regimes on matched days. | Upstream information study |
| `35-historical-opponent-learning.py` | Compare upstream belief updating to frozen and persistence baselines. | Upstream learning study |

| `36-strategic-soc-trajectory.py` | Visualize SOC, floor, chosen report, reference, alarm and audit for one day. | Reporting trajectory illustration |
| `37-historical-gain-weights.py` | Compare exact reporting payoff with local true and lagged proxy weights. | Lemma 1 and Assumption 1 |
| `38-historical-screen-comparison.py` | Compare finite-grid evasion values under exact gain for true-weight, proxy-weight and omnibus screens. | Corollary 1 motivation; not its continuous linear evasion value |
| `39-historical-strategic-response.py` | Generator response to committed audits under exact finite-report gains. | Enforcement-game illustration; not a direct deterrent-fine check |
| `40-historical-mixed-masking.py` | Search mixed signs under two shared-reference one-sided tests. | Section 5 |
| `41-historical-sequential-budget.py` | Backward-induct offline generator responses to fixed policies under a hard daily budget. | Sequential enforcement benchmark; not a noncommitment equilibrium |
| `42-historical-component-masking.py` | Compare aggregate and component-observation masking on assumed component claims. | Theorem 1, Corollary 3 |
| `43-historical-learning-weights.py` | Learn lagged availability proxy from past randomized audits. | Predictable weight calibration |
| `44-historical-weight-robustness.py` | Check a conservative weight envelope and missed profitable coordinate. | Proposition 2 |
| `45-historical-monitor-design.py` | Select among fixed budgeted audit policies against generator responses. | Committed leader policy benchmark |
| `46-terminal-neutral-masking.py` | Illustrate aggregate-null reports with a terminal-neutral affine constraint. | Corollary 3 |
| `47-historical-cone-geometry.py` | Compare unrestricted and cone-constrained frontiers for scenario weights and synthetic negative correlation. | Theorem 2 |
| `48-reporting-incentives.py` | Exact and local reporting incentives. | Supplementary controlled demonstration |
| `49-observability-frontier.py` | Bounded aligned, omnibus and cone frontiers. | Supplementary controlled demonstration |
| `50-predictable-weight-comparison.py` | True-gain evasion with predictable weights. | Supplementary controlled demonstration |
| `51-scalar-enforcement.py` | Scalar enforcement and deterrent fines. | Supplementary controlled demonstration |
| `52-feasible-storage-masking.py` | Feasible fixed-mode storage masking. | Supplementary controlled demonstration |
| `53-tolerance-sensitivity.py` | Tolerance and honest-point alarm sensitivity. | Supplementary sensitivity check |
| `54-costly-mixed-sign-masking.py` | Mixed-sign masking with costly offset. | Supplementary sensitivity check |
| `56-canonical-directional-weights.py` | Full 168-hour operating trajectory and directional gain weights. | Canonical manuscript figure 1 |
| `57-canonical-blind-geometry.py` | Whitened common blind region and sharp gain-aligned tangency. | Canonical manuscript figure 2 |
| `58-canonical-monitor-comparison.py` | Full-window AR(1) aligned, Bonferroni and omnibus comparison with Gaussian holdout draws. | Canonical manuscript figure 3 |
| `59-canonical-weight-misspecification.py` | Controlled weight misspecification and the missed-coordinate gain floor. | Canonical manuscript figure 4 |
| `60-canonical-enforcement.py` | Scalar fixed/proportional sanctions, audit and conditional stealth substitution. | Canonical manuscript figure 5 |
| `61-canonical-mixed-masking.py` | Exact payoff-neutral mixed-sign cancellation and joint directional power. | Canonical manuscript figure 6 |
| `62-canonical-hybrid-observability.py` | 24-hour terminal-neutral hybrid gain identification and meter precision. | Canonical manuscript figure 7 |

## Boundaries and missing evidence

- Experiments 56–62 reproduce the current manuscript's canonical benchmark; see [manuscript](../manuscript/README.md). ID 55 is reserved for a separate operational extension, not yet merged.
- Experiments 48–54 are supplementary controlled synthetic demonstrations and share a seeded operating week where relevant. The fixed-mode storage example enforces SOC and power bounds but is not a full market redispatch. Predictable weights use synthetic pre-report forecasts, not empirically validated shadow prices. See [manuscript numerical section](manuscript-numerical.md).

- Experiments 29–35 replay or recompute selected upstream historical-input counterfactuals. They do not reproduce all empirical facility records, historical claims, market cases or other results in §§1–4. See `historical.md` for sources and limits.
- Experiments 16–20 and 27–28 use a one-hour finite grid, not the paper's multi-hour state-of-charge optimization, forecast/recourse model, or observed awards. They do not reproduce historical numerical values.
- Experiment 27 has a fixed truthful baseline, a simple charge and a stochastic screen. It does not optimize the full dynamic game, enforce a sequential audit budget, or infer an operator equilibrium.
- Experiment 23 illustrates the convex closest-mean result. A nonconvex physical feasible-set gap and the kinked mixed-sign minimax problem remain open.
- Experiment 24's continuous check is numerical, not a mathematical certification. Experiment 25 solves the operator response for stated policies; monitor optimization, verification failures, false adjudication, welfare, participation, and equilibrium selection need additional models.
- Experiments 36–47 add finite-grid report incentives and policy responses on fixed retrospective scenarios. They do not re-solve physical dispatch for each report, identify actual report-time information, or compute a noncommitment equilibrium; see `generator-monitor.md`.
- Calibration against held-out independent real reference data, heavy tails, conditional dependence, historical event reconstructions and actual market-rule adapters require data and specifications not present here. Do not treat simulated probabilities as empirical detection rates.

## Multi-generator learning extension (64–70)

| Experiment | Claim and scope |
| --- | --- |
| 64 | Stage game equilibria and exact best-response cycles under simultaneous updates; convergence under sequential updates in the congestion-charge benchmark. |
| 65 | Censored feedback permits a self-confirming wrong belief; persistent random exploration identifies the stationary two-type model. |
| 66 | Frozen repeated-game policies require unilateral deviation checks; above-Nash profits alone do not establish collusion. |
| 67 | Missing coverage permits reporting gain despite unchanged nominal alarms. |
| 68 | Audit selection biases naive label averages; inverse-probability estimating equations correct the population target. |
| 69 | Coupled myopic learning can reduce economic gain with adaptive scores but does not establish asymptotic convergence. |
| 70 | Safety-constrained predictable screening preserves uniform stagewise deterrence, not dynamic truthfulness. |

See Appendices M–N and [the learning protocol](../simulation/multi-generator/coupled.md). These controlled experiments do not establish historical misconduct or a dynamic incomplete-information equilibrium.

## Historical simultaneous-report window scaling (85--87)

| Experiment | Claim and scope |
| --- | --- |
| 85 | Paired historical-input comparisons across six monitoring dimensions; learning representation and feedback frequency change relative to the earlier two-hour game. |
| 86 | Exhaustive checks establish numerical agreement with the count-conditioned surrogate optimizer for 400 seeded cases, not optimality against the true audit law. |
| 87 | Fixed and scaled fines change the protected audit-floor certificate and exposure; stagewise guarantees do not imply dynamic truthfulness. |

See [the window-scaling protocol](historical-window-scaling.md). The same 480 historical hours are used for all dimensions; audit events, reporting horizon, feedback frequency and gain-to-fine ratios vary together. These results do not isolate the theoretical omnibus dimension penalty, validate actual misreporting, or establish an optimal monitoring window.
