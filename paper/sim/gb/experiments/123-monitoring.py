import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
"""Benchmark trends and event-time diagnostic on a different observable outcome."""
import pandas as pd
from core.cases import sample,save_table
from core.panel import load

if __name__=='__main__':
    save_table('123-benchmark',[(2023,6.95,14.03),(2024,5.03,11.28),(2025,3.36,9.10)],
        'year net_pct absolute_pct',[
        'GB wind PN errors (%) transcribed from NESO Operational Transparency Forum slide 20.',
        'https://www.neso.energy/document/389631/download . Published GB series, distinct from 121.'])
    t=sample()
    a=t[t.date<'2024-05-01'].groupby('unit').agg(n=('gap','size'),mae=('absolute','mean'),cap=('cap','first'))
    a=a[a.n>=1000]
    a['high']=a.mae>a.mae.median()
    c=load('cash')
    c=c[c.cut>0]
    rows=[]
    for month in ['2024-08','2025-02']:
        for j in range(-3,4):
            period=pd.Period(month)+j
            x=c[c.date.dt.to_period('M')==period].groupby('unit')[['cut','cash']].sum()
            v=x.reindex(a.index).fillna(0).div(a.cap,axis=0)/period.days_in_month
            for high,g in v.groupby(a.high):
                rows.append([month,j,str(period),int(high),len(g),a.loc[g.index].mae.mean(),
                             (g.cut>0).sum(),g.cut.mean(),g.cash.mean()])
    save_table('123-monitoring',rows,'guidance offset month high units pre_mae active mwh_mw_day gbp_mw_day',[
        'Fixed cohort with >=1000 eligible January-April readings. High = above median pre-period MAE.',
        'Equal unit weights. Zero recorded reduction for silent unit-months. Signed cash on positive MWh.',
        'Offset 0 includes guidance month. Pre and post paths of accepted reductions only.',
        'No linked post-guidance meter panel or contact dates. No treatment effect can be estimated.'])
