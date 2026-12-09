"""Closest means for convex Gaussian testing."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm
a=setup('Closest feasible Gaussian means'); rows=[]
cov=np.array([[1.,-.3],[-.3,1.]])
inv=np.linalg.inv(cov); z=norm.isf(.05)
for gain in (.5,1.,1.5,2.):
    # C=[0,.25]^2, A={x in [0,3]^2: x1+x2>=gain+.5}.
    def objective(x):
        d=x[2:]-x[:2]; return d@inv@d
    opt=minimize(objective,[.25,.25,(gain+.5)/2,(gain+.5)/2],bounds=[(0,.25)]*2+[(0,3)]*2,
                 constraints=[{'type':'ineq','fun':lambda x: x[2]+x[3]-gain-.5}], method='SLSQP',options={'ftol':1e-12})
    if not opt.success: raise RuntimeError(opt.message)
    d=np.sqrt(opt.fun); direction=inv@(opt.x[2:]-opt.x[:2])/d
    rows.append((gain,*opt.x,d,*direction,norm.cdf(d-z)))
output(a,'Closest convex Gaussian mean sets',['excess-gain','null-1','null-2','alternative-1','alternative-2','mahalanobis-distance','weight-1','weight-2','minimum-power'],rows,['C=[0,.25]^2 and A=[0,3]^2 with x1+x2 >= .5+excess-gain; covariance [[1,-.3],[-.3,1]].', 'Illustrates a numerical convex benchmark, not the nonconvex physical action set.'])
