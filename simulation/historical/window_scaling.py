"""Simultaneous historical reporting at arbitrary daily-dividing window sizes.
No within-window feedback; all arms replay the same pinned 480 hours.
"""
import argparse
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.stats import chi2, norm
from historical_fleet import load, export, ROOT, N, K, SD, GRID, PIN, SHA256, interval

TS = (2,4,6,8,12,24)
DESIGNS = ('uniform','D0','omnibus-risk','D1','D2','D3')
POLICIES = ('truth','fixed','nash0','belief','q')
FIELDS = ('raw','exposure','window_violations','hour_violations','audits','false_alarms','truthful_windows','unused','net','certified','mixed_windows')
DEVS = np.array([0,5,-5])  # tie preference: truth, over, under


def bins(T):
    return np.ceil(4*np.arange(T+1)/T).astype(int)


def best_count(g, feasible, prob, fine):
    """Exact maximizer of the count-bin audit surrogate, not of the full game.
    g shape (...,T,3), with truthful gain zero. prob shape (...,5).
    """
    T = g.shape[-2]
    nonzero = np.where(feasible[...,1:],g[...,1:],-np.inf)
    nz = nonzero.argmax(axis=-1)+1
    v = nonzero.max(axis=-1)
    order = np.argsort(-v,axis=-1,kind='stable')
    top = np.take_along_axis(v,order,axis=-1)
    total = np.concatenate([np.zeros_like(top[...,:1]),np.cumsum(top,axis=-1)],axis=-1)
    p = prob[...,bins(T)]
    val = total-p*(np.maximum(total,0)+fine)
    val[...,0] = 0
    count = val.argmax(axis=-1)
    rank = np.argsort(order,axis=-1)
    j = np.where(rank<count[...,None],nz,0)
    return j,np.take_along_axis(val,count[...,None],axis=-1)[...,0]


def exact_check(seed=20261210):
    rng=np.random.default_rng(seed); out=[]
    for T in (2,4,6,8):
        a=np.array(list(itertools.product(range(3),repeat=T)))
        gaps=[]
        for _ in range(100):
            g=rng.normal(0,100,(T,3)); g[:,0]=0
            feasible=np.ones((T,3),bool); feasible[:,2]=rng.random(T)>.25
            p=rng.random(5); F=float(rng.choice([600,1200,2400]))
            j,v=best_count(g,feasible,p,F)
            ok=feasible[np.arange(T),a].all(axis=1)
            gain=g[np.arange(T),a].sum(axis=1); count=(a!=0).sum(axis=1)
            prob=p[bins(T)[count]]; score=gain-prob*(np.maximum(gain,0)+F); score[count==0]=0
            exact=score[ok].max(); gaps.append(float(abs(exact-v)))
            assert feasible[np.arange(T),j].all() and abs(exact-v)<1e-9
        out.append(dict(T=T,profiles=3**T,checks=100,max_gap=max(gaps)))
    return out


def tape(runs,seed):
    # Common hourly random tapes across every T and policy; boundary draws use first hour.
    r=np.random.default_rng(seed)
    return dict(explore=r.random((480,runs,N)),action=r.random((480,runs,N)),noise=r.normal(size=(480,runs,N)),pace=r.random((480,runs)),mix=r.random((480,runs)),order=r.random((480,runs,N)),tie=r.random((480,runs,N)))


def windows(T):
    q,p=load(); return q.transpose(0,2,1).reshape(480,N).reshape(-1,T,N).transpose(0,2,1),p.reshape(-1,T)


