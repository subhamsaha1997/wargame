"""Information available before scoring and the retrospective evaluation labels."""
import pandas as pd
import numpy as np
from .panel import load

START=pd.Timestamp('2024-04-01')


def sample():
    x=load('physical')
    t=x.query('instruction==0 and cut==0 and mel>=2*pn and meter>=0 and meter<=0.525*cap and pn<=0.525*cap').copy()
    t['gap']=t.pn-t.meter
    t['error']=200*t.gap/t.cap
    t['absolute']=t.error.abs()
    t['positive']=t.gap.clip(lower=0)
    return t


def features(t):
    # Use only dates t-37 through t-8, inclusive. Calendar days with no cuts count.
    cal=pd.date_range('2024-01-01',t.date.max())
    group=t.groupby('unit').north.first()
    c=load('cash')
    c=c[c.unit.isin(group.index)&(c.cut>0)&(c.date<=cal[-1])]
    def prior(key,n):
        d=c.pivot_table(index='date',columns='unit',values=key,aggfunc='sum')
        return d.reindex(index=cal,columns=group.index).fillna(0).rolling(n).sum().shift(8)
    v=prior('cut',30)
    g=prior('cash',30)
    price=(g/v).T.fillna(g.sum(axis=1)/v.sum(axis=1)).T.clip(lower=0)
    c=c.assign(flag=1.)
    count=prior('flag',7)
    peers=count.T.groupby(group).transform('sum').T-count
    size=group.groupby(group).transform('size')-1
    f=pd.concat({'rate':price.stack(),'seen':(v>0).stack(),
                 'pressure':(100*peers/size/(7*48)).stack()},axis=1)
    f.index.names=['date','unit']
    return f.reset_index().dropna()


def blocks(days,runs,seed=42):
    # Resample whole calendar weeks, always pairing competing policies.
    idx=pd.factorize(pd.DatetimeIndex(days).to_period('W'))[0]
    n=idx.max()+1
    return np.random.default_rng(seed).multinomial(n,np.full(n,1/n),runs)[:,idx]


def history(t,day,span):
    return t[t.date.between(day-pd.Timedelta(days=span+7),day-pd.Timedelta(days=8))]


def save_table(name,rows,columns,notes):
    from .data import save,ROOT
    save(ROOT/f'results/{name}.dat',pd.DataFrame(rows,columns=columns.split()),notes)
