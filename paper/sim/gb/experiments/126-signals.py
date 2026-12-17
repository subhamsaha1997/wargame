import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
"""Enumerate counterfactual awards for three rules on the same four-owner example."""
from itertools import product
from collections import defaultdict
import numpy as np
from core.panel import load
from core.cases import save_table
from core.dispatch import allocate


def enumerate_game(rule,prices,basis,shortfall):
    north=np.array([1,1,0,0])
    rows=[]
    for i in range(4):
        signals=defaultdict(list)
        for rivals in product([15.,20.,25.],repeat=3):
            def outcome(r):
                q=np.insert(np.array(rivals),i,r)
                minimum=max(0,q@north-35) if rule=='local' else 0
                need=max(0,q.sum()-75,minimum)
                a=r-allocate(rule,q,prices,north,need,minimum)[i]
                eligible=max(0,(r if basis=='reported' else min(r,20))-a)
                cash=50*min(20,a)+prices[i]*eligible-shortfall*max(a-20,0)
                return a,cash
            signal,truth=outcome(20.)
            signals[round(signal,9)].append([outcome(r)[1]-truth for r in [15.,25.]])
        for y,values in signals.items():
            v=np.array(values)
            b=v.max(1)
            f=lambda g:max(0,g)/(1200+max(0,g))
            rows.append([rule,basis,shortfall,i,prices[i],y,len(b),np.ptp(v,axis=0).max(),
                         b.min(),b.max(),f(b.min()),f(b.max()),int(f(b.min())<=.1<f(b.max()))])
    return rows


if __name__=='__main__':
    d=load('dispatch').query('date<"2025-01-01" and pn>0 and depth>=pn and -500<=bid<0')
    prices=np.round(np.quantile(-d.bid,[.2,.4,.6,.8]),2)
    result=[]
    for rule,basis,penalty in product(['proportional','merit','local'],['reported','verified'],[0,100]):
        result.extend(enumerate_game(rule,prices,basis,penalty))
    save_table('126-signals',result,'rule basis shortfall owner rate award states gain_width low high left right ambiguous',[
        'One simulated hour. 4 owners q=20, K=75. Local cap 35 on owners 0 and 1. Reports 15/20/25 MW.',
        'Rate = 2024 eligible negative bid magnitude quintile cutpoints in GBP/MWh. Energy 50. Fine 1200.',
        'Shortfall price charged per MWh awarded above capability. States count equally likely rival profiles.',
        'Gain width = largest within-signal range across actions. Low/high = extrema of best nontruth gain.',
        'Ambiguous if 0.10 in [left,right). Fixed prices and bids, stylized reruns, no GB profit estimates.'])
