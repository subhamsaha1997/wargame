"""Compare aggregate and component monitoring on signed report reallocations."""
import csv
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, load, output, FOCAL


def main():
    a=args(__doc__); a.sigma_unit='MW'; _,days,_,_,meta=load(a.input_dir,a.tolerance)
    physical=[]
    with (a.input_dir/'hourly.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if r['case']=='compliant' and r['farm']==FOCAL:
                physical.append((float(r['wind']),float(r['discharge'])-float(r['charge'])))
    physical=np.array(physical);rows=[];z=norm.isf(a.alpha)
    for amplitude in (0.,.5,1.,2.,5.):
        # Assumed component report box: generator [0, wind+5], battery [-30,30].
        valid=(physical[:,1]-amplitude>=-30)&(physical[:,1]-amplitude<=30)
        count=int(valid.sum());
        if not count: continue
        agg_noise=a.rng.normal(0,a.sigma,(a.runs,count))
        comp_noise=a.rng.normal(0,a.sigma,(a.runs,count))
        agg=float((agg_noise>z*a.sigma).mean())
        component=float((amplitude-comp_noise>z*a.sigma).mean())
        rows.append((amplitude,count,amplitude,agg,component,a.alpha,norm.sf(z-amplitude/a.sigma)))
    output(a,'Aggregate-null component report masking',
           ['reallocation-MW','eligible-intervals','hypothetical-gain-USD','aggregate-alarm-MC',
            'component-alarm-MC','aggregate-alarm-analytic','component-alarm-analytic'],rows,meta,
           ['Component claims use upstream simulated wind and signed battery discharge-minus-charge as baseline proxies.',
            'Generator claim increases by amplitude while battery claim decreases equally; aggregate report stays unchanged.',
            'Claim boxes are assumed; report reallocation does not change physical dispatch, and terminal-SOC-neutral physical feasibility is not established.',
            'Assumed component gain weights are (2,1) USD/MW; they are not estimated from upstream settlement.',
            'Aggregate and generator-component references have independent Gaussian noise; the component test uses the generator residual.',
            'Shows statistical observational masking under the assumed gain, not an empirical or equilibrium estimate.'])


if __name__=='__main__': main()
