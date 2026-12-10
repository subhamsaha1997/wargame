"""Numerical conventions shared with the archived reference kernels."""
from math import exp, sqrt, pi

MASK = (1 << 32) - 1

class RNG:
    """Xorshift32: same unsigned 32-bit stream as the original kernels."""
    def __init__(self, seed):
        self.state = (seed & MASK) or 1

    def __call__(self):
        x = self.state
        x ^= (x << 13) & MASK
        x ^= x >> 17
        x ^= (x << 5) & MASK
        self.state = x & MASK
        return self.state / 4294967296.0


def total(values):
    result = 0.0
    for x in values:
        result += x
    return result


def mean(values):
    return total(values) / len(values)


def argmax(values, eps=1e-9):
    best = 0
    for i in range(1, len(values)):
        if values[i] > values[best] + eps:
            best = i
    return best


def phi(x):
    """Preserve the original normal-CDF approximation (not scipy.ndtr)."""
    t = 1 / (1 + .2316419 * abs(x))
    p = 1 - exp(-x*x/2) / sqrt(2*pi) * (.319381530*t - .356563782*t*t + 1.781477937*t**3 - 1.821255978*t**4 + 1.330274429*t**5)
    return p if x >= 0 else 1-p
