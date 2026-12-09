"""Chronological five-farm replay; all strategic reports, references and audits are simulated."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / 'results/historical/five-farm-input.csv'
SHA256 = '32307a001b8fd502b1f23eaeb369143630e3f501fff5b4a6d822c4f59aae36bb'
PIN = '2c542f3d733c2d76a79e57013b801dced9c2a47c'
N, H, K, SD = 5, 240, 156.95, 5.
A = np.array([(0,0),(5,0),(0,5),(5,5),(-5,0),(0,-5),(-5,-5),(5,-5),(-5,5)])
GRID = np.arange(0., 605., 5.)  # broad fixed approximation, not a fitted capacity limit
POLICIES = ('truth','random','fixed','nash0','belief','q')
DESIGNS = ('uniform','D0','omnibus-risk','D1','D2','D3')
FIELDS = ('raw','exposure','violations','audits','alarms','truthful','unused','distortion','settlement','net','certified')


def load(path=INPUT):
    path = Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Expected the pinned five-farm input snapshot')
    a = np.loadtxt(path, delimiter=',', skiprows=1, usecols=range(2,8))
    if a.shape != (480,6) or not np.isfinite(a).all() or (a[:,1:] < 0).any():
        raise ValueError('Invalid complete chronological data')
    return a[:,1:].reshape(H,2,N).transpose(0,2,1), a[:,0].reshape(H,2)


def export(q,l,s):
    return np.minimum(np.minimum(q,l), np.divide(K*l,l+s,out=np.zeros_like(l+s),where=l+s>0))


def arms(number):
    if number == 82:
        return [(p,'D0',b,1200) for b in (0,120) for p in POLICIES] + [(p,'D2',120,1200) for p in ('belief','q')]
    if number == 83:
        return [('belief',d,b,1200) for b in (60,120,240) for d in DESIGNS[:-1]]
    if number == 84:
        return [('belief',d,b,f) for b in (60,120,240) for f in (600,1200,2400) for d in ('D2','D3')]
    raise ValueError(number)


def tape(runs,seed):
    # Draw once, reuse across every arm; separate channels for exploration and auditing.
    r = np.random.default_rng(seed)
    return (r.random((H,runs,N)),r.random((H,runs,N)),r.normal(size=(H,runs,N,2)),
            r.random((H,runs)),r.random((H,runs)),r.random((H,runs,N)),r.random((H,runs,N)))


def simulate(qdata,prices,arm,random):
    policy,design,B,F = arm
    explore,choose,noise,pace,mix,order,tie = random
    R = explore.shape[1]; ri = np.arange(R)[:,None]; ii = np.arange(N)[None,:]
    budget = np.full(R,B,dtype=int)
    belief = np.full((R,N,2,len(GRID)),1/len(GRID))
    Q = np.zeros((R,N,16,9)); count = np.zeros_like(Q)
    prob = np.full((R,N,9),B/(H*N)); num = np.ones((R,N,2)); den = num.copy()
    metrics = np.zeros((R,len(FIELDS))); daily = np.zeros((R,20,len(FIELDS)))
    alpha = .05/N; threshold = norm.isf(alpha/4)
    for k,(q,M) in enumerate(zip(qdata,prices)):
        # All weights, quota and floor are predictable. No current rival availability is used by an agent.
        target = np.minimum(3,budget/(H-k)); low = np.floor(target).astype(int); frac = target-low
        slots = low+(pace[k]<frac); coverage = target/N
        bound = 5*np.abs(M).sum()  # Lipschitz bound, valid even if capability is zero
        need = bound/(bound+F)
        rho = np.clip(np.maximum(.1,np.divide(need+1e-6,coverage,out=np.ones_like(coverage),where=coverage>0)),0,1) if design=='D3' else np.full(R,1. if design=='uniform' else .1)
        cert = (coverage*rho>need) if design=='D3' else np.zeros(R,dtype=bool)
        c = num/den
        w = c[:,:,0]/c.sum(axis=2) if design in ('D2','D3') else np.full((R,N),abs(M[0])/np.abs(M).sum() if np.abs(M).sum() else .5)
        w = np.clip(w,.36 if design=='D3' else .15,.64 if design=='D3' else .85)
        feasible = ((q[:,None,:]+A[None,:,:])>=0).all(axis=2)
        # Sample uniformly among feasible actions (truth always available).
        rank = np.floor(choose[k]*feasible.sum(axis=1)).astype(int)
        random_action = (np.cumsum(feasible,axis=1)[None,:,:]<=rank[:,:,None]).sum(axis=2)
        ctx = (q[:,0]>=20).astype(int)+2*(q[:,1]>=20)+4*int(M[0]<0)+8*int(M[1]<0)
        if policy=='truth': j = np.zeros((R,N),dtype=int)
        elif policy=='random': j = random_action
        elif policy=='fixed': j = np.full((R,N),3)
        elif policy=='nash0':
            a = np.where(M[None,:]>0,5,np.where((M[None,:]<0)&(q>=5),-5,0))
            j = np.broadcast_to((a[:,None,:]==A).all(axis=2).argmax(axis=1),(R,N))
        elif policy=='q':
            scores = np.where(feasible,Q[ri,ii,ctx],-np.inf)
            j = np.where(explore[k]<.12,random_action,scores.argmax(axis=2))
        elif policy=='belief':
            # Exact observations are projected onto adjacent grid nodes by linear interpolation.
            # A 2% uniform prior refresh precedes censored conditioning, as in the synthetic learner.
            qs = q[:,:,None]; sgrid = GRID[None,None,:]
            base = export(qs,qs,sgrid)
            e = np.stack([np.sum(belief*(M[None,:,None]*(export(qs,qs+d,sgrid)-base))[None,:,:,:],axis=3) for d in (-5,0,5)],axis=3)
            g = e[:,:,0,A[:,0]//5+1]+e[:,:,1,A[:,1]//5+1]
            scores = g-prob*(np.maximum(g,0)+F); scores[:,:,0]=0
            j = np.where(explore[k]<.08,random_action,np.where(feasible,scores,-np.inf).argmax(axis=2))
        else: raise ValueError(policy)
        assert feasible[ii,j].all()
        d = A[j]; l = q+d; tot = l.sum(axis=1); s = tot[:,None,:]-l
        x = export(q,l,s); truth_same = export(q,np.broadcast_to(q,l.shape),s)
        gain = ((x-truth_same)*M).sum(axis=2); positive = np.maximum(gain,0)
        assert np.max(positive)<=bound+1e-8
        assert (x>=-1e-9).all() and (x<=q+1e-9).all() and (x.sum(axis=1)<=K+1e-9).all()
        # Owner-level alpha is scaled to the five-owner fleet; same familywise bound as the synthetic model.
        z = (d+SD*noise[k])/SD; omni = np.sum(z*z,axis=2)
        score = np.maximum(abs(w*z[:,:,0]+(1-w)*z[:,:,1]),abs(w*z[:,:,0]-(1-w)*z[:,:,1]))/np.hypot(w,1-w)
        if design in ('D0','uniform','omnibus-risk'):
            alarm = omni > -2*np.log(alpha)
            risk = alarm.astype(float) if design in ('D0','uniform') else np.sqrt(omni)
        else:
            alarm = score>threshold; risk = score*(1+alarm)
        ranked = np.lexsort((tie[k],-risk),axis=1).argsort(axis=1)
        uniform = order[k].argsort(axis=1).argsort(axis=1)
        audit = np.where((mix[k]<rho)[:,None],uniform,ranked)<slots[:,None]
        inc = rho[:,None]*coverage[:,None]+(1-rho[:,None])*((1-frac[:,None])*(ranked<low[:,None])+frac[:,None]*(ranked<low[:,None]+1))
        assert np.allclose(inc.sum(axis=1),target) and (inc[audit]>0).all()
        budget -= audit.sum(axis=1); assert (budget>=0).all() and (audit.sum(axis=1)==slots).all()
        violation = j!=0; sanction = audit*violation*(positive+F); observed = (x*M).sum(axis=2)-sanction
        if policy=='q':
            count[ri,ii,ctx,j]+=1
            Q[ri,ii,ctx,j]+=(observed-Q[ri,ii,ctx,j])/np.sqrt(count[ri,ii,ctx,j])
        prob[ri,ii,j]=.8*prob[ri,ii,j]+.2*audit
        if policy=='belief':
            # Infer rival sum from own positive curtailed award, not from privileged rival reports.
            accepted = np.minimum(l,np.divide(K*l,tot[:,None,:],out=np.zeros_like(l),where=tot[:,None,:]>0))
            informative = (accepted>0)&(accepted<l-1e-10)
            inferred = np.divide(K*l,accepted,out=np.zeros_like(l),where=informative)-l
            assert np.allclose(inferred[informative],s[informative])
            assert np.max(s)<=GRID[-1]
            # Zero report supplies no information. Positive full award censors the grid.
            censored = (l>0)&~informative
            p = (.98*belief+.02/len(GRID))*(GRID[None,None,None,:]+l[:,:,:,None]<=K+1e-10)
            denom = p.sum(axis=3,keepdims=True)
            assert (denom[:,:,:,0][censored]>0).all()
            p = np.divide(p,denom,out=np.zeros_like(p),where=denom>0)
            lo = np.clip(np.floor(inferred/5).astype(int),0,len(GRID)-2); frac_s = np.clip(inferred/5-lo,0,1)
            exact = (GRID[None,None,None,:]==5*lo[:,:,:,None])*(1-frac_s[:,:,:,None])+(GRID[None,None,None,:]==5*(lo[:,:,:,None]+1))*frac_s[:,:,:,None]
            belief = np.where(informative[:,:,:,None],exact,np.where(censored[:,:,:,None],p,belief))
            assert np.allclose(belief.sum(axis=3),1)
        # Verified label uses actual rival reports only after selection.
        total_q = q+s
        fac = np.divide(K*s,total_q**2,out=np.zeros_like(s),where=total_q>0)
        label = np.where(q>0,np.where(total_q>K,abs(M)*fac,np.maximum(-M,0)),0)
        inv = np.divide(1.,inc,out=np.zeros_like(inc),where=inc>0)[:,:,None]
        num = np.where(audit[:,:,None],.9*num+.1*label*inv,num)
        den = np.where(audit[:,:,None],.9*den+.1*inv,den)
        true_x = export(q,q,q.sum(axis=0)-q)
        row = np.column_stack((positive.sum(axis=1),(positive*~audit).sum(axis=1),violation.sum(axis=1),audit.sum(axis=1),
            (alarm*~violation).sum(axis=1),(~violation).sum(axis=1),np.minimum(K,q.sum(axis=0)).sum()-x.sum(axis=(1,2)),
            .5*abs(x-true_x).sum(axis=(1,2)),(x*M).sum(axis=(1,2)),(gain-sanction).sum(axis=1),cert))
        assert (row[:,6]>=-1e-8).all() and (row[:,1]<=row[:,0]+1e-8).all()
        metrics += row; daily[:,k//12]+=row
    assert (budget==0).all()
    return metrics,daily


def interval(x):
    m=float(np.mean(x)); se=float(np.std(x,ddof=1)/np.sqrt(len(x))) if len(x)>1 else 0.
    return [m,m-1.96*se,m+1.96*se]


def characterize(q,p):
    # Evaluate maximum unilateral +/-5 MW gain against truthful rivals, not observed misconduct.
    s=q.sum(axis=1,keepdims=True)-q; base=export(q,q,s)
    over=np.maximum((export(q,q+5,s)-base)*p[:,None,:],0)
    under=np.maximum((export(q,np.maximum(q-5,0),s)-base)*p[:,None,:],0)*(q>=5)
    total=q.sum(axis=1); counts=dict(hours=480,negative_hours=int((p<0).sum()),congested_hours=int((total>K).sum()),
        positive_over_owner_hours=int((over>1e-9).sum()),positive_under_owner_hours=int((under>1e-9).sum()),price_min=float(p.min()),price_max=float(p.max()))
    rows=np.column_stack((np.arange(480),p.ravel(),total.ravel(),q.transpose(0,2,1).reshape(480,N),
        (over-under).transpose(0,2,1).reshape(480,N)))
    return counts,rows


def run(number,name,runs,seed,output):
    q,p=load(); output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    stats,operating=characterize(q,p)
    payload=dict(experiment=number,runs=runs,seed=seed,source_commit=PIN,input_sha256=SHA256,operating=stats)
    if number==81:
        np.savetxt(output,operating,fmt='%.10g',header='hour price total_capability wind1 wind2 wind3 wind4 wind5 signed_gain1 signed_gain2 signed_gain3 signed_gain4 signed_gain5')
    else:
        random=tape(runs,seed); summary=[]; dat=[]; paths=[]; losses=[]
        for i,arm in enumerate(arms(number)):
            m,d=simulate(q,p,arm,random); avg=m.mean(axis=0); policy,design,B,F=arm
            row=dict(id=i,policy=policy,design=design,budget=B,fine=F,**dict(zip(FIELDS,map(float,avg))))
            row.update(violation=float(avg[2]/(N*H)),false_alarm=float(avg[4]/avg[5]) if avg[5] else None,
                certificate=float(avg[10]/H),exposure_ci=interval(m[:,1]),p95=float(np.quantile(m[:,1],.95)))
            summary.append(row); losses.append(m[:,1]); dat.append([i,avg[1],avg[0],row['violation'],avg[3],row['false_alarm'] if row['false_alarm'] is not None else np.nan,avg[6],row['certificate'],B,F,DESIGNS.index(design),POLICIES.index(policy)])
            for day,a in enumerate(d.mean(axis=0),1): paths.append([i,day,a[1],a[2]/(12*N),a[3],a[6],a[10]/12])
        contrasts=[]
        for i,a in enumerate(arms(number)):
            p0,d0,B,F=a; ref=next((j for j,b in enumerate(arms(number)) if b==(p0,'D0' if number==83 else 'D2',B,F)),None)
            if ref is not None: contrasts.append(dict(id=i,reference=ref,exposure_difference=interval(losses[i]-losses[ref])))
        payload.update(summary=summary,contrasts=contrasts)
        with output.open('w') as f:
            f.write('# id exposure raw violation audits false_alarm unused certificate budget fine design_id policy_id\n'); np.savetxt(f,dat,fmt='%.10g')
            f.write('\n\n# id day exposure violation audits unused certificate\n'); np.savetxt(f,paths,fmt='%.10g')
    output.with_suffix('.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    print(output,flush=True)


def main(number,name):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--runs',type=int,default=100); p.add_argument('--seed',type=int,default=20261210)
    p.add_argument('--output',type=Path,default=ROOT/'results'/f'{number}-{name}.dat'); a=p.parse_args()
    if a.runs<1 or not 0<=a.seed<2**32: p.error('positive runs and uint32 seed required')
    run(number,name,a.runs,a.seed,a.output)
