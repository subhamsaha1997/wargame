# Five-farm historical-input application

## Scope

This is stage 2 of the generator–monitor study: a unilateral availability-report counterfactual on historical-input dispatch trajectories. The five owners are ANCHOR_WIND1–5, the connection cap is 156.95 MW, and the sample is April 11–30, 2025 (20 complete days). Each owner is the focal generator in turn. No new dispatch equilibrium is claimed.

Source: [upstream operating study](https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame/blob/2c542f3d733c2d76a79e57013b801dced9c2a47c/docs/study_results.md), pinned commit `2c542f3d733c2d76a79e57013b801dced9c2a47c`, `results/strategic_violations/hourly.csv` Git blob `5d431030a66cc16e9d7d990365958e01c0aced43`. Only compliant rows are used.

The focal owner's wind HSL is the modeled true availability. The four rivals' planned net requests are held fixed, as is the common realized hourly price. The original battery dispatch and congestion charges are not recomputed or included in the focal counterfactual payoff. Thus this is a reporting mechanism imposed on historical-input trajectories, not the upstream dispatch or settlement rule. Neither HSL nor assumed Gaussian noise supplies independently verified capability.

## Protocol

- Daily monitoring windows of 24 hours, zero tolerance, target rejection probability 0.8.
- Independent Gaussian reference noise with SD 1 or 5 MW, and additive overstatement caps of 5, 10 or 20 MW. These are stress parameters, not fitted telemetry errors or nameplate bounds.
- Single-tail aligned and omnibus screens at 0.05, two-tail union at 0.025 per tail, budgets per owner-day.
- Exact constrained gain from continuous separable concave maximization. Independent noise allows deletion of nonprofitable coordinates without increasing the omnibus norm. Halfspace and ball programs use scalar Lagrange multipliers and numerical primal/dual checks.
- Lagged HSL proxy (zero at the first hour) uses retrospective prices and rivals as fixed inputs. The omitted-weight stress deletes the largest positive weight.
- Opposite-tail suppression uses feasible overstatement in strictly uncongested negative-margin hours, verifies exact payoff neutrality, and calculates union-power lower/upper bounds.
- Sanction comparisons use the linear surrogate, full audit on alarm, no audit on nonalarm, and a normalized gain domain capped at 6 and by the feasible report box. They are not legal penalty recommendations.

## Main results

Primary setting: 20 MW cap, 5 MW noise. All mean values include zero-gain owner-days. Exact monetary gains are modeled USD.

| Owner | Aligned | Strategic union | Omnibus | Lagged weights |
|---|---:|---:|---:|---:|
| WIND1 | 367.28 | 377.77 | 387.96 | 375.45 |
| WIND2 | 443.51 | 493.88 | 711.98 | 624.14 |
| WIND3 | 501.78 | 557.85 | 759.50 | 640.97 |
| WIND4 | 513.31 | 559.94 | 698.36 | 569.75 |
| WIND5 | 379.86 | 391.76 | 414.62 | 392.14 |
| All | 441.15 | 476.24 | 594.49 | 520.49 |

The equal-system-budget reduction is 19.9% within an owner-day, not across the whole fleet. At equal single-tail levels, the mean reduction is 25.8%; 48 active windows improve, 46 tie, and one is worse. WIND5 on April 14 is the counterexample (1095.00 versus 1090.22). Saturation explains why the exact improvement is heterogeneous.

906 of 2,400 owner-hours admit locally profitable overstatement; the lagged proxy misses 159 of these. At 1 MW noise and the 20 MW cap, mean oracle and lagged values are 116.33 and 227.48, respectively.

Neutral opposite-score shifts reach 11.607 standard deviations. All positive withholding weights lie in the neutral support in this sample. 35 windows reach at least three standard deviations, including 30 positive-overstatement windows. Mean strategic-union lower and single-tail upper fine bounds both round to 1668.81 monetary units. The normalized fixed-only and proportional-only thresholds approach 6.433 and 39 on active windows.

See `results/63-five-farm-application.dat` (600 owner-day/parameter rows; five owner means in block 1) and `docs/five-farm-summary.json` for numerical provenance and additional sensitivity results.

## Reproduction and validation

Prepare the pinned upstream records using the existing historical pipeline. Then:

```sh
python experiments/63-five-farm-application.py --input-dir results/historical/baseline --output results/63-five-farm-application.dat
python -m unittest discover -s tests -p test_five_farm.py -v
make five-farm DATA-63-five-farm-application=results/63-five-farm-application.dat
```

The checked-in results were computed independently from the full upstream CSV via JavaScript, with a stable Gaussian-tail approximation and constrained optimization checks. The SciPy reproduction code was tested against an independent SLSQP optimizer on randomized small cases, analytic fine and neutral-shift checks, zero-gain edge cases, and the April 14 WIND5 record (input rounded to six decimals for that cross-check). The full Python replay on a prepared manifest and the gnuplot/LaTeX build were not executed in the local environment, which had no direct network access or gnuplot. The full dataset evaluation found a maximum numerical primal/dual gap below 1e-8. The analytic Gaussian law eliminates the need for Monte Carlo in these deterministic computations; empirical reference calibration requires additional data.

## Future work beyond stage 2

1. Integrate report-dependent dispatch and intertemporal battery feasibility, degradation and terminal state constraints.
2. Include congestion-charge and price responses; derive value-function sensitivities from operating constraints rather than treating gains as fixed.
3. Model simultaneous reporting, reoptimization and coordination among owners; distinguish individual from coalition harm.
4. Obtain independent verification data, learn predictable gain weights without retrospective inputs, and estimate spatial/temporal reference covariance.
5. Design component/farm/connection-level telemetry using actual component-specific reporting payoffs and feasible state trajectories.
6. Allocate common false-alarm and audit budgets across owners and time, and solve the dynamic incomplete-information game.

These are research extensions, not properties established by experiment 63.
