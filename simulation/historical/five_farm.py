"""Five-farm fixed-rival availability-report counterfactual, independent errors."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2, ncx2, norm

K = 156.95
ALPHA = .05
TARGET = .8
CAPS = (5., 10., 20.)
SDS = (1., 5.)
FARMS = tuple(f'ANCHOR_WIND{i}' for i in range(1, 6))


def load(input_dir):
    path = Path(input_dir) / 'hourly.csv'
    meta = json.loads((Path(input_dir) / 'manifest.json').read_text())
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != meta['hourly_sha256']:
        raise ValueError('Historical input does not match manifest')
    records = {}
    for row in csv.DictReader(raw.decode().splitlines()):
        if row['case'] != 'compliant':
            continue
        day = row['day'][:10]
        key = (day, row['farm'], int(row['hour']))
        values = np.array([float(row[k]) for k in ('wind', 'request', 'price')])
        if key in records or row['converged'].lower() != 'true':
            raise ValueError(f'Duplicate or nonconverged record: {key}')
        if not np.isfinite(values).all() or np.min(values[:2]) < -1e-7:
            raise ValueError(f'Invalid availability, request or price: {key}')
        values[:2] = np.maximum(values[:2], 0.)
        records[key] = values
    days = sorted({key[0] for key in records})
    expected = {(day, farm, h) for day in days for farm in FARMS for h in range(24)}
    if not days or set(records) != expected:
        raise ValueError('Expected complete compliant five-farm days')
    data = np.array([[[records[day, farm, h] for h in range(24)] for farm in FARMS] for day in days])
    if not np.allclose(data[..., 2], data[:, :1, :, 2], atol=1e-9, rtol=0):
        raise ValueError('Owners do not share the same price')
    return days, data, meta


def weights(q, s, p):
    total = q + s
    congested = (q > 0) & (total > K)
    factor = np.divide(K*s, total**2, out=np.zeros_like(q), where=congested)
    return np.maximum(p, 0)*factor, np.maximum(-p, 0)*np.where(congested, factor, q > 0)


def exports(l, q, s):
    return np.minimum(np.minimum(q, l), np.divide(K*l, l+s, out=np.zeros_like(l), where=l+s > 0))


def root_decreasing(f, hi=1.):
    while f(hi) > 0:
        hi *= 2
    return brentq(f, 0., hi, xtol=1e-13, rtol=1e-14)


def exact_program(q, s, p, cap, *, w=None, budget=None, radius=None):
    """Globally solve the independent-error box/halfspace or box/ball problem.

    Nonprofitable hours can be deleted without increasing either constraint.
    Returns a feasible deviation, exact payoff and Lagrangian upper bound.
    A zero-weight screen is interpreted as disabled (no score constraint).
    """
    c, _ = weights(q, s, p)
    active = c > 0
    d = q+s
    a = np.maximum(p, 0)*K*s
    b = np.where(active, cap, 0.)
    finite = active & (q < K)
    b[finite] = np.clip(q[finite]*s[finite]/(K-q[finite])-q[finite], 0, cap)
    base = exports(q, q, s)
    gain = lambda u: float(p @ (exports(q+u, q, s)-base))
    if (w is None) == (radius is None):
        raise ValueError('Choose exactly one score or ball constraint')
    if w is not None:
        if np.any(w < 0) or budget is None or budget < 0:
            raise ValueError('Invalid score budget')
        paid = active & (w > 0)
        def response(lam):
            u = b.copy()
            if lam > 0:
                u[paid] = np.clip(np.sqrt(a[paid]/(lam*w[paid]))-d[paid], 0, b[paid])
            return u
        cost = lambda u: float(w@u)
        limit = float(budget)
    else:
        if radius < 0:
            raise ValueError('Invalid ball radius')
        def response(lam):
            if lam == 0:
                return b.copy()
            # Lagrangian cost is lambda * ||u||^2, hence g' = 2*lambda*u.
            u = b.copy()
            for t in np.flatnonzero(b > 0):
                f = lambda x: a[t]/(d[t]+x)**2-2*lam*x
                if f(b[t]) < 0:
                    u[t] = brentq(f, 0, b[t], xtol=1e-12)
            return u
        cost = lambda u: float(u@u)
        limit = float(radius**2)
    u = b.copy()
    if cost(u) <= limit:
        lam = 0.
    elif limit == 0:
        if w is not None:
            u[w > 0] = 0
        else:
            u[:] = 0
        return u, gain(u), gain(u)
    else:
        lam = root_decreasing(lambda z: cost(response(z))-limit)
        u = response(lam)
    dual = gain(u) + lam*(limit-cost(u))
    if cost(u) > limit:
        scale = limit/cost(u)
        if w is None:
            scale = np.sqrt(scale)
        u *= scale
    value = gain(u)
    if abs(dual-value) > 1e-6*max(1., abs(value)) or cost(u) > limit+1e-7:
        raise RuntimeError('Exact-program primal/dual check failed')
    return u, value, max(dual, value)


def linear_ball(c, cap, radius):
    b = np.where(c > 0, cap, 0.)
    if np.linalg.norm(b) <= radius:
        return float(c@b)
    if radius == 0:
        return 0.
    def response(lam):
        return b if lam == 0 else np.minimum(b, c/lam)
    lam = root_decreasing(lambda z: np.linalg.norm(response(z))-radius)
    return float(c@response(lam))


def maximum_fine(alpha, maximum):
    if maximum <= 0:
        return 0., 0.
    z = norm.isf(alpha)
    f = lambda x: x*(1/norm.cdf(x-z)-1)
    # f'(x) has the sign of H(x-z)-x, where H(y)=Phi(y)Phi(-y)/phi(y).
    # H'(y)=1-2Phi(y)+y H(y)<1 (Mills bound for y>=0), so the root is unique.
    g = lambda x: norm.cdf(x-z)*norm.sf(x-z)-x*norm.pdf(x-z)
    binding = maximum if g(maximum)>=0 else brentq(g, 0, maximum, xtol=1e-13)
    return f(binding), binding


def evaluate(q, s, p, proxy, cap, sd, radius):
    cp, cm = weights(q, s, p)
    wp, _ = weights(proxy, s, p)
    sc, sm = sd*np.linalg.norm(cp), sd*np.linalg.norm(cm)
    mu = norm.isf(ALPHA)+norm.ppf(TARGET)
    score = lambda w, m=mu: exact_program(q, s, p, cap, w=w, budget=m*sd*np.linalg.norm(w))
    _, aligned, a_dual = score(cp)
    _, proxy_evasion, p_dual = score(wp)
    _, omnibus, o_dual = exact_program(q, s, p, cap, radius=sd*radius)
    _, full, _ = score(np.zeros_like(cp))
    linear = min(mu*sc, cap*cp.sum())
    linear_omnibus = linear_ball(cp, cap, sd*radius)
    neutral = np.where((q+s < K) & (p < 0), cap, 0.)
    shift = float(cm@neutral/sm) if sm else 0.
    neutral_gain = float(p@(exports(q+neutral, q, s)-exports(q, q, s)))
    if abs(neutral_gain)>1e-7 or abs(cp@neutral)>1e-7:
        raise RuntimeError('Neutral witness changes gain or aligned score')
    # Under independent errors c+ and c- have disjoint support. If a tail
    # has zero weights, disable it rather than manufacturing a random alarm.
    opposite = norm.sf(norm.isf(ALPHA/2)+shift) if sm else 0.
    union_mu = norm.isf(ALPHA/2)-norm.ppf((1-TARGET)/(1-opposite))
    _, union_witness, _ = score(cp, union_mu)
    _, bonf_upper, _ = score(cp, norm.isf(ALPHA/2)+norm.ppf(TARGET))
    # The exact union evasion is bracketed by these two values. No claim
    # that a negative-margin congested deviation remains payoff-neutral.
    maximum = min(6., cap*cp.sum()/sc) if sc else 0.
    kappa, binding = maximum_fine(ALPHA/2, maximum)
    alarm = norm.sf(norm.isf(ALPHA/2)-binding)
    kappa_lower = binding*(1/(alarm+(1-alarm)*opposite)-1) if sc else 0.
    theta_lower = 1/(ALPHA/2+(1-ALPHA/2)*opposite)-1 if sc else 0.
    omitted = cp.copy()
    if sc:
        omitted[np.argmax(cp)] = 0.
    _, omitted_evasion, _ = score(omitted)
    return dict(active=int(np.count_nonzero(cp)), withholding=int(np.count_nonzero(cm)),
                neutral_hours=int(np.count_nonzero(neutral)), congested=int(np.count_nonzero(q+s>K)),
                negative=int(np.count_nonzero(p<0)), zero_q=int(np.count_nonzero(q==0)),
                sigma_plus=float(sc), sigma_minus=float(sm), aligned=aligned, omnibus=omnibus,
                proxy=proxy_evasion, omitted=omitted_evasion, full=full, linear_aligned=float(linear),
                linear_omnibus=linear_omnibus, proxy_missed=int(np.count_nonzero((cp>0)&(wp==0))),
                proxy_false=int(np.count_nonzero((cp==0)&(wp>0))), shift=shift, opposite_alarm=float(opposite),
                union_lower=union_witness, union_upper=bonf_upper, kappa_lower=float(kappa_lower),
                kappa_upper=float(kappa), theta_lower=float(theta_lower), theta_upper=39. if sc else 0.,
                fixed_fine_lower=float(sc*kappa_lower), fixed_fine_upper=float(sc*kappa),
                dual_gap=max(a_dual-aligned, p_dual-proxy_evasion, o_dual-omnibus))


def calculate(days, data):
    radius = brentq(lambda r: ncx2.sf(chi2.isf(ALPHA,24),24,r*r)-TARGET, 0, 20)
    rows = []
    for di, day in enumerate(days):
        for i, farm in enumerate(FARMS):
            q, _, p = data[di,i].T
            s = data[di,np.arange(5)!=i,:,1].sum(axis=0)
            proxy = np.r_[0., q[:-1]]  # no look-ahead; daily reset as in experiments 37-45
            for cap in CAPS:
                for sd in SDS:
                    rows.append(dict(day=day, day_index=di+1, farm=i+1, cap=cap, sd=sd,
                                     **evaluate(q,s,p,proxy,cap,sd,radius)))
    return rows


def summarize(rows):
    a = [r for r in rows if r['cap']==20 and r['sd']==5]
    active = [r for r in a if r['aligned']>1e-8]
    mean = lambda key, group=a: float(np.mean([r[key] for r in group]))
    return dict(windows=len(a), active_windows=len(active), active_hours=sum(r['active'] for r in a),
                proxy_missed=sum(r['proxy_missed'] for r in a), mean_aligned=mean('aligned'),
                mean_omnibus=mean('omnibus'), mean_proxy=mean('proxy'),
                better=sum(r['omnibus']>r['aligned']+1e-7 for r in active),
                worse=sum(r['omnibus']<r['aligned']-1e-7 for r in active),
                median_ratio=float(np.median([r['omnibus']/r['aligned'] for r in active])) if active else None,
                max_shift=max(r['shift'] for r in a), shift_ge_3=sum(r['shift']>=3 for r in a),
                max_dual_gap=max(r['dual_gap'] for r in a),
                mean_union_lower=mean('union_lower'),mean_union_upper=mean('union_upper'),
                by_farm=[dict(farm=i, **{key:mean(key,[r for r in a if r['farm']==i]) for key in
                        ('aligned','omnibus','proxy','fixed_fine_lower','fixed_fine_upper')}) for i in range(1,6)])


def figure_blocks(days, data, rows):
    """Plot-only aggregates; preserve the existing optimization rows and means."""
    primary = [r for r in rows if r['cap']==20 and r['sd']==5]
    mean = lambda a, k: float(np.mean([r[k] for r in a]))
    both_active = [r for r in primary if r['sigma_plus']>0 and r['sigma_minus']>0]
    example = max(both_active or primary, key=lambda r:r['shift'])['day']
    sample = data[days.index(example)]
    q, _, p = sample[1].T
    s = sample[np.arange(5)!=1,:,1].sum(axis=0)
    operating = np.column_stack((np.arange(1,25),p,q+s,np.full(24,K)))
    heatmap = []
    for i in range(5):
        q, _, p = sample[i].T
        s = sample[np.arange(5)!=i,:,1].sum(axis=0)
        cp,cm = weights(q,s,p)
        heatmap.append(np.column_stack((np.arange(1,25),np.full(24,i+1),cp-cm)))
    farm = []
    for i in range(1,6):
        a = [r for r in primary if r['farm']==i]
        farm.append([i]+[mean(a,k) for k in ('union_lower','union_upper','omnibus','aligned','proxy',
                                             'fixed_fine_lower','fixed_fine_upper','full')])
    precision = []
    for sd in SDS:
        a = [r for r in rows if r['cap']==20 and r['sd']==sd]
        precision.append([sd]+[mean(a,k) for k in ('aligned','proxy','omitted','omnibus','union_lower')])
    masking = []
    for day in days:
        a = [r for r in primary if r['day']==day]
        both = [r['shift'] for r in a if r['sigma_plus']>0 and r['sigma_minus']>0]
        no_tail = sum(r['sigma_plus']>0 and r['sigma_minus']==0 for r in a)
        no_gain = sum(r['sigma_plus']==0 for r in a)
        bounds = [np.mean(both),min(both),max(both)] if both else [np.nan]*3
        masking.append([day,*bounds,len(both),no_tail,no_gain])
    return example,operating,heatmap,farm,precision,masking


def write_figure_blocks(f, days, data, rows):
    example,operating,heatmap,farm,precision,masking = figure_blocks(days,data,rows)
    f.write('\n\n# block 2: selected_day '+example+'; hour price_usd_per_mwh focal_truth_plus_fixed_rivals_mw connection_mw\n')
    np.savetxt(f,operating,fmt='%.12g')
    f.write('\n\n# block 3: selected_day '+example+'; hour farm signed_gain_weight (overstatement positive, withholding negative)\n')
    for i, block in enumerate(heatmap):
        if i:
            f.write('\n')
        np.savetxt(f,block,fmt='%.12g')
    f.write('\n\n# block 4: farm strategic_union_lower strategic_union_upper omnibus aligned lagged fixed_fine_lower fixed_fine_upper max_box_gain\n')
    np.savetxt(f,farm,fmt='%.12g')
    f.write('\n\n# block 5: reference_sd aligned lagged omitted omnibus strategic_union_lower (cap 20)\n')
    np.savetxt(f,precision,fmt='%.12g')
    f.write('\n\n# block 6: date mean_shift min_shift max_shift both_tails_active withholding_tail_absent no_profitable_overstatement\n')
    for day,*values in masking:
        f.write(day+' '+' '.join('NaN' if np.isnan(v) else format(v,'.12g') for v in values)+'\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,default=Path(os.environ.get('WARGAME_HISTORICAL_INPUT',str(Path(__file__).resolve().parents[2]/'results/historical/baseline'))))
    p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[2]/'results/63-five-farm-application.dat')
    p.add_argument('--runs',type=int,default=100,help='Accepted for runner compatibility; deterministic calculation')
    p.add_argument('--seed',type=int,default=20261207,help='Accepted for runner compatibility; no random draws')
    args = p.parse_args()
    days,data,meta = load(args.input_dir)
    rows = calculate(days,data)
    summary = summarize(rows)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    cols = [k for k in rows[0] if k!='day']
    with args.output.open('w') as f:
        f.write('# Five-farm fixed-rival counterfactual; independent Gaussian reference noise; no observed misconduct\n')
        f.write('# provenance='+json.dumps(meta,sort_keys=True)+'\n# summary='+json.dumps(summary,sort_keys=True)+'\n')
        f.write('# days='+','.join(days)+'\n')
        f.write('# block 0: '+ ' '.join(cols)+'\n')
        np.savetxt(f,[[r[k] for k in cols] for r in rows],fmt='%.12g')
        f.write('\n\n# block 1: farm aligned omnibus proxy fixed_fine_lower fixed_fine_upper\n')
        np.savetxt(f,[[r[k] for k in ('farm','aligned','omnibus','proxy','fixed_fine_lower','fixed_fine_upper')] for r in summary['by_farm']],fmt='%.12g')
        write_figure_blocks(f,days,data,rows)
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':
    main()
