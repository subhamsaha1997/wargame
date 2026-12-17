"""Settlement per one-hour interval. Use Fraction for exact scalar calculations."""
from fractions import Fraction
import numpy as np


def settle(q,r,s,k,m,rate,rule='reported'):
    """Return award, delivery, compensated MWh and operating cash in USD."""
    if isinstance(q,Fraction):
        award = min(r,k*Fraction(r)/(r+s)) if r+s else Fraction(0)
        small,large = min,max
    else:
        total = np.asarray(r+s)
        award = np.minimum(r,np.divide(k*r,total,out=np.zeros_like(total,dtype=float),where=total>0))
        small,large = np.minimum,np.maximum
    x = small(q,award)
    if rule=='reported':
        h = r-award
    elif rule=='verified':
        h = large(small(q,r)-award,0)
    elif rule=='energy':
        h = 0*award
    else:
        raise ValueError(rule)
    return award,x,h,m*x+rate*h


def expected(g,p,fine=1200):
    """Expected incremental payoff of a nonzero reporting deviation."""
    return g-p*(fine+max(g,0))
