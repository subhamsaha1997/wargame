# Experiment 55: long-horizon operational storage masking

Experiment 52 remains the four-hour fixed-mode theorem illustration. Experiment
55 is a separate synthetic operational extension, with horizon H and monitoring
window T. H is a positive multiple of 24 and T must divide H. The default is
H=168, T=4, 100 independent operating trajectories, 100 Gaussian noise draws
per window/observation model, observation SD 1 in each channel's own units,
and seed 20261207. No upstream dataset is required.

## Run and plot

Submit the independent operational-storage-masking job through slurm-tui.
The existing Miniforge and resource defaults are inherited.

```sh
slurm-tui project plan operational-storage-masking
slurm-tui project run operational-storage-masking --yes

python experiments/55-operational-storage-masking.py --horizon 168 --window-hours 4 --runs 100 --draws 100 --seed 20261207 --output results/55-operational-storage-masking.dat
make results/figures/55-operational-storage-masking.pdf
```

To retain several runs, select a job-ID-suffixed output explicitly with the
Makefile DATA-55-operational-storage-masking variable. Change H to 24 or 720
for daily or monthly operation, and T to 1, 4, 8 or 24 for the window study.
The plotting horizon is read from the data, not hard-coded to T.

## Model and scope

The wind availability, rival claims and price include daily effects and hourly
innovations drawn independently for each operating trajectory. The shared line
limit is 40 MW and the focal headroom is 40 minus the rival claims. The
pre-scheduled daily battery modes are six hours of charging, six of idling,
six of discharging, and six of idling. Power limit is 3 MW, capacity 30 MWh,
charging and discharging efficiencies .9, and initial and daily terminal
SOC 12 MWh. Nominal charging powers are randomized and discharge is scaled
to satisfy the daily energy balance. Nominal generator output is limited by
wind availability and headroom net of signed battery output. The modes are
fixed in advance for both schedules; the LP does not optimize mode switches.

Let g and b denote nominal generator and signed battery output (positive
discharge). Alternative claims are g+h and b-h. The sparse LP maximizes
sum(0.15 * synthetic price[t] * h[t]), a stipulated linear difference in
component reporting credits. It enforces wind bounds, power and mode
bounds, SOC recurrence, capacity and daily terminal SOC equality. Net
export is unchanged at every hour, so the existing shared-line feasibility
is inherited. The full operating trajectory and price path are given to
the optimizer offline. The payoff difference is synthetic, not derived
from a strategic equilibrium or a real market rule. The alternative
schedule is physically feasible under these constraints but need not have
been delivered. Daily terminal neutrality does not force each four-hour
window's endpoint SOC to be unchanged.

For each non-overlapping monitoring window, four level-.05 omnibus Gaussian
screens use mean shifts: aggregate (zero), aggregate plus end-of-window
SOC deviation, aggregate plus the full sequence of SOC deviations, and
component-resolved output deviations (h,-h). Independent Gaussian errors
of common numerical SD in each channel's own units are assumed for each
observation system; aggregate measurement is not constructed by summing
component measurement errors. The optimizer does not constrain detection
by the additional screens: their power is evaluated on the same aggregate-null
gain-maximizing profile. Per-window power is unconditional over all windows,
including zero-deviation windows. It is not power conditional on violation or
the probability of an alarm anywhere in the week. The point-null false alarm
level applies per window, not familywise across the horizon.

Each window's analytical noncentral-chi-square probability is checked using
raw Gaussian draws. Estimates are averaged within each trajectory, then
across independent trajectories. Standard errors in the summary are
computed across trajectory means; the MC SE includes both operating
variability and finite observation sampling. The output plots the first
replication's full trajectory and an across-replication monitoring summary.

## Data blocks

| Index | Contents |
|---|---|
| 0 | First trajectory: wind, rivals, price, modes, nominal and claimed outputs and SOC, gain |
| 1 | First trajectory: each monitoring window and each observation model, analytical and sampled rejection, null rate, terminal SOC difference |
| 2 | Per-replication total gain, maximum SOC deviation and mean powers/null rates |
| 3 | Across-replication mean power, standard errors, null rates, gain and sample counts |

## Executed local results

At H=168, T=4, 100 independent weeks and 100 draws per window/model, the
mean aggregate-null modeled gain is 54.055 (SE 2.201). The analytical mean
powers and independently sampled powers are:

| Observation model | Analytical | Monte Carlo | Honest MC |
|---|---:|---:|---:|
| Aggregate | .05000 | .05028 | .05028 |
| Aggregate + end SOC | .10681 | .10656 | .05000 |
| Aggregate + full SOC | .19738 | .19675 | .04948 |
| Components | .21586 | .21570 | .04973 |

Window length sensitivity at the same H, same operating seeds and same
number of draws per window/model:

| T | Aggregate | End SOC | Full SOC | Components |
|---:|---:|---:|---:|---:|
| 1 | .05000 | .12968 | .12968 | .12468 |
| 4 | .05000 | .10681 | .19738 | .21586 |
| 8 | .05000 | .08355 | .25252 | .28750 |
| 24 | .05000 | .05000 | .39243 | .55564 |

For T=24, end SOC is blind because every monitoring endpoint is daily
terminal-neutral. Component and full-SOC information recover additional
power, although these averages do not imply universal detection. The
alternative schedule and mean gain are unchanged across T because the LP
does not optimize against the additional screens. A 720-hour run (10
independent trajectories, T=4, 100 draws) also completed. Three new local
unit tests passed, checking feasibility at 24/168/720 hours across seeds,
the terminal-aligned zero-gain control, analytical/raw-noise power, window
lengths, reproducibility, and invalid arguments. Gnuplot PDF rendering and
actual Slurm execution remain unverified in the local environment.
