"""Screen simulated reports against independent noisy SOC references."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
from common import args, load, output, detection_summary


def main():
    a=args(__doc__)
    _,days,_,focal,meta=load(a.input_dir,a.tolerance)
    rows=[]
    for policy in (0,1):
        fraction,alarms,power,false_alarm=detection_summary(
            focal,a.rng,a.runs,a.sigma,a.alpha,a.tolerance,conceal=bool(policy))
        rows.append((policy,len(days),len(focal),fraction,alarms,power,false_alarm))
    output(a,'Simulated report screening on upstream reserve trajectories',
           ['report-policy-0-honest-1-conceal','days','windows','shortfall-fraction',
            'alarm-rate','alarm-rate-given-shortfall','alarm-rate-without-shortfall'],rows,meta,
           ['Both policies use the fixed floor-removed trajectory; report=actual simulated SOC for honest.',
            'Concealment reports actual simulated SOC plus its deficit above tolerance.',
            'Reference=actual simulated SOC plus independent Gaussian noise; flag when report-reference > z(1-alpha)*sigma.',
            'Shortfall labels describe model state, not proof of misconduct; no audit or strategic response is modeled.'])


if __name__=='__main__':
    main()
