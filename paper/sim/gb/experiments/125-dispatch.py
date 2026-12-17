import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
"""Chronological holdout for three dispatch benchmarks."""
from core.panel import load
from core.cases import save_table
from core.dispatch import allocate
import numpy as np
import pandas as pd


def matrices(t):
    def array(col):
        return t.pivot(index=['date','sp'],columns='unit',values=col).fillna(0)
    q=array('pn')
    return (q.index.get_level_values(0),q.values,-array('bid').values,array('north').values,
            array('cut').values,array('cash').values)


def fit(q,north,actual):
    v=q.sum(1)
    z=(north*q).sum(1)
    target=actual.sum(1)
    def grid(x):
        return np.linspace(0,x.max(),51)
    def total(k,l):
        return np.maximum.reduce([v-k,z-l,v*0])
    def loss(k,l):
        return abs(target-total(k,l)).sum()
    k=min(grid(v),key=lambda k:loss(k,z.max()))
    pair=min(((i,j) for i in grid(v) for j in grid(z)),key=lambda ij:loss(*ij))
    return k,pair


def run(t):
    dates,q,price,north,actual,cash=matrices(t)
    train=dates.year==2024
    k,(both,local)=fit(q[train],north[train],actual[train])
    total=q.sum(1)
    regional=(north*q).sum(1)
    obs=actual.sum(1)
    valid=(obs<=total+1e-8)&(actual.min(1)>=0)
    rows=[]
    for mode in ['known','forecast']:
        for rule in ['proportional','merit','local']:
            cap=both if rule=='local' else k
            floor=np.maximum(0,regional-local) if rule=='local' else np.zeros_like(total)
            need=obs if mode=='known' else np.maximum(total-cap,floor)
            pred=allocate(rule,q,price,north,need,floor)
            assert np.allclose(pred.sum(1)[valid],need[valid])
            assert (pred>=-1e-8).all() and (pred<=q+1e-8).all()
            for date in ['train','test',*dates[~train].unique().strftime('%Y-%m-%d')]:
                mask=train if date=='train' else ~train if date=='test' else dates==date
                use=mask&valid if mode=='known' else mask
                mwh=obs[use].sum()
                err=abs(actual[use]-pred[use]).sum()
                money=abs(cash[use]-price[use]*pred[use]).sum()
                rows.append([mode,rule,date,cap,local if rule=='local' else -1,use.sum(),
                             mask.sum()-use.sum(),mwh,pred[use].sum(),err,money,
                             err/mwh if mwh else -1,money/mwh if mwh else -1])
    return rows


if __name__=='__main__':
    d=load('dispatch')
    t=d.query('pn>0 and depth>=pn and abs(bid)<=500')
    save_table('125-dispatch',run(t),
       'mode rule period cap local slots omitted actual predicted abs_mwh abs_gbp relative gbp_per_mwh',[
       'Scottish subset only. MWh per half-hour. 2024 training and 2025 test dates. First bid covers PN.',
       'Known conditions on total accepted subset reductions, omitting infeasible totals. Forecast uses fitted limits.',
       'Grid fit minimizes training absolute aggregate error. Local uses two limits and loss-factor group.',
       'Errors sum over unit-periods. Cash prediction = minus first bid times reduction. -1 means undefined or unused.',
       f'Filtered {len(d)} rows to {len(t)}. Missing accepted records treated as zero. No inference on network topology.'])
