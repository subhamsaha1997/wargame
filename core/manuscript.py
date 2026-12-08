"""Shared synthetic manuscript experiments 48-54; no historical inputs."""
import argparse
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import linprog, minimize, minimize_scalar, brentq
from scipy.stats import norm, chi2, ncx2
from economics import export as scalar_export, slopes as scalar_slopes, utility as scalar_utility

ALPHA, TARGET, T, K = .05, .8, 4, 40.
Z = norm.isf(ALPHA)
M = Z + norm.ppf(TARGET)


def week(seed):
    rng = np.random.default_rng(seed)
    t = np.arange(168)
    forecast = 18 + 8*np.sin(2*np.pi*t/24) + 3*np.cos(2*np.pi*t/168)
    q = forecast + rng.uniform(-4, 4, len(t))
    other = 20 + 7*np.cos(2*np.pi*(t+3)/24)
    margin = 30 + 55*np.sin(2*np.pi*(t-4)/24)
    return t, q, forecast, other, margin


def weights(q, other, margin):
    """Vectorized interface to the original proportional-allocation primitives."""
    return np.vectorize(scalar_slopes, otypes=[float, float])(q, other, K, margin)


def export(l, q, s):
    return np.vectorize(scalar_export, otypes=[float])(l, q, s, K)


def blind(c, w, cov, upper, tau=0.):
    """Exact LP for one pre-report aligned screen; zero weights disable it."""
    sd = np.sqrt(w@cov@w)
    if sd == 0:
        return np.asarray(upper, float)
    fit = linprog(-c, A_ub=[w], b_ub=[tau*w.sum()+M*sd],
                  bounds=list(zip(np.zeros(len(c)), upper)), method='highs')
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x


def ellipse(c, cov, radius, upper):
    """Bounded nonnegative ellipsoid support, independent of aligned LP."""
    inv = np.linalg.inv(cov)
    opt = minimize(lambda x: -c@x, np.zeros(len(c)), jac=lambda x: -c,
                   bounds=list(zip(np.zeros(len(c)), upper)),
                   constraints=[{'type':'ineq', 'fun':lambda x: radius**2-x@inv@x,
                                 'jac':lambda x: -2*inv@x}], method='SLSQP',
                   options={'ftol':1e-10, 'maxiter':500})
    if not opt.success or opt.x@inv@opt.x > radius**2+1e-6:
        raise RuntimeError(opt.message)
    return opt.x


def mc_stats(events):
    n = len(events)
    p = np.mean(events)
    return float(p), float(np.sqrt(p*(1-p)/n)), n


def experiment_48(seed, draws, rng, write):
    t,q,f,s,m = week(seed)
    cp,cm = weights(q,s,m)
    write('week','t,q_hat,q_forecast,rival,margin,c_plus,c_minus',zip(t,q,f,s,m,cp,cm))
    rows=[]
    for congested in (False,True):
        for positive in (False,True):
            ix=np.flatnonzero(((q+s>K)==congested)&((m>0)==positive))
            if not ix.size:
                raise ValueError(f"Seed {seed} has no interval in regime {int(congested)*2+int(positive)}")
            i=ix[np.argmax(np.abs(q[ix]+s[ix]-K))]
            a=K*s[i]/(q[i]+s[i])**2 if congested else 0.
            b=a if congested else 1.
            for d in np.linspace(-min(q[i],12),12,121):
                exact=m[i]*(export(q[i]+d,q[i],s[i])-export(q[i],q[i],s[i]))
                signed=m[i]*d*(a if d>=0 else b)
                trunc=cp[i]*max(d,0)+cm[i]*max(-d,0)
                rows.append((int(congested)*2+int(positive),i,d,exact,signed,trunc,exact-signed,signed-trunc,cp[i],cm[i]))
    write('01-incentives','regime,t,delta,exact,signed,truncated,approx_error,trunc_error,c_plus,c_minus',rows)


