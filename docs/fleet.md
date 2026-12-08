# Finite-horizon fleet testbed

Experiments 71–74 are independent Python wrappers around the shared Node kernel. The checked-in numerical tables use 100 paired seeds (20261210). Run from the root:

```sh
python run_all.py --fleet-only
slurm-tui project register .
slurm-tui project plan fleet-strategies fleet-learning fleet-audit-budget fleet-resilience
slurm-tui project run fleet-strategies fleet-learning fleet-audit-budget fleet-resilience --yes
make fleet PLOTTER=tools/gnuplot2luapdf.sh
make manuscript
make final-report
```

The data have two blocks: episode means by arm ID, and per-window mean unrecovered gain and violation fraction. The JSON sidecars map IDs to policies, horizons, budgets, scenarios, and paired contrasts. Checked-in compact summaries omit the time path because the data retain it. D0 is omnibus/alarm-ranked, D1 uses public margin weights, D2 uses audit-estimated weights, D3 clips weights and protects an action-independent audit floor when feasible. Uniform is a separate audit-allocation control. The fleet false-alarm budget is nominal, conditional on the stipulated Gaussian reference law. No real market is calibrated. Budget pacing uses random rounding and spends all allocated audits, with a cap of three per window. It does not optimize the timing of expenditure. The bound for D3 covers all signed actions on the grid but may be infeasible; uniform fallback is not a guarantee. The action-value learner is myopic contextual sample-average-like learning, not the repeated-game memory-one learner from experiment 66. The belief learner uses censored marginal distributions and empirical action-specific audit probabilities, not a fully Bayesian dynamic equilibrium. There is no pretraining in this campaign. The unmonitored Nash policy is verified by monotonicity and is only a fixed benchmark under enforcement. Positive unilateral gains are not social harm. See the manuscript for physical metrics and limitations.

The Workshop 1 feedback and complete author list were not supplied; fill these in before submitting. No actual Slurm job or full LaTeX build is performed by the kernel.
