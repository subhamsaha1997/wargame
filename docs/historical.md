# Historical-input dispatch and synthetic monitoring

Experiments 29–35 connect to [colocated-wind-storage-wargame](https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame) at commit `2c542f3d733c2d76a79e57013b801dced9c2a47c`. The upstream project models five Anchor wind/battery owners, a shared export limit, and hourly operation using March–April 2025 ERCOT inputs. Its dispatch, prices, strategic deviations and monitoring are modeled counterfactuals; they do not identify observed misconduct.

We keep its source and input data in a separate checkout. Preparation copies three upstream result tables, verifies the selected checkout and tracked source/config/data/result paths, and records their SHA-256 digests. It never writes to the upstream checkout. An explicitly supplied `--allow-unverified` permits a different or modified source and marks its results as unverified.

## Prepare the published trajectories

On shared storage accessible to login and compute nodes:

```sh
git clone https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame.git
cd colocated-wind-storage-wargame
git checkout 2c542f3d733c2d76a79e57013b801dced9c2a47c
export WARGAME_UPSTREAM="$PWD"
cd /path/to/wargame

module load miniforge
python -c 'import numpy, scipy'
python simulation/historical/prepare.py --mode cached
```

Replace `/path/to/wargame` with your checkout. `cached` uses committed upstream outputs, **not a fresh solver run**. It prepares `results/historical/baseline/` containing `hourly.csv`, `coordination.csv`, `beliefs.csv`, and `manifest.json`. It refuses to overwrite different data. A repeat with identical, verified files reuses the prepared directory. The experiment scripts check each input file against its manifest before processing it. These prepared files are excluded from Git.

## Recompute upstream trajectories

The alternative `simulate` mode runs the upstream coordination, opponent-learning and strategic-violation scripts in an isolated temporary copy. It requires the upstream repository's Python environment and pinned dependencies, including CVXPY, HiGHS and a Parquet reader. As documented upstream, use Python 3.13:

```sh
module load miniforge
python3.13 -m venv .venv-historical
.venv-historical/bin/python -m pip install -r "$WARGAME_UPSTREAM/requirements.txt"
.venv-historical/bin/python simulation/historical/prepare.py --mode simulate \
  --output-dir results/historical/recomputed-001
```

Run this on an appropriately resourced compute node, not a login node. The upstream scripts may take substantial time, and two use four processes; request at least four CPUs and adjust memory/wall time for your cluster. `simulate` refuses an existing output directory. The code, configuration and processed data are copied to a temporary working directory, and upstream results are generated there. Different solver versions may produce different values or convergence outcomes; a matching commit alone does not guarantee identical recomputation.

## Run connected experiments

Each experiment reads a prepared directory and writes its own annotated `.dat` file. For example:

```sh
python simulation/experiments/29-historical-reserve-economics.py \
  --input-dir results/historical/baseline \
  --output results/29-historical-reserve-economics.dat
python simulation/experiments/31-historical-reference-sensitivity.py \
  --input-dir results/historical/baseline --runs 100 --seed 20261207 \
  --output results/31-historical-reference-sensitivity.dat
```

The input defaults to `results/historical/baseline`; the environment variable `WARGAME_HISTORICAL_INPUT` or `--input-dir` selects another prepared directory. `--runs` is the number of independently generated measurement-noise/audit replications, not the number of operating days. `--sigma`, `--alpha`, `--tolerance`, `--fine`, and `--audit-cost` control the synthetic monitoring examples. Experiment 31 varies `sigma` internally. Setting `--historical-input` on `simulation/run-all.py` runs all 79 experiments; without it the historical jobs are skipped.

For Slurm, export `WARGAME_UPSTREAM` in the shell before using `slurm-tui`. The seven historical experiments depend on `historical-prepare`, which prepares or reuses the cached baseline. The commands preserve job-ID-suffixed result files. Set `WARGAME_HISTORICAL_INPUT` before submission if you want them to read a separately prepared directory; preparation still checks the baseline checkout.

