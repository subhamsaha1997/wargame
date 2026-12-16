import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fractions import Fraction as Q
from itertools import product
from core.grids import grid

RULES = ('proportional', 'equal-awards', 'priority', 'merit', 'two-lines')


def award(rule, request, y, z, k):
    if rule == 'proportional':
        return min(request, Q(k*request, request+y+z))
    if rule == 'equal-awards':
        # Max-min water filling among the three requests.
        remaining = k
        for j, low in enumerate(sorted([request, y, z])):
            cap = Q(remaining, 3-j)
            if low >= cap:
                return min(request, cap)
            remaining -= low
        return request
    if rule == 'priority':
        return min(request, max(0, k-y))  # y, focal, z
    if rule == 'merit':
        # Fixed offers: z and y are cheaper than the focal generator.
        return min(request, max(0, k-y-z))
    if rule == 'two-lines':
        # First line carries focal + y, second carries y + z. Common scaling.
        return request*min(1, Q(k, max(request+y, y+z)))
    raise ValueError(rule)


def ambiguity(rule, k, q):
    cells = {}
    for y, z in product(range(0, 41, 5), repeat=2):
        truth = award(rule, q, y, z, k)
        vector = tuple(50*(min(q, award(rule, q+d, y, z, k))-truth) for d in (-5, 5))
        cells.setdefault(truth, []).append(vector)
    widths = [max(max(col)-min(col) for col in zip(*vectors)) for vectors in cells.values()]
    return len(cells), sum(w > 0 for w in widths), float(max(widths))


def rows():
    for rule, k, q in product(RULES, (20, 30, 40, 50), (10, 15, 20, 25)):
        count, ambiguous, width = ambiguity(rule, k, q)
        yield rule, k, q, count, ambiguous, width, width/2


if __name__ == '__main__':
    grid('99-mechanisms', 'One hour. Two rivals in 0:5:40 MW. Margin 50 USD/MWh. Exact rational award grouping.',
         'rule K_MW q_MW cells ambiguous_cells max_diameter_usd minimax_error_usd', rows)
