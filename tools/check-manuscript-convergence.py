"""Small multi-seed convergence check; no upstream data or Slurm required."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'simulation' / 'core'))
from manuscript import collect


def main():
    sizes = (1000, 4000, 20000)
    seeds = (42, 20261207, 12345)
    checks = [(49, '02-power', 1, 2), (49, '02-power', 4, 5),
              (51, '04-response', 5, 6), (52, '05-power', 3, 4),
              (54, 'appendix-mixed', 5, 6)]
    print('seed draws max_abs_error')
    maxima = []
    for draws in sizes:
        errors = []
        for seed in seeds:
            blocks = {n: collect(n, seed, draws) for n in (49, 51, 52, 54)}
            error = max(float(np.max(abs(blocks[n][key][1][:, i] -
                                         blocks[n][key][1][:, j])))
                        for n, key, i, j in checks)
            print(seed, draws, f'{error:.6f}')
            errors.append(error)
        maxima.append(max(errors))
    # Conservative deterministic-seed threshold; do not assume every random
    # realization converges monotonically with sample count.
    assert maxima[-1] < .02, maxima
    print('Maximum by draw count:', dict(zip(sizes, maxima)))
    print('seed active_windows envelope_ratio forecast_ratio missed_ratio')
    for seed in (*seeds, 0, 1):
        rows = collect(50, seed, 1000)['03-weights'][1]
        rows = rows[(rows[:, 0] == 1) & (rows[:, 1] == 4)]
        assert len(rows) == 4 and np.all(rows[:2, 6] == 0)
        assert np.isclose(rows[0, 4], 1)
        print(seed, int(rows[0, 3]), *[f'{x:.6f}' for x in rows[1:, 4]])


if __name__ == '__main__':
    main()
