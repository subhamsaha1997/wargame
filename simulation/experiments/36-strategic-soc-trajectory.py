"""SOC trajectory, strategic report, reference, alarm and audit markers."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, load, output


def main():
    a=args(__doc__)
    _,days,_,focal,meta=load(a.input_dir,a.tolerance)
    counts={d:sum(x[4]>a.tolerance for x in focal if x[0]==d) for d in days}
    day=a.day or max(days,key=lambda d:(counts[d],d))
    if day not in days: raise ValueError(f'Day {day} not in prepared data')
    obs=[x for x in focal if x[0]==day]
    soc=np.array([x[3] for x in obs]); deficit=np.array([x[4] for x in obs])
    # The upstream model uses floor H/eta = .2*P/eta. Infer from positive deficits
    # so rounding the displayed floor does not alter the model comparison.
    idx=deficit>a.tolerance
    if not np.any(idx): raise ValueError('Selected day has no shortfall; choose another --day')
    floor=float(np.median(soc[idx]+deficit[idx]))
    z=norm.isf(a.alpha); options=np.array([0,.25,.5,.75,1.])
    utility=[]
    for frac in options:
        dev=frac*deficit; is_lie=dev>a.tolerance
        beta=norm.sf(z-dev/a.sigma)
        utility.append(float((a.report_reward*dev-a.audit_p*beta*a.fine*is_lie).sum()))
    best=max(utility); chosen=float(options[next(i for i,u in enumerate(utility) if u>=best-1e-9)])
    deviation=chosen*deficit
    report=soc+deviation
    ref=soc+a.rng.normal(0,a.sigma,len(soc))
    alarm=report-ref>z*a.sigma
    audit_coin=a.rng.random(len(soc))<a.audit_p
    audit=alarm & audit_coin
    confirmed=audit & (deviation>a.tolerance)
    full_report=soc+deficit
    full_alarm=full_report-ref>z*a.sigma
    full_audit=full_alarm & audit_coin
    rows=[(i,soc[i],floor,report[i],ref[i],deficit[i],chosen,
           int(alarm[i]),int(audit[i]),int(confirmed[i]),float(full_report[i]),
           int(full_alarm[i]),int(full_audit[i])) for i in range(24)]
    output(a,'Strategic SOC reporting and monitor: one illustrative day',
           ['hour','actual-SOC-MWh','reserve-floor-MWh','reported-SOC-MWh','noisy-reference-MWh',
            'SOC-deficit-MWh','selected-concealment-fraction','alarm','audit','verified-report-deviation',
            'full-concealment-report-MWh','full-concealment-alarm','full-concealment-audit'],rows,meta,
           [f'Day={day}; selected from {len(days)} days; default chooses the most shortfall hours.',
            f'Generator maximizes expected reporting reward {a.report_reward} per MWh deviation minus expected fine {a.fine}; audit given alarm {a.audit_p}.',
            'Reporting reward is hypothetical, not derived from upstream settlement; upstream dispatch remains fixed.',
            'Only reporting deviations are sanctioned; honest reporting can coexist with a reserve shortfall.',
            'Generator chooses one fraction from {0,.25,.5,.75,1} before reference noise is drawn; honesty wins ties.',
            'Reference noise is simulated; alarm/audit markers are one seeded realization with perfect audit verification.',
            'Full concealment is a non-selected counterfactual shown with the same noise and audit coins.'])


if __name__=='__main__': main()
