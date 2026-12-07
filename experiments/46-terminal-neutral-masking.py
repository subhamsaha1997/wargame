"""Illustrate terminal-neutral component masking in a fixed affine model."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, load, output


def main():
    a=args(__doc__); a.sigma_unit='MW'; _,_,_,_,meta=load(a.input_dir,a.tolerance)
    # Four fixed-mode intervals, gamma=1 for each. An aggregate-null claim
    # perturbation is (h,-h), h=(x,-x,0,0), so gamma^T h=0.
    direction=np.array([1.,-1.,0.,0.]);gamma=np.ones(4)
    assert abs(gamma@direction)<1e-12
    gain_difference=np.array([2.,0.,0.,0.])
    z=norm.isf(a.alpha);rows=[]
    for x in (0.,.5,1.,2.,4.):
        h=x*direction
        gain=float(gain_difference@h)
        aggregate_noise=a.rng.normal(0,a.sigma,(a.runs*100,4))
        # Component reference: the normalized generator projection onto h's
        # fixed direction, independent equal-variance component noise.
        component_noise=a.rng.normal(0,a.sigma,(a.runs*100,4))
        aggregate=float((aggregate_noise[:,0]>z*a.sigma).mean())
        stat=(component_noise@direction)/(a.sigma*np.linalg.norm(direction))
        component=float((x*np.linalg.norm(direction)/a.sigma-stat>z).mean())
        rows.append((x,float(gamma@h),gain,aggregate,component,a.alpha,
                     norm.sf(z-x*np.linalg.norm(direction)/a.sigma)))
    output(a,'Terminal-neutral aggregate-null component claims',
           ['amplitude','terminal-SOC-linear-change','hypothetical-gain','aggregate-alarm-MC',
            'component-alarm-MC','aggregate-analytic','component-analytic'],rows,meta,
           ['Fixed-mode affine claim example: h=(x,-x,0,0), component deviations (h,-h), gamma=(1,1,1,1).',
            'The aggregate mean and linearized terminal SOC change are exactly zero; claim bounds are assumed large enough.',
            'The constructed gain difference is (2,0,0,0); weights and measurement noise are synthetic.',
            'Only terminal linear equality is checked; full charging, dispatch, SOC trajectory, and actuator feasibility are not established.',
            'Aggregate and component screens have point-null level alpha; component screen uses the known constructed direction.'])


if __name__=='__main__': main()
