"""Backward induction under a fixed committed audit policy."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from policy import sequential
a=setup('Sequential hard-budget response'); rows=[]
for pa,pn in ((0.,0.),(.5,0.),(1.,0.),(1.,.2)):
    value,action,audits=sequential(12,4,pa,pn)
    for n in (1,3,6,12):
        for budget in range(5):
            rows.append((pa,pn,n,budget,value[n,budget],action[n,budget],audits[n,budget]))
output(a,'Finite-horizon response with a hard audit budget',['p-alarm','p-no-alarm','remaining-windows','remaining-audits','operator-value','violate-now','expected-audits'],rows,['Two actions, gain 1, sanction 4, perfect verification; fixed committed policy; ties comply.', 'Backward induction finds operator response to each stated policy; it does not solve the full monitor policy optimization.'])
