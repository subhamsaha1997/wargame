"""Matched information, monitoring and population controls for the nominal fleet."""
import argparse
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.special import ndtr, logsumexp
from scipy.stats import ncx2
from extended_learning import (A, ACTIONS, BASE, F, GRID, M, N, THETA,
                               ci, feedback_mask, gain_table, model, update_risk)

METHODS = ('track', 'empirical', 'prior', 'unconditioned', 'bayes', 'public')
POLICIES = ('uniform', 'D0', 'D2')
COLS = ('crps', 'mae', 'coverage90', 'width90', 'exact', 'pit', 'pit_sq',
        'violation', 'greedy_violation', 'raw', 'recovered', 'unrecovered',
        'settlement', 'operating', 'fines', 'unused', 'audits', 'focal_settlement',
        'focal_raw', 'focal_violation', 'focal_crps', 'regret', 'greedy_regret',
        'focal_regret', 'focal_greedy_regret')


@lru_cache(None)
def models():
    private = np.array([[model(i,h) for h in (0,1)] for i in range(N)])
    public = np.zeros((N,N,len(THETA),len(GRID)))
    for i in range(N):
        for j,(down,up) in enumerate(THETA):
            dist = np.array([1.])
            for _ in range(N-1):
                dist = np.convolve(dist,[down,1-down-up,up])
            for h in range(N):
                start = (BASE.sum()-BASE[i])//5+h-(N-1)
                public[i,h,j,start:start+len(dist)] = dist
    return private, private.mean(axis=1), public


class Predictor:
    def __init__(self, method, runs):
        self.method = method
        self.b = np.full((runs,N,2,len(GRID)),1/len(GRID))
        self.count = self.b.copy()
        self.logpost = np.full((runs,N,2,len(THETA)),-np.log(len(THETA)))

    def predict(self, high):
        private, unconditional, public = models()
        if self.method in ('bayes','prior'):
            self.laws=private; self.group=high
        elif self.method == 'unconditioned':
            self.laws=unconditional[:,None]; self.group=np.zeros_like(high)
        elif self.method == 'public':
            self.laws=public; self.group=high.sum(axis=1,keepdims=True)-high
        else:
            return self.b
        posterior=np.exp(self.logpost)
        for i in range(N):
            for h in range(self.laws.shape[1]):
                active=self.group[:,i]==h
                self.b[:,i][active]=posterior[:,i][active]@self.laws[i,h]
        return self.b

    def update(self, mask):
        if self.method in ('prior','frozen'):
            return
        if self.method in ('track','empirical'):
            mass = (.98*self.b+.02/len(GRID) if self.method=='track' else self.b)*mask
            mass /= mass.sum(axis=-1,keepdims=True)
            if self.method == 'track':
                self.b = np.where(mask.all(axis=-1,keepdims=True),self.b,mass)
            else:
                self.count += mass*(~mask.all(axis=-1,keepdims=True))
                self.b = self.count/self.count.sum(axis=-1,keepdims=True)
        else:
            likelihood=np.empty_like(self.logpost)
            for i in range(N):
                for h in range(self.laws.shape[1]):
                    active=self.group[:,i]==h
                    likelihood[:,i][active]=mask[:,i][active]@self.laws[i,h].T
            with np.errstate(divide='ignore'):
                self.logpost += np.log(likelihood)
            norm = logsumexp(self.logpost,axis=-1,keepdims=True)
            if not np.isfinite(norm).all():
                raise ValueError('feedback outside model support')
            self.logpost -= norm


def risk_score(deviation, noise, w, policy):
    r = deviation/5+noise
    if policy == 'D0':
        return (np.sum(r*r,axis=-1)>-2*np.log(.05/N)).astype(float)
    z = (w*np.abs(r[...,0])+(1-w)*np.abs(r[...,1]))/np.hypot(w,1-w)
    return z*(1+(z>3.023341439739))


def audit(policy, chosen, noise, w, uniform_order, tie, mix):
    """Exact one-audit specialization of fleet.audit_selection."""
    score = risk_score(ACTIONS[chosen],noise,w,policy)
    rank = np.lexsort((tie,-score),axis=1)[:,0]
    uniform = uniform_order.argmin(axis=1)
    rho = 1. if policy=='uniform' else .1
    selected = np.where(mix<rho,uniform,rank)
    audited = np.arange(N)[None,:]==selected[:,None]
    propensity = rho/N+(1-rho)*(np.arange(N)[None,:]==rank[:,None])
    return audited, propensity


