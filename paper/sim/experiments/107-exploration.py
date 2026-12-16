import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from math import ceil, sqrt
import numpy as np
from core.runner import run
from core.settlement import settle, expected


def simulate(runs,seed,horizon):
    p = .05
    endpoints = [expected(settle(20,25,s,30,50,30)[3]-1000,p) for s in (5,10)]
    tape = np.random.default_rng(seed).random((runs,horizon))
    for label,prob in [('low',.25),('high',.85)]:
        rival = np.where(tape<prob,10,5)
        gap = (1-prob)*endpoints[0]+prob*endpoints[1]
        for rule,n in [('truth',0),('one',1),('sqrt',ceil(sqrt(horizon)))]:
            if n:
                award = settle(20,25,rival[:,:n],30,50,30)[0]
                score = ((25-award)*30*(1-p)-1200*p).mean(axis=1)
                pick = score>0
            else:
                # Under equal prior odds the expected net gain is negative.
                pick = np.zeros(runs,dtype=bool)
            count = n+(horizon-n)*pick
            metrics = dict(probes=np.full(runs,n), decision_error=(pick!=(gap>0)).astype(float),
                           deviation=count/horizon, regret_usd=horizon*max(gap,0)-count*gap)
            yield f'{label}-{rule}',metrics,{},f'{label}-truth' if n else None


if __name__ == '__main__':
    run(107,'exploration',simulate,'Paired i.i.d. rival draws. P(s=10) low=.25 high=.85, else s=5. p=.05 F=1200. Post-probe decision error and cumulative pseudo-regret vs best fixed report.')
