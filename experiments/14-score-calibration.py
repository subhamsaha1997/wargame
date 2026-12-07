import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, score
from scipy.stats import norm
import numpy as np

a=setup('Score calibration sensitivity')
sigma=1.; z=norm.isf(.05); rows=[]
for scale in (.75,1.,1.25):
    for bias in np.linspace(-1,1,41):
        p,se=score(a,bias,scale*sigma,sigma*z)
        rows.append((scale,bias,p,se,norm.sf((sigma*z-bias)/(scale*sigma))))
output(a,'Actual false alarm under score bias and scale error',['actual-to-assumed-std','score-bias','mc-false-alarm','mc-se','analytic-false-alarm'],rows,['At a feasible gain-maximizing compliant profile; bias is additive to the centered score.', 'Conditional Gaussian law assumed; this explores misspecification of its mean and standard deviation.'])
