# Operational fleet testbed (71--78)

From the root, run `python simulation/run-all.py --fleet-only`; use `--runs 1000 --seed 20261210` for extended Monte Carlo. Jobs are independent, use Slurm-TUI job-ID naming, and require only Python (standard library). Baseline runs use 100 paired seeds per treatment for 71--77 and 50 for 78. The eight scripts and plotting sources use two blocks (episode means; time path). The JSON sidecar maps arm IDs to policy, scenario, horizon, budget, fine, intervals and paired contrasts. Checked-in compact summaries omit the time path because the DAT retains it.

```sh
python tools/check-repository.py
python simulation/multi-generator/python_checks.py
python -m unittest discover -s tests -v
slurm-tui project register .
slurm-tui project plan fleet-strategies fleet-learning fleet-audit-budget fleet-resilience fleet-feasibility fleet-ablation fleet-adaptation fleet-tradeoff
slurm-tui project run fleet-strategies fleet-learning fleet-audit-budget fleet-resilience fleet-feasibility fleet-ablation fleet-adaptation fleet-tradeoff --yes
make fleet PLOTTER=tools/gnuplot2luapdf.sh
make manuscript
make final-report
```

D0 ranks by binary omnibus alarm; uniform audits ignore alarms, omnibus-risk ranks continuously, weighted-uniform uses weighted contrasts but ignores them for allocation, D1 uses public absolute-margin weights, D2 uses audit-estimated weights, D3 clips weights and protects an action-independent audit floor when feasible. Optional policies rank continuously and can decline audits at severity <2, with 10% uniform mixture; the thresholds differ in operational meaning. Fixed quotas are paced to spend all budgets, optional quotas are caps. The uniform permutation is independent of the risk tie ordering, so conditional inclusion probabilities are valid. Tests include 50,000 draws each for forced and optional selection. The bounds enumerate a conservative outer grid; the certificate applies to stage payoffs only. The belief learner uses a marginal gain approximation, action-specific empirical inclusion probabilities, and exploration. The contextual value learner observes actual settlement net of fines, not oracle gains. No real-market parameter is estimated.

71--74 were recomputed after the audit and reward corrections; earlier values are superseded. 75 varies fines and quotas; 76 isolates screening and ranking at 25, 50 and 100 audits (seven policies per budget, 21 arms); 77 tests a mid-episode defense change with fixed, unrestricted and direction-restricted learners; 78 compares nominal audit expenditure and contested exposure across forced and optional policies. The last is a cost-effectiveness sensitivity, not an optimized social-welfare frontier. The report uses rounded baseline means, not future extended runs. Paired intervals are descriptive normal Monte Carlo intervals.

The project authors are Ziqi Wei, Nicolas Acevodo V, and Subham Saha. Workshop 1 feedback remains to be verified before submission. The full checkout regression suite, actual Slurm jobs and gnuplot rendering require the local checkout and toolchain. No CI/CD or visualization application was added.

## Experiment 76: complete budget-by-ranking ablation

Run from the root:

```sh
python simulation/experiments/76-fleet-ablation.py --runs 100 --seed 20261210
make results/figures/76-fleet-ablation.pdf PLOTTER=tools/gnuplot2luapdf.sh
make report-figures PLOTTER=tools/gnuplot2luapdf.sh
```

The compact summary includes within-budget paired differences (treatment minus reference)
for continuous omnibus vs binary, fixed weights vs continuous omnibus, learned vs fixed,
and learned vs continuous omnibus. The 100-audit baseline is unchanged. At 25 and 50
audits, learned weights have the lowest mean exposure, but their improvements over
continuous omnibus are not established by the paired 95% intervals. At 100 audits,
continuous omnibus beats learned weights by 85 USD [22,149]. This is a comparison of
closed-loop policies, not a decomposition of direct recovery and behavioral response.
