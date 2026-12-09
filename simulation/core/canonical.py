"""Canonical manuscript experiments 56–62; independent, reproducible jobs."""
import argparse, json
from pathlib import Path
import numpy as np
import scipy
from operating_week import week as operating_week, weights, export
from scipy.linalg import null_space
from scipy.integrate import quad
from scipy.optimize import linprog, brentq, minimize_scalar
from scipy.stats import norm, chi2, ncx2

ALPHA=.05; Q=.8; MU=norm.isf(ALPHA)+norm.ppf(Q); MB=norm.isf(ALPHA/2)+norm.ppf(Q)
N=168; RHO=.7; K=40.; CAP=60.; SEED=20261207

def covariance(n, sd=5.): return sd**2*RHO**np.abs(np.arange(n)[:,None]-np.arange(n))
def radius(n): return np.sqrt(brentq(lambda v:ncx2.sf(chi2.isf(ALPHA,n),n,v)-Q,0,10000))
def beta(mu,alpha=ALPHA): return norm.sf(norm.isf(alpha)-mu)
def week(seed):
    t,q,f,s,m=operating_week(seed)
    cp,cm=weights(q,s,m)
    return t,q,f,s,m,cp,cm

def lp(c,upper,w=None,limit=None):
    r=linprog(-c,A_ub=None if w is None else [w],b_ub=None if w is None else [limit],bounds=list(zip(np.zeros(len(c)),upper)),method='highs')
    if not r.success: raise RuntimeError(r.message)
    return -r.fun,r.x

def max1(fun,lo,hi):
    grid=np.linspace(lo,hi,4001); v=fun(grid); candidates=[(v[0],lo),(v[-1],hi)]
    for i in np.flatnonzero((v[1:-1]>=v[:-2])&(v[1:-1]>=v[2:])&((v[1:-1]>v[:-2])|(v[1:-1]>v[2:])))+1:
        r=minimize_scalar(lambda x:-fun(x),bounds=(grid[i-1],grid[i+1]),method='bounded')
        if not r.success: raise RuntimeError(r.message)
        candidates.append((-r.fun,r.x))
    return max(candidates)

def experiment_56(seed,draws,save,summary):
    t,q,f,s,m,c,cm=week(seed); C=covariance(N); sig=np.sqrt(c@C@c); upper=CAP-q; ray=C@c/sig
    save('01-weights','t q_hat q_forecast S M c_plus c_minus',np.c_[t+1,q,f,s,m,c,cm]); summary.update(positive_plus=int((c>0).sum()),positive_minus=int((cm>0).sum()),sigma_c=float(sig))


def experiment_57(seed,draws,save,summary):
    t,q,f,s,m,c,cm=week(seed); C=covariance(N); sig=np.sqrt(c@C@c); upper=CAP-q; ray=C@c/sig
    # Full-window, calibrated overstatement tail. Positive AR(1) ensures ray >=0.
    R=radius(N); assert np.all(ray>=0) and np.all(R*ray<=upper+1e-9)
    gain,x=lp(c,upper,c,MU*sig); assert np.isclose(gain,MU*sig)
    # Whitened 2D slice: x-axis is normalized gain direction, y-axis orthogonal.
    ang=np.linspace(0,2*np.pi,361); save('02-geometry','angle x y',np.c_[ang,MU*np.cos(ang),MU*np.sin(ang)])


