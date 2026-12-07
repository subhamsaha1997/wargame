"""Economic and physical primitives for the demonstrations."""
import numpy as np
from scipy.stats import norm

def export(report, q, other, capacity):
    total = report + other
    return min(q, report, capacity * report / total) if total > 0 else 0.0

def slopes(q, other, capacity, margin):
    if q <= 0:
        raise ValueError('Lemma 1 requires positive availability')
    factor = capacity * other / (q + other)**2 if q + other > capacity else 0.0
    minus = factor if q + other > capacity else 1.0
    return max(margin, 0) * factor, max(-margin, 0) * minus

def beta(mu, alpha=.05):
    return norm.cdf(mu - norm.isf(alpha))

def utility(mu, sigma, fine, p, theta=0, alpha=.05, pnone=0):
    detection = pnone + (p - pnone) * beta(mu, alpha)
    return sigma * mu - detection * ((1 + theta) * sigma * mu + fine)

def capability(soc, wind, pmax=20., energy=80., line=40., efficiency=.9, hours=1.):
    up = max(0., min(pmax, efficiency * soc / hours, line - wind))
    down = max(0., min(pmax, (energy - soc) / (efficiency * hours), line + wind))
    return up, down
