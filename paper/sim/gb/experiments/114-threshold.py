"""Apply the full-acceptance threshold to empirical unit-period payment rates."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.panel import legacy
import pandas as pd
import numpy as np
from core.data import ROOT,save


def thresholds(m):
    out=[]
    for year,g in m.groupby('year'):
        for sample,x in [('matched',g[g.matched]),('positive',g[g.positive])]:
            v=x.curtailed_mwh.values
            rate=x.payment_gbp.values/v
            for hours in (.5,1):
                for fine in (600,1200,2400):
                    for p in (.01,.025,.05,.075,.10,.15,.20,.25):
                        limit=p*fine/(1-p)*35/(25*5*hours)
                        peak=(1-p)*rate*hours*25/7-p*fine
                        high=rate>limit
                        out.append([year,sample,hours,fine,p,limit,len(rate),
                                    high.mean(),np.average(high,weights=v),np.maximum(peak,0).mean()])
    save(ROOT/'results/114-threshold.dat',pd.DataFrame(out,columns=
         'year sample hours fine_gbp p critical_gbp_mwh n row_share mwh_share mean_positive_peak_gbp'.split()),
         ['Model q=20 K=30 d=5 MW, rival total in [0,10]. Positive payments only.',
          'Fractions above strict ambiguity threshold. Peak at s=10, floored at zero before averaging.',
          'Each observed GBP/MWh is a hypothetical fixed price, not evidence of profitable deviations.'])


if __name__=='__main__':
    thresholds(legacy())