```sh
export WARGAME_UPSTREAM=/path/to/colocated-wind-storage-wargame
slurm-tui project plan historical-reserve-economics
slurm-tui project run historical-reserve-economics --yes
slurm-tui project status --refresh
```

If preparation cannot verify the upstream checkout, check the path and Git output from the project root:

```sh
printf 'WARGAME_UPSTREAM=%s\n' "${WARGAME_UPSTREAM:-<not set>}"
ls -ld -- "$WARGAME_UPSTREAM"
git -C "$WARGAME_UPSTREAM" rev-parse --show-toplevel
git -C "$WARGAME_UPSTREAM" rev-parse HEAD
git -C "$WARGAME_UPSTREAM" status --short -- code config data/processed \
  results/strategic_violations/hourly.csv \
  results/coordination_information/daily.csv results/matched_beliefs/daily.csv
```

The path must be the upstream checkout root, not the `wargame` checkout or the upstream `data` directory, and must be accessible on the compute node. For a sibling checkout, from the `wargame` root you can set it with `export WARGAME_UPSTREAM="$(cd ../colocated-wind-storage-wargame && pwd -P)"`. Ensure `git` is available in the job environment and that Git permits access to the checkout; a Git ownership or permission error is printed directly. The expected commit is `2c542f3d733c2d76a79e57013b801dced9c2a47c` and the checked source and input files must be clean. Inspect any local changes before switching commits or discarding anything. If you intentionally use different inputs, `--allow-unverified` records this in the manifest; it is not a fix for an inaccessible directory or missing data.

Use a unique output path or job ID for new data. The `make` plotting workflow accepts the generated `.dat` files as described in `PLOTTING.md`; all 79 plots require their corresponding data before `make` can build every figure. Use `make paper` for only the seven canonical manuscript plots or explicit targets for historical plots.

## What the experiments show

| Experiment | Input and comparison |
|---|---|
| 29 | Paired compliant versus reserve-floor-relaxed focal, peer, and fleet net settlement; daily SOC-deficit hours. |
| 30 | A synthetic honest-SOC report versus a synthetic concealment report on the fixed relaxed trajectory, screened using an independently generated noisy SOC reference. |
| 31 | Modeled alarm rates as assumed reference-noise standard deviation varies, with a Gaussian analytical check. |
| 32 | A fixed daily audit budget on the same simulated concealed reports; audits and penalties do not alter dispatch or reporting. |
| 33 | Centralized versus fully informed decentralized operating margin on the same historical-input days. |
| 34 | Decentralized zero, aggregate, and individual rival-information comparisons. |
| 35 | Paired effects of belief updating compared with frozen beliefs and with persistence. |

For 30–32, the simulated report is the modeled end-of-hour SOC, with concealment adding the amount of modeled reserve-floor deficit. The independent reference is modeled SOC plus independent zero-mean Gaussian noise; the one-sided threshold is calibrated at the point null. Ground-truth shortfall is obtained from the upstream counterfactual state. Perfect verification and a per-hour fine are additional assumptions in 32. The upstream optimizer does not choose reports in response to this monitor, the noise is not calibrated from independent measurements, and the audit policy is not optimized. These experiments do not claim real-world detection rates, intent, or deterrence.

The upstream models assume perfect foresight in several dispatch comparisons. The `D_P_EQ_PRICE` cell exposes aggregate rival requests; its name should not be read as a price forecast. The learning comparison against persistence changes the forecast as well as the updating rule. The full strategy-dependent gain-weight, mixed-sign minimax, actual reporting, calibrated reference and endogenous strategic monitoring games remain outside this integration. No public gain weight `c` is assumed by experiments 29–35.

Experiments 36–47 build on the prepared data and add strategic reporting and monitoring; see `generator-monitor.md`.
