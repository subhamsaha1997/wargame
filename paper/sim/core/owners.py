"""Private forecast, audit-risk estimators and the uniform-audit game (90, 92)."""
from functools import lru_cache
import numpy as np
from .fleet import A, GRID, N, gain

M = (50, -15)
F = 1200
ACTIONS = np.array(A)
BASE = 10 + 5*(np.arange(N)%3)
GRID = np.array(GRID)
THETA = [(a/4,b/4) for a in range(5) for b in range(5-a)] + [(1/3,1/3)]

@lru_cache(None)
def model(i, high):
    """Private capability-conditioned parametric distribution of rival reports."""
    nodes, weights = np.polynomial.legendre.leggauss(10)
    p = .5 + .25*nodes
    weights = weights*(p if high else 1-p)
    weights /= weights.sum()
    out = np.zeros((len(THETA),len(GRID)))
    for j,(down,up) in enumerate(THETA):
        for prob,w in zip(p,weights):
            one = np.convolve([1-prob,prob],[down,1-down-up,up])
            dist = np.array([1.])
            for _ in range(N-1):
                dist = np.convolve(dist,one)
            start = (BASE.sum()-BASE[i])//5-(N-1)
            out[j,start:start+len(dist)] += w*dist
    return out

@lru_cache(None)
def gain_table(K):
    return np.array([[[[gain(q,int(d[t]),int(s),K,M[t]) for s in GRID] for d in A] for q in (10,15,20,25)] for t in range(2)])

def update_risk(method, p, count, hits, selected, audited, truth):
    count[selected] += 1
    hits[selected] += audited
    if method == 'ema':
        p[selected] = .8*p[selected]+.2*audited
    elif method == 'empirical':
        p[selected] = hits[selected]/count[selected]
    elif method == 'beta':
        p[selected] = (10*truth+hits[selected])/(10+count[selected])
    elif method == 'pooled':
        p[:] = (10*truth+hits.sum(axis=-1,keepdims=True))/(10+count.sum(axis=-1,keepdims=True))


def feedback_mask(report, schedule, K):
    """Only public clearing feedback enters the forecasting update."""
    exact = (schedule>0)&(schedule<report)
    ratio = np.divide(K*report,schedule,out=np.zeros_like(schedule,dtype=float),where=schedule>0)
    revealed = np.rint((ratio-report)/5)*5
    mask = np.where(exact[...,None],GRID==revealed[...,None],GRID<=K-report[...,None])
    return np.where((report==0)[...,None],True,mask), exact


