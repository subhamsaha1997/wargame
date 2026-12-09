"""Vary scarcity in a one-period fixed-reserve benchmark."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from plant import Plant, optimize
a=setup('Scarcity and opportunity cost'); rows=[]
for line in (7.,8.,10.,12.,15.):
    p=Plant(line=line)
    for price in (0.,1.,3.):
        legal=optimize(p,price,2.,fixed_award=4.,require_compliance=True)
        relaxed=optimize(p,price,2.,fixed_award=4.)
        rows.append((line,price,legal['profit'],relaxed['profit'],relaxed['profit']-legal['profit'],relaxed['shortage']))
output(a,'Scarcity with a constant one-hour price',['line-MW','constant-price','legal-profit','relaxed-profit','opportunity-gain','relaxed-shortage-MW'],rows,['One-period wind-storage example, fixed 4 MW reserve award; price is constant within the period.', 'At line 15 MW, 10 MW wind and 5 MW reserve fit simultaneously.'])
