import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, estimate
from scipy.stats import norm, chi2, ncx2
from scipy.optimize import brentq
import numpy as np

a=setup('Chi-square comparison')
alpha=.05; q=.8; mu=norm.isf(alpha)+norm.ppf(q); rows=[]
for t in [1,2,4,8,16,32,64,128,256]:
    critical=chi2.isf(alpha,t); hi=1.
    while ncx2.sf(critical,t,hi)<q: hi*=2
    lam=brentq(lambda x:ncx2.sf(critical,t,x)-q,0,hi)
    power,se=estimate(a,ncx2.sf(critical,t,lam))
    rows.append((t,np.sqrt(lam)/mu,(2*t)**.25/np.sqrt(mu),lam,power,se))
output(a,'Omnibus versus aligned evasion ratio',['dimension','exact-ratio','asymptotic-ratio','noncentrality','mc-power','mc-se'],rows,['Each dimension is a distinct Gaussian window; reporting box assumed sufficiently large.', 'Window counts in the month are fixed for comparisons rather than derived from dimension.'])
