import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, frontier, score
from scipy.stats import norm
import numpy as np

a=setup('Aligned evasion frontier')
c=np.array([1.,.7,.4,.2]); cov=np.diag([1.,1.2,.8,.5]); tau=.1; alpha=.05; q=.8
bound,sigma,mu=frontier(c,cov,tau,alpha,q)
base=tau*np.ones(4); direction=cov@c/sigma; rows=[]
for m in np.linspace(0,4,41):
    gain=float(c@(base+m*direction))
    power,se=score(a,gain,sigma,tau*c.sum()+sigma*norm.isf(alpha))
    rows.append((m,gain,power,se,norm.cdf(m-norm.isf(alpha)),bound,q))
output(a,'Aligned power along least-favorable ray',['distance','gain','mc-power','mc-se','analytic-power','frontier','target-power'],rows,['Fixed four-dimensional statistical window; large enough box contains entire ray.', 'Monte Carlo draws exact Gaussian-score rejection counts independently for each month.'])
