# Generator–monitor experiments

Experiments 36–47 add reporting, screening, generator response, audits and monitor-policy comparisons to the existing pipeline. They use the prepared upstream historical-input trajectories described in [historical.md](historical.md); they do not rerun the upstream dispatch optimization for each report. The existing 01–15 experiments remain isolated checks of the paper's theoretical results.

## Reading the figures in manuscript notation

In the availability game, the scenario's modeled honest availability is `q_hat`, its report is `ell = q_hat + u - w`, and the monitor uses the residual `r = ell - q_ref = u - w - e`. The true nonnegative local directional gain weights are `c_+` and `c_-`; `c_hat` denotes a screen weight computed from the lagged availability proxy, or the audit-updated proxy in 43. In these historical examples, treating retrospective price and rival inputs as known before the report is an assumption, not an established information structure.

For a screen `phi`, the manuscript's blind set contains violating deviations whose rejection probability `beta_phi(delta)` is at most `bar_q`. The manuscript's evasion value maximizes linear gain over that set. Experiment 38 instead reports the **zero-clipped maximum exact nonlinear gain** on its finite nonnegative overstatement grid, with `tau=0`; call this a grid evasion value. A zero can mean no positive-gain violating point was found, rather than an attained maximum of zero on a nonempty blind set. Experiment 40 applies the same convention to a finite mixed-sign grid and estimated joint two-tail power. Its generator best-response expected utility is a separate object.

| Manuscript question | Figures | Interpretation and limitation |
|---|---|---|
| Reporting interface and local gains | 37 | Compare exact reporting gain with `c_+ u + c_- w`. The truncated local expression does not represent losses or guarantee a finite-deviation approximation. |
| Blind sets and the tailwise frontier | 38 | Compare grid evasion values for aligned screens using `c` or `c_hat`, and an omnibus screen. Exact gain, a finite grid and retrospective inputs differ from the continuous linear theorem. |
| Deterrence and generator response | 39 | Fraction of windows in which a finite-grid violation maximizes utility under committed audit intensity and the stated sanction; not the deterrent-fine formula or observed misconduct. |
| Mixed-sign reporting | 40 | Compare a mixed-grid evasion value with the selected best-response utility. Two one-sided screens share the same simulated reference; selection and independent holdout power are separate. |
| Sequential budget | 41 | Backward induction for a generator knowing all six scenario windows, against a fixed alarm-only audit policy; not a noncommitment equilibrium. |
| Observability and aggregate-null directions | 42 | A constructed component reallocation has `H delta = 0` for aggregate measurement and positive assumed gain; component screening uses additional information. Full physical feasibility is not checked. |
| Predictable weights and robustness | 43–44 | A past-audit bias update produces one `c_hat` estimate; 44 compares an assumed conservative envelope and a missing coordinate using linear gain. Neither establishes empirical calibration. |
| Committed monitor policy | 45 | Select a policy on a small grid under a hard budget. The added objective panel displays assumed gross reporting gain plus audit cost; it is not a welfare estimate. |
| Terminal-neutral observability | 46 | The constructed perturbation satisfies `H delta=0` and an affine terminal equality, but intermediate SOC and actuator feasibility are untested. |
| Cone-constrained frontier | 47 | Compare the unrestricted expression with the nonnegative cone frontier using true local `c` and synthetic negative covariance, under the plotted feasibility condition. |

Figure 36 is a separate operational SOC-reporting illustration: its MWh report, reference and hypothetical reward are **not** the availability report, reference forecast and market gain in the manuscript. The `--tolerance` argument is a numerical/input-validation threshold in this pipeline; it should not be confused with the manuscript's legal safe-harbor parameter `tau`. The tests in 38–40 and 44–47 use zero modeled tolerance where applicable.

Data columns 1–7 of 38 and 1–12 of 40 retain their existing order. Newly generated 38 files append each screen's maximizing positive-gain deviation `u` and its power; 40 appends the mixed-sign maximizing deviation and both training and independent holdout powers. `NaN` means no positive-gain witness was selected. A holdout power above `bar_q` reveals Monte Carlo selection error; the independent check does not recalculate the training optimum. Older result files still plot, but they do not contain these appended witness columns. All 36–47 files now include manuscript mapping notes and parameter metadata.

## Two distinct reporting settings

**SOC diagnostic (36).** On one fixed reserve-floor-relaxed trajectory, the generator selects a fraction of each SOC deficit to conceal. It maximizes a hypothetical per-MWh reporting reward less an expected fine over five fractions. The day-long deficit path is known to the generator before it chooses; this is an offline benchmark. A noisy independent SOC reference, alarms and randomized audits are drawn after the choice. The reward is not inferred from upstream settlements. The audit sanctions misreporting, not the underlying shortfall: truthful reporting can coexist with a reserve shortfall. The data file records the day, floor, chosen fraction, assumptions, and all hourly observations. A full-concealment counterfactual uses the same reference noise and audit coins, even if the generator chooses honest reporting.

**Availability game (37–41, 43–45).** Treat the focal owner's historical-input wind HSL as modeled truthful availability `q`, and the other four owners' simulated planned requests as fixed rival claims `S`. Use the upstream scenario's realized hourly price as margin (zero marginal-cost proxy) and the rounded modeled connection limit `K=156.95 MW`. For each candidate report `l`, compute the counterfactual proportional allocation

```
x(l) = min(q, l, K*l/(l+S))
gain(l) = margin * (x(l)-x(q))
```