def experiment_49(seed, draws, rng, write):
    c=np.array([1.,.7,.4,.2]); base=np.diag([1.,1.2,.8,.5]); upper=np.full(T,20.)
    cutoff=chi2.isf(ALPHA,T)
    rad=np.sqrt(brentq(lambda lam:ncx2.sf(cutoff,T,lam)-TARGET,0,100))
    rows=[]; powers=[]
    for scale in (.25,.5,1.,2.,4.):
        cov=scale**2*base; sd=np.sqrt(c@cov@c); direction=cov@c/sd
        for cap in (2.,20.):
            box=np.full(T,cap)
            x=blind(c,c,cov,box); y=ellipse(c,cov,rad,box)
            ray=M*direction; feasible=bool(np.all(ray<=box+1e-8))
            if feasible: assert np.isclose(c@x,M*sd,atol=1e-7)
            rows.append((scale,cap,M*sd,c@x,c@y,int(feasible),*x,*y))
        if scale==1.:
            noise=rng.multivariate_normal(np.zeros(T),cov,draws)
            inv=np.linalg.inv(cov)
            for mu in np.linspace(0,4,41):
                x=mu*direction; r=x+noise
                p,se,n=mc_stats(r@c/sd>Z)
                o,ose,_=mc_stats(np.einsum('ij,jk,ik->i',r,inv,r)>cutoff)
                powers.append((c@x,norm.sf(Z-mu),p,se,ncx2.sf(cutoff,T,mu**2),o,ose,n))
    write('02-frontier','scale,cap,analytic_aligned,bounded_aligned,bounded_omnibus,ray_feasible,x1,x2,x3,x4,y1,y2,y3,y4',rows)
    write('02-power','gain,aligned,aligned_mc,aligned_se,omnibus,omnibus_mc,omnibus_se,n',powers)
    cc=np.array([1.,.1]); cov=np.array([[1.,-.8],[-.8,1.]])
    ray=M*(cov@cc)/np.sqrt(cc@cov@cc)
    x=ellipse(cc,cov,M,np.full(2,20.)); assert np.all(x>=-1e-8)
    assert x@np.linalg.inv(cov)@x<=M*M+1e-6
    w=np.linalg.solve(cov,x)/M
    xlp=blind(cc,w,cov,np.full(2,20.))
    assert np.isclose(cc@xlp,cc@x,atol=1e-6)
    write('02-cone','kind,d1,d2,gain',[(0,*ray,cc@ray),(1,*x,cc@x),(2,*xlp,cc@xlp)])


