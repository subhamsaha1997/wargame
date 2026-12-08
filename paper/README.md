# Manuscript numerical section

This independent synthetic suite complements experiments 01–47. It does not
replace their inputs, run_all.py, Slurm jobs or gnuplot workflows. The five
plots correspond to the manuscript questions rather than historical experiment
numbers. Run from the repository root:

```sh
python -m pip install -r paper/requirements.txt
python paper/numerical.py --seed 20261207 --draws 20000 --output-dir results/paper
python paper/figures.py --data results/paper --output-dir results/paper/figures
python -m unittest discover -s paper -v
```

Choose a different output directory to preserve runs. The computational script
only requires NumPy and SciPy; the optional renderer uses Matplotlib and writes
PNG previews rather than the repository's usual LuaTeX/gnuplot PDF format.
The CSV files are also directly usable in gnuplot (set datafile separator ",").
The default seed and library version are in metadata.json. All scenarios are
synthetic, and monetary quantities are modeled, not estimated settlements.

## Shared setup and scope

The 168 hourly operating states have a deterministic availability forecast,
rival claim and margin, and a private uniform availability innovation in
[-4,4] MW. The shared limit K is 40 MW. The report is ell = q_hat + u - w;
q_ref = q_hat + e; the residual is u - w - e. The monitor knows forecast,
rival claims, margin and the innovation bound before the report, but not
realized availability, except in the oracle benchmark. Errors e are independent
of these states. The generator observes true state and fixed test weights,
not the realization of reference noise. Four-hour windows, alpha=.05,
target power=.8, tau=0 unless varied, and a 20 MW upper deviation apply
to the main one-tail linear experiments. Figure 1 and Figure 3 use the week;
Figures 2, 4 and 5 use deliberately controlled settings, not claims that all
five experiments are the same physical trajectory.

## Figures and captions

1. **Reporting incentives (01-incentives).** Four representative intervals
   chosen far from the congestion boundary, one per margin/congestion regime.
   The exact proportional-allocation payoff is compared with signed one-sided
   local approximations and truncated directional gains. The separate error
   columns identify approximation versus truncation. The deviation sweep is
   [-min(q,12),12] MW. These are counterfactual modeled gains, not measured
   payoff functions. The week file records both directional weights.
2. **Observability frontier (02-frontier).** Panel A compares level-.05
   aligned and chi-square tests on the same least-favorable ray in a
   four-dimensional Gaussian model. Panel B compares the analytical aligned
   value with an independently solved bounded LP and the noncentral-chi-square
   ellipsoid support computed by SLSQP; the 2 and 20 MW caps are explicit.
   The ray-feasible flag says whether the theoretical least-favorable point
   fits the box; if not, use the bounded LP result. Panel C contrasts the
   unconstrained ray with a nonnegative Mahalanobis support direction for
   negative correlation and an independently solved cone-aligned screen LP.
   These are distinct from the ordinary aligned screen's blind set. The
   common false-alarm comparison is at zero tolerance.
3. **Unknown payoff weights (03-weights).** True c is c_plus; this is the
   overstatement tail only. Compare the oracle, a conservative forecast
   interval envelope, a point-forecast weight, and a deliberately adversarial
   stress that zeros the largest positive true coordinate. Inactive windows
   are excluded from ratios; all active windows and selected deviations
   appear in 03-witnesses. The envelope is computed from q in
   [max(0,forecast-width), forecast+width] and a known margin and rival claim;
   its conservative derivative upper bound is valid even if the interval
   crosses the congestion boundary. The envelope covers c componentwise.
   At these settings the oracle ray fits the box, so the bound on relative
   evasion is ||chat||/||c|| for independent equal-variance errors and
   chat>=c>=0. A zero-weight screen is disabled, explaining a lower pooled
   false-alarm rate. This is a scenario-based proxy evaluation, not empirical
   learning or identification of a public shadow price.
