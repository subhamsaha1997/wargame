import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
"""Retrospective ranking of units for a fixed daily review budget."""
import argparse
import pandas as pd
import numpy as np
from core.cases import sample,START,history,features,blocks,save_table


def daily(t,day,units,prices):
    # Eligibility and rankings are fixed without knowing today's coverage or outputs.
    x=history(t,day,28)
    h=x.groupby('unit').agg(signed=('error','mean'),mae=('absolute','mean'),
                            gap=('positive','sum')).reindex(units).fillna(0)
    rate=prices.loc[day].reindex(units)
    assert rate.notna().all()
    weights=np.exp2((x.date-day).dt.days/7)
    recent=(x.positive*weights).groupby(x.unit).sum().reindex(units,fill_value=0)
    y=t[t.date==day].groupby('unit').positive.sum()
    raw=y.reindex(units,fill_value=0)
    target=raw*rate
    threshold=np.maximum(abs(h.signed)/3,h.mae/9.4)
    policies={'capacity':t.groupby('unit').cap.first().loc[units],'threshold':threshold,'volume':h.gap,'price':rate,'weighted':h.gap*rate,
              'recent':recent*rate,'oracle':target,'uniform':None}
    for name,score in policies.items():
        for k in [1,3,5,10]:
            if score is None:
                selected=np.full(len(units),k/len(units))
            else:
                selected=np.zeros(len(units))
                selected[np.argsort(-score.values,kind='stable')[:k]]=1
            yield [day,name,k,selected@target,selected@raw,selected@y.reindex(units).notna(),
                   target.sum(),raw.sum()]


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--runs',type=int,default=2000)
    runs=p.parse_args().runs
    t=sample()
    a=t[t.date<'2024-03-01'].groupby('unit').size()
    units=a[a>=500].sort_index().index
    prices=features(t).pivot(index='date',columns='unit',values='rate')
    data=[r for day in t.loc[t.date>=START,'date'].unique() for r in daily(t,day,units,prices)]
    df=pd.DataFrame(data,columns='date policy k found raw covered total mwh'.split())
    rows=[]
    for (k,name),g in df.groupby(['k','policy']):
        w=blocks(g.date,runs)
        ref=df[(df.k==k)&(df.policy=='volume')]
        delta=(w@(g.found.values-ref.found.values))/(w@g.total.values)
        rows.append([name,k,len(units),len(g),g.covered.mean()/k,g.raw.sum()/g.mwh.sum(),
                     g.found.sum()/g.total.sum(),*np.quantile(delta,[.025,.975])])
    save_table('124-review',rows,'policy budget units dates coverage gap_share weighted_share delta_lo delta_hi',[
       'April-May 2024. Fixed cohort >=500 eligible Jan-Feb records. One review covers one unit-day.',
       'Observed positive schedule gaps weighted by lagged rates. Missing labels add no observable mass.',
       'Coverage = choices with readings. Uniform exact expectation. Oracle sees the weighted outcome.',
       'Threshold uses max(abs(mean)/3, MAE/9.4). 28-day history ending t-8. Recent half-life 7 days.',
       f'Paired week bootstrap ({runs} draws) limits for weighted share minus volume. No fraud or recovery labels.'])