def experiment_50(seed, draws, rng, write):
    t,q,f,s,m = week(seed)
    cp,cm = weights(q,s,m)
    upper=np.full(T,20.)
    # Forecast and known rival/margin are pre-report; actual q is private.
    # The scenario generator guarantees |q-f|<=4. Wider intervals also cover q.
    proxy=weights(f,s,m)[0]; per=[]; summary=[]
    for scale in (.5,1.,2.,4.):
        cov=scale**2*np.eye(T)
        for width in (4.,8.,16.):
            env=np.maximum(m,0)*np.where(f+width+s>K,K*s/(np.maximum(f-width,0)+s)**2,0.)
            assert np.all(env>=cp-1e-10)
            groups=[[] for _ in range(4)]; misses=[[] for _ in groups]; alarms=[[] for _ in groups]
            for start in range(0,len(t),T):
                sl=slice(start,start+T); c=cp[sl]
                if not np.any(c>0): continue
                ray=M*(cov@c)/np.sqrt(c@cov@c)
                assert np.all(ray<=upper+1e-8), "Oracle ray outside the report box"
                oracle=c@blind(c,c,cov,upper)
                miss=c.copy(); miss[np.argmax(c)]=0.
                noise=rng.normal(0,scale,(max(100,draws//42),T))
                for k,w in enumerate((c,env[sl],proxy[sl],miss)):
                    x=blind(c,w,cov,upper); gain=c@x
                    sd=np.sqrt(w@cov@w)
                    events=(noise@w/sd>Z) if sd else np.zeros(len(noise),bool)
                    p=norm.sf(Z-w@x/sd) if sd else 0.
                    assert p<=TARGET+1e-8
                    ratio=gain/oracle; missed=int(np.any((c>0)&(w==0)))
                    bound=np.linalg.norm(w)/np.linalg.norm(c) if np.all(w>=c) else np.nan
                    if np.isfinite(bound): assert ratio<=bound+1e-7
                    holdout=rng.normal(0,scale,(max(100,draws//42),T))
                    pmc,pse,pn=mc_stats(((holdout+x)@w/sd>Z) if sd else np.zeros(len(holdout),bool))
                    groups[k].append(ratio); misses[k].append(missed); alarms[k].extend(events)
                    per.append((scale,width,start,k,gain,oracle,ratio,missed,p,pmc,pse,pn,bound,*x))
            for k in range(4):
                p,se,n=mc_stats(alarms[k]); vals=groups[k]
                summary.append((scale,width,k,len(vals),np.mean(vals),np.max(vals),np.mean(misses[k]),p,se,n))
    write('03-weights','scale,width,method,windows,mean_ratio,max_ratio,miss_rate,false_alarm,false_alarm_se,n',summary)
    write('03-witnesses','scale,width,start,method,gain,oracle,ratio,miss,power,power_mc,power_se,n,envelope_bound,x1,x2,x3,x4',per)


def experiment_51(seed, draws, rng, write):
    def maximize(fun, lo=.05, hi=6.):
        grid=np.linspace(lo,hi,601); vals=fun(grid)
        cand=[(vals[0],lo),(vals[-1],hi)]
        for i in np.flatnonzero((vals[1:-1]>=vals[:-2])&(vals[1:-1]>=vals[2:]))+1:
            opt=minimize_scalar(lambda x:-fun(x),bounds=(grid[i-1],grid[i+1]),method='bounded')
            if not opt.success:
                raise RuntimeError(opt.message)
            cand.append((-opt.fun,opt.x))
        return max(cand)
    def utility(mu,sigma,p,fine):
        return scalar_utility(mu,sigma,fine,p,alpha=ALPHA)
    rows=[]; responses=[]; fines=[]
    for p in (.2,.5,.8,1.):
        for sigma in (.5,1.,2.,4.):
            fine,at=maximize(lambda mu:sigma*mu*(1/(p*norm.sf(Z-mu))-1))
            check,_=maximize(lambda mu:utility(mu,sigma,p,fine))
            assert check<1e-6
            fines.append((p,sigma,fine,at,check))
        for fine in (0.,4.,8.,12.):
            val,mu=maximize(lambda x:utility(x,2.,p,fine))
            events=(rng.normal(size=draws)+mu>Z)&(rng.random(draws)<p)
            mc,se,n=mc_stats(events)
            responses.append((p,fine,mu,val,mu if val>0 else 0.,p*norm.sf(Z-mu),mc,se,n))
            for x in np.linspace(.05,6,120): rows.append((p,fine,x,utility(x,2.,p,fine)))
    write('04-utility','p,fine,mu,utility',rows)
    write('04-response','p,fine,conditional_mu,conditional_utility,unconditional_mu,sanction_prob,sanction_mc,se,n',responses)
    write('04-fine','p,sigma,fine,critical_mu,max_residual',fines)


def experiment_52(seed, draws, rng, write):
    t=np.arange(T)
    # Fixed discharge mode; alternative feasible schedule need not be delivered.
    g=np.full(T,6.); b=np.full(T,3.); eta=.9; initial=22.; energy=25.
    L=np.tril(np.ones((T,T)))/eta
    soc=initial-L@b; d=np.array([2.,0.,1.,0.]); gamma=L[-1]
    def storage(weight):
        opt=linprog(-weight,A_ub=np.vstack((L,-L)),b_ub=np.r_[energy-soc,soc],
                    A_eq=[gamma],b_eq=[0.],bounds=list(zip(np.maximum(-g,b-5),np.minimum(10-g,b))),method='highs')
        if not opt.success: raise RuntimeError(opt.message)
        return opt.x
    h=storage(d); alt=soc+L@h; control=storage(gamma)
    assert np.all((alt>=-1e-9)&(alt<=energy+1e-9)) and abs(alt[-1]-soc[-1])<1e-9
    assert np.allclose(g+b,g+h+b-h) and np.all(g+b<=12)
    assert abs(gamma@control)<1e-9 and abs(gamma@h)<1e-9
    write('05-storage','t,g_nom,b_nom,g_claim,b_claim,aggregate,soc_nom,soc_claim,h,gain',zip(t[:T],g,b,g+h,b-h,g+b,soc,alt,h,d*h))
    obs=[np.zeros(T),np.r_[np.zeros(T),gamma@h],np.r_[np.zeros(T),L@h],np.r_[h,-h]]
    rows=[]
    for k,shift in enumerate(obs):
        for scale in (.5,1.,2.):
            # Independent observation noise, equal numerical SD in own units.
            std=shift/scale; df=len(std); threshold=chi2.isf(ALPHA,df)
            noise=rng.normal(size=(draws,df)); mc,se,n=mc_stats(np.sum((noise+std)**2,axis=1)>threshold)
            rows.append((k,scale,d@h,ncx2.sf(threshold,df,std@std),mc,se,n,df,gamma@h,gamma@control))
    write('05-power','model,scale,gain,power,mc,se,n,df,terminal_delta,control_gain',rows)


def experiment_53(seed, draws, rng, write):
    c=np.array([1.,.7,.4,.2]); base=np.diag([1.,1.2,.8,.5]); upper=np.full(T,20.)
    checks=[]
    for tau in (0.,.25,1.):
        x=blind(c,c,base,upper,tau)
        checks.append((tau,c@x,tau*c.sum()+M*np.sqrt(c@base@c),norm.sf(Z+tau*c.sum()/np.sqrt(c@base@c))))
    write('appendix-tolerance','tau,lp,formula,truth_alarm',checks)


def experiment_54(seed, draws, rng, write):
    # Two opposite tails of a shared score; each has level alpha/2.
    z2=norm.isf(ALPHA/2); sd=np.sqrt(2.)
    joint=lambda mu: norm.sf(z2-mu)+norm.cdf(-z2-mu)
    limit=sd*brentq(lambda mu:joint(mu)-TARGET,0,10)
    rows=[]
    for cost in (0.,.25,1.):
        for mixed in (0,1):
            fit=linprog([-1.,-cost],A_ub=[[1.,1.],[-1.,-1.]],b_ub=[limit,limit],
                        bounds=[(0,20),(-20,0) if mixed else (0,0)],method='highs')
            if not fit.success: raise RuntimeError(fit.message)
            x=fit.x; mu=x.sum()/sd
            events=np.abs(rng.normal(size=(draws,2)).sum(axis=1)/sd+mu)>z2
            mc,se,n=mc_stats(events)
            rows.append((cost,mixed,*x,-fit.fun,joint(mu),mc,se,n))
    write('appendix-mixed','cost,mixed,x1,x2,gain,power,mc,se,n',rows)


EXPERIMENTS = {
    48: ('reporting-incentives', experiment_48, "Exact and local reporting incentives", "Fixed 168-hour synthetic week; block 0 contains operating states, block 1 compares exact, signed and truncated gains. Regime=2*congested+positive_margin."),
    49: ('observability-frontier', experiment_49, "Bounded aligned, omnibus and cone frontiers", "Zero tolerance; blocks 0/1/2: bounded frontier, raw Gaussian power on the unrestricted ray, negative-correlation geometry. ray_feasible indicates whether the analytical ray fits the cap."),
    50: ('predictable-weight-comparison', experiment_50, "True-gain evasion with predictable weights", "Fixed synthetic week, private availability innovation in [-4,4] MW; blocks 0/1: window summaries and LP witnesses. Methods 0=oracle, 1=envelope, 2=point forecast, 3=missed coordinate. Per-window MC count=max(100,runs//42); independent holdout noise."),
    51: ('scalar-enforcement', experiment_51, "Scalar enforcement and deterrent fines", "Alarm-only audit with perfect verification, theta=0; violating mu in [0.05,6], compliance utility zero. Blocks 0/1/2: utility, conditional/unconditional response, numerical fine threshold."),
    52: ('feasible-storage-masking', experiment_52, "Feasible fixed-mode storage masking", "Fixed discharge mode, initial SOC 22 MWh, capacity 25 MWh, efficiency .9; blocks 0/1: feasible claim trajectory and power. Models 0=aggregate, 1=+terminal SOC, 2=+full SOC, 3=component resolved. Independent Gaussian noise in each channel own units."),
    53: ('tolerance-sensitivity', experiment_53, "Tolerance and honest-point alarm sensitivity", "One-tail screen; compares analytical and LP frontier, honest-point alarm rate (not worst-null rate)."),
    54: ('costly-mixed-sign-masking', experiment_54, "Mixed-sign masking with costly offset", "Two opposite tails of a shared score, each at alpha/2; bounded LP with neutral or costly masking leg; raw Gaussian holdout power."),
}


def collect(number, seed=20261207, runs=20000):
    """Compute only the requested experiment; return ordered named numeric blocks."""
    if number not in EXPERIMENTS:
        raise ValueError(f'unknown manuscript experiment: {number}')
    if runs < 100:
        raise ValueError('runs must be >= 100')
    if seed < 0:
        raise ValueError('seed must be nonnegative')
    blocks = {}
    def write(name, columns, rows):
        blocks[name] = (columns.split(','), np.asarray(list(rows), dtype=float))
    rng = np.random.default_rng(np.random.SeedSequence([seed, number]))
    EXPERIMENTS[number][1](seed, runs, rng, write)
    return blocks


def save(number, seed, runs, path):
    """Annotated whitespace-delimited blocks, separated by two blank lines (gnuplot index)."""
    blocks = collect(number, seed, runs)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    name, _, title, note = EXPERIMENTS[number]
    with path.open('w', encoding='utf-8') as f:
        f.write(f'# {title}\n# script={number}-{name}.py numpy={np.__version__} scipy={scipy.__version__}\n')
        f.write(f'# synthetic; seed={seed} runs={runs} alpha={ALPHA} target-power={TARGET} T={T} K={K}\n')
        f.write('# rng=SeedSequence([seed, experiment_number]); fixed week uses seed directly. See docs/manuscript-numerical.md.\n')
        f.write('# '+note+'\n')
        for index, (name, (columns, rows)) in enumerate(blocks.items()):
            if index:
                f.write('\n\n')
            f.write(f'# block {index}: {name}\n')
            for i, column in enumerate(columns, 1):
                f.write(f'# column {i}: {column}\n')
            for row in rows:
                f.write(' '.join(f'{x:.12g}' for x in row)+'\n')
    return path


def main(number):
    name, _, title, _ = EXPERIMENTS[number]
    p = argparse.ArgumentParser(description=title)
    p.add_argument('--runs', type=int, default=20000, help='reference-noise draws (where applicable; >=100)')
    p.add_argument('--seed', type=int, default=20261207)
    p.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1]/'results'/f'{number}-{name}.dat')
    a = p.parse_args()
    if a.runs < 100 or a.seed < 0:
        p.error('runs must be >=100 and seed nonnegative')
    print(save(number, a.seed, a.runs, a.output))
