"""Enumerate the fleet's feasible rival states for each realized pair of hourly rates."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from core.data import ROOT,rates,save
from core.fleet import M,F
from core.observations import hour,FLEET,TYPES,threshold


def catalog(base,k,margin):
    # Awards, state weights and affine gross gains at each state. Sort by signal.
    a=hour(base,k,0,'reported',margin)
    b=hour(base,k,1,'reported',margin)
    z=sorted(zip(a,b),key=lambda row:row[0][0])
    starts=[j for j,v in enumerate(z) if j==0 or v[0][0]!=z[j-1][0][0]]
    w=np.array([v[0][2] for v in z])
    weights=np.add.reduceat(w,starts)
    cash=np.array([[x[1][-5],x[1][5],y[1][-5]-x[1][-5],y[1][5]-x[1][5]]
                   for x,y in z],float)
    return cash,np.array(starts),weights


def evaluate(path,k,base,p=.1):
    catalogues=[catalog(base,k,m) for m in M]
    weights=np.outer(*[item[2] for item in catalogues])
    assert abs(weights.sum()-1)<1e-10
    rows=[]
    for start in range(0,len(path),64):
        pair=path[start:start+64]
        (u,left,_),(v,right,_)=catalogues
        def alternatives(matrix,rate):
            a,b,c,d=matrix.T
            return np.maximum(a+rate[:,None]*c,b+rate[:,None]*d)
        x=alternatives(u,pair[:,0])[:,:,None]
        y=alternatives(v,pair[:,1])[:,None,:]
        best=np.maximum(x+np.maximum(0,y),np.maximum(0,x)+y)
        def group(op):
            return op.reduceat(op.reduceat(best,left,axis=1),right,axis=2)
        lo,hi=group(np.minimum),group(np.maximum)
        limit=p*F/(1-p)
        amb=(lo<=limit+1e-8)&(hi>limit+1e-8)
        unknown=hi-lo>1e-8
        mass=(amb*weights).sum(axis=(1,2))
        uncertain=(unknown*weights).sum(axis=(1,2))
        h=np.where(unknown,np.maximum(hi,0),0).max(axis=(1,2))
        t=np.maximum(0,hi.max(axis=(1,2)))
        rows.append(np.stack([mass,uncertain,h/(F+h),t/(F+t)],axis=1))
    return np.concatenate(rows)


def calculate():
    table=[]
    for year in [2024,2025]:
        path=rates(year)
        for k in (125,175,200):
            types=[evaluate(path,k,b) for b in TYPES]
            avg=sum(x*FLEET.count(b) for x,b in zip(types,TYPES))/10
            worst=sum(x.max(axis=0)*FLEET.count(b) for x,b in zip(types,TYPES))
            table.append([year,k,len(path),*avg[:,:2].mean(axis=0),
                          *worst[2:],*np.ceil(worst[2:]).astype(int)])
    save(ROOT/'results/119-varying-rates.dat',pd.DataFrame(table,columns=
         'year k_mw windows ambiguous uncertain_best sum_safe sum_deter b_safe b_deter'.split()),[
        'Reported basis. Uniform p=.10 for prevalence. Uniform rivals, owners and retained windows.',
        'Exact state enumeration in floating point, 1e-8 GBP tolerance, fixed known hourly rates.',
        'Worst-case quotas use a single marginal vector covering every retained price pair.',
        'Extreme prices can dominate worst-case budgets. No frequencies inferred from actual generators.'])


if __name__=='__main__':
    calculate()