with zero allocation when the denominator is zero. Four adjacent hours form a window. Report deviations are chosen from a finite MW grid and constrained to nonnegative reports. Prices and rival requests are **retrospective scenario inputs assumed fixed before the report**, not proven public forecasts. HSL is treated as truth within the example, not independently verified capability. The proportional rule is an additional reporting-market benchmark; it is not the upstream dispatch solver's settlement rule, and these gains do not recreate upstream actual settlements. The upstream battery and rival dispatch do not reoptimize when reports change. These choices make the economic and statistical interface explicit while avoiding a false claim of causal or empirical identification.

For aligned screens the true `c` is the local directional derivative at modeled truth. An **oracle** comparison uses this true weight. The implementable proxy replaces current focal HSL with the previous hour's HSL, or zero for hour 0, while holding price and rivals fixed. It is a toy predictable proxy under the assumed information structure, not a calibrated or measured public shadow price. The generator's finite-deviation payoff is calculated from the exact nonlinear rule, so its marginal payoff can change as the report changes. The monitor's proxy weight is fixed before the tested report. A zero proxy weight disables that screen, and a nonalarm audit can still be used in the policy comparison. Independent Gaussian reference error has configurable standard deviation; no calibration to observed errors is claimed.

**Component claims (42, 46).** These are synthetic observation-map experiments using signed component reports, not a physical redispatch optimization. Experiment 42 uses simulated upstream component trajectories as baseline proxies, with assumed report bounds and component gains. Experiment 46 constructs a terminal-neutral *linearized claim perturbation*. Its affine terminal equality holds by construction, but full state-of-charge, power, mode and intermediate-time feasibility are not verified. Neither experiment demonstrates a profitable physical reallocation in the upstream plant.

## Experiments and hypotheses

| Experiment | Hypothesis or question | Interpretation |
|---|---|---|
| 36 | How do actual SOC, reserve floor, chosen report, reference, alarms and audits relate over a day? | One seeded trajectory; reporting incentive and verification are hypothetical. |
| 37 | Do local directional gain weights approximate exact gains when reports move? | Exact benchmark payoff vs truncated local weights, using oracle and lagged proxies. |
| 38 | How do aligned, proxy-aligned and chi-square screens compare on the same feasible reports? | Largest true exact gain below target alarm over a finite nonnegative grid, not a continuous minimax solution. |
| 39 | How does a generator's optimal report vary with committed audit intensity, sanctions and weight information? | Each static window is solved over a finite action library; the monitor does not react after commitment. |
| 40 | Can mixed overstatement and withholding hide gain from two one-sided screens? | Both tests share reference noise; training and independent holdout alarm estimates expose sampling error. Grid search is not a proof of optimal masking. |
| 41 | How does a finite hard audit budget affect a generator's response? | Backward induction for a fixed policy and an offline generator who knows the day's six windows. Audits consume budget; findings do not terminate the game. |
| 42 | Can offsetting component reports preserve an aggregate claim while component telemetry detects a discrepancy? | Illustrates observation-level masking with assumed component rewards and report boxes. |
| 43 | Can past random audits improve a pre-report weight proxy? | A bias-corrected lagged forecast uses only earlier audited windows. Improvement is not guaranteed; selection is independent of current data. |
| 44 | How do bounded conservative weight errors and a missed profitable coordinate affect evasion? | Linear-gain, zero-tolerance stress with finite action grid; the analytical envelope is a comparison bound, not an empirical validation. |
| 45 | Which of a small set of committed audit probabilities minimizes an illustrative monitor objective? | The monitor anticipates the budget-aware generator response; compares alarm-only with uniform auditing. Gain is an assumed harm proxy and fines are transfers. |
| 46 | Can aggregate-null component claims also preserve a linearized terminal SOC constraint? | Constructed fixed-mode affine equality and observation map; physical trajectory feasibility remains untested. |
| 47 | Does the feasible cone change the frontier under negative error correlation? | Oracle local weights from retrospective scenario inputs, with an explicitly synthetic covariance. |

The full theory includes continuous deviations, composite-null tolerances, cone-constrained optima, unknown weights, mixed-sign nonlinear gains, continuation values and noncommitment stage equilibria. Experiments 03–15 supply isolated analytical checks for several of these; the new historical-input experiments do **not** establish that every theorem applies to the upstream storage game. In particular, jointly optimized mixed-sign screening, full physical-feasibility coupling, empirically calibrated conditional references, strategic prices, and the manuscript's noncommitment equilibrium remain open.

## Running

Prepare a pinned upstream checkout once as in `historical.md`. Run an individual experiment:

```sh
python simulation/experiments/36-strategic-soc-trajectory.py \
  --input-dir results/historical/baseline --runs 100 --seed 20261207 \
  --output results/36-strategic-soc-trajectory.dat

python simulation/experiments/39-historical-strategic-response.py \
  --input-dir results/historical/baseline --runs 100 --seed 20261207 \
  --output results/39-historical-strategic-response.dat
```

For 36, `--day YYYY-MM-DD` selects a day with a shortfall; otherwise the day with the most shortfall hours is selected. `--report-reward`, `--fine`, `--audit-p`, `--sigma` and `--alpha` change the assumed one-day policy. Experiment 40 uses at least 1,000 training and 4,000 holdout Gaussian draws, regardless of a smaller `--runs` value. Re-running with an existing output path overwrites that file.

`python simulation/run-all.py --historical-input results/historical/baseline` runs all 79 registered scripts; without `--historical-input` it runs the 59 standalone synthetic experiments. Use `--paper-only` for the seven canonical manuscript jobs. The new Slurm definitions depend on `historical-prepare`, use the same `WARGAME_UPSTREAM` setup, and include the Slurm job ID in result names. `make` can plot the resulting `.dat` files; all 79 datasets must exist to build every plot. Select an individual Slurm dataset via `DATA-<experiment-name>=...` when there are multiple matches, as described in `PLOTTING.md`.
