import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from core.owners import campaign_arm, COLS


def simulate(runs, seed, horizon):
    for decay in (0, .01, .05, .2):
        x = campaign_arm(runs, seed, horizon, 125, 'track', 'ema', .1, .08,
                            False, decay=decay)
        data = dict(zip(COLS, x.transpose(2, 0, 1)))
        path = {k: data[k] for k in ('violation', 'greedy_violation', 'selected_risk', 'avoided_risk')}
        metrics = {k: v.mean(1) for k, v in path.items()}
        metrics['unrecovered_usd'] = data['unrecovered'].sum(1)
        yield f'd{decay:g}', metrics, path, 'd0' if decay else None


if __name__ == '__main__':
    run(97, 'memory', simulate, 'Uniform audits. d = shrinkage per idle window toward 0.1. Rates per owner-window, gain per episode.')
