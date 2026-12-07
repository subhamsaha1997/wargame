"""Compare detection under alternative simulated reference uncertainty."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, load, output, detection_summary


def main():
    a=args(__doc__)
    _,_,_,focal,meta=load(a.input_dir,a.tolerance)
    deficit=np.array([r[4] for r in focal])
    selected=deficit> a.tolerance
    rows=[]
    for sigma in (.25,.5,1.,2.,4.):
        _,alarm,power,false_alarm=detection_summary(focal,a.rng,a.runs,sigma,a.alpha,a.tolerance,True)
        analytic=float(np.mean(norm.sf(norm.isf(a.alpha)-deficit[selected]/sigma))) if selected.any() else np.nan
        rows.append((sigma,alarm,power,analytic,false_alarm,int(selected.sum()),len(focal)-int(selected.sum())))
    output(a,'Reference-noise sensitivity on historical-input deviations',
           ['reference-sd-MWh','alarm-rate','shortfall-alarm-MC','shortfall-alarm-analytic',
            'no-shortfall-alarm-MC','shortfall-windows','other-windows'],rows,meta,
           ['Uses fixed floor-removed SOC trajectories and the synthetic deficit-concealment report.',
            'Independent zero-mean Gaussian reference noise; alpha is the modeled per-window point-null level.',
            'Analytic power is averaged over observed simulated shortfall magnitudes; MC averages independent noise draws.',
            'No calibration to empirical sensor errors or estimate of intent is implied.'])


if __name__=='__main__':
    main()
