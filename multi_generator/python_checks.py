"""Smoke parity against archived kernels; no JavaScript runtime required."""
from math import floor
from random_stream import RNG
from numbered import execute, blocks_for
from fleet import campaign, audit_selection
from fleet_runner import COLS

# Reference fingerprints of numeric DAT rows at runs=1, seed=42, generated
# using the archived original kernels. Quantization 1e-5 allows roundoff.
REFERENCE = {64:'4209afa0',65:'86d8a3b9',66:'dcb2cd1b',67:'3c394128',68:'a01316a5',69:'dc3d05c7',70:'7ea59ba5',71:'dde01239',72:'3c87720',73:'3efc0592',74:'3da9e887',75:'a889f533',76:'479ee47d',77:'6b0ffc60',78:'53cac907'}


def fingerprint(rows):
    h=2166136261
    for row in rows:
        for x in row:
            value='null' if x is None else str(floor(x*1e5+.5))
            for c in value+';': h=((h^ord(c))*16777619)&0xffffffff
    return format(h,'x')


def check_propensities(draws=50000):
    r=RNG(42); n=10; risk=[3,3,3,1,1,0,0,0,0,0]
    errors=[]
    for optional in (False,True):
        actual=[0]*n; expected=[0.]*n
        for _ in range(draws):
            rho=.37; low=1; frac=.6; slots=low+(r()<frac); mix=r(); order=[r() for _ in range(n)]; tie=[r() for _ in range(n)]
            selected,prop,exp=audit_selection(n,risk,order,tie,rho,low,frac,slots,mix,optional)
            assert len(selected)<=slots and abs(sum(prop)-exp)<1e-8
            for i in range(n): actual[i]+=i in selected; expected[i]+=prop[i]
        err=max(abs(a-b)/draws for a,b in zip(actual,expected)); assert err<.012
        errors.append(err)
    return errors


def check_reference(number):
    if number<=70:
        p=execute(number,1,42); rows=[r for _,_,b in blocks_for(number,p['summary']) for r in b]
    else:
        p=campaign(number,1,42); rows=[[r[k] for k in COLS] for r in p['summary']]
    digest=fingerprint(rows)
    assert digest==REFERENCE[number],f'experiment {number}: {digest} != {REFERENCE[number]}'
    return digest


if __name__=='__main__':
    print('Maximum audit propensity discrepancy:',check_propensities())
    for n in range(64,79): print(n,check_reference(n),flush=True)
