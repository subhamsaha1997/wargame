"""Apply fixed daily audit budgets to paired simulated reserve trajectories."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, load, output


def main():
    a=args(__doc__)
    _,days,_,focal,meta=load(a.input_dir,a.tolerance)
    deficit=np.array([x[4] for x in focal]).reshape(len(days),24)
    gain=np.array([x[5] for x in focal]).reshape(len(days),24).sum(axis=1)
    violation=deficit>a.tolerance
    shift=np.where(violation,deficit,0.)
    z=norm.isf(a.alpha)
    rows=[]
    for budget in (1,3,6,24):
        for probability in (.25,.5,1.):
            summaries=[]
            for _ in range(a.runs):
                flags=shift-a.rng.normal(0,a.sigma,deficit.shape)>z*a.sigma
                offered=flags & (a.rng.random(deficit.shape)<probability)
                selected=offered & (np.cumsum(offered,axis=1)<=budget)
                detected=(selected&violation).sum(axis=1)
                used=selected.sum(axis=1)
                false=(selected&~violation).sum(axis=1)
                summaries.append((used.mean(),detected.mean(),false.mean(),
                                  gain.mean(),(gain-a.fine*detected).mean(),
                                  a.audit_cost*used.mean()))
            rows.append((budget,probability,*np.mean(summaries,axis=0)))
    output(a,'Daily fixed-budget audits of simulated SOC reports',
           ['daily-budget','audit-prob-if-alarm','mean-audits-per-day','verified-shortfalls-per-day',
            'audits-without-shortfall-per-day','focal-pre-sanction-net-gain-USD-day',
            'focal-post-sanction-net-gain-USD-day','audit-cost-per-day'],rows,meta,
           ['Concealment, reference noise, screening and audits are simulated over fixed upstream floor-removed trajectories.',
            'Every alert is considered in chronological order; only flagged reports can be audited and every audit consumes one unit.',
            'Audit verifies simulated shortfall perfectly; fixed fine applies per verified hour and no false sanction is modeled.',
            'Payoff change compares paired focal net settlement before further sanctions; audits and fines do not change dispatch.',
            'This is a fixed-policy evaluation, not a strategic response, calibrated detector, or optimal enforcement policy.'])


if __name__=='__main__':
    main()
