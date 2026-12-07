"""Optimize a bounded report against a committed monitoring policy."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from common import args, output
from market_game import windows, slopes, candidates, exact_gain, aligned_power, best_response


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance); rows=[]
    actions=candidates(np.zeros(4))
    for screen in (0,1):
        for fine in (0.,25.,100.,500.):
            for audit in (0.,.25,.5,1.):
                outcomes=[]
                for w in data:
                    true,_=slopes(w['q'],w['other'],w['margin'])
                    proxy,_=slopes(w['proxy'],w['other'],w['margin'])
                    weight=(true if screen==0 else proxy)
                    gain=exact_gain(w,actions)
                    power=aligned_power(actions,weight,a.sigma,a.alpha)
                    i,utility,p_audit=best_response(gain,power,actions,audit,fine)
                    violated=np.any(actions[i]>1e-9)
                    outcomes.append((float(violated),gain[i],utility,float(actions[i].sum()),power[i],p_audit,
                                     float(np.linalg.norm(weight)<1e-12)))
                rows.append((screen,fine,audit,*np.mean(outcomes,axis=0)))
    output(a,'Generator best response to committed monitoring',
           ['screen-0-oracle-1-proxy','fine-USD','audit-prob-after-alarm','violation-fraction',
            'mean-exact-gross-gain-USD','mean-expected-utility-USD','mean-total-overstatement-MW',
            'mean-alarm-prob','mean-audit-prob','zero-weight-window-fraction'],rows,meta,
           ['Each window is a separate 4-hour static game: generator knows the model and chooses the best finite overstatement vector.',
            'Exact nonlinear payoff under the proportional rule with retrospective weather, rivals and price proxies; dispatch does not reoptimize.',
            'Gaussian independent reference noise; one-sided alarm; no nonalarm audits; perfect verification.',
            'For a violating report, sanction = fixed fine + positive exact gain (no double recovery). Honesty is unsanctioned; ties choose the smallest deviation.',
            'Monitor commits to its stated policy. This computes a finite-library best response, not a full equilibrium or real-world deterrence.'])


if __name__=='__main__': main()
