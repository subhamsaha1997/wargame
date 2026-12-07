"""Compare screens using the same finite overstatement action library."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from common import args, output
from market_game import windows, slopes, candidates, exact_gain, aligned_power, chi_power


def blind_gain(gain,power,dev,target):
    valid=(power<=target)&np.any(dev>1e-9,axis=1)
    return max(0.,float(np.max(gain[valid]))) if valid.any() else 0.


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance); rows=[]
    actions=candidates(np.zeros(4)); target=a.target_power
    for w in data:
        true,_=slopes(w['q'],w['other'],w['margin'])
        proxy,_=slopes(w['proxy'],w['other'],w['margin'])
        gain=exact_gain(w,actions)
        ptrue=aligned_power(actions,true,a.sigma,a.alpha)
        pproxy=aligned_power(actions,proxy,a.sigma,a.alpha)
        pomni=chi_power(actions,a.sigma,a.alpha)
        rows.append((w['day_index'],w['start'],blind_gain(gain,ptrue,actions,target),
                     blind_gain(gain,pproxy,actions,target),blind_gain(gain,pomni,actions,target),
                     float(np.max(gain)),int(np.linalg.norm(proxy)<1e-12)))
    output(a,'Matched-screen finite-grid evasion comparison',
           ['day-index','window-start-hour','oracle-aligned-blind-gain-USD','lag-proxy-blind-gain-USD',
            'chi-square-blind-gain-USD','maximum-grid-gain-USD','proxy-is-zero'],rows,meta,
           [f'4-hour pure-overstatement windows; target alarm={target}; alpha={a.alpha}; independent Gaussian errors sigma={a.sigma} MW.',
            'Action grid 0, 2.5, 5, 10, 20 MW per interval; exact nonlinear proportional-allocation payoff.',
            'Oracle screen uses true local overstatement weights; lag screen uses prior-hour HSL proxy; chi-square uses full residual.',
            'Prices and rivals are retrospective scenario proxies held fixed. The proxy is not independently calibrated.',
            'A zero weight vector disables that screen; its alarm probability is zero. Results are finite-grid comparisons, not minimax proofs.'])


if __name__=='__main__': main()
