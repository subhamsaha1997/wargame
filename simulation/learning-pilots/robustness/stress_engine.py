"""Python implementation of the finite-horizon fleet campaigns 71--78."""
from functools import lru_cache
from math import ceil, cos, floor, hypot, log, pi as PI, sqrt
from random_stream import RNG, argmax, mean, total
import numpy as np
from models import pmfs, private_baseline, PARAMS
from stress_monitor import Monitor, BroadMonitor

N = 10
SD = 5
ALPHA = .05/N
A = ((0,0),(5,0),(0,5),(5,5),(-5,0),(0,-5),(-5,-5),(5,-5),(-5,5))
GRID = tuple(range(0,275,5))
G = len(GRID)


def audit_selection(n, risk, order, tie, rho, low, frac, slots, mix, optional):
    coverage = (low+frac)/n
    uniform = sorted(range(n), key=lambda i: order[i])
    ranked = sorted(range(n), key=lambda i: (-risk[i], tie[i]))
    eligible = [i for i in ranked if not optional or risk[i]>=2]
    selected = set((uniform if mix<rho else eligible)[:slots])
    ranks = {i:j for j,i in enumerate(eligible)}
    prop = [rho*coverage+(1-rho)*((1-frac)*(ranks[i]<low)+frac*(ranks[i]<low+1) if i in ranks else 0) for i in range(n)]
    expected = rho*(low+frac)+(1-rho)*((1-frac)*min(low,len(eligible))+frac*min(low+1,len(eligible)))
    return selected,prop,expected


def export(q,l,s,k):
    return min(q,l,k*l/(l+s) if l+s>0 else 0)


@lru_cache(maxsize=None)
def gain(q,d,s,k,m):
    return m*(export(q,q+d,s,k)-export(q,q,s,k))


@lru_cache(maxsize=None)
def gain_bound(k,m):
    return total([max(gain(q,d,s,k,mt) for q in range(10,26,5) for s in range(45,271,5) for d in (-5,0,5)) for mt in m])


@lru_cache(maxsize=None)
def positive_matrix(q0,q1,d0,d1,K,M):
    a=np.array([gain(q0,d0,h,K,M[0]) for h in GRID]); b=np.array([gain(q1,d1,h,K,M[1]) for h in GRID]); return np.maximum(a[:,None]+b[None,:],0)

def clip(x,l,h):
    return max(l,min(h,x))


def arms_for(number):
    if number == 71:
        return [(p,'D0','stationary',50,b,1200) for b in (0,50) for p in ('truth','random','fixed','nash0','belief','q')]
    if number == 72:
        return [(p,'D2','stationary',h,h,1200) for h in (20,50,100) for p in ('belief','q','fixed')]
    if number == 73:
        return [('belief',d,'stationary',50,b,1200) for b in (25,50,100) for d in ('uniform','D0','D1','D2','D3')]
    if number == 74:
        return [('truth' if s=='nominal' else 'q' if s=='holdout' else 'belief',d,s,50,50,1200) for s in ('nominal','stationary','shift','noise','rare','holdout') for d in ('D0','D1','D2','D3')]
    if number == 75:
        return [('belief',d,'stationary',50,b,f) for f in (600,1200,2400) for b in (50,100,150) for d in ('D2','D3')]
    if number == 76:
        return [('belief',d,'stationary',50,100,1200) for d in ('uniform','D0','omnibus-risk','weighted-uniform','D1','D2','D3')]
    if number == 77:
        return [(p,'D0',s,50,50,1200) for p in ('fixed','belief','q','over','under') for s in ('stationary','defense-switch')]
    if number == 78:
        return [('truth' if s=='nominal' else 'belief',d,s,50,b,1200) for b in (25,50,100) for d in ('D0','D1','D2','D3','optional-omnibus','optional-economic') for s in ('nominal','stationary','shift','rare')]
    raise ValueError('invalid fleet experiment')


