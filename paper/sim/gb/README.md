# Scottish wind payments and reporting incentives

Start with [the market study](MARKET.md). This standalone package covers experiments 113–126. The four new figures are [review and dispatch](figures/market.pdf), [forecasts](figures/forecasts.pdf), [trends](figures/guidance.pdf) and [identification](figures/signals.pdf). Use the aggregate DAT files to plot without downloading any raw records.

## What is empirical

British generators can receive money for accepted bids to reduce output. In the British Balancing Mechanism a negative bid price can represent a payment to the generator. Cashflows can also run in the opposite direction. See the [REF data notes](https://www.ref.org.uk/energy-data/wind-farm-constraint-payments), [Ofgem’s Scottish example](https://www.ofgem.gov.uk/press-release/ofgem-action-delivers-ps3314-million-back-energy-consumers) and [Intini and Waterson (2023)](https://doi.org/10.1016/j.ijindorg.2023.102947). The latter uses 2018–19 data. This package builds a different sample for 2024 and 2025.

1. [Elexon-derived indicative cashflows and volumes](https://github.com/ConnorLava42/scottish-wind-curtailment/tree/9457402e6295f9a27a8ffa2eca2d4024f6b8af8d) from the public Scottish wind extract. The source joins tagged accepted bid volumes to bid cashflows by unit, date and period. We inherit its Scottish unit classification, including manual assignments using transmission loss factors. It covers a subset of units. Cash per MWh is an effective rate and may differ from a quoted price. These are indicative figures, subject to revision. Accepted bid reductions may include energy balancing as well as congestion relief.
2. [NESO wind BOA volume definition](https://www.neso.energy/data-portal/wind-bmu-boa-volumes) and [CSV mirror](https://github.com/KshitanjaySondhi/UK-Energy-and-Curtailment-Grid-Analysis/tree/deece79e3ff370e199a0606f24c541cbcbf73e6a) for 2023/24 to 2025/26. This extract covers units used for wind forecasts. We cross-check reduction volumes only. Both sources describe related balancing actions. This comparison provides no independent verification of cash.
3. prepare.py lists source revisions and SHA-256 digests. The reference run retrieved the pinned files via GitHub, decoded the Parquet with hyparquet and passed the columns to the same Python matching code. The optional download script uses pandas with PyArrow. Its live HTTP download and PyArrow reader were not exercised here. Raw inputs are excluded from the archive.

## Sample construction

The Scottish input contains 745,468 rows including partial 2026. We keep the two full years and separate positive payments with positive MWh from the signed net. Strip T_ or E_ from the start of the BM identifier. Sum duplicate NESO keys, join on unit, settlement date and settlement period, then keep positive records with a corresponding negative BOA and an absolute energy discrepancy at most 0.01 MWh. Convert the BOA value to positive half-hour energy by multiplying by −0.5. This choice matches the numerical scaling of the two series. The cashflow sign comes from Elexon. Results 113 and 114 include wider sample comparisons. Each balancing unit is distinct, even when several belong to the same wind farm.

For the chronological runs we sum matched cash and MWh across units within each UTC hour and divide. Require a matched positive observation in every half-hour of a nonoverlapping UTC two-hour block. Skip missing blocks and preserve the remaining order. data/rates.dat contains all retained hours, rates and their MWh weights. It is a selected sample of paid reductions. Missing price observations do not mean a zero price. Experiment 117 includes that assumption as a sensitivity check. Annual rates in 113, 115 and 118 use all matched volumes, including incomplete blocks. The constant arm in 116 averages the retained hourly rates equally.

## Model and experiment map

The ten generators, physical capabilities, proportional rule, common rate, £1,200 fine and margins of £50 and −£15/MWh are hypothetical. The numerical fine and margins follow the paper in GBP units with no exchange-rate conversion. The simulation does not estimate real misconduct, the cash impact of changing a British physical notification, the actual transmission constraint or regulatory fines. A British bid acceptance does not establish automatic payment for a reported quantity minus an award.

| Experiment | Calculation |
|---|---|
| 113 | Sample accounting and hourly rate construction |
| 114 | Single-period ambiguity under a full 20 MW award, 25 MW alternative, 30 MW limit and rival reports on [0,10]. The critical rate is pF/(1−p) times 7/(25 hours), where hours is the duration. |
| 115 | Finite-support quotas and ambiguity for one constant annual rate rounded to pennies |
| 116 | Two-hour repeated learning at 125 MW with one to three inspections. Price paths change the settlement while the owners learn only from chosen cash. |
| 117 | Positive margins, higher fine, missing-window convention and shuffled two-hour blocks |
| 118 | Theorem 4 two-law example evaluated by exact binomial probabilities, including half-hour durations. With the 2025 rate and 30 minutes both laws favor truth. The opposite-sign assumption fails in that case. |
| 119 | Full support enumeration at each retained rate pair with numerical tolerance £1e−8. An owner knows the rate for the identification question. The fixed lottery must cover all retained pairs. |

Experiments 120–126 test rate prediction, schedule discrepancies, learning, monitoring trends, review allocation, dispatch fit and alternative mechanisms. The [market study](MARKET.md) gives the estimands, limits and results.

In 115 and 119 the rates of ambiguity assume a uniformly chosen owner, independent uniform rival actions, and the paper’s common weather distribution. They are distinct from frequencies along the learning trajectories. The safe quota allows a fixed lottery that identifies the existence of a strictly profitable deviation even as each risk increases. The deterrence quota rules out every such profit. Both are worst-case statements.

In 116 and 117 the owners explore with probability 0.08 and update the chosen action score with weight 0.1. One owner-window counts as an overstatement if either component is positive. A deviation is any nonzero component. The adaptive monitor updates priorities only from audited gains, with weight 0.2, and uses a uniform lottery 20% of the time. Exposure sums positive gains for unaudited owners against separate unilateral truth counterfactuals. Annual totals cover different numbers of active windows. Paired differences use 100 Monte Carlo episodes per arm, shared random streams and normal 95% intervals conditional on the price path. These intervals exclude uncertainty about actual market behavior or seasons.

## Reproduce

Python 3.12. From this directory install the dependencies and check the bundled results.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python plot.py
python market_plots.py
```

The bundled results and rates suffice for 115–119. The following runs replace the corresponding reference outputs.

```sh
python experiments/115-quotas.py
python experiments/116-learning.py
python experiments/117-robustness.py
python experiments/118-exploration.py
python experiments/119-varying-rates.py
python plot.py
python market_plots.py
```

For a quick check or additional independent episodes, use another directory. The available historical horizon is fixed. Experiments 116 and 117 accept --year and --runs. Changing the run count can change random streams.

```sh
python experiments/116-learning.py --year 2025 --runs 5 --horizon 100 --output-dir results/short
python experiments/116-learning.py --runs 500 --output-dir results/long
python experiments/117-robustness.py --runs 500 --output-dir results/long
```

## Full reproduction

The GitHub version includes the source manifest and summaries. To restore the unit-level panels run the first command below once with internet and PyArrow. Skip that command if the 14 quarterly CSV.XZ files are already present in data/ as in the offline bundle. No Git checkout or parent repository is needed.

```sh
python prepare_market.py
for script in experiments/*.py; do python "$script" || exit 1; done
python plot.py
python market_plots.py
python -m unittest discover -s tests -v
```

The HTTP and PyArrow path was unavailable in the build environment. The reference run used hash-checked copies of the pinned files, decoded with hyparquet, followed by the same Python joins. The optional --converted flag uses a local CSV beside each verified Parquet and expects a prepared cash panel. The manifest includes adjacent days and acceptance archives for provenance. Only the matched days, registry, weekly physical files and meter files enter the new panels.

For Slurm, use experiments.toml from this directory after preparing the panels once. The longer jobs use 500 Monte Carlo runs or 10,000 review bootstraps. Each job runs a private copy of its script, with symlinks to read-only panels. Example local run in a new directory.

```sh
python job.py 116 --runs 500 --output-dir results/jobs/large-116
```

All DAT files have comment headers and use whitespace separators. Read them with core.data.read. NPZ archives contain the episode samples. The figure scripts use the DAT summaries. The prose and tables in report.py describe the bundled reference run and must be reviewed if any settings change. Six tests check the saved outputs, zero-rate benchmark, threshold ties, hard quota, paired estimates and agreement with rational enumeration at fixed rates. The adapted game was additionally checked against the original experiment 111 constant-rate 60 archive for both policies at budgets 1–3.
