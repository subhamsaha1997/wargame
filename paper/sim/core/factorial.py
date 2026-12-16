"""Experiment 88. Preserve the original draw order across treatments."""
from math import cos, hypot, log, pi, sqrt
from functools import lru_cache
from .fleet import A, G, GRID, N, SD, audit_selection, gain, clip, RNG, argmax, mean, total

COLS = ('violation','raw','unrecovered','net','changes','audit_est','audit_prop','audit_sqerr','audits')

@lru_cache(maxsize=8192)
def expected_gain(q, margin, belief):
    return tuple(total(p*gain(q,d,s,125,margin) for s,p in zip(GRID,belief) if p) for d in (-5,5))

def episode(rival, enforcement, monitor_start, horizon, seed, rep):
    """None freezes D2 at equal weights; otherwise update from monitor_start."""
    rng=RNG(seed+(rep+1)*2654435761)
    prior=(1/G,)*G
    beliefs=[[prior,prior] for _ in range(N)]
    prob=[[.1]*len(A) for _ in range(N)]
    learned=[[1.,1.] for _ in range(N)]; den=[[1.,1.] for _ in range(N)]
    prev=None; path=[]
    def normal():
        return sqrt(-2*log(max(1e-15,rng())))*cos(2*pi*rng())
    for k in range(horizon):
        weather=[rng(),rng()]; u=[[rng() for _ in range(5)] for _ in range(N)]
        noise=[[normal(),normal()] for _ in range(N)]; pace=rng(); mix=rng()
        order=[rng() for _ in range(N)]; tie=[rng() for _ in range(N)]
        q=[[10+5*(i%3)+5*(v[t]<.25+.5*weather[t]) for t in range(2)] for i,v in enumerate(u)]
        weights=[]; chosen=[]
        for i,v in enumerate(q):
            a,b=[learned[i][t]/den[i][t] for t in range(2)]
            weights.append(clip(a/(a+b),.15,.85))
            if u[i][2]<.08:
                j=int(u[i][3]*len(A))
            else:
                eg=[]
                for t,margin in enumerate((50,-15)):
                    minus,plus=expected_gain(v[t],margin,beliefs[i][t]); eg.append((minus,0.,plus))
                scores=[0.]
                for idx,(d0,d1) in enumerate(A[1:],1):
                    g=eg[0][d0//5+1]+eg[1][d1//5+1]
                    scores.append(g-prob[i][idx]*(max(0,g)+1200))
                j=argmax(scores)
            chosen.append(j)
        l=[[v[t]+A[chosen[i]][t] for t in range(2)] for i,v in enumerate(q)]
        totals=[total(v[t] for v in l) for t in range(2)]
        gs=[total(gain(x,A[chosen[i]][t],totals[t]-l[i][t],125,margin) for t,(x,margin) in enumerate(zip(v,(50,-15)))) for i,v in enumerate(q)]
        risk=[]
        for i,j in enumerate(chosen):
            a,b=[(A[j][t]+SD*noise[i][t])/SD for t in range(2)]
            w=weights[i]; h=hypot(w,1-w)
            score=max(abs((w*a+(1-w)*b)/h),abs((w*a-(1-w)*b)/h))
            risk.append(score*(2 if score>3.023341439739 else 1))
        selected,prop,expected=audit_selection(N,risk,order,tie,.1,1,0.,1,mix,False)
        assert len(selected)==1 and abs(total(prop)-1)<1e-8
        raw=unrec=net=viol=changes=est=actual=sqerr=0.
        for i,j in enumerate(chosen):
            audited=i in selected; g=gs[i]; positive=max(0,g)
            raw+=positive; unrec+=0 if audited else positive
            net+=g-(positive+1200 if audited and j else 0); viol+=j!=0
            changes+=prev is not None and prev[i]!=j
            est+=prob[i][j]; actual+=prop[i]; sqerr+=(prob[i][j]-prop[i])**2
            if enforcement:
                prob[i][j]=.8*prob[i][j]+.2*audited
            for t,margin in enumerate((50,-15)):
                s=totals[t]-l[i][t]
                if rival:
                    if totals[t]<=125:
                        p=[(.98*v+.02/G)*(l[i][t]+GRID[h]<=125) for h,v in enumerate(beliefs[i][t])]
                        dp=total(p); assert dp>0
                        beliefs[i][t]=tuple(v/dp for v in p)
                    else:
                        assert s in GRID
                        p=[0.]*G; p[int(s)//5]=1.; beliefs[i][t]=tuple(p)
                if audited and monitor_start is not None and k>=monitor_start:
                    c=abs(margin)*125*s/(q[i][t]+s)**2 if q[i][t]+s>125 else max(0,-margin)
                    learned[i][t]=.9*learned[i][t]+.1*c/prop[i]
                    den[i][t]=.9*den[i][t]+.1/prop[i]
        path.append((viol/N,raw,unrec,net,changes/N,est/N,actual/N,sqerr/N,len(selected)))
        prev=chosen
    return path

