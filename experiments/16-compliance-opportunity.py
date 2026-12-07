"""One-period operating opportunity cost."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from plant import Plant, optimize
a=setup('Compliance opportunity cost'); rows=[]
for line in (7., 10., 15.):
    plant=Plant(line=line)
    for price in (0., 1., 3.):
        legal=optimize(plant,price,2.,fixed_award=4.,require_compliance=True)
        relaxed=optimize(plant,price,2.,fixed_award=4.)
        if legal is None: continue
        rows.append((line,price,legal['profit'],relaxed['profit'],relaxed['profit']-legal['profit'],legal['generation'],relaxed['generation'],relaxed['shortage']))
output(a,'Fixed-award compliance opportunity', ['line-MW','energy-price-per-MWh','legal-profit','relaxed-profit','increment','legal-wind-MW','relaxed-wind-MW','relaxed-shortage-MW'],rows,['One hour, fixed award 4 MW, zero baseline battery output, 0.5 MW grid, no deficiency charge; no infeasible physical delivery.', 'Single-period synthetic example; flat price does not represent a daily dispatch optimization.'])