def experiment_58(seed,draws,save,summary):
    t,q,f,s,m,c,cm=week(seed); C=covariance(N); sig=np.sqrt(c@C@c); upper=CAP-q; ray=C@c/sig
    R=radius(N); assert np.all(ray>=0) and np.all(R*ray<=upper+1e-9)
    gain,x=lp(c,upper,c,MU*sig); assert np.isclose(gain,MU*sig)
    rng=np.random.default_rng(seed+1)
    # Raw 168D Gaussian samples; rotate whitened noise using orthogonal invariance.
    # First coordinate equals aligned score; remaining coordinates are independent.
    noise=rng.standard_normal((draws,N)); residual=np.sum(noise[:,1:]**2,axis=1)
    mus=np.linspace(0,10,101); rows=[]
    for u in mus:
        a=noise[:,0]+u
        rows.append((u,beta(u),beta(u,ALPHA/2),ncx2.sf(chi2.isf(ALPHA,N),N,u*u),np.mean(a>norm.isf(ALPHA)),np.mean(a>norm.isf(ALPHA/2)),np.mean(a*a+residual>chi2.isf(ALPHA,N))))
    save('03-power','mu aligned bonferroni_tail omnibus aligned_mc bonferroni_mc omnibus_mc',rows)
    dim=np.unique(np.r_[np.arange(1,25),[32,48,64,96,128,168,256,512,1024,2048]])
    save('03-dimension','T aligned bonferroni omnibus ratio asymptotic_ratio',[(n,MU,MB,radius(n),radius(n)/MU,(2*n)**.25/np.sqrt(MU)) for n in dim])
    sd=np.linspace(.1,5,50); save('03-noise','sd aligned bonferroni omnibus',[(a,MU*sig*a/5,MB*sig*a/5,R*sig*a/5) for a in sd]); summary.update(mu_aligned=MU,mu_bonferroni=MB,mu_omnibus=R,frontier=float(gain),omnibus_frontier=float(R*sig),mc_max_error=float(np.max(np.abs(np.array(rows)[:,1:4]-np.array(rows)[:,4:7]))),max_ray=float(np.max(R*ray)),min_cap_slack=float(np.min(upper-R*ray)))


def experiment_59(seed,draws,save,summary):
    t,q,f,s,m,c,cm=week(seed); C=covariance(N); sig=np.sqrt(c@C@c); upper=CAP-q; ray=C@c/sig
    # Controlled multiplicative misspecification; screen weights fixed conditional on G.
    env=c*(1.15+.45*(1+np.sin(2*np.pi*t/N))/2); missed=c.copy(); i=int(np.argmax(c*upper)); missed[i]=0
    rows=[]
    for a in np.r_[.001,.01,.05,.1,.2,.5,1,2,3,4,5]:
        cov=covariance(N,a); vals=[]
        for w in (c,env,missed):
            v,z=lp(c,upper,w,MU*np.sqrt(w@cov@w)); assert w@z<=MU*np.sqrt(w@cov@w)+1e-7; vals.append(v)
        assert vals[1]<=1.6**2*vals[0]+1e-7 and vals[2]>=c[i]*upper[i]-1e-7
        rows.append((a,*vals,vals[1]/vals[0],1.6**2*vals[0],c[i]*upper[i]))
    save('04-weights','sd oracle envelope missed ratio bound missed_floor',rows); summary.update(envelope_ratio=float(rows[0][4]),missed_floor=float(c[i]*upper[i]),omitted_hour=i+1)


def experiment_60(seed,draws,save,summary):
    # Scalar enforcement, inclusive zero for limit; fixed normalized domain [0,6].
    def audit(u,p,pn): return pn+(p-pn)*beta(u)
    fine=[]; resp=[]; utility=[]
    for p,pn,theta in [(1,0,0),(.6,0,0),(.6,.1,0),(.6,0,1),(.6,.1,1),(1,0,19)]:
        k,at=max1(lambda u:np.maximum(0,u*(1/audit(u,p,pn)-1-theta)),0,6)
        v,_=max1(lambda u:u-audit(u,p,pn)*((1+theta)*u+k),0,6); assert v<1e-7
        fine.append((p,pn,theta,k,at,1/audit(0,p,pn)-1,(1+theta)*p>=1))
        for u in np.linspace(0,6,121): utility.append((p,pn,theta,u,u-audit(u,p,pn)*((1+theta)*u+k)))
    for p in np.linspace(.05,1,40):
        for f0,theta,W in [(1,0,0),(3,0,0),(3,1,0),(3,1,2)]:
            v,u=max1(lambda x:x+W-p*beta(x)*((1+theta)*x+f0+W),.05,6)
            resp.append((p,f0,theta,W,u,beta(u),v))
    assert np.all(np.diff(np.asarray(resp)[:,4].reshape(-1,4),axis=0)<=1e-5)
    assert np.all(np.diff(np.asarray(resp)[:,4].reshape(-1,4),axis=1)<=1e-5)
    save('05-fines','p_A p_N theta kappa binding_mu theta_min asymptotic_condition',fine); save('05-response','p_A f0_over_sigma theta W_over_sigma conditional_mu alarm conditional_value',resp); save('05-utility','p_A p_N theta mu utility_at_threshold',utility)
    summary.update(kappa=float(fine[0][3]),binding_mu=float(fine[0][4]),theta_min=float(fine[0][5]))


