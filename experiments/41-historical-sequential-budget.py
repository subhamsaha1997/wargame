"""Solve the generator's budget-aware response to fixed audit policies."""
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from common import args, output
from market_game import windows
from sequential_game import solve


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance);byday=defaultdict(list)
    for w in data:byday[w['day']].append(w)
    rows=[]
    for budget in (0,1,3,6):
        for p in (0.,.25,.5,1.):
            result=[solve(day,budget,p,a.fine,a.sigma,a.alpha,a.audit_cost)[0] for day in byday.values()]
            mean=np.mean(result,axis=0)
            rows.append((budget,p,*mean,a.audit_cost*mean[2]))
    output(a,'Budget-aware generator response to committed audits',
           ['daily-audit-budget','audit-prob-after-alarm','generator-expected-utility-USD-day',
            'generator-gross-gain-USD-day','expected-audits-day','expected-verified-reports-day',
            'expected-violating-windows-day','expected-monitor-audit-cost-USD-day'],rows,meta,
           ['Six chronological four-hour windows per day; independent reference errors across windows; no nonalarm audits.',
            'Monitor commits to a constant alarm-conditional audit probability. All audits consume the hard daily budget.',
            'Generator knows all six retrospective scenario windows and the policy; it optimizes exact nonlinear report gain by backward induction.',
            'Fine plus positive gain applies on a verified reporting violation; a finding does not terminate future operation.',
            'Finite report grid, no intertemporal storage feedback, no strategic changes to rival dispatch, no monitor policy optimization.'])


if __name__=='__main__': main()
