"""Stress predictable weights under an envelope and a missed interval."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, output
from market_game import windows, slopes, candidates, aligned_power


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance); actions=candidates(np.zeros(4));rows=[]
    mu=norm.isf(a.alpha)+norm.ppf(a.target_power)
    for sigma in (.25,.5,1.,2.,4.):
        if sigma*mu > 20:
            raise ValueError('Oracle extremal point may leave the [0,20] box; adjust alpha or target power')
        for eps in (0.,.25,.6):
            ratios=[];missed=[];miss_count=0
            for w in data:
                c,_=slopes(w['q'],w['other'],w['margin'])
                if np.linalg.norm(c)<1e-12:continue
                gain=actions@c
                # c <= chat <= (1+eps)c componentwise.
                envelope=c*(1+eps*np.linspace(0,1,4))
                p=aligned_power(actions,envelope,sigma,a.alpha)
                valid=(p<=a.target_power)&np.any(actions>0,axis=1)
                evasion=max(0.,float(gain[valid].max())) if valid.any() else 0.
                oracle=sigma*np.linalg.norm(c)*mu
                ratios.append(evasion/oracle)
                bad=envelope.copy();bad[np.argmax(c)]=0.
                pb=aligned_power(actions,bad,sigma,a.alpha)
                blind=(pb<=a.target_power)&np.any(actions>0,axis=1)
                missed.append(max(0.,float(gain[blind].max())) if blind.any() else 0.)
                miss_count+=1
            rows.append((sigma,eps,len(ratios),float(np.mean(ratios)) if ratios else np.nan,
                         float(np.max(ratios)) if ratios else np.nan,(1+eps)**2,
                         float(np.mean(missed)) if missed else np.nan,miss_count))
    output(a,'Predictable-weight envelope and missed-regime stress',
           ['reference-sigma-MW','relative-error-epsilon','active-windows','mean-grid-oracle-ratio',
            'max-grid-oracle-ratio','theoretical-envelope-bound','mean-missed-regime-blind-linear-gain-USD','missed-windows'],rows,meta,
           ['This test uses linear surrogate gain c^T delta, zero tolerance and independent Gaussian reference errors.',
            'Oracle denominator is sigma*||c||*(z(1-alpha)+z(target)); its extremal direction fits the [0,20]^4 box at these settings.',
            'Envelope weights c <= chat <= (1+epsilon)c; missed-regime stress sets the largest true positive coordinate to zero.',
            'The feasible action grid is finite; an empirical ratio below the analytical bound is not a proof or a market calibration.'])


if __name__=='__main__': main()
