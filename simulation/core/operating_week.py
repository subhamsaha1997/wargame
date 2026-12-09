"""Common synthetic operating trajectory and proportional-allocation primitives."""
import numpy as np
from economics import export as scalar_export, slopes as scalar_slopes

K = 40.


def week(seed):
    rng = np.random.default_rng(seed)
    t = np.arange(168)
    forecast = 18 + 8*np.sin(2*np.pi*t/24) + 3*np.cos(2*np.pi*t/168)
    q = forecast + rng.uniform(-4, 4, len(t))
    other = 20 + 7*np.cos(2*np.pi*(t+3)/24)
    margin = 30 + 55*np.sin(2*np.pi*(t-4)/24)
    return t, q, forecast, other, margin


def weights(q, other, margin):
    """Vectorized interface to the original proportional-allocation primitives."""
    return np.vectorize(scalar_slopes, otypes=[float, float])(q, other, K, margin)


def export(l, q, s):
    return np.vectorize(scalar_export, otypes=[float])(l, q, s, K)
