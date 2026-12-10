"""Pooled conditional availability models. Decisions use only reports, noisy refs,
known synthetic nameplate-type support and public parameters; audit labels train.
"""
import numpy as np
from scipy.special import expit, logsumexp
from functools import lru_cache
from math import log
from fleet import gain
THETA=np.linspace(.025,.975,39)
LOGODDS=np.log(THETA/(1-THETA))
class Monitor:
    def __init__(self,design):
        self.design=design
        self.ll=np.zeros((2,4,len(THETA)))
        self.qv=np.zeros(5); self.count=np.zeros(5)
        self.last=None
    def score(self, reports, refs, K, margins):
        l=np.array(reports,float); r=np.array(refs,float)
        base=np.array([10+5*(i%3) for i in range(len(l))])[:,None]
        offset=np.rint((l-base)/5).astype(int)+1
        assert np.all((offset>=0)&(offset<=3))
        # q low or high, with equal initial probabilities for ambiguous reports.
        # likelihood ratio from reference N(q,5^2).
        lr=((r-base)**2-(r-base-5)**2)/50
        pmat=expit(lr[:,:,None]+LOGODDS)
        pmat=np.where(offset[:,:,None]==0,0,np.where(offset[:,:,None]==3,1,pmat))
        ll=self.ll[np.arange(2)[None,:],offset]
        if self.design=='q-bayes':
            w=np.exp(ll-logsumexp(ll,axis=-1,keepdims=True))
        elif self.design=='q-mle':
            w=np.isclose(ll,ll.max(axis=-1,keepdims=True),atol=1e-10,rtol=0).astype(float); w/=w.sum(axis=-1,keepdims=True)
        else:
            w=np.zeros_like(ll); w[:,:,len(THETA)//2]=1
        p=(w*pmat).sum(axis=-1)
        qlo=np.broadcast_to(base,l.shape); qhi=qlo+5
        # Probabilities of truth within each interval.
        pt=(1-p)*(l==qlo)+p*(l==qhi); pv=1-pt.prod(axis=1)
        s=l.sum(axis=0)-l
        gl=np.zeros_like(l); gh=np.zeros_like(l)
        for i in range(len(l)):
            for t in range(2):
                # Impossible deviations have zero probability; still safe to evaluate.
                gl[i,t]=gain(qlo[i,t],l[i,t]-qlo[i,t],s[i,t],K,margins[t])
                gh[i,t]=gain(qhi[i,t],l[i,t]-qhi[i,t],s[i,t],K,margins[t])
        risk=np.zeros(len(l))
        for a in range(2):
            for b in range(2):
                weight=(p[:,0] if a else 1-p[:,0])*(p[:,1] if b else 1-p[:,1])
                risk+=weight*np.maximum(0,(gh if a else gl)[:,0]+(gh if b else gl)[:,1])
        ctx=np.digitize(risk,[1,25,75,150])
        self.last=(offset,pmat,p,qlo,pv,ctx,risk.copy())
        if self.design=='q-value': risk=self.qv[ctx]  # directly learn expected audit recovery in coarse contexts
        return risk.tolist()
    def observe(self, selected, labels, gains):
        offset,pmat,p,qlo,pv,ctx,risk=self.last
        for i in selected:
            # Only audited labels provided. Conditioning on observed features is
            # valid under the working conditional model; no claim of unbiased unconditional frequencies.
            for t in range(2):
                c=offset[i,t]; y=int(labels[i][t]>qlo[i,t])
                if self.design in ('q-bayes','q-mle') and c in (1,2):
                    likelihood=pmat[i,t] if y else 1-pmat[i,t]
                    self.ll[t,c]+=np.log(np.maximum(likelihood,1e-300))
            if self.design=='q-value':
                j=ctx[i]; self.count[j]+=1
                self.qv[j]+=(max(0,gains[i])-self.qv[j])/np.sqrt(self.count[j])
    def diagnostics(self,q,viol):
        offset,pmat,p,qlo,pv,ctx,risk=self.last
        return float(np.abs(qlo+5*p-np.asarray(q)).mean()),float(np.mean((pv-np.asarray(viol))**2))