def expected_positive(table, q, belief, eg):
    """Positive part of the sum, integrated under product predictive marginals."""
    pos = np.zeros_like(eg)
    for a in range(1,len(A)):
        if A[a][0]*A[a][1]>0:
            # Opposite signed gains under the nominal opposite-signed margins.
            for x in (10,15,20,25):
                for y in (10,15,20,25):
                    mask = (q[:,:,0]==x)&(q[:,:,1]==y)
                    mat = np.maximum(0,table[0,(x-10)//5,a,:,None]+table[1,(y-10)//5,a,None,:])
                    pos[:,:,a][mask] = np.sum((belief[:,:,0][mask]@mat)*belief[:,:,1][mask],axis=-1)
        else:
            pos[:,:,a] = np.maximum(0,eg[:,:,a])
    return pos


def uniform_audit(rng, runs, p):
    """Report-independent randomized quotas with exact conditional inclusion p."""
    low = int(p*N+1e-9)
    quota = low+(rng.random(runs)<p*N-low)
    order = rng.random((runs,N)).argsort(axis=1).argsort(axis=1)
    audited = order<quota[:,None]
    assert np.all(audited.sum(axis=1)==quota) and np.all(quota<=3)
    return audited


def campaign_arm(runs, seed, H, K, method, risk, p, explore, corrected, fixed=False, decay=0.):
    """Vectorize independent episodes; reset independent streams for every arm."""
    rng = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(4)]
    shape = (runs,N,2,len(GRID))
    belief = np.full(shape,1/len(GRID))
    counts = np.ones(shape)/len(GRID)
    posterior = np.full((runs,N,2,len(THETA)),1/len(THETA))
    prob = np.full((runs,N,len(A)),p)
    visits = np.zeros_like(prob); hits = np.zeros_like(prob)
    rr,ii = np.indices((runs,N)); tt = np.arange(2)[None,None,:]
    table = gain_table(K)
    paths = []
    # (rep, owner, interval, parameter, aggregate)
    models = np.array([[model(i,h) for h in (0,1)] for i in range(N)])
    for _ in range(H):
        weather = rng[0].random((runs,1,2))
        high = (rng[0].random((runs,N,2)) < .25+.5*weather).astype(int)
        q = BASE[None,:,None]+5*high
        if method == 'bayes':
            likelihood = models[ii[:,:,None],high]
            belief = np.einsum('ritp,ritps->rits',posterior,likelihood)
        gs = table[tt,(q-10)//5]
        eg = np.einsum('ritas,rits->ria',gs,belief)
        pos = expected_positive(table,q,belief,eg) if corrected else np.maximum(0,eg)
        score = eg-prob*(pos+F); score[:,:,0]=0
        greedy = (score >= score.max(axis=-1,keepdims=True)-1e-9).argmax(axis=-1)
        random_action = rng[1].integers(len(A),size=(runs,N)); exploratory = rng[1].random((runs,N))<explore
        chosen = np.where(exploratory,random_action,greedy)
        if fixed:
            chosen = random_action
        reports = q+ACTIONS[chosen]
        rival = reports.sum(axis=1,keepdims=True)-reports
        schedule = np.minimum(reports,K*reports/(reports+rival))
        mask, exact = feedback_mask(reports,schedule,K)
        assert np.array_equal(exact,reports+rival>K)
        idx = rival//5
        assert np.all((idx>=0)&(idx<len(GRID)))
        actual = gs[rr[:,:,None],ii[:,:,None],tt,chosen[:,:,None],idx].sum(axis=-1)
        all_gain = np.take_along_axis(gs,idx[:,:,:,None,None],axis=-1)[...,0].sum(axis=2)
        oracle = all_gain-p*(np.maximum(0,all_gain)+F); oracle[:,:,0]=0
        greedy_regret = oracle.max(axis=-1)-oracle[rr,ii,greedy]
        audited = uniform_audit(rng[2],runs,p)
        gross = np.maximum(0,actual); sanction = audited*(chosen!=0)*(gross+F)
        export = np.minimum(q,schedule)
        assert np.all(export.sum(axis=1)<=K+1e-8) and np.all(export<=q)
        settlement = (export*np.array(M)).sum(axis=-1)-sanction
        cdf = belief.cumsum(axis=-1)
        crps = 5*((cdf-(GRID>=rival[...,None]))**2).sum(axis=-1)
        chosen_idx = (rr,ii,chosen)
        avoided = np.ones_like(prob,dtype=bool); avoided[chosen_idx]=False
        vals = [
            np.mean(chosen != 0, axis=1), np.mean(greedy != 0, axis=1),
            (gross * ~audited).sum(axis=1), settlement.sum(axis=1),
            greedy_regret.mean(axis=1), crps.mean(axis=(1, 2)),
            prob[chosen_idx].mean(axis=1),
            np.mean(np.where(avoided, prob, 0), axis=(1, 2)) * len(A)/(len(A)-1),
            audited.sum(axis=1),
        ]
        paths.append(np.stack(vals,axis=-1))
        update_risk(risk, prob, visits, hits, chosen_idx, audited, p)
        if decay:
            # Only idle actions drift toward the common initial belief.
            prob[avoided] += decay * (p - prob[avoided])
        if method == 'track':
            b=(.98*belief+.02/len(GRID))*mask; belief=np.where((reports==0)[...,None],belief,b/b.sum(axis=-1,keepdims=True))
        elif method == 'empirical':
            b=belief*mask; counts+=(reports!=0)[...,None]*b/b.sum(axis=-1,keepdims=True); belief=counts/counts.sum(axis=-1,keepdims=True)
        elif method == 'bayes':
            l = np.einsum('ritps,rits->ritp',likelihood,mask)
            posterior *= l; den=posterior.sum(axis=-1,keepdims=True)
            if np.any(den<=0): raise ValueError('observation outside Bayesian support')
            posterior /= den
    path = np.stack(paths,axis=1)
    audits = path[:, :, COLS.index('audits')].sum(axis=1)
    assert np.all(audits <= H * np.ceil(N*p))
    if (N*p).is_integer():
        assert np.all(audits == H*N*p)
    return path


COLS = ('violation', 'greedy_violation', 'unrecovered', 'settlement',
        'greedy_regret', 'crps', 'selected_risk', 'avoided_risk', 'audits')
