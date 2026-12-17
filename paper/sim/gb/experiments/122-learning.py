import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
"""Forecast the gap on held-out dates. No labels from the previous seven days."""
import numpy as np
import pandas as pd
from core.cases import sample,START,history,blocks,save_table


def daily(t,day,span):
    x=history(t,day,span)
    test=t[t.date==day]
    own=x.groupby('unit').error.agg(['sum','size'])
    pool=x.error.mean()
    prior=test.unit.map(own['sum']/own['size']).fillna(pool)
    # Shrink unit-specific forecasts in similar schedule bands toward a shared mean.
    band=(10*2*t.pn/t.cap).astype(int).clip(0,9)
    common=x.groupby(band.loc[x.index]).error.mean()
    own_band=x.groupby(['unit',band.loc[x.index]]).error.agg(['sum','size'])
    key=pd.MultiIndex.from_arrays([test.unit,band.loc[test.index]])
    pred=own_band.reindex(key).fillna(0)
    target=band.loc[test.index].map(common).fillna(pool).to_numpy()
    estimate=(pred['sum'].to_numpy()+50*target)/(pred['size'].to_numpy()+50)
    for name,p in [('zero',0),('pool',pool),('own',prior),('bands',estimate)]:
        diff=(test.error-p).to_numpy()
        yield [day,name,len(test),np.abs(diff).sum(),diff@diff,diff.sum()]


if __name__=='__main__':
    t=sample()
    rows=[]
    for n in (3,7,14,28,56):
        data=[v for day in t.loc[t.date>=START,'date'].unique() for v in daily(t,day,n)]
        df=pd.DataFrame(data,columns='day model n ae se bias'.split())
        ref=df[df.model=='zero'].set_index('day')
        w=blocks(ref.index,2000)
        for name,g in df.groupby('model'):
            g=g.set_index('day').loc[ref.index]
            a=g.sum()
            improvement=(w@(ref.se-g.se).values)/(w@ref.se.values)
            rows.append([n,name,len(g),a.n,a.ae/a.n,np.sqrt(a.se/a.n),a.bias/a.n,
                         1-a.se/ref.se.sum(),*np.quantile(improvement,[.025,.975])])
    save_table('122-learning',rows,'days model test_dates n mae rmse bias mse_reduction lo hi',[
        'Predict signed schedule error in percentage points of capacity on April-May 2024 observed dates.',
        'Zero, common mean, own mean, own by notification decile shrunk by 50 pooled band observations.',
        'History omits previous 7 days. Positive bias = underprediction. MSE reduction relative to zero.',
        'Paired calendar week bootstrap percentile limits (2000 draws). Selected sample. No inference of intent.'])