def episode(arm,rep,seed, nlearn=10, rivals="random", exactscore=False, equalexplore=False, known_uniform=False, weighted=False, noiseaware=False, persistent=False, frozen=False, supportshift=False, expanded=False, forgetting=1., monitor_forgetting=1.):
    policy,design,scenario,H,B,F = arm
    r=RNG(seed+(rep+1)*2654435761)
    budget=B; metrics=[0.0]*19; trace=[]; prev=[0]*N
    beliefs=[[[1/G]*G for _ in range(2)] for _ in range(N)]
    posterior=np.full((N,2,len(PARAMS)),1/len(PARAMS))
    hist=np.ones((N,2,G))/G
    diag=[]
    monitor=(BroadMonitor if design.startswith("q-broad") else Monitor)(design, weighted=weighted, expanded=expanded) if design.startswith("q-") else None
    weather_state=None
    Q=[[[0.0]*len(A) for _ in range(4)] for _ in range(N)]
    counts=[[[0]*len(A) for _ in range(4)] for _ in range(N)]
    prob=[[B/(N*H)]*len(A) for _ in range(N)]
    learned=[[1.,1.] for _ in range(N)]; den=[[1.,1.] for _ in range(N)]
    available=(0,1,2,3) if policy=='over' else (0,4,5,6) if policy=='under' else tuple(range(len(A)))
    def normal():
        return sqrt(-2*log(max(1e-15,r())))*cos(2*PI*r())
    for k in range(H):
        if monitor is not None: monitor.ll*=monitor_forgetting
        if forgetting<1:
            hist*=forgetting
        weather=[r(),r()]; u=[[r() for _ in range(5)] for _ in range(N)]
        noise=[[normal(),normal()] for _ in range(N)]; pace=r(); mix=r()
        order=[r() for _ in range(N)]; tie=[r() for _ in range(N)]
        defense='D2' if scenario=='defense-switch' and k>=H//2 else design
        changed=scenario=='shift' and k>=H//2; rare=scenario=='rare' and k==H//2
        K=175 if scenario=="censored" else 65 if rare else 90 if changed else 125
        M=(-15,55) if changed else (100,80) if rare else (50,-15)
        actualSD=10 if scenario=='noise' and k>=H//2 else SD
        if persistent:
            weather_state=weather if weather_state is None else [.85*a+.15*b for a,b in zip(weather_state,weather)]
            weather=[.9 if a>.5 else .1 for a in weather_state]
        q=[[10+5*(i%3)+5*(v[t]<.25+.5*weather[t]) for t in range(2)] for i,v in enumerate(u)]
        if supportshift and k>=H//2:
            q=[[x+5*int(u[i][t]<.12) for t,x in enumerate(v)] for i,v in enumerate(q)]
        hon=[total([v[t] for v in q]) for t in range(2)]
        target=min(3,budget/(H-k)); low=floor(target); frac=target-low; slots=low+(pace<frac); coverage=target/N
        optional=defense.startswith('optional-')
        loose=5*(abs(M[0])+abs(M[1])); gmax=gain_bound(K,M)
        assert gmax<=loose+1e-8
        need=gmax/(gmax+F)
        rho=clip(max(.1,(need+1e-6)/coverage) if coverage else 1,0,1) if defense=='D3' else 1 if defense in ('uniform','weighted-uniform') else .1
        cert=defense=='D3' and coverage*rho>need+1e-12
        weights=[]
        for i in range(N):
            a,b=[learned[i][t]/den[i][t] for t in range(2)]
            w=a/(a+b) if defense in ('D2','D3') else abs(M[0])/(abs(M[0])+abs(M[1]))
            weights.append(clip(w,.36 if defense=='D3' else .15,.64 if defense=='D3' else .85))
        st=[int(v[0]>=20)+2*int(v[1]>=20) for v in q]
        chosen=[]; forecasts={}; models={}
        localpol=[policy if i<nlearn else ("nash0" if scenario=="policy-switch" and k>=H//2 else rivals) for i in range(N)]
        for i,v in enumerate(q):
            pol=localpol[i]
            if pol in ('belief','empirical','bayes-private','bayes-public'):
                for t in range(2):
                    if pol.startswith('bayes'):
                        baseline=hon[t]-v[t] if pol=='bayes-public' else private_baseline(i,v[t])
                        pmat=pmfs(baseline); models[i,t]=pmat
                        p=posterior[i,t]@pmat
                    elif pol=='empirical': p=hist[i,t]/hist[i,t].sum()
                    else: p=np.asarray(beliefs[i][t])
                    forecasts[i,t]=p
            if pol=='truth': j=0
            elif pol=='random': j=int(u[i][2]*len(A))
            elif pol=='fixed': j=3
            elif pol=='nash0': j=7
            elif pol=='q': j=int(u[i][3]*len(A)) if u[i][2]<(.08 if equalexplore else .12) else argmax(Q[i][st[i]])
            elif u[i][2]<.08: j=available[int(u[i][3]*len(available))]
            else:
                eg=[[0.,0.,0.] for _ in range(2)]
                for t in range(2):
                    for h,p in enumerate(forecasts[i,t]):
                        if p:
                            eg[t][0]+=p*gain(v[t],-5,GRID[h],K,M[t]); eg[t][2]+=p*gain(v[t],5,GRID[h],K,M[t])
                scores=[]
                for idx,a in enumerate(A):
                    g=eg[0][a[0]//5+1]+eg[1][a[1]//5+1]
                    p_a=coverage if known_uniform and design=='uniform' else prob[i][idx]
                    positive=max(0,g)
                    if exactscore and idx:
                        positive=float(np.asarray(forecasts[i,0])@positive_matrix(v[0],v[1],a[0],a[1],K,M)@np.asarray(forecasts[i,1]))
                    scores.append(-float('inf') if idx not in available else 0. if idx==0 else g-p_a*(positive+F))
                j=argmax(scores)
            chosen.append(j)
        l=[[v[t]+A[chosen[i]][t] for t in range(2)] for i,v in enumerate(q)]
        totals=[total([v[t] for v in l]) for t in range(2)]
        xs=[[export(v[t],l[i][t],totals[t]-l[i][t],K) for t in range(2)] for i,v in enumerate(q)]
        truthful=[[export(x,x,hon[t]-x,K) for t,x in enumerate(v)] for v in q]
        gs=[total([gain(x,A[chosen[i]][t],totals[t]-l[i][t],K,M[t]) for t,x in enumerate(v)]) for i,v in enumerate(q)]
        alarms=[]; risk=[]
        for i in range(N):
            a,b=[(A[chosen[i]][t]+actualSD*noise[i][t])/SD for t in range(2)]; w=weights[i]; h=hypot(w,1-w)
            score=max(abs((w*a+(1-w)*b)/h),abs((w*a-(1-w)*b)/h))
            omnibus=defense in ('D0','uniform','omnibus-risk','optional-omnibus'); stat=a*a+b*b
            alarm=stat>-2*log(ALPHA) if omnibus else score>3.023341439739
            alarms.append(alarm); risk.append(int(alarm) if defense in ('D0','uniform') else sqrt(stat) if omnibus else score*(2 if alarm else 1))
        if monitor is not None:
            refs=[[q[i][t]-actualSD*noise[i][t] for t in range(2)] for i in range(N)]
            risk=monitor.score(l,refs,K,M, actualSD if noiseaware else SD)
            # Keep a common D0 alarm for all new monitor variants (audit score is separate).
            alarms=[sum(((l[i][t]-refs[i][t])/SD)**2 for t in range(2))>-2*log(ALPHA) for i in range(N)]
        selected,prop,expected=audit_selection(N,risk,order,tie,rho,low,frac,slots,mix,optional)
        if monitor is not None:
            qmae,brier=monitor.diagnostics(q,[j!=0 for j in chosen])
            monitor.observe(selected,{i:q[i] for i in selected},{i:gs[i] for i in selected},prop)
        else: qmae=brier=float("nan")
        budget-=len(selected)
        assert budget>=0 and slots<=3 and len(selected)<=slots
        assert abs(total(prop)-expected)<1e-8
        raw=unrec=net=viol=fa=honest=changes=over=under=mixed=compliant=ab=0.
        errors=[]; crps=[]; exact=[]; focalpay=[]; fviol=[]
        for i,j in enumerate(chosen):
            pol=localpol[i]
            audit=i in selected; v=j!=0; a=A[j]
            raw+=max(0,gs[i]); unrec+=0 if audit else max(0,gs[i]); viol+=v
            if not v: honest+=1; fa+=alarms[i]
            sanction=max(0,gs[i])+F if audit and v else 0
            net+=gs[i]-sanction; observed=total([M[t]*x for t,x in enumerate(xs[i])])-sanction
            if i==0: owner0=observed; owner0viol=int(v)
            pos=max(a)>0; neg=min(a)<0
            over+=pos and not neg; under+=neg and not pos; mixed+=pos and neg
            compliant+=audit and not v; ab+=prob[i][j]
            if k>0: changes+=j!=prev[i]
            if i<nlearn:
                focalpay.append(observed); fviol.append(int(v))
            if pol=='q':
                counts[i][st[i]][j]+=1
                Q[i][st[i]][j]+=(observed-Q[i][st[i]][j])/sqrt(counts[i][st[i]][j])
            prob[i][j]=.8*prob[i][j]+.2*audit
            for t in range(2):
                s=totals[t]-l[i][t]
                # The learner gets its award, not latent total. All fleet reports are positive.
                award=min(l[i][t],K*l[i][t]/totals[t]); censored=abs(award-l[i][t])<1e-9
                inferred=None if censored else int(round((K*l[i][t]/award-l[i][t])/5))*5
                assert censored==(totals[t]<=K) and (censored or inferred==s)
                # Exact likelihood collapses the posterior to a point mass.
                # Skip unused beliefs for fixed and action-value policies.
                if (i,t) in forecasts:
                    p=forecasts[i,t]; si=int(s)//5
                    errors.append(abs(float(p@np.asarray(GRID))-s))
                    crps.append(5*float(np.sum((np.cumsum(p)[:-1]-(np.arange(G-1)>=si))**2)))
                    exact.append(not censored)
                if pol.startswith('bayes') and not frozen:
                    pmat=models[i,t]
                    likelihood=pmat[:,np.asarray(GRID)<=K-l[i][t]].sum(axis=1) if censored else pmat[:,inferred//5]
                    post=np.maximum(posterior[i,t],1e-300)**forgetting*np.maximum(likelihood,1e-300)
                    posterior[i,t]=post/post.sum()
                if pol=='empirical' and not frozen:
                    if censored:
                        w=forecasts[i,t]*(np.asarray(GRID)<=K-l[i][t]); hist[i,t]+=w/w.sum()
                    else: hist[i,t,inferred//5]+=1
                if pol in ('belief','over','under') and not frozen:
                    if censored:
                        p=[(.98*v+.02/G)*(l[i][t]+GRID[h]<=K) for h,v in enumerate(beliefs[i][t])]
                        dp=total(p); assert dp>0
                        beliefs[i][t]=[v/dp for v in p]
                    else:
                        assert s in GRID
                        p=[0.]*G; p[inferred//5]=1.; beliefs[i][t]=p
                if audit:
                    assert prop[i]>0
                    c=abs(M[t])*K*s/(q[i][t]+s)**2 if q[i][t]+s>K else max(0,-M[t])
                    learned[i][t]=.9*learned[i][t]+.1*c/prop[i]; den[i][t]=.9*den[i][t]+.1/prop[i]
        unused=total([min(K,hon[t])-total([v[t] for v in xs]) for t in range(2)])
        distortion=.5*total([total([abs(x-truthful[i][t]) for t,x in enumerate(v)]) for i,v in enumerate(xs)])
        surplus=total([total([x*M[t] for t,x in enumerate(v)]) for v in xs])
        assert unused>=-1e-8 and all(0<=x<=q[i][t]+1e-9 for i,v in enumerate(xs) for t,x in enumerate(v))
        row=[raw,unrec,net,viol,len(selected),fa,honest,unused,distortion,surplus,changes,int(cert),over,under,mixed,compliant,ab,gmax,loose]
        metrics=[a+b for a,b in zip(metrics,row)]
        trace.append([unrec,viol,over,under,mixed,ab,len(selected)]); prev=chosen
        diag.append([np.mean(errors) if errors else float("nan"),np.mean(crps) if crps else float("nan"),np.mean(exact) if exact else float("nan"),sum(focalpay),np.mean(fviol),qmae,brier,unrec,raw,compliant,len(selected),viol,sum(focalpay)/nlearn,sum(exact),len(exact),owner0,owner0viol])
    assert design.startswith('optional-') or budget==0
    return metrics,trace,diag


def interval(x):
    m=mean(x); n=len(x); se=sqrt(total([(v-m)**2 for v in x])/(n-1)/n) if n>1 else 0
    return [m,m-1.96*se,m+1.96*se]


def campaign(number,runs=100,seed=20261210):
    if not isinstance(runs,int) or runs<1 or not 0<=seed<2**32: raise ValueError('invalid settings')
    arms=arms_for(number)
    for q in range(10,26,5):
        for s in range(45,271,5):
            for d in (-5,0,5):
                assert gain(q,5,s,125,50)>=gain(q,d,s,125,50)-1e-8
                assert gain(q,-5,s,125,-15)>=gain(q,d,s,125,-15)-1e-8
    summary=[]; losses_by_arm=[]
    for i,arm in enumerate(arms):
        policy,defense,scenario,H,B,F=arm
        m=[0.]*19; path_sum=[[0.]*7 for _ in range(H)]; losses=[]
        for rep in range(runs):
            metrics,path=episode(arm,rep,seed)
            m=[a+b for a,b in zip(m,metrics)]; losses.append(metrics[1])
            for k,row in enumerate(path):
                for j,v in enumerate(row): path_sum[k][j]+=v
        m=[v/runs for v in m]; losses_by_arm.append(losses); ordered=sorted(losses)
        path=[[k+1,v[0]/runs,*[v[j]/runs/N for j in range(1,6)],v[6]/runs] for k,v in enumerate(path_sum)]
        summary.append(dict(id=i,policy=policy,defense=defense,scenario=scenario,horizon=H,budget=B,fine=F,raw=m[0],unrecovered=m[1],net=m[2],violation=m[3]/(N*H),audits=m[4],falseAlarm=m[5]/m[6] if m[6] else None,honest=m[6],unused=m[7],distortion=m[8],surplus=m[9],changes=m[10],certificate=m[11]/H,over=m[12]/(N*H),under=m[13]/(N*H),mixed=m[14]/(N*H),compliantAudits=m[15],auditBel=m[16]/(N*H),bound=m[17]/H,loose=m[18]/H,interval=interval(ordered),p95=ordered[ceil(.95*runs)-1],path=path))
    contrasts=[]
    for i,a in enumerate(arms):
        j=next(j for j,b in enumerate(arms) if (b[0]==a[0] and b[2]=='stationary' if number==77 else b[2]==a[2]) and b[3:]==a[3:])
        contrasts.append(dict(id=i,reference=j,unrecovered=interval([x-y for x,y in zip(losses_by_arm[i],losses_by_arm[j])])))
    return dict(summary=summary,contrasts=contrasts)
