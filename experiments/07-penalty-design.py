import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, estimate
from economics import beta, utility
import numpy as np

a=setup('Penalty design')
sigma=2.; p=1.; alpha=.05
grid=np.linspace(.001,6,6000)
kappa=max(0.,np.max(grid*(1/(p*beta(grid,alpha))-1)))
rows=[]
for fine in (0.,.5*sigma*kappa,sigma*kappa,1.2*sigma*kappa):
    for mu in np.linspace(0,6,121):
        probability=p*beta(mu,alpha)
        detection,se=estimate(a,probability)
        rows.append((fine,mu,utility(mu,sigma,fine,p,alpha=alpha),detection,se,probability,sigma*kappa))
output(a,'Single-window penalty design',['fine','normalized-gain','utility','mc-sanction-probability','mc-se','analytic-sanction-probability','numerical-threshold-fine'],rows,['Threshold computed on a finite grid over mu in (0,6]; pA=1 pN=0 theta=0.', 'Monetary utility is the exact expectation; Monte Carlo samples audit outcomes.'])