def experiment_61(seed,draws,save,summary):
    t,q,f,s,m,c,cm=week(seed); C=covariance(N); sig=np.sqrt(c@C@c); upper=CAP-q; ray=C@c/sig
    # Exact zero-cost masking in two strictly uncongested negative-margin hours.
    eligible=np.flatnonzero((q+s<K)&(m<0)); assert len(eligible)>=2
    i,j=eligible[:2]; ratio=cm[i]/cm[j]; xmax=min(q[i],upper[j]/ratio)
    sc=np.sqrt(c@C@c); sm=np.sqrt(cm@C@cm); r=-c@C@cm/(sc*sm)
    z=norm.isf(ALPHA/2); joint0=1-quad(lambda y:norm.pdf(y)*norm.cdf((z-r*y)/np.sqrt(1-r*r)),-np.inf,z,epsabs=1e-12)[0]
    rows=[]
    for x in np.linspace(0,xmax,81):
        xi=np.zeros(N); xi[i]=-x; xi[j]=ratio*x
        exact=np.sum(m*(export(q+xi,q,s)-export(q,q,s))); a=c@xi/sc; b=-cm@xi/sm
        assert np.isclose(exact,cm[i]*x,atol=1e-9) and abs(a)+abs(b)<1e-10
        lam=xi@np.linalg.solve(C,xi); rows.append((x,ratio*x,exact,a,b,joint0,ncx2.sf(chi2.isf(ALPHA,N),N,lam)))
    save('06-masking','withhold overstate exact_gain plus_mean minus_mean joint_flag omnibus',rows); summary.update(mask_hours=[int(i+1),int(j+1)],mask_gain=float(rows[-1][2]),mask_flag=float(joint0),mask_omnibus=float(rows[-1][-1]))


def experiment_62(seed,draws,save,summary):
    # Fixed-mode hybrid, T=24, terminal battery constraint via null-space coordinates.
    n=24; tt=np.arange(n); I=np.eye(n); g=np.full(n,10.); b=np.r_[np.full(12,-2.),np.full(12,1.62)]; gamma=np.where(b<0,.9,1/.9); L=np.tril(np.ones((n,n)))*gamma; soc=12-L@b
    cg=8+2*np.sin(2*np.pi*tt/n); cb=5+2*np.cos(2*np.pi*tt/n); cc=np.r_[cg,cb]; d=cg-cb
    # Bounds ensure generator, fixed battery mode and net output feasibility.
    lo=np.r_[-g,np.where(b<0,-4.,0.)-b]; hi=np.r_[20-g,np.where(b<0,0.,4.)-b]
    A=np.vstack([np.c_[np.zeros((n,n)),L],np.c_[np.zeros((n,n)),-L],np.c_[I,I],np.c_[-I,-I]])
    B=np.r_[soc,35-soc,40-g-b,g+b]; eq=np.r_[np.zeros(n),gamma][None,:]; agg=np.c_[I,I]; gen=np.c_[I,np.zeros((n,n))]
    def opt(ae,be,extra=None,lim=None):
        r=linprog(-cc,A_ub=A if extra is None else np.vstack([A,extra]),b_ub=B if extra is None else np.r_[B,lim],A_eq=ae,b_eq=be,bounds=list(zip(lo,hi)),method='highs'); assert r.success,r.message; return r.x
    v=opt(np.vstack([eq,agg]),np.zeros(n+1)); h=v[:n]; assert np.allclose(v[n:],-h) and cc@v>0
    assert abs(gamma@h)<1e-8 and np.all(v>=lo-1e-8) and np.all(v<=hi+1e-8) and np.all(A@v<=B+1e-8)
    assert np.allclose(soc+L@h,12-L@(b-h)) and np.isclose((soc+L@h)[-1],12)
    save('07-trajectory','hour h generator_claim battery_claim aggregate soc_nom soc_claim gain',np.c_[tt+1,h,g+h,b-h,g+b,soc,soc+L@h,d*h])
    basis=null_space(eq); csub=basis.T@cc; ha=agg@basis; residual=np.linalg.norm(csub-ha.T@np.linalg.lstsq(ha.T,csub,rcond=None)[0]); assert residual>1e-6
    rows=[]
    for sg in [.1,.2,.3,.5,.75,1.,1.5,2.,3.]:
        sa=.5; H=np.vstack([agg,gen]); Hs=H@basis; W=Hs/np.r_[np.full(n,sa),np.full(n,sg)][:,None]; F=W.T@W; direction=np.linalg.solve(F,csub); scale=np.sqrt(csub@direction); delta=MU*basis@direction/scale
        feasible=np.all(delta>=lo-1e-9) and np.all(delta<=hi+1e-9) and np.all(A@delta<=B+1e-9)
        x=opt(eq,[0],cc,MU*scale); value=cc@x
        assert value<=MU*scale+1e-7
        if feasible: assert np.isclose(value,MU*scale,atol=1e-7)
        unconstrained=np.sqrt(sa**2*(cb@cb)+sg**2*(d@d)); assert scale<=unconstrained+1e-7
        rows.append((sg,scale,MU*scale,value,int(feasible),unconstrained,cc@v))
    save('07-meter','generator_sd sigma_c_restricted aligned_bound aligned_lp ray_feasible sigma_c_unrestricted null_gain',rows); summary.update(hybrid_null_gain=float(cc@v),hybrid_identification_residual=float(residual),hybrid_rows=rows)


