"""Single-window deterrence and conditional stealth substitution."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from shared import options,save,style,interval,ALPHA,plt
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import norm


def beta(mu): return norm.cdf(np.asarray(mu)-norm.isf(ALPHA))


def utility(mu,sigma,fine,p,theta=0.,pnone=0.):
    audit=pnone+(p-pnone)*beta(mu)
    return sigma*np.asarray(mu)-audit*((1+theta)*sigma*np.asarray(mu)+fine)


def maximize(f,lo,hi):
    grid=np.linspace(lo,hi,6001); vals=np.asarray(f(grid)); points=[(float(vals[0]),lo),(float(vals[-1]),hi)]
    for i in np.flatnonzero((vals[1:-1]>=vals[:-2])&(vals[1:-1]>=vals[2:]))+1:
        opt=minimize_scalar(lambda x:-float(f(x)),bounds=(grid[i-1],grid[i+1]),method='bounded')
        points.append((-float(opt.fun),float(opt.x)))
    return max(points)


def main():
    a=options(__doc__,'51-enforcement-game');style(); rows=[];sigma=2.; fine=4.;theta=0.;mu_min=.05;mu_max=6.
    mu=np.linspace(0,mu_max,241); fig,axes=plt.subplots(1,3,figsize=(11,3.3))
    for k,p in enumerate((.25,.5,1.)):
        u=utility(mu,sigma,fine,p,theta)
        axes[0].plot(mu,u,label=fr'$p_A={p:g}$')
        for x,y in zip(mu,u):rows.append((0,k,p,x,y,np.nan,np.nan,np.nan,np.nan))
    axes[0].axhline(0,color='0.4',lw=.8);axes[0].set_xlabel(r'Violation intensity $\mu$')
    axes[0].set_ylabel('Expected utility (USD)');axes[0].set_title(r'Fixed fine $f_0=4$');axes[0].legend(fontsize=8)
    pvals=np.linspace(.1,1,37); choices=[]; positive=[]
    for p in pvals:
        val,x=maximize(lambda m:utility(m,sigma,fine,p,theta),mu_min,mu_max)
        choices.append(x);positive.append(val>0)
        rows.append((1,0,p,x,val,float(val>0),float(beta(x)),np.nan,np.nan))
    choices=np.array(choices);positive=np.array(positive)
    axes[1].plot(pvals,choices,label='Conditional violation best response')
    axes[1].scatter(pvals[~positive],choices[~positive],marker='x',color='C3',label='Compliance preferred')
    axes[1].set_xlabel(r'Audit probability $p_A$');axes[1].set_ylabel(r'Chosen intensity $\mu^*$')
    axes[1].set_title('Stealth substitution');axes[1].legend(fontsize=7)
    # kappa is optimized over the normalized bounded interval (0,mu_max].
    p=1.;kap,where=maximize(lambda m:m*(1/(p*beta(m))-1-theta),1e-10,mu_max)
    sigmas=np.linspace(.25,4,16)
    axes[2].plot(sigmas,sigmas*kap,marker='o',ms=3)
    axes[2].set_xlabel(r'Gain uncertainty $\sigma_c$ (USD)');axes[2].set_ylabel('Deterrent fixed fine (USD)')
    axes[2].set_title(r'Fixed normalized $\mu_{\max}=6$')
    for s in sigmas:rows.append((2,0,s,kap,s*kap,where,np.nan,np.nan,np.nan))
    # Independent audit simulation at fixed policy and fixed candidate actions.
    for m in (.25,.5,1.,2.):
        alarm=a.rng.standard_normal(a.draws)+m>norm.isf(ALPHA)
        audit=alarm & (a.rng.random(a.draws)<.5)
        rate,lo,hi=interval(audit)
        rows.append((3,0,.5,m,float(.5*beta(m)),rate,lo,hi,utility(m,sigma,fine,.5)))
    fig.tight_layout()
    save(a,['panel-0-utility-1-response-2-fine-3-MC','curve','audit-p-or-sigma','mu-or-kappa','utility-fine-or-analytic-audit',
            'positive-utility-or-argmax-or-MC-audit','alarm-or-MC-low95','MC-high95','MC-expected-utility'],rows,
         ['Scalar game, tau=0, alpha=.05, pN=0, theta=0; sanction=disgorgement plus fixed fine; perfect audit verification.',
          'Panels 0-1 use sigma_c=2 USD, f0=4 USD and conditional violation domain [0.05,6]; x marks a conditional best response with nonpositive utility.',
          'Panel 2 numerically optimizes Proposition 3 fine threshold with pA=1 and mu_max=6 fixed in normalized units.',
          'Panel 3 contains independent Monte Carlo audit rates and 95% Wilson intervals for pA=.5 and specified fixed intensities.',
          'Single-window committed policy; no claim to solve the noncommitment or sequential-budget equilibrium.'],fig)

if __name__=='__main__':main()
