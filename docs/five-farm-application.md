# Five-farm historical-input application

## Scope

This is stage 2 of the generator–monitor study: a unilateral availability-report counterfactual on historical-input dispatch trajectories. The five owners are ANCHOR_WIND1–5, the connection cap is 156.95 MW, and the sample is April 11–30, 2025 (20 complete days). Each owner is the focal generator in turn. No new dispatch equilibrium is claimed.

Source: [upstream operating study](https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame/blob/2c542f3d733c2d76a79e57013b801dced9c2a47c/docs/study_results.md), pinned commit `2c542f3d733c2d76a79e57013b801dced9c2a47c`, `results/strategic_violations/hourly.csv` Git blob `5d431030a66cc16e9d7d990365958e01c0aced43`. Only compliant rows are used.

The focal owner's wind HSL is the modeled true availability. The four rivals' planned net requests are held fixed, as is the common realized hourly price. The original battery dispatch and congestion charges are not recomputed or included in the focal counterfactual payoff. Thus this is a reporting mechanism imposed on historical-input trajectories, not the upstream dispatch or settlement rule. Neither HSL nor assumed Gaussian noise supplies independently verified capability.

## Protocol

- Daily monitoring windows of 24 hours, zero tolerance, target rejection probability 0.8.
- Independent Gaussian reference noise with SD 1 or 5 MW, and additive overstatement caps of 5, 10 or 20 MW. These are stress parameters, not fitted telemetry errors or nameplate bounds.
- Single-tail aligned and omnibus screens at 0.05, two-tail union at 0.025 per tail, budgets per 24-hour monitoring window.
- Exact constrained gain from continuous separable concave maximization. Independent noise allows deletion of nonprofitable coordinates without increasing the omnibus norm. Halfspace and ball programs use scalar Lagrange multipliers and numerical primal/dual checks.
- Lagged HSL proxy (zero at the first hour) uses retrospective prices and rivals as fixed inputs. The omitted-weight stress deletes the largest positive weight.
- Opposite-tail suppression uses feasible overstatement in strictly uncongested negative-margin hours, verifies exact payoff neutrality, and calculates union-power lower/upper bounds.
- Sanction comparisons use the linear surrogate, full audit on alarm, no audit on nonalarm, and a normalized gain domain capped at 6 and by the feasible report box. They are not legal penalty recommendations.

## Historical-input results (separate from experiments 56–62)

Primary setting: 20 MW cap, 5 MW noise. All mean values include zero-gain 24-hour monitoring windows. Exact monetary gains are modeled USD.

| Owner | Aligned | Strategic union | Omnibus | Previous-hour proxy |
|---|---:|---:|---:|---:|
| WIND1 | 367.28 | 377.77 | 387.96 | 375.45 |
| WIND2 | 443.51 | 493.88 | 711.98 | 624.14 |
| WIND3 | 501.78 | 557.85 | 759.50 | 640.97 |
| WIND4 | 513.31 | 559.94 | 698.36 | 569.75 |
| WIND5 | 379.86 | 391.76 | 414.62 | 392.14 |
| All | 441.15 | 476.24 | 594.49 | 520.49 |

The equal-system-budget reduction is 19.9% within an 24-hour monitoring window, not across the whole fleet. At equal single-tail levels, the mean reduction is 25.8%; 48 active windows improve, 46 tie, and one is worse. WIND5 on April 14 is the counterexample (1095.00 versus 1090.22). Saturation explains why the exact improvement is heterogeneous.

906 of 2,400 owner-hours admit locally profitable overstatement; the previous-hour proxy misses 159 of these. At 1 MW noise and the 20 MW cap, mean oracle and lagged values are 116.33 and 227.48, respectively.

