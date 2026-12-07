"""Connect feasible plant states, reporting, screening and audit."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from plant import Plant, optimize
from scipy.stats import norm
a=setup('Integrated physical-economic screening'); rows=[]
plant=Plant(); truth=plant.capacity(10.); price=2.; payment=2.; charge=1.
alpha=.05; sd=1.; audit_if_flag=.8; sanction=3.
# Automatic award equals report. Physical capability is independently assessed.
for report in np.arange(0.,5.01,.5):
    selected=optimize(plant,price,payment,charge,fixed_award=report)
    honest=optimize(plant,price,payment,charge,fixed_award=truth)
    gain=selected['profit']-honest['profit']
    residual=report-truth-a.rng.normal(0,sd,size=(a.runs,a.windows))
    flags=residual>norm.isf(alpha)*sd
    audit=(a.rng.random(flags.shape)<audit_if_flag)&flags
    violation=report>truth
    audit_rate=float(audit.mean()); sanction_rate=audit_rate if violation else 0.
    rows.append((report,truth,report-truth,selected['generation'],selected['capacity'],selected['shortage'],gain,float(flags.mean()),audit_rate,sanction_rate,gain-sanction*sanction_rate))
output(a,'Connected one-period report-screen-audit example',['report-MW','truth-report-MW','report-deviation-MW','wind-MW','delivery-capability-MW','shortage-MW','pre-sanction-gain','alarm-rate','audit-rate','proven-rate','expected-net-gain'],rows,['Synthetic single-period zero-baseline battery, independent Gaussian reference sigma=1, alpha=.05.', 'Truthful report is capability at pre-report wind=10; reports are fixed before selected redispatch.', 'Each report is automatically awarded, charge=1 per unavailable MW, and truthful report is the comparator; sanctions only for positive report deviation.', 'Perfect verification; no budget or intertemporal storage coupling. The model is a connected example, not an equilibrium.'])
