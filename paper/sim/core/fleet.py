"""Numerical conventions shared with the archived reference kernels."""


from functools import lru_cache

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


N = 10
SD = 5
ALPHA = .05/N
A = ((0,0),(5,0),(0,5),(5,5),(-5,0),(0,-5),(-5,-5),(5,-5),(-5,5))
GRID = tuple(range(0,275,5))
G = len(GRID)


def audit_selection(n, risk, order, tie, rho, low, frac, slots, mix, optional):
    coverage = (low+frac)/n
    uniform = sorted(range(n), key=lambda i: order[i])
    ranked = sorted(range(n), key=lambda i: (-risk[i], tie[i]))
    eligible = [i for i in ranked if not optional or risk[i]>=2]
    selected = set((uniform if mix<rho else eligible)[:slots])
    ranks = {i:j for j,i in enumerate(eligible)}
    prop = [rho*coverage+(1-rho)*((1-frac)*(ranks[i]<low)+frac*(ranks[i]<low+1) if i in ranks else 0) for i in range(n)]
    expected = rho*(low+frac)+(1-rho)*((1-frac)*min(low,len(eligible))+frac*min(low+1,len(eligible)))
    return selected,prop,expected


def export(q,l,s,k):
    return min(q,l,k*l/(l+s) if l+s>0 else 0)


@lru_cache(maxsize=None)
def gain(q,d,s,k,m):
    return m*(export(q,q+d,s,k)-export(q,q,s,k))


def clip(x,l,h):
    return max(l,min(h,x))


