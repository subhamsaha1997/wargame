import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, score
from scipy.optimize import minimize
from scipy.stats import norm
import numpy as np

a=setup('Cone frontier')
c=np.array([1.,.1]); cov=np.array([[1.,-.8],[-.8,1.]])
inv=np.linalg.inv(cov)
opt=minimize(lambda x:-c@x,[1.,0.],bounds=[(0,None)]*2,constraints=[{'type':'ineq','fun':lambda x:1-x@inv@x}],method='SLSQP',options={'ftol':1e-12})
if not opt.success: raise RuntimeError(opt.message)
d=opt.x/np.sqrt(opt.x@inv@opt.x); sigma=float(c@d); z=norm.isf(.05); mu=z+norm.ppf(.8); rows=[]
for m in np.linspace(0,4,41):
    power,se=score(a,m,1,z)
    rows.append((m,m*sigma,power,se,norm.cdf(m-z),mu*sigma,d[0],d[1],*(cov@c)))
output(a,'Cone-aligned frontier',['distance','gain','mc-power','mc-se','analytic-power','frontier','cone-d1','cone-d2','sigma-c1','sigma-c2'],rows,['Zero tolerance; two-dimensional covariance has Sigma c outside nonnegative cone.'])
