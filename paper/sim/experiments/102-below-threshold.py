import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.owners import campaign_arm, COLS
from core.runner import run


def simulate(runs, seed, horizon):
    for risk in ('known', 'ema', 'beta', 'pooled'):
        paths = []
        for start in range(0, runs, 100):
            x = campaign_arm(min(100, runs-start), seed+start, horizon, 125,
                             'track', risk, .1, .08, False)
            paths.append(x[:, :, COLS.index('violation')].copy())
            del x
        v = np.concatenate(paths)
        tail = max(1, horizon//10)
        metrics = dict(violation=v.mean(1), first=v[:, :tail].mean(1),
                       last=v[:, -tail:].mean(1))
        yield risk, metrics, {'violation': v}, None if risk == 'known' else 'known'


if __name__ == '__main__':
    run(102, 'below-threshold', simulate,
        'One uniform audit. Mean deviation rates over all windows and first/last deciles. Batches of at most 100.')
