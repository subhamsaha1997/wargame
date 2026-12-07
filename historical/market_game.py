"""Finite availability-report games built from historical-input scenarios.

The proportional allocation and payoff are a counterfactual, not the upstream
market dispatch mechanism. Wind HSL stands in for truthful availability.
Other owners' planned requests and realized price are held fixed retrospectively.
"""
import csv
from itertools import product
import numpy as np
from scipy.stats import norm, ncx2, chi2
from common import FOCAL, load

K = 156.95
LEVELS = np.array([0., 2.5, 5., 10., 20.])


def windows(input_dir, tolerance):
    _, days, farms, _, meta = load(input_dir, tolerance)
    records = {}
    with (input_dir/'hourly.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if r['case'] != 'compliant': continue
            key = (r['day'][:10], int(r['hour']), r['farm'])
            if key in records: raise ValueError(f'Duplicate {key}')
            records[key] = r
    output = []
    for di, day in enumerate(days,1):
        for start in range(0,24,4):
            q, other, margin, proxy = [], [], [], []
            for hour in range(start,start+4):
                r=records[(day,hour,FOCAL)]
                wind=float(r['wind']); price=float(r['price'])
                previous = float(records[(day,hour-1,FOCAL)]['wind']) if hour else 0.
                rivals=sum(float(records[(day,hour,farm)]['request']) for farm in farms if farm!=FOCAL)
                if min(wind,rivals,previous)<-1e-7: raise ValueError('Negative availability or rival request')
                q.append(max(wind,0.)); other.append(max(rivals,0.)); margin.append(price);proxy.append(max(previous,0.))
            output.append(dict(day=day, day_index=di, start=start, q=np.array(q),
                               other=np.array(other), margin=np.array(margin), proxy=np.array(proxy)))
    return output, meta


def slopes(q, other, margin):
    total=q+other
    factor=np.zeros_like(q,dtype=float)
    active=(q>0)&(other>0)&(total>K)
    factor[active]=K*other[active]/(total[active]**2)
    minus=np.where(total>K,factor,np.where(q>0,1.,0.))
    return np.maximum(margin,0.)*factor, np.maximum(-margin,0.)*minus


def export(report, q, other):
    total=report+other
    allocation=np.divide(K*report,total,out=np.zeros_like(report,dtype=float),where=total>0)
    return np.minimum(q,np.minimum(report,allocation))


def exact_gain(window, deviations):
    q,other,margin=(window[k] for k in ('q','other','margin'))
    dev=np.asarray(deviations,dtype=float)
    report=q+dev
    if np.any(report < -1e-9): raise ValueError('negative report')
    return ((export(report,q,other)-export(q,q,other))*margin).sum(axis=-1)


def candidates(q, mixed=False):
    """Finite action library; overstatement capped at 20 MW per interval."""
    levels=([-10.,-5.,0.,5.,10.,20.] if mixed else LEVELS)
    v=np.asarray(list(product(levels,repeat=len(q))),dtype=float)
    v=np.maximum(v,-np.asarray(q))
    return np.unique(v,axis=0)


def aligned_power(deviations, weight, sigma, alpha):
    weight=np.asarray(weight); scale=sigma*np.linalg.norm(weight)
    if scale<1e-12:
        return np.zeros(len(deviations))
    return norm.sf(norm.isf(alpha)-deviations@weight/scale)


def chi_power(deviations, sigma, alpha):
    return ncx2.sf(chi2.isf(alpha,deviations.shape[1]),deviations.shape[1],
                   np.sum((deviations/sigma)**2,axis=1))


def best_response(gain, power, deviations, audit_p, fine, theta=0., pnone=0.):
    """Maximize exact gain less expected sanction; honesty wins ties."""
    violated=np.any(np.abs(deviations)>1e-9,axis=1)
    audit=pnone+(audit_p-pnone)*power
    sanction=np.where(violated,fine+(1+theta)*np.maximum(gain,0.),0.)
    utility=gain-audit*sanction
    best=float(utility.max())
    near=np.flatnonzero(utility>=best-1e-9)
    i=near[np.argmin(np.sum(np.abs(deviations[near]),axis=1))]
    return int(i),float(utility[i]),float(audit[i])


def cone_direction(c, cov):
    """Exact two-dimensional nonnegative ellipsoid support direction."""
    c=np.asarray(c,dtype=float);cov=np.asarray(cov,dtype=float)
    if c.shape!=(2,) or cov.shape!=(2,2) or np.any(c<0):
        raise ValueError('Expected nonnegative 2D gain and a 2x2 covariance')
    inv=np.linalg.inv(cov);sigma=float(np.sqrt(c@cov@c))
    if sigma<=1e-12: raise ValueError('Gain vector must be nonzero')
    raw=cov@c/sigma
    if np.all(raw>=-1e-12):
        best=np.maximum(raw,0.)
    else:
        axes=np.diag(1/np.sqrt(np.diag(inv)))
        best=axes[int(np.argmax(axes@c))]
    best/=np.sqrt(best@inv@best)
    return raw,best
