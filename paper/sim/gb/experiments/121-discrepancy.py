import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from core.cases import sample,features,save_table


def demean(a,keys):
    a=a.copy()
    for _ in range(100):
        delta=0
        for key in keys:
            n=np.bincount(key)
            for col in a.T:
                offset=np.bincount(key,col)/n
                col-=offset[key]
                delta=max(delta,np.abs(offset).max())
        if delta<1e-9:
            return a
    raise RuntimeError('Fixed effects did not converge')


def fit(t,label):
    u,d,s=[pd.factorize(v)[0] for v in [t.unit,t.date,pd.MultiIndex.from_frame(t[['date','sp']])]]
    p=(t.rate-50)/10
    c=t.pressure/10
    a=demean(np.column_stack([p,c,p*c,t.error,t.absolute]),[u,s])
    X=a[:,:3]
    inv=np.linalg.inv(X.T@X)
    for outcome,y in zip(['signed','absolute'],a[:,3:].T):
        b=inv@X.T@y
        scores=(X@inv)*(y-X@b)[:,None]
        def variance(key):
            n=key.max()+1
            return np.array([np.sum(np.bincount(key,col)**2) for col in scores.T])*n/(n-1)
        v1,v2=variance(u),variance(d)
        joint=variance(pd.factorize(d*10000+u)[0])
        for j,name in enumerate(['price','peers','interaction']):
            yield [label,outcome,name,len(u),u.max()+1,d.max()+1,b[j],
                   np.sqrt(v1[j]),np.sqrt(v2[j]),np.sqrt(max(0,v1[j]+v2[j]-joint[j]))]


if __name__=='__main__':
    t=sample()
    z=t.merge(features(t),on=['date','unit'],validate='m:1')
    rows=[]
    for label,x in [('all',z),('own',z[z.seen]),('below_limit',z[z.pn<.45*z.mel])]:
        rows.extend(fit(x,label))
    save_table('121-discrepancy',rows,'sample outcome term n units days beta se_unit se_day se_two_way',[
        'Signed = 200*(PN MWh - meter MWh)/MW capacity. Absolute = magnitude. Percentage points.',
        'Unit and date x settlement-period FE. Separate cluster SEs and unit + day - unit/day variance.',
        'Price = (nonnegative trailing signed GBP/MWh - 50)/10. Fallback to pool. Peers = prior zonal cut frequency in 10pp.',
        'History ends eight days before target. Own requires prior cut. Below_limit requires PN <90% MEL.',
        'Association only. Excludes observed actions. A discrepancy does not identify strategic behavior.'])
