"""Test cone-constrained screening using historical-input gain weights."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, output
from market_game import windows, slopes, cone_direction


def main():
    a=args(__doc__);a.sigma_unit='MW';data,meta=windows(a.input_dir,a.tolerance);rows=[]
    cov=a.sigma**2*np.array([[1.,-.8],[-.8,1.]])
    mu=norm.isf(a.alpha)+norm.ppf(a.target_power)
    for w in data:
        c,_=slopes(w['q'],w['other'],w['margin']);c=c[:2]
        sigma=float(np.sqrt(c@cov@c))
        if sigma<1e-12:
            rows.append((w['day_index'],w['start'],0,0,0,0,0,0,0,0,0));continue
        unconstrained,direction=cone_direction(c,cov)
        cone=float(c@direction)
        feasible=bool(np.all(mu*direction<=20.+1e-7))
        rows.append((w['day_index'],w['start'],1,c[0],c[1],unconstrained[0],unconstrained[1],
                     mu*sigma,mu*cone,int(feasible),int(np.any(unconstrained< -1e-9))))
    output(a,'Cone-constrained geometry on scenario gain weights',
           ['day-index','window-start-hour','active','c1','c2','unrestricted-direction-1-MW',
            'unrestricted-direction-2-MW','unrestricted-frontier-USD','cone-frontier-USD',
            'cone-extremal-inside-box','unrestricted-direction-infeasible'],rows,meta,
           ['First two hours of each four-hour window; oracle true local overstatement weights from the counterfactual allocation model.',
            f'Gaussian covariance is sigma^2 [[1,-0.8],[-0.8,1]] with sigma={a.sigma} MW, tau=0 and target={a.target_power}.',
            'The 2D cone solution compares the unrestricted direction with the ellipse-axis boundary candidates.',
            'Frontiers use the linear surrogate c^T delta; they apply to the cone optimum when its extremal point is inside the [0,20]^2 box.',
            'Covariance is a controlled synthetic stress, not an estimated historical reference-error covariance.',
            'Price and rival requests are retrospective fixed scenario inputs; gain weights are oracle and not public estimates.'])


if __name__=='__main__':main()
