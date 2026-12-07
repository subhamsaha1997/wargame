"""Separate report error from capability and delivered response."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
a=setup('Report, capability and delivery'); rows=[]
# Scheduled quantity, truthful report, submitted report, actual capability, activation.
for case,(award,truth,report,cap,activation) in enumerate([(4,4,4,4,1),(4,4,6,4,1),(4,4,4,2,1),(4,4,6,2,0),(4,4,6,2,1)],1):
    delivered=min(award,cap) if activation else 0.
    rows.append((case,award,truth,report,report-truth,cap,max(0,award-cap),activation,delivered,(award-delivered) if activation else 0.))
output(a,'Reporting, capability, and activation',['case','award-MW','truthful-report-MW','report-MW','report-deviation-MW','delivery-capability-MW','unavailable-reserve-MW','activated','delivered-MW','activation-shortfall-MW'],rows,['Discrete synthetic cases; activation requests the full award when activated.', 'Capability and truthful report can differ due to later changes; cases do not infer intent.'])
