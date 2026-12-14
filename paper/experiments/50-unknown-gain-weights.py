"""Finite-box evasion under weight errors and synthetic past-audit learning."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from shared import options,save,style,evasion,MU,plt
import numpy as np


def fast_evasion(c,w,sigma,upper):
    """Solve diagonal-Gaussian, nonnegative box LP by fractional knapsack."""
    capacity=MU*sigma*np.linalg.norm(w); x=np.zeros_like(c)
    for j in np.argsort(-np.divide(c,w,out=np.full_like(c,np.inf),where=w>0)):
        if w[j]==0: x[j]=upper if c[j]>0 else 0.
        else:
            x[j]=min(upper,max(0.,capacity/w[j]));capacity-=x[j]*w[j]
    return float(c@x)


def main():
    a=options(__doc__,'50-unknown-gain-weights');style()
    c=np.array([1.,.6,.25,0.]); upper=10.
    weights=[c,c*np.array([1.,1.1,1.25,1.]),np.array([1.,.2,0.,0.])]
    sigmas=np.array([.1,.25,.5,1.,2.]);rows=[]
    fig,axes=plt.subplots(1,2,figsize=(9,3.3))
    for k,w in enumerate(weights):
        vals=[]
        for sigma in sigmas:
            cov=np.eye(4)*sigma**2
            delta,v=evasion(c,w,cov,upper)
            if abs(v-fast_evasion(c,w,sigma,upper))>1e-7: raise RuntimeError('LP mismatch')
            vals.append(v);rows.append((0,k,sigma,v,np.nan,np.nan,*delta))
        axes[0].plot(sigmas,vals,marker='o',label=['True $c$','Conservative $\\hat c$','Missed coordinate'][k])
    axes[0].set_xlabel(r'Reference SD $\sigma$ (MW)');axes[0].set_ylabel('Bounded evasion value (USD)')
    axes[0].set_title('Controlled weight misspecification');axes[0].legend(fontsize=8)
    # iid synthetic regimes: a pre-report binary feature predicts the regime
    # correctly 80% of the time. Random audits reveal c only after a window.
    regimes=np.array([[1.,.2,0.,0.],[.2,1.,.25,0.]])
    checkpoints=[0,5,10,20,50,100,200,400]; reps=a.runs; sigma=1.
    metrics=np.zeros((reps,len(checkpoints),2))
    for rep in range(reps):
        count=np.zeros(2); total=np.zeros((2,4)); t=0
        for ix,stop in enumerate(checkpoints):
            while t<stop:
                regime=int(a.rng.integers(2)); feature=regime if a.rng.random()<.8 else 1-regime
                if a.rng.random()<.2: count[feature]+=1;total[feature]+=regimes[regime]
                t+=1
            learned=np.array([(total[j]+regimes.mean(axis=0))/(count[j]+1) for j in (0,1)])
            fixed=regimes.mean(axis=0)
            for regime in (0,1):
                for feat in (0,1):
                    prob=.5*(.8 if regime==feat else .2)
                    oracle=fast_evasion(regimes[regime],regimes[regime],sigma,upper)
                    metrics[rep,ix,0]+=prob*fast_evasion(regimes[regime],fixed,sigma,upper)/oracle
                    metrics[rep,ix,1]+=prob*fast_evasion(regimes[regime],learned[feat],sigma,upper)/oracle
    for k,label in enumerate(['Unconditional prior','Past-audit estimate']):
        mean=metrics[:,:,k].mean(axis=0);se=metrics[:,:,k].std(axis=0,ddof=1)/np.sqrt(reps)
        axes[1].errorbar(checkpoints,mean,yerr=1.96*se,marker='o',capsize=2,label=label)
        for t,m,s in zip(checkpoints,mean,se):rows.append((1,k,t,m,m-1.96*s,m+1.96*s,np.nan,np.nan,np.nan,np.nan))
    axes[1].axhline(1.,color='0.5',ls=':',lw=1)
    axes[1].set_xlabel('Past windows available for audit');axes[1].set_ylabel('Mean evasion / oracle evasion')
    axes[1].set_title('Predictable weights from past audits');axes[1].legend(fontsize=8)
    fig.tight_layout()
    save(a,['panel-0-controlled-1-learning','weight-method','sigma-or-past-windows','evasion-or-ratio',
            'MC-mean-low95','MC-mean-high95','witness-delta1','witness-delta2','witness-delta3','witness-delta4'],rows,
         ['Panel 0: c=(1,.6,.25,0); Sigma=sigma^2 I, tau=0; deviation box [0,10]^4. LP solutions cross-checked by fractional knapsack.',
          'Missed-coordinate proxy=(1,.2,0,0); envelope=c*(1,1.1,1.25,1). Theoretical comparison, not empirical calibration.',
          'Panel 1: iid equally likely synthetic regimes, binary pre-report feature with 80% accuracy and independent audit probability 0.2.',
          'Audits reveal true weights after each past window; feature-specific posterior mean uses one prior pseudocount; no current/future information.',
          f'Each checkpoint evaluates the exact expected future evasion ratio over independent regime/feature outcomes; {reps} independent training histories.',
          'Error bars are normal 95% intervals across training histories; --runs controls their number.'],fig)

if __name__=='__main__':main()
