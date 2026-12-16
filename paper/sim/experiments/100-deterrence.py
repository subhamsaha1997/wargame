import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from itertools import product
from core.frontier import frontier, worst_gains
from core.grids import grid


def rows():
    for n, k, fine, slots in product((5, 10, 15), range(50, 301, 5), (600, 1200, 2400), (1, 2, 3)):
        fleet = tuple(10+5*(j % 3) for j in range(n))
        g = worst_gains(k, fleet)
        f = frontier(k, slots, fine, fleet)
        yield (n, k, fine, slots, *g[:3], f['required'], f['quota'], f['uniform_quota'],
               f['uniform_margin'], f['optimal_margin'])


if __name__ == '__main__':
    grid('100-deterrence', 'Per-window audit quotas, maximum gains by owner base MW and guaranteed margins in USD.',
         'N K_MW fine slots gain10 gain15 gain20 sum_p minimum_quota uniform_quota uniform_margin optimal_margin', rows)
