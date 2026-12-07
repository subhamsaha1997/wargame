"""Separate pre-award from binding-award incentives."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from plant import Plant, optimize
a=setup('Award stage incentives'); rows=[]
plant=Plant()
for fee in np.linspace(0,6,25):
    free=optimize(plant,3.,2.,charge=fee)
    fixed=optimize(plant,3.,2.,charge=fee,fixed_award=4.)
    legal=optimize(plant,3.,2.,fixed_award=4.,require_compliance=True)
    rows.append((fee,free['award'],free['shortage'],free['profit'],fixed['shortage'],fixed['profit']-legal['profit']))
output(a,'Flexible and binding awards',['charge-per-MW','free-award-MW','free-shortage-MW','free-profit','binding-shortage-MW','binding-profit-over-legal'],rows,['Fixed award 4 MW; energy price 3, reserve payment 2; tie breaking favors zero shortage.', 'Charges are independently assessed and are hypothetical.'])