def simulate(T,policy,design,coverage,fine,random):
    qdata,prices=windows(T); H=len(prices); R=random['pace'].shape[1]
    B=int(round(coverage*N*H)); budget=np.full(R,B,dtype=int)
    ri=np.arange(R)[:,None,None]; ii=np.arange(N)[None,:,None]
    # Hour-of-day marginal histories and predictable economic labels, updated only after the window.
    belief=np.full((R,N,24,len(GRID)),1/len(GRID)); num=np.ones((R,N,24)); den=num.copy()
    prob=np.full((R,N,5),coverage)
    # Factored Q: local capacity/price-sign context; observed settlement minus allocated sanction.
    Q=np.zeros((R,N,24,4,3)); count=np.zeros_like(Q)
    metrics=np.zeros((R,len(FIELDS))); daily=np.zeros((R,20,len(FIELDS)))
    threshold=norm.isf(.05/(N*4)); omni_threshold=chi2.isf(.05/N,T)
    for k,(q,M) in enumerate(zip(qdata,prices)):
        start=k*T; h=np.arange(start,start+T)%24; hh=h[None,None,:]
        target=np.minimum(3,budget/(H-k)); low=np.floor(target).astype(int); frac=target-low
        slots=low+(random['pace'][start]<frac); cov=target/N
        bound=5*np.abs(M).sum(); need=bound/(bound+fine)
        rho=np.clip(np.maximum(.1,np.divide(need+1e-6,cov,out=np.ones_like(cov),where=cov>0)),0,1) if design=='D3' else np.full(R,1. if design=='uniform' else .1)
        cert=(rho*cov>need) if design=='D3' else np.zeros(R,bool)
        w=num[:,:,h]/den[:,:,h] if design in ('D2','D3') else np.broadcast_to(np.abs(M),(R,N,T)).copy()
        w=np.divide(w,w.sum(axis=-1,keepdims=True),out=np.full_like(w,1/T),where=w.sum(axis=-1,keepdims=True)>0)
        w=np.clip(w,(.72 if design=='D3' else .3)/T,(1.28 if design=='D3' else 1.7)/T)
        # Norm standardizes the score; the normalization is irrelevant after division by its norm.
        feasible=(q[...,None]+DEVS)>=0
        u=random['action'][start:start+T].transpose(1,2,0)
        rindex=np.floor(u*feasible.sum(axis=-1)).astype(int)
        explore_j=(np.cumsum(feasible,axis=-1)[None,...]<=rindex[...,None]).sum(axis=-1)
        ctx=(q>=20).astype(int)+2*(M<0)
        if policy=='truth': j=np.zeros((R,N,T),int)
        elif policy=='fixed': j=np.ones((R,N,T),int)
        elif policy=='nash0': j=np.broadcast_to(np.where(M>0,1,np.where((M<0)&(q>=5),2,0)),(R,N,T))
        elif policy=='q':
            val=np.where(feasible,Q[ri,ii,hh,ctx],-np.inf)
            j=np.where(random['explore'][start,:,:,None]<.12,explore_j,val.argmax(axis=-1))
        elif policy=='belief':
            qs=q[...,None]; sg=GRID[None,None,:]; base=export(qs,qs,sg)
            # Matrix product along grid avoids forming a full action x grid array.
            local=belief[:,:,h,:]
            g=np.stack([np.sum(local*(M[None,:,None]*(export(qs,qs+d,sg)-base)),axis=-1) for d in DEVS],axis=-1)
            greedy,_=best_count(g,feasible,prob,fine)
            j=np.where(random['explore'][start,:,:,None]<.08,explore_j,greedy)
        else: raise ValueError(policy)
        assert np.take_along_axis(np.broadcast_to(feasible,(R,N,T,3)),j[...,None],axis=-1).all()
        d=DEVS[j]; l=q+d; tot=l.sum(axis=1); s=tot[:,None,:]-l
        x=export(q,l,s); truth_same=export(q,np.broadcast_to(q,l.shape),s)
        gain=((x-truth_same)*M).sum(axis=-1); positive=np.maximum(gain,0)
        assert positive.max()<=bound+1e-8 and (x>=-1e-9).all() and (x<=q+1e-9).all() and (x.sum(axis=1)<=K+1e-9).all()
        z=(d+SD*random['noise'][start:start+T].transpose(1,2,0))/SD; omni=np.sum(z*z,axis=-1)
        if design in ('uniform','D0','omnibus-risk'):
            alarm=omni>omni_threshold; risk=alarm.astype(float) if design!='omnibus-risk' else np.sqrt(omni)
        else:
            # Two predictable contrasts: magnitude and price-sign direction. In same-sign
            # windows use alternating contrast to retain two distinct scores (T=2 matches 81-84).
            contrast=np.where(M<0,-1,1)
            if np.all(contrast==contrast[0]): contrast=(-1)**np.arange(T)
            score=np.maximum(abs(np.sum(w*z,axis=-1)),abs(np.sum(w*z*contrast,axis=-1)))/np.linalg.norm(w,axis=-1)
            alarm=score>threshold; risk=score*(1+alarm)
        ranked=np.lexsort((random['tie'][start],-risk),axis=1).argsort(axis=1)
        uniform=random['order'][start].argsort(axis=1).argsort(axis=1)
        audit=np.where((random['mix'][start]<rho)[:,None],uniform,ranked)<slots[:,None]
        inc=rho[:,None]*cov[:,None]+(1-rho[:,None])*((1-frac[:,None])*(ranked<low[:,None])+frac[:,None]*(ranked<low[:,None]+1))
        assert np.allclose(inc.sum(axis=1),target) and (inc[audit]>0).all()
        budget-=audit.sum(axis=1); assert (budget>=0).all()
        n=(j!=0).sum(axis=-1); violation=n>0; sanction=audit*violation*(positive+fine)
        if policy=='q':
            count[ri,ii,hh,ctx,j]+=1
            observed=x*M-sanction[...,None]/T
            Q[ri,ii,hh,ctx,j]+=(observed-Q[ri,ii,hh,ctx,j])/np.sqrt(count[ri,ii,hh,ctx,j])
        bi=bins(T)[n]; r2=np.arange(R)[:,None]; i2=np.arange(N)[None,:]
        prob[r2,i2,bi]=.8*prob[r2,i2,bi]+.2*audit
        if policy=='belief':
            accepted=np.minimum(l,np.divide(K*l,tot[:,None,:],out=np.zeros_like(l),where=tot[:,None,:]>0))
            informative=(accepted>0)&(accepted<l-1e-10)
            inferred=np.divide(K*l,accepted,out=np.zeros_like(l),where=informative)-l
            assert np.allclose(inferred[informative],s[informative]) and s.max()<=GRID[-1]
            censored=(l>0)&~informative
            p=(.98*local+.02/len(GRID))*(GRID+l[...,None]<=K+1e-10)
            mass=p.sum(axis=-1,keepdims=True); assert (mass[...,0][censored]>0).all()
            p=np.divide(p,mass,out=np.zeros_like(p),where=mass>0)
            lo=np.clip(np.floor(inferred/5).astype(int),0,len(GRID)-2); f=np.clip(inferred/5-lo,0,1)
            exact=(GRID==5*lo[...,None])*(1-f[...,None])+(GRID==5*(lo[...,None]+1))*f[...,None]
            belief[:,:,h,:]=np.where(informative[...,None],exact,np.where(censored[...,None],p,local))
            assert np.allclose(belief[:,:,h,:].sum(axis=-1),1)
        tq=q+s; factor=np.divide(K*s,tq*tq,out=np.zeros_like(s),where=tq>0)
        label=np.where(q>0,np.where(tq>K,abs(M)*factor,np.maximum(-M,0)),0)
        inv=np.divide(1.,inc,out=np.zeros_like(inc),where=inc>0)[...,None]
        num[:,:,h]=np.where(audit[...,None],.9*num[:,:,h]+.1*label*inv,num[:,:,h]); den[:,:,h]=np.where(audit[...,None],.9*den[:,:,h]+.1*inv,den[:,:,h])
        row=np.column_stack([positive.sum(axis=1),(positive*~audit).sum(axis=1),violation.sum(axis=1),n.sum(axis=1),audit.sum(axis=1),(alarm*~violation).sum(axis=1),(~violation).sum(axis=1),np.minimum(K,q.sum(axis=0)).sum()-x.sum(axis=(1,2)),(gain-sanction).sum(axis=1),cert,((d>0).any(axis=-1)&(d<0).any(axis=-1)).sum(axis=1)])
        assert (row[:,7]>=-1e-8).all() and (row[:,1]<=row[:,0]+1e-8).all()
        metrics+=row; daily[:,start//24]+=row
    assert (budget==0).all()
    return metrics,daily


def arms(number):
    for T in TS:
        if number==85:
            for design in DESIGNS[:5]: yield T,'belief',design,.1,1200,'fixed'
            for policy,design,cov in [('belief','D0',0),('q','D0',.1),('q','D2',.1),('fixed','D0',.1),('nash0','D0',.1),('truth','D0',.1),('truth','D2',.1)]: yield T,policy,design,cov,1200,'fixed'
        elif number==87:
            for cov in (.1,.2):
                for mode,F in [('fixed',1200),('scaled',600*T)]:
                    if mode=='scaled' and T==2: continue
                    for design in ('D2','D3'): yield T,'belief',design,cov,F,mode


def run(number,name,runs,seed,output):
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    payload=dict(experiment=number,runs=runs,seed=seed,source_commit=PIN,input_sha256=SHA256)
    if number==86:
        checks=exact_check(seed); payload['checks']=checks
        np.savetxt(output,[[x[k] for k in ('T','profiles','checks','max_gap')] for x in checks],header='T profiles checks max_gap',fmt='%.12g')
    else:
        random=tape(runs,seed); summary=[]; losses=[]; dailyrows=[]; rows=[]
        for i,(T,policy,design,cov,F,mode) in enumerate(arms(number)):
            m,d=simulate(T,policy,design,cov,F,random); avg=m.mean(axis=0); H=480//T
            row=dict(id=i,T=T,policy=policy,design=design,coverage=cov,fine=F,fine_mode=mode,**dict(zip(FIELDS,map(float,avg))))
            row.update(exposure_per_owner_hour=float(avg[1]/2400),hour_violation=float(avg[3]/2400),window_violation=float(avg[2]/(N*H)),certificate=float(avg[9]/H),false_alarm=float(avg[5]/avg[6]) if avg[6] else None,mixed_fraction=float(avg[10]/(N*H)),verified_hours=float(avg[4]*T),exposure_ci=interval(m[:,1]))
            summary.append(row); losses.append(m[:,1]); rows.append([i,T,POLICIES.index(policy),DESIGNS.index(design),cov,F,int(mode=='scaled'),avg[1],avg[0],row['hour_violation'],row['window_violation'],row['certificate'],row['verified_hours'],row['false_alarm'] if row['false_alarm'] is not None else np.nan,row['mixed_fraction'],avg[7]])
            for day,a in enumerate(d.mean(axis=0),1): dailyrows.append([i,day,a[1],a[3]/120,a[4],a[9]/(24/T)])
            print(number,T,policy,design,cov,F,round(avg[1],2),flush=True)
        contrasts=[]
        for i,a in enumerate(summary):
            ref=next((j for j,b in enumerate(summary) if all(a[k]==b[k] for k in ('T','policy','coverage','fine','fine_mode')) and b['design']==('D0' if number==85 else 'D2')),None)
            if ref is not None: contrasts.append(dict(id=i,reference=ref,difference=interval(losses[i]-losses[ref])))
        payload.update(summary=summary,contrasts=contrasts)
        with output.open('w') as f:
            np.savetxt(f,rows,fmt='%.12g',header='id T policy_id design_id coverage fine scaled exposure raw hourly_violation window_violation certificate verified_hours false_alarm mixed_fraction unused')
            f.write('\n\n'); np.savetxt(f,dailyrows,fmt='%.12g',header='id day exposure hourly_violation audits certificate')
    output.with_suffix('.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')


def main(number,name):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--runs',type=int,default=100); p.add_argument('--seed',type=int,default=20261210); p.add_argument('--output',type=Path,default=ROOT/'results'/f'{number}-{name}.dat'); a=p.parse_args()
    if a.runs<1 or not 0<=a.seed<2**32: p.error('positive runs and uint32 seed required')
    run(number,name,a.runs,a.seed,a.output)
