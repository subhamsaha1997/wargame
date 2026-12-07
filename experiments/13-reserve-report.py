import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np

a=setup('Reserve reporting payoff')
rows=[]; q=10.; payment=2.
for fee in (1.,2.,3.):
    for deviation in np.linspace(-5,5,41):
        report=q+deviation
        gain=payment*report-fee*max(report-q,0)-payment*q
        sample=gain+a.rng.normal(0,.1/np.sqrt(a.windows),a.runs)
        se=sample.std(ddof=1)/np.sqrt(a.runs) if a.runs>1 else np.nan
        rows.append((fee,deviation,gain,sample.mean(),se,max(payment-fee,0)))
output(a,'Reserve-report benchmark',['deficiency-charge','report-minus-availability','exact-gain','mc-gain','mc-se','profitable-overstatement-slope'],rows,['Automatic charge applied with certainty; physical operation held fixed.', 'Independent zero-mean measurement noise with standard deviation 0.1 per window.'])
