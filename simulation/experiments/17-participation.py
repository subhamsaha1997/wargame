"""Compare voluntary and forced reserve offers."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from plant import Plant, optimize
a=setup('Flexible participation'); rows=[]
plant=Plant()
for payment in np.linspace(0,4,17):
    energy=optimize(plant,2.,0.,fixed_award=0.,require_compliance=True)
    fixed=optimize(plant,2.,payment,fixed_award=4.,require_compliance=True)
    flexible=optimize(plant,2.,payment,require_compliance=True)
    rows.append((payment,energy['profit'],fixed['profit'],flexible['profit'],flexible['award'],max(energy['profit'],fixed['profit'])))
output(a,'Forced and voluntary participation',['reserve-price','energy-only-profit','forced-profit','flexible-profit','flexible-award-MW','best-binary-profit'],rows,['One-period synthetic grid; no entry cost, all offers perfectly deliverable.', 'Fixed offer 4 MW; voluntary choices include no offer.'])