def binary_probability(chosen):
    """Integrate independent Gaussian binary alarms and uniform ties exactly."""
    alarm = ncx2.sf(-2*np.log(.05/N),2,np.sum((ACTIONS/5)**2,axis=1))
    r = chosen.shape[0]
    out = np.empty((r,N,len(A)))
    for i in range(N):
        pmf = np.ones((r,1))
        for j in range(N):
            if i==j: continue
            p = alarm[chosen[:,j],None]
            pmf = np.pad(pmf*(1-p),((0,0),(0,1)))+np.pad(pmf*p,((0,0),(1,0)))
        ranked = alarm[None,:]*(pmf/(1+np.arange(N))).sum(axis=1,keepdims=True)+(1-alarm[None,:])*pmf[:,:1]/N
        out[:,i] = .01+.9*ranked
    return out


# With a common threshold, alarm enhancement is strictly increasing in the
# weighted score. Ranking therefore needs only the folded-normal sum law.
PATTERN = (np.abs(ACTIONS[:,0])//5)*2+np.abs(ACTIONS[:,1])//5


@lru_cache(None)
def folded_cdf(step=.02, weight_step=.01):
    """Quadrature CDF of weighted sums of two independent folded normals."""
    edge = np.arange(0,12+step/2,step)
    weights = np.arange(.15,.85+weight_step/2,weight_step)
    nodes, quad = np.polynomial.legendre.leggauss(160)
    # Integrate over first folded-normal variate, whose support above 12 is negligible.
    x = 6*(nodes+1)
    quad = 6*quad
    table = np.empty((len(weights),4,len(edge)))
    for j,w in enumerate(weights):
        a,b = np.array([w,1-w])/np.hypot(w,1-w)
        y = np.maximum((edge[:,None]-a*x)/b,0)
        for pat in range(4):
            m,n = divmod(pat,2)
            dens = (np.exp(-.5*(x-m)**2)+np.exp(-.5*(x+m)**2))/np.sqrt(2*np.pi)
            table[j,pat] = (ndtr(y-n)-ndtr(-y-n))@(quad*dens)
    table = np.maximum.accumulate(np.clip(table,0,1),axis=-1)
    table[...,0]=0; table[...,-1]=1
    return table


def weighted_probability(chosen,w,step=.02,weight_step=.01):
    """Numerical ranked inclusion by independent rival CDF products."""
    table = folded_cdf(step,weight_step)
    index = np.clip((w-.15)/weight_step,0,len(table)-1)
    lo = index.astype(int); hi = np.minimum(lo+1,len(table)-1)
    frac = (index-lo)[...,None,None]
    laws = table[lo]*(1-frac)+table[hi]*frac
    rows,owners = np.indices(chosen.shape)
    actual = laws[rows,owners,PATTERN[chosen]]
    out = np.empty(chosen.shape+(len(A),))
    for i in range(N):
        rivals = np.prod(np.concatenate((actual[:,:i],actual[:,i+1:]),axis=1),axis=1)
        mid = .5*(rivals[:,:-1]+rivals[:,1:])
        ranked = np.sum(np.diff(laws[:,i],axis=-1)*mid[:,None,:],axis=-1)
        out[:,i] = .01+.9*ranked[:,PATTERN]
    return out


def counterfactual_probability(policy,chosen,w,step=.02,weight_step=.01):
    if policy=='uniform': return np.full(chosen.shape+(len(A),),1/N)
    if policy=='D0': return binary_probability(chosen)
    return weighted_probability(chosen,w,step,weight_step)


def payoff_regret(gain, chosen, greedy, propensity):
    value = gain-propensity*(np.maximum(gain,0)+F)
    value[...,0]=0
    best = value.max(axis=-1)
    rr,ii = np.indices(chosen.shape)
    return best-value[rr,ii,chosen],best-value[rr,ii,greedy]


def campaign(runs,seed,H,K,method,policy,risk='ema',fixed=False,learners=10,
             opponents='random',oracle=False,corrected=False,focal_frozen=False):
    """Each arm has separate, identically seeded physical and decision streams."""
    cap,exp,noise_rng,audit_rng,pit_rng,pop_rng = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(6)]
    predictor = Predictor(method,runs)
    prob=np.full((runs,N,len(A)),.1); count=np.zeros_like(prob); hits=np.zeros_like(prob)
    u=np.ones((runs,N,2)); v=np.ones_like(u)
    rr,ii=np.indices((runs,N)); tt=np.arange(2)[None,None,:]
    # A fixed focal owner, with nested random competitor subsets per replicate.
    order=pop_rng.random((runs,N-1)).argsort(axis=1).argsort(axis=1)
    active=np.concatenate((np.ones((runs,1),bool),order<learners-1),axis=1)
    table=gain_table(K); paths=[]; snapshots=[]; pits=[]
    for k in range(H):
        weather=cap.random((runs,1,2))
        high=(cap.random((runs,N,2))<.25+.5*weather).astype(int)
        q=BASE[None,:,None]+5*high
        b=predictor.predict(high)
        if focal_frozen:
            b=b.copy(); b[:,0]=1/len(GRID)
        gs=table[tt,(q-10)//5]
        eg=np.einsum('ritas,rits->ria',gs,b)
        if corrected:
            from extended_learning import expected_positive
            pos=expected_positive(table,q,b,eg)
        else: pos=np.maximum(eg,0)
        score=eg-prob*(pos+F); score[:,:,0]=0
        greedy=(score>=score.max(axis=-1,keepdims=True)-1e-9).argmax(axis=-1)
        random=exp.integers(len(A),size=(runs,N)); explore=exp.random((runs,N))<.08
        chosen=np.where(explore,random,greedy)
        other=random if opponents=='random' else 0 if opponents=='truth' else 7
        chosen=random if fixed else np.where(active,chosen,other)
        reports=q+ACTIONS[chosen]; rival=reports.sum(axis=1,keepdims=True)-reports
        schedule=np.minimum(reports,K*reports/(reports+rival)); export=np.minimum(q,schedule)
        mask,exact=feedback_mask(reports,schedule,K)
        idx=rival//5
        assert np.all((idx>=0)&(idx<len(GRID))) and np.all(export.sum(axis=1)<=K+1e-8)
        gain=np.take_along_axis(gs,idx[:,:,:,None,None],axis=-1)[...,0].sum(axis=2)
        gross=np.maximum(0,gain[rr,ii,chosen])
        w=np.clip((u/v)[...,0]/(u/v).sum(axis=-1),.15,.85)
        noise=noise_rng.normal(size=(runs,N,2))
        audited,prop=audit(policy,chosen,noise,w,audit_rng.random((runs,N)),audit_rng.random((runs,N)),audit_rng.random(runs))
        assert np.all(audited.sum(axis=1)==1) and np.allclose(prop.sum(axis=1),1)
        recovered=gross*audited; fines=F*(chosen!=0)*audited
        operating=(export*np.array(M)).sum(axis=-1); settlement=operating-recovered-fines
        cdf=b.cumsum(axis=-1); crps=5*((cdf-(GRID>=rival[...,None]))**2).sum(axis=-1)
        mae=np.abs(b@GRID-rival); lo=(cdf>=.05).argmax(axis=-1)*5; hi=(cdf>=.95).argmax(axis=-1)*5
        mass=np.take_along_axis(b,idx[...,None],axis=-1)[...,0]
        pit=np.take_along_axis(cdf,idx[...,None],axis=-1)[...,0]-mass+pit_rng.random(idx.shape)*mass
        pits.append(np.clip(pit,0,1))
        regret=greedy_regret=np.zeros((runs,N))
        if policy=='uniform':
            regret,greedy_regret=payoff_regret(gain,chosen,greedy,np.full_like(gain,.1))
        elif oracle and (k+1)%10==0:
            snapshots.append((chosen.copy(),greedy.copy(),w.copy(),gain.copy()))
        unused=(np.minimum(K,q.sum(axis=1))-export.sum(axis=1)).sum(axis=1)
        paths.append(np.stack([crps.mean((1,2)),mae.mean((1,2)),((rival>=lo)&(rival<=hi)).mean((1,2)),(hi-lo).mean((1,2)),exact.mean((1,2)),pit.mean((1,2)),(pit**2).mean((1,2)),(chosen!=0).mean(1),(greedy!=0).mean(1),gross.sum(1),recovered.sum(1),(gross-recovered).sum(1),settlement.sum(1),operating.sum(1),fines.sum(1),unused,audited.sum(1),settlement[:,0],gross[:,0],chosen[:,0]!=0,crps[:,0].mean(1),regret.mean(1),greedy_regret.mean(1),regret[:,0],greedy_regret[:,0]],axis=-1))
        predictor.update(mask)
        update_risk(risk,prob,count,hits,(rr,ii,chosen),audited,.1)
        if policy=='D2':
            c=np.where(q+rival>K,np.abs(M)*K*rival/(q+rival)**2,np.maximum(0,-np.array(M)))
            u=np.where(audited[...,None],.9*u+.1*c/prop[...,None],u)
            v=np.where(audited[...,None],.9*v+.1/prop[...,None],v)
    path=np.stack(paths,axis=1); pit=np.stack(pits,axis=1)
    hist=np.stack([((pit>=j/10)&(pit<(j+1)/10 if j<9 else pit<=1)).mean((1,2,3)) for j in range(10)],axis=-1)
    # Targeted oracle is evaluated separately from the learning loop.
    diag=None
    if snapshots:
        values=[]; errors=[]
        for chosen,greedy,w,gain in snapshots:
            p=counterfactual_probability(policy,chosen,w)
            a,b=payoff_regret(gain,chosen,greedy,p)
            values.append(np.stack([a.mean(1),b.mean(1),a[:,0],b[:,0]],axis=-1))
            errors.append(np.abs(p[np.arange(runs)[:,None],np.arange(N)[None,:],chosen].sum(1)-1).max())
        samples=np.mean(values,axis=0)
        diag=dict(samples=samples.tolist(),summary={k:ci(samples[:,j]) for j,k in enumerate(('regret','greedy_regret','focal_regret','focal_greedy_regret'))},max_probability_sum_error=float(max(errors)),windows=len(snapshots))
    return path,hist,diag


def covariance_control(runs, seed, draws=200):
    """Focal capability (15,15), exogenous uniform rival deviations, equal weights.

    The controlled distribution is distinct from endogenous fleet histories.
    Average over both rival reports and audit noise (the latter analytically or
    by folded-score integration); use independent episodes for uncertainty.
    """
    rng=np.random.default_rng(np.random.SeedSequence([seed,95,1]))
    # P given high focal capability has density proportional to P.
    p=np.sqrt(.25**2+(.75**2-.25**2)*rng.random((runs,draws,1,2)))
    q=BASE[None,None,1:,None]+5*(rng.random((runs,draws,N-1,2))<p)
    other=rng.integers(len(A),size=(runs,draws,N-1))
    rival=(q+ACTIONS[other]).sum(axis=2)//5
    chosen=np.concatenate((np.zeros((runs,draws,1),int),other),axis=2).reshape(-1,N)
    probs={}
    for policy in ('D0','D2'):
        pieces=[]
        for j in range(0,len(chosen),100):
            z=chosen[j:j+100]; w=np.full(z.shape,.5)
            pieces.append(counterfactual_probability(policy,z,w)[:,0])
        probs[policy]=np.concatenate(pieces).reshape(runs,draws,len(A))
    result=[]
    for K in (125,175):
        g=gain_table(K)[:,1]
        gain=g[0][:,rival[...,0]].transpose(1,2,0)+g[1][:,rival[...,1]].transpose(1,2,0)
        positive=np.maximum(gain,0); eg=gain.mean(1); ep=positive.mean(1)
        for policy,audit_prob in probs.items():
            mean=audit_prob.mean(1)
            exact=eg-(audit_prob*(positive+F)).mean(1)
            plugin=eg-mean*(np.maximum(eg,0)+F)
            jensen=mean*(ep-np.maximum(eg,0)); covariance=(audit_prob*positive).mean(1)-mean*ep
            np.testing.assert_allclose(plugin-exact,jensen+covariance,atol=1e-9)
            for a in range(1,len(A)):
                result.append(dict(K=K,policy=policy,action=list(A[a]),summary={k:ci(x[:,a]) for k,x in [('audit_probability',mean),('jensen',jensen),('covariance',covariance),('plugin_error',plugin-exact)]}))
    return dict(runs=runs,draws=draws,seed=seed,results=result)


def configurations(number):
    if number==93:
        return [dict(K=K,method=m,policy='uniform',risk='known',fixed=True) for K in (100,125,150,175,200) for m in METHODS]
    if number==94:
        return [dict(K=K,method=m,policy=p) for K in (125,175) for p in POLICIES for m in ('track','empirical','bayes','public')]
    if number==95:
        return [dict(K=K,method=m,policy=p,oracle=True,corrected=c) for K in (125,175) for p in ('D0','D2') for m in ('track','empirical','bayes') for c in (False,True)]
    if number==96:
        return [dict(K=K,method=m,policy='uniform',risk='known',learners=1) for K in (125,175) for m in ('frozen','track','empirical','bayes')]+[dict(K=125,method='bayes',policy='uniform',risk='known',learners=n,opponents=o) for o in ('truth','random','strategic') for n in (1,3,5,7,10)]+[dict(K=125,method='bayes',policy='uniform',risk='known',learners=n,opponents=o,focal_frozen=True) for o in ('truth','random','strategic') for n in (1,3,5,7,10)]
    raise ValueError(number)


def main(number):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',type=int,default=100); parser.add_argument('--seed',type=int,default=20261212)
    parser.add_argument('--output',type=Path,required=True); parser.add_argument('--arm',type=int,action='append')
    parser.add_argument('--horizon',type=int,default=200)
    parser.add_argument('--checkpoint',type=Path,help='save each completed arm independently for resumable execution')
    args=parser.parse_args()
    if args.runs<2 or args.horizon<10: parser.error('need at least two episodes and ten windows')
    config=configurations(number); results=[]; data=['# arm window '+' '.join(COLS)]
    for i,c in enumerate(config):
        if args.arm is not None and i not in args.arm: continue
        checkpoint=args.checkpoint/f'{number}-{i:02d}.json' if args.checkpoint else None
        if checkpoint and checkpoint.exists():
            saved=json.loads(checkpoint.read_text())
            if saved['settings']!=[args.runs,args.seed,args.horizon,c]: raise ValueError('checkpoint settings mismatch')
            results.append(saved['arm']); data.extend(saved['data']); print(number,i,'checkpoint',flush=True); continue
        x,pit,diag=campaign(args.runs,args.seed,args.horizon,**c)
        samples=x.mean(1)
        if c['policy']!='uniform':
            # No uniform-risk surrogate is reported as targeted regret.
            samples[:,21:]=np.nan
        summary={k:ci(samples[:,j]) if np.isfinite(samples[:,j]).all() else None for j,k in enumerate(COLS)}
        summary['recovered_fraction']=ci(np.divide(samples[:,10],samples[:,9],out=np.zeros(args.runs),where=samples[:,9]>0))
        results.append(dict(arm=i,config=c,summary=summary,episode_samples={k:samples[:,j].tolist() for j,k in enumerate(COLS) if summary[k] is not None},pit_histogram=pit.tolist(),oracle=diag))
        arm_data=[]
        for k,row in enumerate(x.mean(0)):
            if c['policy']!='uniform': row[21:]=np.nan
            arm_data.append(' '.join(map(str,[i,k+1,*row])))
        arm_data.extend(['','']); data.extend(arm_data)
        if checkpoint:
            checkpoint.parent.mkdir(parents=True,exist_ok=True)
            tmp=checkpoint.with_suffix('.tmp'); tmp.write_text(json.dumps(dict(settings=[args.runs,args.seed,args.horizon,c],arm=results[-1],data=arm_data),allow_nan=False)); tmp.replace(checkpoint)
        print(number,i,c,{k:round(summary[k][0],4) for k in ('crps','violation','settlement','unrecovered')},flush=True)
    contrasts=[]
    for a in results:
        for b in results:
            if a['arm']>=b['arm']: continue
            keys=set(a['config'])|set(b['config'])
            if sum(a['config'].get(k,False)!=b['config'].get(k,False) for k in keys)!=1: continue
            metrics={k:ci(np.array(b['episode_samples'][k])-a['episode_samples'][k]) for k in a['episode_samples'] if k in b['episode_samples']}
            if a['oracle'] and b['oracle']:
                for j,k in enumerate(('regret','greedy_regret','focal_regret','focal_greedy_regret')):
                    metrics[k]=ci(np.array(b['oracle']['samples'])[:,j]-np.array(a['oracle']['samples'])[:,j])
            contrasts.append(dict(a=a['arm'],b=b['arm'],difference=metrics))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text('\n'.join(data)+'\n')
    args.output.with_suffix('.json').write_text(json.dumps(dict(experiment=number,runs=args.runs,seed=args.seed,horizon=args.horizon,columns=COLS,arms=results,contrasts=contrasts),indent=2,allow_nan=False)+'\n')
    if number==95 and args.arm is None:
        args.output.with_suffix('.covariance.json').write_text(json.dumps(covariance_control(args.runs,args.seed),indent=2,allow_nan=False)+'\n')
