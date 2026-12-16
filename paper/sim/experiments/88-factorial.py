import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from itertools import product
from core.factorial import episode, COLS


def simulate(runs, seed, horizon):
    for r, e, m in product((0, 1), repeat=3):
        key = f'{r}{e}{m}'
        paths = np.array([episode(r, e, 0 if m else None, horizon, seed, rep)
                          for rep in range(runs)])
        data = dict(zip(COLS, paths.transpose(2, 0, 1)))
        metrics = {k: data[k].mean(1) for k in ('violation', 'changes')}
        metrics.update({k: data[k].sum(1) for k in ('raw', 'unrecovered', 'audits')})
        baseline = f'{r}{e}0' if m else f'{r}00' if e else '000' if r else None
        yield key, metrics, {'violation': data['violation']}, baseline


if __name__ == '__main__':
    run(88, 'factorial', simulate, 'Bits = rival, enforcement, monitor updates. Raw and unrecovered USD, audits per episode. Rates per owner-window.')
