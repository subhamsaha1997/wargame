import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.history import load, tape, simulate as replay, FIELDS, N
from core.runner import run


def simulate(runs, seed, horizon):
    q, prices = load()
    draws = tape(runs, seed, horizon)
    for budget in sorted({max(1, int(horizon*f)) for f in (.25, .375, .5, .75, 1.)}):
        for label, design in [('random', 'uniform'), ('norm', 'omnibus-risk'),
                              ('equal', 'equal'), ('adaptive', 'D2')]:
            rows, _ = replay(q[:horizon], prices[:horizon],
                             ('belief', design, budget, 1200), draws)
            m = dict(zip(FIELDS, rows.T))
            values = dict(exposure_usd=m['exposure'], violation=m['violations']/(N*horizon),
                          audits=m['audits'])
            assert np.all(m['audits'] == budget)
            yield f'{budget}-{label}', values, {}, (None if label == 'random' else f'{budget}-random')


if __name__ == '__main__':
    run(103, 'adaptive-budget', simulate,
        'Replay. Episode audit quota and ranker. Total unrecovered USD, owner-window deviation rate and audits.')
