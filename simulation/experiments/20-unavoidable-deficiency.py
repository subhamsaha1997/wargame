"""Distinguish unavoidable and discretionary shortages."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from plant import Plant, optimize
a=setup('Unavoidable shortage'); rows=[]
for energy in (1.,2.,5.):
    plant=Plant(energy=energy)
    for award in (1.,3.,5.):
        lower=max(0.,award-min(plant.power,plant.efficiency*plant.energy/plant.duration,plant.line))
        actual=optimize(plant,3.,2.,charge=0.,fixed_award=award)
        rows.append((energy,award,lower,actual['shortage'],max(0.,actual['shortage']-lower)))
output(a,'Minimum and discretionary shortage',['soc-MWh','award-MW','minimum-shortage-MW','selected-shortage-MW','discretionary-excess-MW'],rows,['One hour; minimum is over the feasible generation grid, where zero generation is allowed.', 'Shortage is unavailable reserve, not nondelivered energy.'])
