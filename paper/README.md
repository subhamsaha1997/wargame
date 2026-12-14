# Manuscript-oriented numerical experiments

Five independent synthetic experiments support the manuscript's reporting, surveillance, enforcement and component-observability claims. The scripts generate both an annotated `.dat` file and a vector PDF; the committed outputs are reproducible examples, not historical observations. No prepared historical checkout is needed. Python 3.10+, NumPy, SciPy, and Matplotlib are required (`python -m pip install -r paper/requirements.txt`).

```sh
python paper/run_all.py --draws 20000 --runs 200 --seed 20261207
python -m unittest discover -s paper/tests -v
```

Each script can be run separately with `--draws`, `--runs`, `--seed`, `--output`, and `--figure`. `--draws` is the number of independent normal/no-audit Monte Carlo draws per indicated comparison; `--runs` controls the independent audited training histories in experiment 50. Experiments 48 and the analytical curves of 49–52 do not require Monte Carlo. The original experiment files and Slurm definitions are unaffected. For the Slurm TUI, use `paper/experiments.toml`; output paths include the job ID.

## Assumptions and figures

| Figure | What is evaluated | Boundaries |
|---|---|---|
| 48 | Exact proportional-allocation gains against signed and truncated local approximations, in three regimes. | Hypothetical one-hour benchmark; a local gain slope need not hold for a finite report change. |
| 49 | Numerically optimized aligned, cone-optimal and omnibus blind-set gains for independent and negatively correlated reference errors. Fixed witnesses are checked with Monte Carlo. | T=2, Gaussian point null (`tau=0`), known `c`, nonnegative reports, synthetic covariance. The report box is checked for the cone and ellipsoid extremals; the unrestricted formula is a reference and can be infeasible. |
| 50 | Controlled true, conservative and missing-coordinate weights; predictive weights learned from prior randomized audits. | A finite box and linear gain. Learning is an iid synthetic two-regime example with a noisy pre-report feature, not historical calibration; bars are 95% normal intervals over independent training histories. |
| 51 | Scalar single-window utility, conditional violating best response and the deterrent fine. Monte Carlo checks audit rates at fixed deviations. | Committed policy, perfect verification, `pN=0`, no proportional fine, no sequential equilibrium. Conditional violations with nonpositive utility are marked as dominated by compliance. |
| 52 | LP-optimized aggregate-null reallocation under full fixed-mode SOC-path, report and terminal bounds; compare aggregate, SOC and generator-component observation. | Synthetic 6-hour, unit-efficiency fixed-discharge model. The alternative is a feasible *claim trajectory*, not observed fraud, actual redispatch, or a general minimax solution. Screens are matched to this fixed, known direction; measurement SDs and gain differences are assumed. |

### Why the proportional benchmark is plausible

When all relevant offers have the same marginal offer price, a congested shared constraint can leave multiple dispatches with the same primary objective. A feasible proportional allocation is one such optimum if the other system constraints permit it. The proportional rule is an additional tie-breaking assumption: identical offers alone do not imply that an optimizer must choose that allocation. The Australian National Electricity Rules, clause 3.8.16, explicitly require pro-rata dispatch of qualifying equal-priced offers where feasible and without undue costs (see https://energy-rules.aemc.gov.au/ner/396/127102). This supports the mechanism's plausibility, but does not establish that the manuscript's shared-line formula describes ERCOT or any other particular market. The formula allocates declared quantities, which need not coincide with the offer blocks covered by a market's actual rule. Offer price and market-clearing price are different quantities.

The allocation benchmark holds the operating state and price/margin fixed when calculating a generator's reporting gain. It does not claim that clearing prices or competing dispatch are invariant to strategy in a full market model. The weight `c` is a local derivative of the generator's modeled private gain, not automatically the public market price or a shadow price.

## Statistical and numerical interpretation

All confidence intervals in 49, 51 and 52 are 95% Wilson binomial intervals for independent draws at fixed, analytically or numerically chosen deviations. The learning interval in 50 is a normal 95% interval for the mean over independent simulated training histories, not an interval for observed market performance. The figures do not prove the theorems. In 49, LP and 2D ellipsoid solutions are checked numerically and the extremal feasibility is verified; bounds in a more general model may bind differently. Figure 52 tests one fixed alternative and does not solve the mixed-sign or physically coupled minimax surveillance problem. Real report-time information, reference errors, settlements and audit verification require independent calibration.

The `.dat` files document all columns and assumptions. In 49, rows with `MC-evaluated=0` contain NaN for Monte Carlo columns; in 50, columns not applicable to a panel are NaN. In 51, panel codes distinguish utility, response, fine and Monte Carlo rows. The Monte Carlo audit table is recorded in the dataset rather than plotted.
