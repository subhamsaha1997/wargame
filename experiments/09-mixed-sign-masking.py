import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
from scipy.stats import norm
import numpy as np

a=setup('Mixed-sign masking')
z=norm.isf(.025); rows=[]
for x in np.linspace(0,5,26):
    # Both intervals have M=-1 and are uncongested: c-plus=0, c-minus=(1,1).
    # Negative report in interval 1 is offset by payoff-neutral overstatement.
    per=[]
    for run in range(a.runs):
        residual=a.rng.normal(size=(a.windows,2))+np.array([-x,x])
        flags=(-(residual[:,0]+residual[:,1])/np.sqrt(2))>z
        per.append(flags.mean())
    values=np.array(per)
    se=values.std(ddof=1)/np.sqrt(a.runs) if a.runs>1 else np.nan
    rows.append((x,x,values.mean(),se,.025,0.,0.))
output(a,'Cancellation in the nonzero directional test',['withholding-MW','true-gain','mc-joint-alarm','mc-se','analytic-alarm','plus-score-mean','minus-score-mean'],rows,['Two uncongested intervals with negative margins, c-plus=0, c-minus=(1,1).', 'The zero-weight positive tail is omitted, so the joint alarm here equals the negative-tail alarm at alpha=0.025.', 'Large physical box permits plotted deviations. This example does not establish general mixed-sign minimax optimality.'])
