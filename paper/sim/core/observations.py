"""Finite-support observation classes, identified decisions and exact audit bands."""
from itertools import product
from fractions import Fraction as Q
from functools import lru_cache
import numpy as np
from .owners import BASE,M,F
from .fleet import A
from .settlement import settle

FLEET = tuple(map(int,BASE))
TYPES = tuple(sorted(set(FLEET)))
CAPS = (125,175,200)
RATES = (0,30,50,60,100)


@lru_cache(None)
def hour_states(base):
    # Polynomial mixture of degree ten integrated by six Gauss-Legendre nodes.
    nodes,weights = np.polynomial.legendre.leggauss(6)
    law = np.zeros((2,28))
    for z,w in zip(nodes,weights):
        p = .5+.25*z
        one = np.convolve([1-p,p],[1/3]*3)
        rival = np.ones(1)
        for _ in range(9):
            rival = np.convolve(rival,one)
        law += w/2*np.outer([1-p,p],rival)
    low = sum(FLEET)-base-45
    return [(Q(base+5*i),Q(low+5*j),law[i,j]) for i,j in np.ndindex(law.shape)]


def hour(base,k,rate,rule,m):
    rows = []
    for q,s,w in hour_states(base):
        a,_,_,cash = settle(q,q,s,k,m,rate,rule)
        gains = {d:settle(q,q+d,s,k,m,rate,rule)[3]-cash for d in (-5,0,5)}
        rows.append(((q,a),gains,w))
    return rows


@lru_cache(maxsize=9)
def observations(base,k,rate,rule):
    """One class per truthful capability and award pair. Include all feasible rivals."""
    first,second = (hour(base,k,rate,rule,m) for m in M)
    groups = {}
    for (y,u,w),(z,v,h) in product(first,second):
        best = max(u[a]+v[b] for a,b in A[1:])
        groups.setdefault((y,z),[]).append((best,w*h))
    return [(min(vals)[0],max(vals)[0],vals) for vals in groups.values()]


def threshold(g):
    return g/(F+g) if g>0 else 0


def ambiguity(groups,p=Q(1,10)):
    mass = positive = strict = unknown = 0.
    n = 0
    for low,high,states in groups:
        weight = sum(w for _,w in states)
        if low!=high:
            unknown += weight
        if threshold(low)<=p<threshold(high):
            mass += weight
            n += 1
            positive += sum(w for g,w in states if threshold(g)>p)
            if low-p*(F+max(0,low))<0:
                strict += weight
    return np.array([len(groups),n,unknown,mass,strict,positive])


def intervals(groups):
    """Union of half-open intervals making the existence of a profit ambiguous."""
    merged = []
    for l,h in sorted((threshold(x),threshold(y)) for x,y,_ in groups):
        if l>=h:
            continue
        if merged and l<=merged[-1][1]:
            merged[-1][1] = max(merged[-1][1],h)
        else:
            merged.append([l,h])
    return merged


def requirements(groups):
    bad = intervals(groups)
    first = bad[0][1] if bad and bad[0][0]==0 else 0
    last = bad[-1][1] if bad else 0
    return first,last,threshold(max(h for _,h,_ in groups))


def fleet(k,rate,rule):
    return [observations(b,k,rate,rule) for b in TYPES]
