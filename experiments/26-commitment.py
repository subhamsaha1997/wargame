"""A simple noncommitment stage-game illustration."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from policy import alarm
a=setup('Commitment and incentives'); rows=[]
gain=1.; fine=4.; cost=.1; beta=float(alarm(1.))
for p in np.linspace(0,1,21):
    utility=gain-p*beta*fine
    selected=int(utility>0)
    rows.append((p,beta,utility,selected,p*.05*cost))
output(a,'Committed audit policy and stage incentives',['alarm-audit-prob','violation-alarm-prob','violation-utility','selected-violation','compliant-audit-cost'],rows,['Single window, no nonalarm audits, perfect verification, gain 1 and sanction 4; ties comply.', 'Positive compliant audit cost makes zero audit a monitor best response when compliance is certain; this table does not solve mixed equilibria.'])
