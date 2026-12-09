"""Controlled multi-generator experiments 64, 65 and 67."""
from math import exp, sqrt
from random_stream import RNG, argmax, mean, phi, total

K, Q, M = 30, 20, 50
A = [20,25,30,35,40]
B = [10,15,20,25,30,35,40]
EPS = 1e-8
Z = 1.959963984540054


def output(l,s):
    return min(Q,l,K*l/(l+s))


def exact_gain(l,s):
    return M*(output(l,s)-output(Q,s))


def stage(actions,fee,overflow):
    return [[M*output(l,s)-fee*max(l-Q,0)-overflow*max(l+s-K,0)/2 for s in actions] for l in actions]


def enumerate_game(a,U):
    n=len(a); br=[argmax([r[j] for r in U],1e-10) for j in range(n)]
    ne=[]; joint=-float('inf'); profiles=[]
    for i in range(n):
        for j in range(n):
            if U[i][j]>=U[br[j]][j]-EPS and U[j][i]>=U[br[i]][i]-EPS: ne.append([a[i],a[j]])
            v=U[i][j]+U[j][i]
            if v>joint+EPS: joint=v; profiles=[]
            if abs(v-joint)<EPS: profiles.append([a[i],a[j]])
    return dict(actions=a,payoffs=U,br=[a[i] for i in br],ne=ne,joint=joint,jointProfiles=profiles)


def cycle(f,s):
    seen={}; path=[]
    while s not in seen:
        seen[s]=len(path); path.append(s); s=f(s)
    return path,path[seen[s]:]


