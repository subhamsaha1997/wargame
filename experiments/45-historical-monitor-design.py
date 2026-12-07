"""Compare simple committed policies against budget-aware generator responses."""
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from common import args, output
from market_game import windows
from sequential_game import solve


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance); groups=defaultdict(list)
    for w in data: groups[w['day']].append(w)
    rows=[]
    for budget in (1,3,6):
        for kind in (0,1):
            choices=[]
            for p in (0.,.25,.5,.75,1.):
                day=np.array([solve(group,budget,p,a.fine,a.sigma,a.alpha,a.audit_cost,
                                    pnone=(p if kind==1 else 0.))[0] for group in groups.values()])
                avg=day.mean(axis=0)
                choices.append((p,*avg))
            for cost in (0.,5.,25.,100.):
                # Minimize expected reporting gain as an assumed harm proxy,
                # plus the monitor's audit cost; fines are transfers.
                ranked=sorted(choices,key=lambda x:(x[2]+cost*x[3],x[3],x[0]))
                p,utility,gross,audits,verified,violating=ranked[0]
                rows.append((budget,kind,cost,p,gross,audits,gross+cost*audits,
                             utility,verified,violating))
    output(a,'Committed monitor policy design on a finite grid',
           ['daily-budget','policy-0-alarm-only-1-uniform','audit-cost-USD','chosen-audit-prob',
            'expected-generator-gross-gain-USD','expected-audits','monitor-objective-USD',
            'generator-expected-utility-USD','verified-violations','violating-windows'],rows,meta,
           ['For each policy, compute an offline generator best response by backward induction over six 4-hour windows.',
            'Monitor selects a single constant probability from {0,.25,.5,.75,1}; it commits and anticipates that response.',
            'Monitor objective is expected reporting gain plus audit cost, using gain as a hypothetical harm proxy; fine is treated as a transfer.',
            'Alarm-only audits follow flags; uniform audits ignore flags. All audits consume the hard daily budget.',
            'This is a finite-policy leader problem, not a welfare calibration or a noncommitment equilibrium.'])


if __name__=='__main__': main()
