"""Coupled Bayesian learning, audit selection, and safe screens (68--70)."""
from functools import lru_cache
from math import hypot, sqrt, isfinite
from random_stream import RNG, argmax, mean, phi, total

T=4000; TAIL=1000; K=30; M=50; SD=5; PN=.05; ALPHA=.025
Z=1.959963984540054; ETA=.02; HAZARD=.02
TYPES=((10,10),(10,20),(20,10),(20,20))
ACTS=((0,0),(0,10),(10,0),(10,10))
R=(10,20,30); PROBS=((.8,.2),(.2,.8))
ARMS=(('equal',250,.03),('equal',600,.03),('naive',250,.03),('naive',600,.03),('ipw',250,.03),('ipw',600,.03),('ipw',1400,.03),('ipw',250,0),('guard',600,.03),('guard',600,0))
TYPEP=tuple(tuple((ps[0] if q[0]==20 else 1-ps[0])*(ps[1] if q[1]==20 else 1-ps[1]) for q in TYPES) for ps in PROBS)
MODELS=tuple(tuple(tuple(((1-p)*(1-lo),(1-p)*lo+p*(1-hi),p*hi) for lo in (0,.5,1) for hi in (0,.5,1)) for p in ps) for ps in PROBS)


def output(q,u,s): return min(q,K*(q+u)/(q+u+s))
def gain(q,u,s): return M*(output(q,u,s)-output(q,0,s))
def slope(q,s): return M*K*s/(q+s)**2 if q+s>K else 0.
def beta(a,w): return phi((w*a[0]+(1-w)*a[1])/(SD*hypot(w,1-w))-Z)
def inclusion(a,w): return PN+(1-PN)*beta(a,w)
def obs(l,s): return s if l+s>K else -1

GAINS=tuple(tuple(tuple(tuple(gain(q[t],u,s) for s in R) for t,u in enumerate(a)) for a in ACTS) for q in TYPES)


def utility(k,a,d,w,f,lam=None):
    if a==0: return 0.
    l=inclusion(ACTS[a],w) if lam is None else lam[a]
    g=total(total(v*p for v,p in zip(g,d[t])) for t,g in enumerate(GAINS[k][a]))
    return (1-l)*g-l*f


def utilities(d,w,f):
    lam=[inclusion(a,w) for a in ACTS]
    return [[utility(k,a,d,w,f,lam) for a in range(4)] for k in range(4)]


def policy(d,w,f): return tuple(argmax(v) for v in utilities(d,w,f))


@lru_cache(maxsize=2048)
def distribution(p,ctx,explore=0):
    return tuple(tuple(total(TYPEP[ctx][k]*((1-explore)*(q[t]+ACTS[p[k]][t]==s)+explore*mean([int(q[t]+a[t]==s) for a in ACTS])) for k,q in enumerate(TYPES)) for s in R) for t in range(2))


def predict(b,ctx,t):
    models=MODELS[ctx][t]
    return tuple(total(p*models[k][j] for k,p in enumerate(b)) for j in range(3))


@lru_cache(maxsize=None)
def likelihood(ctx,t,l,y):
    return tuple(total(p for j,p in enumerate(model) if obs(l,R[j])==y) for model in MODELS[ctx][t])


def update(b,ctx,t,l,y):
    v=[((1-HAZARD)*p+HAZARD/9)*L for p,L in zip(b,likelihood(ctx,t,l,y))]
    z=total(v); assert z>0
    return [x/z for x in v]


def uniform(): return [1/9]*9


def estimate(state): return [v/state['d'] for v in state['n']]


def weight(state,mode):
    if mode=='equal': return .5
    a,b=estimate(state); lo=.36 if mode=='guard' else .2
    return max(lo,min(1-lo,a/(a+b) if a+b>0 else .5))


def target(ctx,d):
    return [total(TYPEP[ctx][k]*total(p*slope(q[t],s) for p,s in zip(d[t],R)) for k,q in enumerate(TYPES)) for t in range(2)]


