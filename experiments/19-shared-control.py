"""Compare compensation and liability allocation."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
import numpy as np
from plant import shared_control
a=setup('Shared control and liability'); rows=[]
for margin in (1.,3.,5.):
    for charge in (0.,2.,6.):
        for share in (0.,.5,1.):
            for transfer in (0.,margin):
                award,short,profit,honor,curtail=shared_control(2.,5.,margin,2.,charge,share,transfer)
                rows.append((margin,charge,share,transfer,award,short,profit,honor,curtail))
output(a,'Shared-control game',['wind-margin','charge','wind-liability-share','compensation','award-MW','shortage-MW','storage-profit','wind-honors','needed-curtailment-MW'],rows,['One interval, headroom 2 MW, cap 5 MW, sufficient battery energy; wind controls curtailment.', 'Wind honors when compensation plus its charge share covers margin; ties honor. Storage selects an award on a 0.05 MW grid.'])
