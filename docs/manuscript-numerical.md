# Manuscript numerical section (experiments 48–54)

Seven independently executable synthetic experiments complement 01–47. Five
main figures and two appendix checks use the original project conventions:
`experiments/NN-name.py`, `plots/NN-name.gp`,
`results/NN-name[-SLURM_JOB_ID].dat`, `core/manuscript.py`,
and `tests/test_manuscript.py`. The old separate paper/ suite is superseded.

| Number | Job | Numeric blocks (zero-based gnuplot index) |
|---|---|---|
| 48 | `reporting-incentives` | week; incentive curves |
| 49 | `observability-frontier` | frontier; power; cone geometry |
| 50 | `predictable-weight-comparison` | summaries; LP witnesses |
| 51 | `scalar-enforcement` | utility; response; fine threshold |
| 52 | `feasible-storage-masking` | trajectory; power |
| 53 | `tolerance-sensitivity` | tolerance |
| 54 | `costly-mixed-sign-masking` | mixed-sign witnesses |

All blocks are whitespace-delimited with numbered column headers. Two blank
lines separate blocks. The filenames and block order are stable. Use the
existing NumPy/SciPy requirements and no additional plotting dependencies
on the compute node. The job-ID output suffix preserves independent runs.

## Run

```sh
python run_all.py --paper-only --paper-runs 20000 --seed 20261207 --output-dir results
python -m unittest discover -s tests -p 'test_manuscript.py' -v
```

Each job is registered separately in experiments.toml, inherits the original
Miniforge and resource defaults, and has no historical dependencies. Use
the TUI to select the desired jobs or submit an individual job:

```sh
slurm-tui project plan predictable-weight-comparison
slurm-tui project run predictable-weight-comparison --yes
```

Build a figure after its data are available:

```sh
make results/figures/50-predictable-weight-comparison.pdf \
  DATA-50-predictable-weight-comparison=results/50-predictable-weight-comparison-12345.dat
```

Replace 12345 with the actual job ID. Each script accepts --runs (default
20,000, minimum 100), --seed, --output. Deterministic experiments accept
--runs for uniformity but do not sample. The operating week is shared by
48 and 50 through the same seed, while each experiment's Monte Carlo uses
SeedSequence([seed, experiment_number]). Consequently rerunning one
experiment reproduces its data without running others first. Monte Carlo
draws differ from the superseded monolithic suite, not its mathematical model.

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

1. **Reporting incentives (48).** Four representative intervals
   chosen far from the congestion boundary, one per margin/congestion regime.
   The exact proportional-allocation payoff is compared with signed one-sided
   local approximations and truncated directional gains. The separate error
   columns identify approximation versus truncation. The deviation sweep is
   [-min(q,12),12] MW. These are counterfactual modeled gains, not measured
   payoff functions. Block 0 records both directional weights.
2. **Observability frontier (49).** Panel A compares level-.05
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
3. **Unknown payoff weights (50).** True c is c_plus; this is the
   overstatement tail only. Compare the oracle, a conservative forecast
   interval envelope, a point-forecast weight, and a deliberately adversarial
   stress that zeros the largest positive true coordinate. Inactive windows
   are excluded from ratios; all active windows and selected deviations
   appear in block 1 (03-witnesses). The envelope is computed from q in
   [max(0,forecast-width), forecast+width] and a known margin and rival claim;
   its conservative derivative upper bound is valid even if the interval
   crosses the congestion boundary. The envelope covers c componentwise.
   At these settings the oracle ray fits the box, so the bound on relative
   evasion is ||chat||/||c|| for independent equal-variance errors and
   chat>=c>=0. A zero-weight screen is disabled, explaining a lower pooled
   false-alarm rate. This is a scenario-based proxy evaluation, not empirical
   learning or identification of a public shadow price.
4. **Scalar enforcement (51).** Utility is sigma*mu -
   p*beta(mu)*(sigma*mu+F), with perfect verification, alarm-only auditing,
   theta=0, no continuation payoff, and violating actions in [.05,6].
   The compliance payoff is zero, and ties favor compliance. Grid bracketing
   followed by local scalar optimization reports conditional and unrestricted
   choices separately. The deterrent fine is the numerical maximum of
   sigma*mu*(1/(p*beta(mu))-1) over the specified compact set; the maximum
   residual utility is checked. This is not a dynamic equilibrium or a
   global certificate outside the chosen interval.
5. **Feasible storage masking (52).** Four one-hour discharge-mode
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

- 53 (appendix-tolerance): compare the aligned LP and formula at three tolerance
  values, and report honest-point rather than worst-null false-alarm power.
- 54 (appendix-mixed): shared score with opposite tails, each at alpha/2; solve a
  bounded LP for an overstatement with or without an offsetting withholding
  leg. Compare neutral and costly masking legs and independently simulate power.
  This is a two-coordinate construction, not the full mixed-sign minimax game.
- Bounded frontier sensitivity, negative correlation and forecast interval
  widths are in the main data blocks. Existing experiments 11 and 25 cover fixed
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

## Pre-merge validation and limitations

Local checks at this revision: six manuscript unit tests passed, and the seven
default 20,000-draw runs completed. The tested core and test source blobs were
verified against the uploaded Git objects. The numerical suite reuses the
original proportional-allocation and enforcement functions. Independent KKT
clipping/root calculations verify the diagonal bounded omnibus supports;
dense grids check deterrence and conditional responses; tests cover the
congestion kink, invalid arguments and report feasibility.

The maximum absolute power/sanction-probability error across experiments
49, 51, 52 and 54, three seeds (42, 20261207, 12345), and their tested
parameter points was 0.03969 at 1,000 draws, about 0.01758 at 4,000 draws,
and 0.00907 at 20,000 draws. These are seeded diagnostic maxima, not a
uniform statistical guarantee. For five seeded private-availability
realizations, the average relative evasion of the envelope was 1.375–1.996,
the point forecast 3.165–3.835 and the deliberately missed coordinate
7.283–7.515 at unit reference SD and width 4. The envelope missed no
profitable windows. Other operating-state components remain fixed, so this
does not establish robustness over changing market conditions.

Reproduce with `python tools/check_manuscript_convergence.py`. The
pre-merge GitHub Actions workflow runs the full unit suite (including
historical fixtures), synthetic smoke runs, full manuscript runs, pinned
slurm-tui v0.11.0 schema/plan checks, isolated job commands, and all seven
figure builds through the Makefile using a CI fish wrapper. It uploads
data and figure artifacts. CI success must be verified separately; actual
cluster submission and real upstream historical-input experiments require
external access. The local execution environment could not clone the full
repository or run gnuplot/fish; PDF visual review remains pending until
rendered output is available.

## Long-horizon extension

Experiment 55 retains the same structural question as 52 but separates the
operational horizon H from the monitoring window T, adds time-varying
synthetic operating states, charging/discharging cycles, daily SOC equality,
and independent scenario replications. See [operational benchmark](operational-storage.md).
