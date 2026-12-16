"""Owner information and evaluator-only counterfactuals for 98 and 101."""
import numpy as np
from .owners import BASE, ACTIONS, M, F, N


def capabilities(rng, runs):
    weather = rng.random((runs, 1, 2))
    return BASE[None, :, None] + 5*(rng.random((runs, N, 2)) < .25 + .5*weather)


def awards(reports, rivals, capacity):
    total = reports + rivals
    ratio = np.divide(capacity*reports, total, out=np.zeros_like(total, dtype=float),
                      where=total > 0)
    return np.minimum(reports, ratio)


def gain_vector(q, rivals, capacity):
    """Full-information evaluator. Leading dimensions identify owner-windows."""
    return ((deliveries(q, rivals, capacity) -
             awards(q, rivals, capacity)[..., None, :]) * M).sum(-1)


def deliveries(q, rivals, capacity):
    requests = q[..., None, :] + ACTIONS
    if np.any(requests < 0):
        raise ValueError('gain vectors require a feasible action grid')
    return np.minimum(q[..., None, :], awards(requests, rivals[..., None, :], capacity))


def from_truth(q, accepted, capacity):
    """Public parameters, own capability and own truthful award only."""
    curtailed = (accepted < q) & (accepted > 0)
    inferred = np.divide(capacity*q, accepted, where=curtailed,
                         out=np.zeros_like(accepted, dtype=float)) - q
    # On a full award we only need a representative from the pooled states.
    representative = np.where(curtailed, inferred, 0.)
    return gain_vector(q, representative, capacity)


def net(g, probability):
    """Expected incremental value under a known independent audit marginal."""
    value = g - probability*(np.maximum(g, 0) + F)
    value[..., 0] = 0.
    return value
