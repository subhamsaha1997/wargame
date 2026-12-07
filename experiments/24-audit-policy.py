"""Solve finite-grid expected budget deterrence LP."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from policy import deterrence_policy, continuous_residual
a=setup('Minimum expected audit cost'); rows=[]
for fine in (4.,7.,10.,20.):
    result=deterrence_policy(fine)
    if result is None: raise RuntimeError('Infeasible LP')
    (pa,pn),cost=result
    worst=continuous_residual(pa,pn,fine)
    uniform=12/(12+fine)
    rows.append((fine,pa,pn,cost,uniform,worst))
output(a,'Expected-budget deterrence LP',['fixed-fine','alarm-audit-prob','nonalarm-audit-prob','honest-audit-rate','uniform-audit-rate','max-continuous-residual'],rows,['Gain=2*mu, mu in [.05,6]; alpha=.05, perfect verification, theta=0; LP uses 1201 grid points.', 'Residual uses dense scan and local optimization: numerical evidence, not a rigorous continuum certificate.', 'Budget is expected under compliance; it is not a pathwise cap.'])
