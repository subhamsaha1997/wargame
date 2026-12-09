import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output, estimate
from economics import beta, utility
from scipy.optimize import minimize_scalar
import numpy as np

a=setup('Stealth substitution')
rows=[]
for p in np.linspace(.05,1,40):
    f=lambda x: -utility(x,2.,4.,p)
    opt=minimize_scalar(f,bounds=(.05,6),method='bounded')
    candidates=[(.05,f(.05)),(6.,f(6.)),(opt.x,opt.fun)]
    mu,_=min(candidates,key=lambda pair:pair[1])
    alarm=beta(mu); sanction,se=estimate(a,p*alarm)
    rows.append((p,mu,alarm,p*alarm,sanction,se,utility(mu,2.,4.,p)))
output(a,'Best response conditional on violation',['audit-probability','best-mu','alarm-probability','sanction-probability','mc-sanction','mc-se','expected-utility'],rows,['Violation restricted to [0.05,6]; continuation value fixed at zero.', 'This is a conditional best response, even if compliance has higher utility.'])