4. **Scalar enforcement (04-enforcement).** Utility is sigma*mu -
   p*beta(mu)*(sigma*mu+F), with perfect verification, alarm-only auditing,
   theta=0, no continuation payoff, and violating actions in [.05,6].
   The compliance payoff is zero, and ties favor compliance. Grid bracketing
   followed by local scalar optimization reports conditional and unrestricted
   choices separately. The deterrent fine is the numerical maximum of
   sigma*mu*(1/(p*beta(mu))-1) over the specified compact set; the maximum
   residual utility is checked. This is not a dynamic equilibrium or a
   global certificate outside the chosen interval.
5. **Feasible storage masking (05-storage).** Four one-hour discharge-mode
   intervals, generator output 6 MW, storage discharge 3 MW, generator
   bounds [0,10], discharge [0,5], SOC [0,25] MWh, initial SOC 22 MWh,
   efficiency .9, line cap 12 MW. Optimize h with generator claim g+h and
   storage claim b-h, constant aggregate, intermediate SOC inequalities and
   terminal equality. The linear gain difference [2,0,1,0] is assumed.
   Both schedules are feasible under these simplified fixed-mode constraints;
   the claim is not evidence that alternate dispatch was physically delivered.
   The control uses a gain difference proportional to the terminal vector
   and yields zero gain. Compare four level-.05 omnibus screens: aggregate,
   aggregate plus terminal SOC, aggregate plus intermediate SOC trajectory,
   and component-resolved observation. Noise is independent Gaussian, with
   the same numerical standard deviation in each observation's own units.
   Terminal-only SOC is blind, while intermediate SOC and components can
   distinguish the example. This is not a full market redispatch optimizer.

## Numerical checks and appendix

- appendix-tolerance: compare the aligned LP and formula at three tolerance
  values, and report honest-point rather than worst-null false-alarm power.
- appendix-mixed: shared score with opposite tails, each at alpha/2; solve a
  bounded LP for an overstatement with or without an offsetting withholding
  leg. Compare neutral and costly masking legs and independently simulate power.
  This is a two-coordinate construction, not the full mixed-sign minimax game.
- Bounded frontier sensitivity, negative correlation and forecast interval
  widths are in the main CSVs. Existing experiments 11 and 25 cover fixed
  sequential budget benchmarks; the new suite does not rerun them.
- Monte Carlo draws raw Gaussian observations (and audit coins for Figure 4).
  Figure 2 shares noise across gain points; Figure 3 pools per-window null
  draws (476 per active window at the default) and draws independent holdout
  noise for each optimized witness. Other Monte Carlo points use 20,000
  draws by default. SE is the plug-in Bernoulli standard error, and plotted
  1.96 SE bars are pointwise normal approximations, not simultaneous bands;
  a zero SE at 0/1 is not a certainty guarantee. No Monte Carlo is needed
  for deterministic gain or feasibility checks. A held-out estimate can
  exceed target by sampling variation: optimization uses analytical power,
  not estimated power.
- New tests check directional derivatives, analytical vs numerical frontier,
  raw-noise power, envelope inequality, deterrence and physical feasibility.

## Default-run observations

At reference SD 1 MW and envelope width 4 MW, 17 of the 42 windows have
positive c_plus. Their mean true-gain evasion relative to the oracle is
1.996 for the conservative envelope, 3.802 for the point forecast, and
7.513 for the deliberately missed-coordinate stress. The envelope misses
zero profitable windows; the point forecast misses 5 of 17. These numbers
are specific to this seeded synthetic week.

The storage LP finds h=(3,-2,1,-2) MW, gain 7 modeled units and identical
terminal SOC 8.667 MWh. The aggregate and aggregate-plus-terminal-SOC tests
have power .05. At observation SD 1 in each channel's units, aggregate
plus full SOC has analytic power .863 and component-resolved power .997.
The terminal-aligned gain control is zero.

The default run and a seed-42 smoke run were executed locally. The two
new unittest cases passed. The existing repository regression tests and
historical-input runs were not executed: the execution environment could
not clone the repository or access the upstream historical data. The
suite is independent of those files. The full manuscript itself is not
tracked here; this implementation follows the repository claim map and
the supplied numerical-section plan.
