"""Finite-support robust deterrence under fixed marginal audit probabilities."""
from functools import lru_cache
import numpy as np
from .fleet import gain
from .owners import BASE, F, M


@lru_cache(None)
def worst_gains(capacity, fleet=tuple(BASE)):
    # Each rival can submit base + {-5,0,5,10} independently in each hour.
    # Compute attainable sums directly rather than admitting phantom profiles.
    worst = []
    for i, base in enumerate(fleet):
        totals = {0}
        for j, other in enumerate(fleet):
            if j != i:
                totals = {s+other+d for s in totals for d in (-5, 0, 5, 10)}
        peaks = [max(gain(q, d, s, capacity, margin)
                     for q in (base, base+5) for s in totals for d in (-5, 0, 5))
                 for margin in M]
        worst.append(sum(peaks))
    return np.asarray(worst)


def frontier(capacity, slots, fine=F, fleet=tuple(BASE)):
    g = worst_gains(capacity, fleet)
    cost = g + fine
    needed = g/cost
    threshold = needed.sum()
    uniform = slots/len(g)
    # A nonnegative common guaranteed margin only exists above the threshold.
    margin = min(fine, (slots-threshold)/np.sum(1/cost)) if slots >= threshold else None
    return dict(required=threshold, quota=int(np.ceil(threshold)),
                uniform_quota=int(np.ceil(len(g)*needed.max())),
                uniform_margin=(uniform*cost-g).min(), optimal_margin=margin)
