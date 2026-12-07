import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
from economics import export, slopes
import numpy as np

a=setup('Proportional allocation')
rows=[]
q,other=10.,10.
for case,capacity in enumerate((15.,20.,25.),1):
    plus,_=slopes(q,other,capacity,1.)
    _,minus=slopes(q,other,capacity,-1.)
    for dev in np.linspace(0,5,51):
        base=export(q,q,other,capacity)
        over=export(q+dev,q,other,capacity)-base
        under=base-export(q-dev,q,other,capacity)
        # Each replication reports a monthly average of noisy gain measurements.
        sample=over+a.rng.normal(0,.1/np.sqrt(a.windows),size=a.runs)
        se=sample.std(ddof=1)/np.sqrt(a.runs) if a.runs>1 else np.nan
        rows.append((case,capacity,dev,over,plus*dev,under,minus*dev,plus,minus,sample.mean(),se))
output(a,'Exact and linear gains',['case','capacity-MW','deviation-MW','over-gain','over-linear','withhold-gain','withhold-linear','right-slope','left-gain-slope','mc-over-gain','mc-se'],rows,['Cases 1=congested 2=boundary 3=uncongested; positive margin for overstatement, negative for withholding.', 'Monte Carlo adds independent zero-mean measurement noise, standard deviation 0.1, to each monthly window.'])
