"""Independent checks of report calibration, gain bounds and dimension penalty."""
import argparse
from itertools import product
from math import exp, log, sqrt

import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2, ncx2, norm

from fleet import episode, gain_bound


def check_alarms(draws, runs, seed):
    alpha = .005
    threshold = chi2.isf(alpha, 2)
    p5, p10 = alpha, exp(-threshold / 8)
    rng = np.random.default_rng(seed)
    # Sample the fleet's owner mix and fresh weather, not a fixed capability.
    i = rng.integers(0, 10, size=(draws, 1))
    q = 10 + 5*(i % 3) + 5*(rng.random((draws, 2)) < .25 + .5*rng.random((draws, 2)))
    z = rng.standard_normal((draws, 2))
    print(f'(a) threshold={threshold:.8f}, analytic SD5={p5:.6f}, SD10={p10:.6f}, equal halves={(p5+p10)/2:.6f}')
    for clipped in (False, True):
        rates = []
        for sd in (5, 10):
            ref = q + sd*z
            if clipped:
                ref = np.maximum(0, ref)
            rates.append(np.mean(np.sum(((q-ref)/5)**2, axis=1) > threshold))
        # Explicit equal-sized first/second halves on the same simulated tape.
        sd = np.where(np.arange(draws)[:, None] < draws//2, 5, 10)
        ref = q + sd*z
        if clipped:
            ref = np.maximum(0, ref)
        mixed = np.mean(np.sum(((q-ref)/5)**2, axis=1) > threshold)
        print(f'clip={clipped}: SD5={rates[0]:.6f}, SD10={rates[1]:.6f}, midpoint={mixed:.6f}')
    # Actual report denominator: truthful owner-windows, not all owner-windows.
    # Reuse the unmodified fleet kernel; trace column 1 is violation count.
    before = after = alarms = honest = 0
    arm = ('belief', 'D0', 'noise', 50, 50, 1200)
    for rep in range(runs):
        metrics, trace = episode(arm, rep, seed)
        before += sum(10-row[1] for row in trace[:25])
        after += sum(10-row[1] for row in trace[25:])
        alarms += metrics[5]
        honest += metrics[6]
    assert before+after == honest
    weighted = (p5*before+p10*after)/honest
    print(f'belief/D0/noise ({runs} episodes): truthful pre={before:.0f}, post={after:.0f}, post share={after/honest:.6f}')
    print(f'pooled alarms={alarms:.0f}/{honest:.0f}={alarms/honest:.6f}; analytic weighted rate={weighted:.6f}')
    if runs == 100 and seed == 20261210:
        assert abs(alarms/honest - .18991596638655464) < 1e-10
    assert abs(p10 - alpha**.25) < 1e-12


def check_bounds():
    print('\n(b) independent enumeration; per-interval maximizers (q,S,delta)')
    def export(q, report, s, k):
        return min(q, report, k*report/(report+s))
    for k, margins in ((125, (50,-15)), (90, (-15,55)), (65, (100,80))):
        terms = []
        for m in margins:
            candidates = [(m*(export(q,q+d,s,k)-export(q,q,s,k)), (q,s,d))
                          for q,s,d in product(range(10,26,5), range(45,271,5), (-5,0,5))]
            terms.append(max(candidates))
        bound = sum(g for g,_ in terms)
        assert abs(bound-gain_bound(k,margins)) < 1e-10
        if k == 125:
            assert abs(bound-247.41379310344809) < 1e-10
        print(f'K={k}, M={margins}: {bound:.8f}; terms={terms}')


def check_ratios():
    alpha, target = .05, .8
    mu = norm.isf(alpha)+norm.ppf(target)
    print(f'\n(c) mu*={mu:.8f}; exact ratio and asymptotic')
    print('T       lambda_bar       exact      asymptotic')
    # Include 168 and 2048 (the experiment 58 benchmark and plotted endpoint).
    for t in (1, 10, 100, 168, 1000, 2048, 10000):
        threshold = chi2.isf(alpha, t)
        lam = brentq(lambda x: ncx2.sf(threshold,t,x)-target, 0, 10000)
        ratio = sqrt(lam)/mu
        print(f'{t:5d}   {lam:12.6f}   {ratio:8.5f}   {(2*t)**.25/sqrt(mu):10.5f}')
        assert abs(ncx2.sf(threshold,t,lam)-target) < 1e-10
    print('Experiment 58 plots through T=2048; its center panel uses set autoscale y.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--draws', type=int, default=1000000)
    p.add_argument('--runs', type=int, default=100)
    p.add_argument('--seed', type=int, default=20261210)
    a = p.parse_args()
    if a.draws < 2 or a.runs < 1:
        p.error('require draws >= 2 and runs >= 1')
    check_alarms(a.draws,a.runs,a.seed)
    check_bounds()
    check_ratios()