def run(experiment,N=100,seed=20261208):
    UA=stage(A,12,0); UB=stage(B,0,100)
    games=dict(free=enumerate_game(A,stage(A,0,0)),charge=enumerate_game(A,UA),congestion=enumerate_game(B,UB))
    summary=dict(seed=seed,parameters=dict(K=K,q=Q,M=M,A=A,B=B,reportCharge=12,overflowCharge=100,alphaOwner=.025,referenceSD=5,fine=600)); tables={}
    if experiment==64:
        n=len(B); br=[argmax([row[j] for row in UB],1e-10) for j in range(n)]
        def sync(s): return br[s%n]*n+br[s//n]
        def seq(s):
            i=br[s%n]; return i*n+br[i]
        rows=[]
        for s in range(n*n):
            for method,f in [('simultaneous',sync),('sequential',seq)]:
                path,c=cycle(f,s)
                rows.append(dict(method=method,initial_i=B[s//n],initial_j=B[s%n],period=len(c),transient=len(path)-len(c),cycle='|'.join(f'{B[v//n]}:{B[v%n]}' for v in c)))
        bs={}
        for m in ('simultaneous','sequential'):
            r=[v for v in rows if v['method']==m]; bs[m]=dict(fixed=sum(v['period']==1 for v in r),cycling=sum(v['period']>1 for v in r),maxPeriod=max(v['period'] for v in r))
        assert games['charge']['ne']==[[30,30]] and len(games['congestion']['ne'])==3 and len(cycle(sync,2*n+2)[1])==2
        summary.update(games=games,brSummary=bs); tables['best_response']=rows
    elif experiment==65:
        def obs(l,s): return s if l+s>K else -1
        H=((.9,.1),(.1,.9)); R=(10,20); prior=.95; train=2000; rows=[]
        def eu(l,p):
            j=B.index(l); return (1-p)*UB[j][0]+p*UB[j][2]
        true_opt=max(eu(l,.1) for l in B); gaps={l:true_opt-eu(l,.1) for l in B}
        for explore in (0,.02,.1):
            for rep in range(N):
                r=RNG(seed+rep*1009); b=prior; reg=tail=inform=0; first=-1
                for t in range(train):
                    p=.1+.8*b; l=B[argmax([eu(a,p) for a in B],1e-10)]
                    e=r(); draw=r(); s=10 if r()<.9 else 20
                    if e<explore: l=B[int(draw*len(B))]
                    y=obs(l,s); L=[total(v for j,v in enumerate(h) if obs(l,R[j])==y) for h in H]
                    if abs(L[0]-L[1])>EPS: inform+=1
                    a=b*L[1]; d=(1-b)*L[0]+a; b=a/d
                    if b<.05 and first==-1: first=t+1
                    gap=gaps[l]; reg+=gap
                    if t>=train-200: tail+=gap
                final=B[argmax([eu(l,.1+.8*b) for l in B],1e-10)]
                rows.append(dict(exploration=explore,seed=rep,posterior_wrong=b,informative=inform,first_correct=first,mean_regret=reg/train,last200_regret=tail/200,final_action=final,final_policy_regret=gaps[final]))
        out=[]
        for e in (0,.02,.1):
            r=[v for v in rows if v['exploration']==e]
            out.append(dict(exploration=e,runs=len(r),correct=sum(v['posterior_wrong']<.05 for v in r),meanWrong=mean([v['posterior_wrong'] for v in r]),meanInformative=mean([v['informative'] for v in r]),meanRegret=mean([v['mean_regret'] for v in r]),tailRegret=mean([v['last200_regret'] for v in r]),finalPolicyRegret=mean([v['final_policy_regret'] for v in r])))
        assert out[0]['meanInformative']==0 and abs(out[0]['meanWrong']-.95)<1e-9
        summary['learning']=dict(trueOpt=true_opt,summary=out); tables['censored_learning']=rows
    elif experiment==67:
        P=[[20,20],[20,30],[30,20],[30,30]]; F=600; rows=[]; matrices={}
        for mode in ('both_hours','missing_hour'):
            def metrics(a,b):
                l,s=P[a],P[b]; g=total(exact_gain(li,s[t]) for t,li in enumerate(l)); gross=total(M*output(li,s[t]) for t,li in enumerate(l)); u=[li-Q for li in l]
                beta=phi(((u[0]+u[1])/(5*sqrt(2)) if mode=='both_hours' else u[0]/5)-Z)
                return dict(gain=g,gross=gross,beta=beta,net=gross-(beta*(g+F) if a else 0),unrecovered=(1-beta)*g)
            met=[[metrics(a,b) for b in range(4)] for a in range(4)]
            U=[[v['net'] for v in row] for row in met]
            en=enumerate_game(list(range(4)),U)
            matrices[mode]=dict(profiles=P,**en,maxViolationUtility=max(U[i][j]-U[0][j] for i in range(1,4) for j in range(4)))
            for rep in range(N):
                r=RNG(seed+rep*1009+5521); q=[[0.]*4 for _ in range(2)]; cnt=[[0]*4 for _ in range(2)]; steps=30000
                for t in range(steps):
                    e=.03+.97*exp(-t/(steps/5)); a=int(r()*4) if r()<e else argmax(q[0],1e-10); b=int(r()*4) if r()<e else argmax(q[1],1e-10)
                    ma,mb=met[a][b],met[b][a]
                    ra=ma['gross']-(ma['gain']+F if r()<ma['beta'] and a else 0)
                    rb=mb['gross']-(mb['gain']+F if r()<mb['beta'] and b else 0)
                    cnt[0][a]+=1; cnt[1][b]+=1
                    q[0][a]+=(1/cnt[0][a]**.65)*(ra-q[0][a]); q[1][b]+=(1/cnt[1][b]**.65)*(rb-q[1][b])
                a=argmax(q[0],1e-10); b=argmax(q[1],1e-10); ma,mb=met[a][b],met[b][a]
                rows.append(dict(mode=mode,seed=rep,profile_i=a,profile_j=b,truthful_owners=int(a==0)+int(b==0),second_hour_overstaters=int(P[a][1]>Q)+int(P[b][1]>Q),mean_alarm=(ma['beta']+mb['beta'])/2,raw_gain=ma['gain']+mb['gain'],unrecovered=ma['unrecovered']+mb['unrecovered'],gap=max(max(r[b] for r in U)-U[a][b],max(r[a] for r in U)-U[b][a])))
        out=[]
        for mode in ('both_hours','missing_hour'):
            r=[v for v in rows if v['mode']==mode]
            out.append(dict(mode=mode,runs=len(r),bothTruth=sum(v['truthful_owners']==2 for v in r),bothSecond=sum(v['second_hour_overstaters']==2 for v in r),meanRawGain=mean([v['raw_gain'] for v in r]),meanUnrecovered=mean([v['unrecovered'] for v in r]),meanAlarm=mean([v['mean_alarm'] for v in r]),meanGap=mean([v['gap'] for v in r])))
        req=[dict(report=l,rival=s,required=exact_gain(l,s)*(1/phi((l-Q)/5-Z)-1)) for s in A for l in A[1:]]
        fine=max(req,key=lambda v:v['required']); env=18.75*5*6.43259093182
        assert matrices['both_hours']['maxViolationUtility']<0<matrices['missing_hour']['maxViolationUtility'] and fine['required']<=env
        summary['monitor']=dict(matrices=matrices,summary=out); summary['fine']=dict(discrete=fine,continuousEnvelope=env); tables['monitor_learning']=rows
    else: raise ValueError('invalid controlled experiment')
    return dict(summary=summary,tables=tables)