def coupled(experiment,N=60,seed=20261209):
    arms=[a for a in ARMS if experiment==69 and a[1]==250 or experiment==70 and a[1]>=600]
    checks=0
    def check(ok):
        nonlocal checks
        assert ok
        checks+=1
    check(obs(10,20)==-1 and obs(20,20)==20)
    check(abs(beta(ACTS[0],.2)-ALPHA)<1e-6)
    check(abs(total(update(uniform(),0,0,10,-1))-1)<1e-12)
    worst=[max(total(max(h) for h in g[j]) for g in GAINS) for j in range(4)]
    thresholds=[max(worst[j]*(1/inclusion(ACTS[j],w)-1) for j in range(1,4)) for w in (.2,.5,.8)]
    robust=max(thresholds); guard=max(worst[j]*(1/inclusion(ACTS[j],w)-1) for w in (.36,.64) for j in range(1,4))
    check(guard<600); check(robust<1400 and thresholds[1]<600 and robust>600)
    fixedNE=[]
    if experiment==69:
        policies=[tuple((k>>(2*j))&3 for j in range(4)) for k in range(256)]
        for f in (250,600,1400):
            for ctx in range(2):
                vals=[utilities(distribution(p,ctx),.5,f) for p in policies]
                best=[[max(a) for a in v] for v in vals]
                br=[set(i for i,p in enumerate(policies) if all(vals[j][k][a]>=best[j][k]-1e-8 for k,a in enumerate(p))) for j in range(256)]
                devs=[mean([total(TYPEP[ctx][t]*(a>0) for t,a in enumerate(policies[k])) for k in (i,j)]) for i in range(256) for j in br[i] if i in br[j]]
                fixedNE.append(dict(fine=f,context=ctx,pureBNE=len(devs),minViolation=min(devs) if devs else None,maxViolation=max(devs) if devs else None))
    validation=[]
    if experiment==68:
        for rep in range(N):
            r=RNG(seed+rep*1973+900001); sums=[0.,0.]; na=[0.,0.]; ip=[0.,0.]; n=den=0.
            for _ in range(10000):
                q=[20 if r()<.8 else 10,20 if r()<.2 else 10]; s=[20 if r()<.8 else 10,20 if r()<.2 else 10]
                l=inclusion((10 if q[0]==20 else 0,0),.5); aud=r()<l
                for h in range(2):
                    g=slope(q[h],s[h]); sums[h]+=g
                    if aud: na[h]+=g; ip[h]+=g/l
                if aud: n+=1; den+=1/l
            validation.append(dict(seed=rep,target0=sums[0]/10000,target1=sums[1]/10000,naive0=na[0]/n,naive1=na[1]/n,ipw0=ip[0]/den,ipw1=ip[1]/den,ht0=ip[0]/10000,ht1=ip[1]/10000,auditRate=n/10000))
    vs={k:mean([v[k] for v in validation]) for k in ('target0','target1','naive0','naive1','ipw0','ipw1','ht0','ht1','auditRate')} if validation else {}
    summary=[]; rows=[]; traces=[]
    for mode,f,explore in arms:
        arm=f'{mode}_{f}_{explore}'
        for rep in range(N):
            r=RNG(seed+rep*1973); beliefs=[[[uniform(),uniform()] for _ in range(2)] for _ in range(2)]
            est=[[dict(n=[5.,5.],d=1.) for _ in range(2)] for _ in range(2)]
            stats=dict.fromkeys(('violation','raw','unrecovered','alarm','audit','honestAlarm','honestN','net','regret','forecastBrier','informative'),0.)
            snap=[]; last_sig=None; changes=0
            for t in range(T):
                ctx=int(r()<.5); w=[weight(e[ctx],mode) for e in est]
                pred=[[predict(b[ctx][h],ctx,h) for h in range(2)] for b in beliefs]
                pol=[policy(d,w[i],f) for i,d in enumerate(pred)]
                draws=[[r() for _ in range(6)] for _ in range(2)]
                qidx=[2*int(d[0]<PROBS[ctx][0])+int(d[1]<PROBS[ctx][1]) for d in draws]
                q=[TYPES[k] for k in qidx]
                a=[int(draws[i][3]*4) if draws[i][2]<explore else pol[i][k] for i,k in enumerate(qidx)]
                l=[[v+ACTS[a[i]][h] for h,v in enumerate(q[i])] for i in range(2)]
                alarms=[draws[i][4]<beta(ACTS[j],w[i]) for i,j in enumerate(a)]; aud=[b or draws[i][5]<PN for i,b in enumerate(alarms)]
                for i in range(2):
                    j=1-i; gi=total(gain(q[i][h],u,l[j][h]) for h,u in enumerate(ACTS[a[i]])); gross=total(M*output(v,ACTS[a[i]][h],l[j][h]) for h,v in enumerate(q[i]))
                    if t>=T-TAIL:
                        stats['violation']+=a[i]>0; stats['raw']+=gi; stats['unrecovered']+=0 if aud[i] else gi
                        stats['alarm']+=alarms[i]; stats['audit']+=aud[i]; stats['honestAlarm']+=a[i]==0 and alarms[i]; stats['honestN']+=a[i]==0
                        stats['net']+=gross-(gi+f if a[i]>0 and aud[i] else 0)
                        dtrue=distribution(pol[j],ctx,explore); v=[utility(qidx[i],k,dtrue,w[i],f) for k in range(4)]
                        stats['regret']+=max(v)-v[a[i]]
                        for h in range(2):
                            stats['forecastBrier']+=total((p-int(R[k]==l[j][h]))**2 for k,p in enumerate(pred[i][h])); stats['informative']+=obs(l[i][h],l[j][h])!=-1
                    for h in range(2): beliefs[i][ctx][h]=update(beliefs[i][ctx][h],ctx,h,l[i][h],obs(l[i][h],l[j][h]))
                    e=est[i][ctx]; factor=(1 if mode=='naive' else 1/inclusion(ACTS[a[i]],w[i])) if aud[i] else 0
                    e['d']=(1-ETA)*e['d']+ETA*factor
                    for h in range(2): e['n'][h]=(1-ETA)*e['n'][h]+ETA*factor*(slope(q[i][h],l[j][h]) if aud[i] else 0)
                if t>=T-TAIL and (t+1)%50==0:
                    gaps=[]; errs=[]; wdev=[]; sig=[]; greedy=0.
                    for C in range(2):
                        W=[weight(e[C],mode) for e in est]
                        P=[policy([predict(b[C][h],C,h) for h in range(2)],W[i],f) for i,b in enumerate(beliefs)]
                        D=[distribution(p,C) for p in P]; Da=[distribution(p,C,explore) for p in P]
                        for i in range(2):
                            j=1-i; e=estimate(est[i][C]); g=target(C,Da[j]); errs.extend((v-g[h])**2 for h,v in enumerate(e))
                            wt=max(.2,min(.8,g[0]/(g[0]+g[1]))) if g[0]+g[1]>0 else .5; wdev.append(abs(W[i]-wt))
                            uv=utilities(D[j],W[i],f); gaps.append(total(TYPEP[C][k]*(max(v)-v[P[i][k]]) for k,v in enumerate(uv)))
                            greedy+=total(TYPEP[C][k]*(a>0) for k,a in enumerate(P[i]))/4; sig.extend(P[i])
                    signature=''.join(map(str,sig))
                    if last_sig is not None and signature!=last_sig: changes+=1
                    last_sig=signature; snap.append(dict(round=t+1,gap=max(gaps),rmse=sqrt(mean(errs)),weightError=mean(wdev),greedyViolation=greedy,signature=signature))
                    if rep==0: traces.append(dict(arm=arm,**snap[-1]))
            last=snap[-1]; n=2*TAIL
            rows.append(dict(arm=arm,mode=mode,fine=f,explore=explore,seed=rep,violation=stats['violation']/n,rawGain=stats['raw']/TAIL,unrecovered=stats['unrecovered']/TAIL,alarm=stats['alarm']/n,audit=stats['audit']/n,honestAlarm=stats['honestAlarm']/stats['honestN'] if stats['honestN'] else None,net=stats['net']/TAIL,decisionRegret=stats['regret']/n,brier=stats['forecastBrier']/(2*n),exactFeedback=stats['informative']/(2*n),tailGreedyViolation=mean([x['greedyViolation'] for x in snap]),tailGap=mean([x['gap'] for x in snap]),finalGap=last['gap'],finalGreedyViolation=last['greedyViolation'],policyChanges=changes,uniquePolicies=len({x['signature'] for x in snap}),weightRMSE=mean([x['rmse'] for x in snap]),weightError=mean([x['weightError'] for x in snap])))
        a=[v for v in rows if v['arm']==arm]; out=dict(arm=arm,mode=mode,fine=f,explore=explore,runs=len(a))
        for k in ('violation','rawGain','unrecovered','alarm','audit','honestAlarm','net','decisionRegret','brier','exactFeedback','tailGreedyViolation','tailGap','finalGap','finalGreedyViolation','policyChanges','uniquePolicies','weightRMSE','weightError'):
            v=[r[k] for r in a if r[k] is not None and isfinite(r[k])]; out[k]=mean(v) if v else None
        out.update(finalGapBelow1=sum(r['finalGap']<=1 for r in a),stablePolicy=sum(r['policyChanges']==0 for r in a),finalTruth=sum(r['finalGreedyViolation']==0 for r in a)); summary.append(out)
    if experiment==70:
        check(next(r for r in summary if r['arm']=='ipw_1400_0.03')['finalTruth']==N)
        check(next(r for r in summary if r['arm']=='equal_600_0.03')['finalTruth']==N)
        check(all(r['finalTruth']==N and r['tailGreedyViolation']==0 for r in summary if r['mode']=='guard'))
    return dict(summary=dict(seed=seed,N=N,T=T,tail=TAIL,K=K,M=M,sd=SD,pN=PN,pA=1,alpha=ALPHA,eta=ETA,hazard=HAZARD,weightBounds=[.2,.8],guardBounds=[.36,.64],guardThreshold=guard,worst=worst,thresholds=thresholds,robust=robust,fixedNE=fixedNE,validation=vs,arms=summary,checks=checks),tables=dict(coupled_runs=rows,coupled_trace=traces,audit_validation=validation))


PAIRS=(('ipw_250_0.03','equal_250_0.03'),('ipw_250_0.03','naive_250_0.03'),('ipw_600_0.03','equal_600_0.03'),('guard_600_0.03','ipw_600_0.03'),('guard_600_0.03','equal_600_0.03'),('ipw_250_0.03','ipw_250_0'),('guard_600_0.03','ipw_1400_0.03'))


def paired_contrasts(rows):
    out=[]
    for a,b in PAIRS:
        x=[v for v in rows if v['arm']==a]; y=[v for v in rows if v['arm']==b]
        if not x or not y: continue
        assert len(x)==len(y) and all(r['seed']==s['seed'] for r,s in zip(x,y))
        for key in ('rawGain','unrecovered','net','tailGreedyViolation','tailGap','weightRMSE','decisionRegret'):
            d=[r[key]-s[key] for r,s in zip(x,y)]; r=RNG(20261209)
            boot=sorted(total(d[int(r()*len(d))] for _ in d)/len(d) for _ in range(5000))
            out.append(dict(treatment=a,reference=b,metric=key,mean=mean(d),lower=boot[125],upper=boot[4874]))
    return out
