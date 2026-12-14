"""Compare analytical and numerical tailwise frontiers under two covariances."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from shared import options, save, style, interval, evasion, ALPHA, TARGET, MU, plt
import numpy as np
from scipy.optimize import minimize, brentq, linprog
from scipy.stats import norm, chi2, ncx2


def max_ellipsoid(c, cov, radius, upper=30.):
    inv=np.linalg.inv(cov)
    raw=cov@c/np.sqrt(c@cov@c)
    axes=np.diag(1/np.sqrt(np.diag(inv)))
    direction=raw if np.all(raw>=0) else axes[int(np.argmax(axes@c))]
    exact=radius*direction
    if np.any(exact>upper+1e-9): raise RuntimeError('ellipsoid extremal is outside the report box')
    f=lambda d: radius**2-d@inv@d
    res=minimize(lambda d:-c@d,.95*exact,bounds=[(0,upper)]*len(c),
                 constraints=[{'type':'ineq','fun':f}],method='SLSQP',
                 options={'ftol':1e-9,'maxiter':500})
    if f(res.x)<-1e-6 or abs(c@res.x-c@exact)>1e-6:
        raise RuntimeError(f'ellipsoid check: {res.message}; residual={f(res.x)}')
    return exact


def main():
    a=options(__doc__,'49-observability-frontier');style()
    c=np.array([1.,.1]); upper=30.; sigmas=np.linspace(.4,2.4,6)
    correlation=[0.,-.8]; chi_cut=chi2.isf(ALPHA,2)
    lam=brentq(lambda x:ncx2.sf(chi_cut,2,x)-TARGET,0,100); chi_radius=np.sqrt(lam)
    rows=[]; fig,axes=plt.subplots(1,3,figsize=(10.7,3.2))
    for ci,rho in enumerate(correlation):
        curves=[[],[],[]]
        for sigma in sigmas:
            cov=sigma**2*np.array([[1.,rho],[rho,1.]])
            direction=max_ellipsoid(c,cov,1.)
            w=np.linalg.solve(cov,direction)
            cone_lp=linprog(-c,A_ub=[w],b_ub=[MU],bounds=[(0,upper)]*2,method='highs')
            if not cone_lp.success: raise RuntimeError(cone_lp.message)
            true_cone=MU*(c@direction)
            if np.max(MU*direction)>upper or abs(c@cone_lp.x-true_cone)>1e-6:
                raise RuntimeError('cone extremal is infeasible or LP disagrees')
            aligned,aligned_value=evasion(c,c,cov,upper)
            omnibus=max_ellipsoid(c,cov,chi_radius,upper)
            raw=MU*np.sqrt(c@cov@c)
            solutions=[aligned,cone_lp.x,omnibus]
            values=[aligned_value,c@cone_lp.x,c@omnibus]
            for j,v in enumerate(values): curves[j].append(v)
            if abs(sigma-1.2)<1e-8:
                e=a.rng.multivariate_normal([0.,0.],cov,size=a.draws)
                ev_a=np.stack([e@c,e@w],axis=1)
                threshold=[norm.isf(ALPHA)*np.sqrt(c@cov@c),norm.isf(ALPHA)]
                for j,d in enumerate(solutions):
                    if j<2:
                        weights=[c,w][j]; s0=ev_a[:,j]; threshold_j=threshold[j]
                        null=s0>threshold_j; alt=s0+d@weights>threshold_j
                    else:
                        inv=np.linalg.inv(cov)
                        null=np.einsum('ni,ij,nj->n',e,inv,e)>chi_cut
                        shifted=e+d
                        alt=np.einsum('ni,ij,nj->n',shifted,inv,shifted)>chi_cut
                    p,lo,hi=interval(alt); nullp,nlo,nhi=interval(null)
                    rows.append((ci,rho,sigma,j,values[j],raw,true_cone,*d,p,lo,hi,nullp,nlo,nhi,1))
            else:
                for j,d in enumerate(solutions):
                    rows.append((ci,rho,sigma,j,values[j],raw,true_cone,*d,np.nan,np.nan,np.nan,np.nan,np.nan,np.nan,0))
        ax=axes[ci]
        for values,label,marker in zip(curves,['Aligned screen','Cone-optimal screen','Omnibus screen'],['o','s','^']):
            ax.plot(sigmas,values,marker=marker,ms=3,label=label)
        ax.set_title(f'Reference correlation {rho:g}');ax.set_xlabel(r'Reference SD $\sigma$ (MW)')
        ax.set_ylabel('Bounded evasion value (USD)')
    axes[0].legend(fontsize=7)
    rows_mc=[r for r in rows if r[-1]==1]
    for ci in (0,1):
        for j in (0,1,2):
            row=next(r for r in rows_mc if r[0]==ci and r[3]==j)
            x=3*ci+j;axes[2].errorbar(x,row[9],yerr=[[row[9]-row[10]],[row[11]-row[9]]],fmt='o',capsize=3,color=f'C{j}')
    axes[2].axhline(TARGET,color='0.3',ls='--',lw=1,label='Target power')
    axes[2].set_xticks(range(6),['A','C','O','A','C','O']);axes[2].set_xlabel('Independent (left) / negative correlation (right)')
    axes[2].set_ylabel('MC rejection probability');axes[2].set_ylim(.72,.87)
    axes[2].set_title(r'Witness check, $\sigma=1.2$');axes[2].legend(fontsize=7)
    fig.tight_layout()
    save(a,['covariance-case','correlation','sigma-MW','screen-0-aligned-1-cone-2-omnibus',
            'bounded-evasion-USD','unrestricted-formula-USD','cone-formula-USD','witness-delta1-MW','witness-delta2-MW',
            'MC-power','MC-power-low95','MC-power-high95','MC-null-rejection','MC-null-low95','MC-null-high95','MC-evaluated'],rows,
         ['Synthetic T=2, c=(1,0.1), tau=0, report box [0,30]^2; values are linear gains.',
          'Aligned and cone tests maximize gain on their bounded blind half-spaces by LP; omnibus uses a 2D nonnegative ellipsoid extremal checked by SLSQP.',
          'The unrestricted formula may be infeasible when Sigma*c has a negative component; it is a reference, not the aligned-screen value.',
          'At sigma=1.2, independent Gaussian draws evaluate each fixed witness and honest point; intervals are 95% Wilson.',
          'Theory requires a feasible cone extremal; code checks its box feasibility and agreement with an independent LP.'],fig)

if __name__=='__main__':main()