Neutral opposite-score shifts reach 11.607 standard deviations. The 30 windows with both directional weights present all attain shifts of at least three standard deviations (six dates). In 65 other windows there is profitable overstatement but no withholding tail; five windows have no profitable overstatement. All positive withholding weights lie in the neutral support in this sample. Mean strategic-union necessary lower and single-tail sufficient upper fine bounds both round to 1668.81 USD per monitoring window. The normalized thresholds approach 6.433 and 39 on active windows, but monetary fines differ by owner: WIND5's mean of 2016.01 USD is 1.66 times WIND2's 1218.08 USD. These figures are conditional linear-surrogate deterrence requirements, not legal recommendations.

## Revised six-panel figure

The original comparison of three single-tail screening values, overlapping daily shift markers, and nearly constant normalized fines is replaced by:

- (a) WIND2's counterfactual truthful total claims and price on April 12, selected because it attains the largest opposite-score shift among windows with both weights present.
- (b) Signed directional gain weights for all five farms on the same day. Positive means profitable overstatement, negative means profitable withholding; the total claims in (a) are not actual grid exports.
- (c) Aligned union versus omnibus at a common nominal alarm budget of 0.05, with the maximum attainable gain without screening. Owner-specific reductions range from 2.6% to 30.6%; both single-tail oracle and omnibus allow the full attainable gain in 46 active windows.
- (d) True versus previous-hour availability proxy weights at 1 and 5 MW reference-error SD, both at single-tail level 0.05. No interpolation beyond the two tested points is claimed.
- (e) Date-level shift mean and range among windows with both tails present; separate symbols identify absent withholding tails and no profitable overstatement.
- (f) Sufficient fixed fines in USD per monitoring window, rather than the coincident normalized lower and upper thresholds.

Panels (a) and (b) are illustrative, not representative by construction. All other summaries use the full 20-day sample. Appendix K is exclusively the controlled numerical benchmark, Appendix L the historical-input application; the two use different horizons, report limits and covariance assumptions.

See `results/63-five-farm-application.dat` (600 24-hour monitoring window/parameter rows; five owner means in block 1; selected-day inputs and weights in blocks 2–3; owner means, precision sensitivity and dated tail status in blocks 4–6) and `results/five-farm-summary.json` for numerical provenance and additional sensitivity results.

## Reproduction and validation

Prepare the pinned upstream records using the existing historical pipeline. Then:

```sh
python simulation/experiments/63-five-farm-application.py --input-dir results/historical/baseline --output results/63-five-farm-application.dat
python -m unittest discover -s tests -p test_five_farm.py -v
make five-farm DATA-63-five-farm-application=results/63-five-farm-application.dat
```

The checked-in results were computed independently from the full upstream CSV via JavaScript, with a stable Gaussian-tail approximation and constrained optimization checks. The SciPy reproduction code was tested against an independent SLSQP optimizer on randomized small cases, analytic fine and neutral-shift checks, zero-gain edge cases, and the April 14 WIND5 record (input rounded to six decimals for that cross-check). The revised plot blocks were computed from the pinned upstream records and existing optimization output without changing the optimized values. The Python figure aggregation and block separators were checked with a synthetic three-day fixture covering all tail-status categories. The full Python replay on a prepared manifest and the gnuplot/LaTeX build were not executed in the local environment, which had no direct network access or gnuplot. The full dataset evaluation found a maximum numerical primal/dual gap below 1e-8. The analytic Gaussian law eliminates the need for Monte Carlo in these deterministic computations; empirical reference calibration requires additional data.

## Future work beyond stage 2

1. Integrate report-dependent dispatch and intertemporal battery feasibility, degradation and terminal state constraints.
2. Include congestion-charge and price responses; derive value-function sensitivities from operating constraints rather than treating gains as fixed.
3. Model simultaneous reporting, reoptimization and coordination among owners; distinguish individual from coalition harm.
4. Obtain independent verification data, learn predictable gain weights without retrospective inputs, and estimate spatial/temporal reference covariance.
5. Design component/farm/connection-level telemetry using actual component-specific reporting payoffs and feasible state trajectories.
6. Allocate common false-alarm and audit budgets across owners and time, and solve the dynamic incomplete-information game.

These are research extensions, not properties established by experiment 63.
