import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from core.runner import run
from core.identification import ACTIONS, capabilities, awards, M, N, F
from core.owners import BASE
from core.observations import CAPS, RATES


def best(q,s,k,c):
    r = q[...,None,:]+ACTIONS[1:]
    a = awards(r,s[...,None,:],k)
    truth = awards(q,s,k)[...,None,:]
    gains = ((np.minimum(a,q[...,None,:])-truth)*M+c*((r-a)-(q[...,None,:]-truth))).sum(-1)
    return (gains-.1*(F+np.maximum(0,gains))).max(-1)


def simulate(runs,seed,horizon):
    rng = np.random.default_rng(seed)
    hits = {(k,c):np.zeros((2,runs)) for k in CAPS for c in RATES}
    for start in range(0,horizon,32):
        h = min(horizon-start,32)
        n = runs*h
        cap = capabilities(rng,n)
        i = rng.integers(N,size=n)
        q = cap[np.arange(n),i]
        reports = cap+ACTIONS[rng.integers(len(ACTIONS),size=(n,N))]
        s = reports.sum(1)-reports[np.arange(n),i]
        for k in CAPS:
            full = q+s<=k
            lo = np.where(full,(sum(BASE)-BASE[i]-45)[:,None],s)
            hi = np.where(full,k-q,s)
            # A full award leaves a monotone gain in the rival total for each action.
            # At a cut the owner can infer the exact rival total.
            for c in RATES:
                amb = (best(q,lo,k,c)<=1e-9)&(best(q,hi,k,c)>1e-9)
                pos = amb & (best(q,s,k,c)>1e-9)
                hits[k,c] += np.stack([amb,pos]).reshape(2,runs,h).sum(-1)
    for (k,c),(a,b) in hits.items():
        yield f'K{k}-c{c}',dict(ambiguous=a/horizon,ambiguous_positive=b/horizon),{},None


if __name__=='__main__':
    run(112,'validation',simulate,'Uniform owner, random rivals. Ambiguity of any strict profit, and its joint probability with realized profitability. Reported basis, p=.1 F=1200.')
