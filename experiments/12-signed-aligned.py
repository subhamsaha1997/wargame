import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, score
from scipy.stats import norm
import numpy as np

a=setup('Signed gain aligned test')
weights=np.array([1.,-1.]); cov=np.eye(2); sigma=np.linalg.norm(weights); z=norm.isf(.05); q=.8
mu=z+norm.ppf(q); rows=[]
for distance in np.linspace(0,4,41):
    deviation=distance*weights/sigma
    gain=weights@deviation
    power,se=score(a,gain,sigma,sigma*z)
    rows.append((distance,deviation[0],deviation[1],gain,power,se,norm.cdf(distance-z),sigma*mu))
output(a,'Signed test with mixed reporting directions',['distance','overstatement','negative-deviation','signed-gain','mc-power','mc-se','analytic-power','frontier'],rows,['Smooth signed linear gain, zero tolerance and a box large enough to contain the least-favorable point.', 'This test does not solve the kinked mixed-sign objective of section 5.'])
