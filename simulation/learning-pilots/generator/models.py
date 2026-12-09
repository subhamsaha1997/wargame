import numpy as np
from scipy.special import ndtr
from functools import lru_cache
GRID=np.arange(0,275,5.)
PARAMS=np.array([(mu,sigma) for mu in (-45,-30,-15,0,15,30,45) for sigma in (5,10,20,35)],float)
@lru_cache(None)
def pmfs(baseline):
    edges=np.r_[0,(GRID[:-1]+GRID[1:])/2,270.]
    z=(edges[None,:]-(baseline+PARAMS[:,0,None]))/PARAMS[:,1,None]
    p=np.maximum(np.diff(ndtr(z),axis=1),1e-300)
    return p/p.sum(axis=1,keepdims=True)
def private_baseline(i,qi):
    high=qi>10+5*(i%3)
    return sum(10+5*(j%3) for j in range(10) if j!=i)+45*(13 if high else 11)/24
