import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, score
from scipy.stats import norm
import numpy as np

a=setup('Tolerance equivalence')
c=np.array([1.,.7,.4,.2]); sigma=np.linalg.norm(c); tau=.1
threshold=tau*c.sum()+sigma*norm.isf(.05); ah=norm.sf(threshold/sigma); rows=[]
for x in np.linspace(0,2,41):
    mean=x*c.sum(); power,se=score(a,mean,sigma,threshold)
    rows.append((x,power,se,norm.sf((threshold-mean)/sigma),ah,threshold,sigma*norm.isf(ah)))
output(a,'Equivalent screening thresholds',['deviation','mc-alarm','mc-se','analytic-alarm','honest-alpha','tolerance-threshold','equivalent-threshold'],rows,['The equivalent zero-tolerance test has level alpha-h at the honest point.'])