EXPERIMENTS = {
    56: ('canonical-directional-weights', experiment_56),
    57: ('canonical-blind-geometry', experiment_57),
    58: ('canonical-monitor-comparison', experiment_58),
    59: ('canonical-weight-misspecification', experiment_59),
    60: ('canonical-enforcement', experiment_60),
    61: ('canonical-mixed-masking', experiment_61),
    62: ('canonical-hybrid-observability', experiment_62),
}


def collect(number, seed=SEED, runs=20000):
    """Return ordered blocks and summary without running any other experiment."""
    if number not in EXPERIMENTS: raise ValueError('unknown canonical experiment')
    if runs < 100 or seed < 0: raise ValueError('runs must be >=100 and seed nonnegative')
    blocks = {}
    summary = {}
    def save(name, cols, data):
        blocks[name] = (cols.split(), np.asarray(data, dtype=float))
    EXPERIMENTS[number][1](seed, runs, save, summary)
    return blocks, summary


def save(number, seed, runs, path):
    """Write a single indexed gnuplot dataset, with run metadata and block labels."""
    blocks, summary = collect(number, seed, runs)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as f:
        f.write(f'# {number}-{EXPERIMENTS[number][0]}.py numpy={np.__version__} scipy={scipy.__version__}\n')
        f.write(f'# seed={seed} runs={runs} alpha={ALPHA} target={Q}\n')
        if number in (56,57,58,59,61):
            f.write(f'# operating_window={N} reference_sd=5 rho={RHO}; SD sweeps are recorded in the corresponding blocks\n')
        elif number == 60:
            f.write('# normalized scalar enforcement; feasible gain range [0,6], conditional material range [0.05,6]\n')
        else:
            f.write('# hybrid_window=24 aggregate_sd=0.5 generator_sd=swept; independent observation errors\n')
        f.write('# Gaussian draws are used only by experiment 58; other experiments are deterministic conditional on inputs\n')
        f.write('# summary='+json.dumps(summary, default=float, sort_keys=True)+'\n')
        for idx,(name,(cols,rows)) in enumerate(blocks.items()):
            if idx: f.write('\n\n')
            f.write(f'# block {idx}: {name}\n')
            for i,col in enumerate(cols,1): f.write(f'# column {i}: {col}\n')
            np.savetxt(f, rows, fmt='%.12g')
    return path


def calculate(out, seed=SEED, draws=20000):
    """Compatibility entry point: write the original separate datasets and summary."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for number in EXPERIMENTS:
        blocks, part = collect(number, seed, draws)
        for name,(cols,rows) in blocks.items():
            np.savetxt(out/(name+'.dat'), rows, header=' '.join(cols), fmt='%.12g')
        summary.update(part)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,default=float)+'\n')
    return summary


def main(number):
    name = EXPERIMENTS[number][0]
    p = argparse.ArgumentParser(description=name)
    p.add_argument('--runs',type=int,default=20000,help='Gaussian reference-noise draws (where applicable)')
    p.add_argument('--seed',type=int,default=SEED)
    p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[2]/'results'/f'{number}-{name}.dat')
    a=p.parse_args()
    if a.runs < 100 or a.seed < 0: p.error('runs must be >=100 and seed nonnegative')
    print(save(number,a.seed,a.runs,a.output))
