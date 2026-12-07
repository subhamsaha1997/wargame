"""Compare exact reporting gains and local slopes."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from economics import export, slopes
a=setup('Exact gain versus local approximation'); rows=[]
q=10.; other=10.; price=1.
for line in (15.,20.,25.):
    up,_=slopes(q,other,line,price)
    for delta in np.linspace(0,10,41):
        exact=price*(export(q+delta,q,other,line)-export(q,q,other,line))
        rows.append((line,delta,exact,up*delta,exact-up*delta))
output(a,'Exact and local reporting gains',['line-MW','report-increase-MW','exact-gain','linear-gain','error'],rows,['Proportional allocation benchmark, fixed physical capacity 10 MW, rival report 10 MW and margin 1.', 'Local slopes may not predict large perturbations or regime changes.'])
