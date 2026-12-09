import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, frontier, score
from scipy.stats import norm
import numpy as np

a=setup('Gain calibration error')
c=np.array([1.,.7,.4,.2]); cov=np.eye(4); tau=.1
bound,sigma,mu=frontier(c,cov,tau,.05,.8); z=norm.isf(.05); rows=[]
for eps in np.linspace(0,2,21):
    # The fixed positive error attains the uniform bound and preserves argmax.
    true_evasion=bound+eps
    power,se=score(a,bound,sigma,tau*c.sum()+sigma*z)
    rows.append((eps,bound,true_evasion,abs(true_evasion-bound),bound-eps,bound+eps,power,se))
output(a,'Uniform true-gain calibration error',['epsilon','model-evasion','example-true-evasion','absolute-error','lower-bound','upper-bound','mc-alarm-at-frontier','mc-se'],rows,['Example Gtrue(d)=c.d+epsilon for violating deviations; truthful gain is zero.', 'The additive 2 epsilon optimality bound concerns the unknown true minimax test; it is not estimated here.'])
