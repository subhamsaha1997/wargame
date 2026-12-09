# Five-farm simultaneous historical-input wargame (81--84)

This presentation-only extension preserves experiments 01--80 and both manuscripts.
It replays April 11--30, 2025 wind HSL and price inputs for ANCHOR_WIND1--5 at the
156.95 MW shared connection. Unlike experiment 63, all five owners report
simultaneously; the proportional allocation is recomputed each hour. HSL is a
modeled capability proxy; price is a zero-marginal-cost margin proxy, assumed
known before reporting. No storage dispatch, congestion fees, endogenous prices,
actual strategic reports or independently calibrated reference errors are used.

## Input and provenance

`results/historical/five-farm-input.csv` is a compact, chronologically ordered
480-row snapshot derived from only the 2400 complete, converged compliant rows of
`results/strategic_violations/hourly.csv` in
[alcohol-freeWhisky/colocated-wind-storage-wargame](https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame/tree/2c542f3d733c2d76a79e57013b801dced9c2a47c),
commit `2c542f3d733c2d76a79e57013b801dced9c2a47c`, source Git blob
`5d431030a66cc16e9d7d990365958e01c0aced43`. HSL is represented to three
decimal places (multiples of 0.025 MW) and price to four decimals; conversion
agrees with every original selected value within 1e-9. The loader verifies the
snapshot SHA-256 `32307a001b8fd502b1f23eaeb369143630e3f501fff5b4a6d822c4f59aae36bb`.
The compact tracked input avoids requiring another checkout or rerunning the
upstream optimizer for these experiments. The existing prepared historical input
pipeline remains unchanged for experiments 29--47 and 63.

## Design

- All 480 hours are replayed in order, in 240 nonoverlapping two-hour windows.
  There are 1200 owner-windows per episode; budgets 60, 120 and 240 correspond to
  5%, 10% and 20% audit coverage. Keep the absolute three-audit per-window cap,
  not the original ten-owner fleet's relative cap.
- Nonnegative reports only; the deviation grid is {-5,0,+5} MW per interval,
  and infeasible actions are excluded. Random exploration is uniform over
  feasible actions. The no-audit Nash benchmark uses the contemporaneous
  margin signs and feasible directional extremes, not the old fixed mixed sign.
- The belief learner uses a fixed 0--600 MW aggregate grid in steps of 5 MW;
  exact curtailed awards are inverted and projected onto adjacent grid nodes by
  linear interpolation. Full acceptance with a positive report censors the
  support after 2% prior refresh. Zero claims reveal nothing. This is an
  approximate, time-varying predictive belief rather than an exact stationary
  Bayesian model. Exploration 8%, audit-belief update 0.2. The action-value
  learner augments the original two capability threshold bits with two price
  sign bits (16 contexts), with 12% exploration and visit-count step sizes.
- SD 5 MW independent Gaussian references, perfect audits, recovery of positive
  unilateral gain and a fixed violation fine. Fleet alarm bound 0.05; D0 uses
  owner level 0.01 and weighted screens use the four-tail Bonferroni threshold.
  D1 uses public price magnitudes; D2 uses the prior-window discounted
  inverse-inclusion label ratios; D3 clips weights and protects uniform audit
  coverage. Only forced policies are studied. For the predictable D3 certificate,
  the conservative bound is 5 times the sum of absolute prices in each window,
  not the synthetic-grid bound of 247.41 USD.
- Experiments 82--84 use 100 paired NumPy random tapes, seed 20261210. All arms
  share the historical trajectory and random channels; intervals describe Monte
  Carlo error conditional on this trajectory, not uncertainty across historical
  datasets. Learning starts cold and updates chronologically without future
  capability or reference observations. No equilibrium or out-of-sample claim.

## Experiments and findings

| ID | Comparison |
| --- | --- |
| 81 | Deterministic congestion, price and signed unilateral gain characterization against truthful rivals. |
| 82 | Truth, random, fixed, sign-aware Nash, belief and action-value at zero or 120 D0 audits; belief/action-value also under D2. |
| 83 | Uniform, D0, continuous omnibus, D1 and D2 at 60, 120 and 240 audits, fixed fine 1200 USD. |
| 84 | D2 and D3 at all three budgets and fines 600, 1200 and 2400 USD. |

There are 215 congested truthful hours, 42 negative-price hours, and 895/203
owner-hours with positive feasible 5 MW overstatement/withholding gains against
truthful rivals. Under D0 at 120 audits, belief exposure is 9072.11 USD and
violation rate 16.01%; under D2 they are 7189.32 USD and 14.02%. D2 reduces
exposure by 20.75%; paired difference D2 minus D0 = -1882.79 USD (95% Monte
Carlo interval [-2224.81,-1540.77]). Continuous omnibus gives 7070.71 USD, so
we do not infer an advantage of learned weights over continuous ranking. At
240 audits and fine 1200 USD, D3 certifies 64.58% of windows on average and
leaves 2128.91 USD exposure vs 1504.21 USD for D2 (paired difference 624.70 USD,
interval [442.44,806.97]). At fine 2400 USD, D3 certifies 93.33% of windows,
not all. These are stagewise certificates, not dynamic deterrence. The different
fleet sizes, horizons, gain bounds and agent context representations preclude
attributing differences from 71--78 solely to historical inputs.

## Reproduction

```sh
python simulation/run-all.py --historical-fleet-only
python -m unittest discover -s tests -p test_historical_fleet.py -v
make historical-fleet
make -C presentation
```

Each numbered script accepts `--runs`, `--seed`, `--output`; 81 is deterministic.
Four independent Slurm-TUI jobs are registered with the same 100-run/seed
settings and job-ID-suffixed output names, with no upstream preparation dependency.
The DAT block 0 for 82--84 contains arm means; block 1 contains day-level means.
JSON sidecars record operating statistics, arm summaries, exposure intervals,
95th percentiles and paired contrasts (83 uses same-budget D0, 84 uses same-fine
same-budget D2; 82 reports the D0-minus-D2 contrasts at 120 audits).
Default local runs overwrite the corresponding canonical output, so select a new
`--output` for sensitivity work. If multiple job-ID files match a plot, use
`DATA-<stem>=results/<chosen-file>.dat` as in the existing Makefile.

The full 100-replication campaigns were executed with NumPy 2.3.5 and SciPy 1.17.0.
The four new regression tests cover the pinned input, signed Nash dominance and
Lipschitz bound, truth/paired fixed behavior, budget invariants and deterministic
replay. The kernels also assert physical feasibility, propensity sums, audit
budgets, gain bounds and belief normalization in every window. The native
Gnuplot scripts follow the existing workflow; Gnuplot was not installed in the
execution environment. Committed new figure PDFs were rendered from the exact
DATs using `python tools/preview-historical-fleet.py` (LuaLaTeX/PGFPlots), an
optional alternative that does not rerun experiments. `make historical-fleet`
regenerates them with the standard Gnuplot/LuaTikZ backend. The three-slide
`presentation/historical-preview.tex` build was visually checked. The existing
report figures and manuscripts have not been changed.
