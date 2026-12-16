import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from core.owners import campaign_arm, COLS


def simulate(runs, seed, horizon):
    for risk in ('known', 'ema', 'empirical', 'beta', 'pooled'):
        x = campaign_arm(runs, seed, horizon, 125, 'track', risk, .1, .08, False)
        data = dict(zip(COLS, x.transpose(2, 0, 1)))
        path = {k: data[k] for k in ('violation', 'greedy_violation', 'selected_risk', 'avoided_risk')}
        metrics = {k: v.mean(1) for k, v in path.items()}
        metrics['unrecovered_usd'] = data['unrecovered'].sum(1)
        yield risk, metrics, path, None if risk == 'known' else 'known'


if __name__ == '__main__':
    run(90, 'enforcement', simulate, 'Uniform audit p=0.1. Rates averaged over owner-windows. Unrecovered gain per episode.')
