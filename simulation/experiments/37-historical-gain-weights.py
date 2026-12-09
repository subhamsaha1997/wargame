"""Compare local gain weights with exact report-dependent allocation payoffs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from common import args, output
from market_game import windows, slopes, exact_gain


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance); rows=[]
    for w in data:
        true_plus,true_minus=slopes(w['q'],w['other'],w['margin'])
        proxy_plus,proxy_minus=slopes(w['proxy'],w['other'],w['margin'])
        for j in range(4):
            for deviation in (-10.,-5.,0.,2.5,5.,10.,20.):
                d=np.zeros(4);d[j]=max(-w['q'][j],deviation)
                gain=exact_gain(w,d); local=true_plus[j]*max(d[j],0)+true_minus[j]*max(-d[j],0)
                rows.append((w['day_index'],w['start']+j,w['q'][j],w['proxy'][j],w['other'][j],w['margin'][j],
                             d[j],gain,local,true_plus[j],true_minus[j],proxy_plus[j],proxy_minus[j]))
    output(a,'Exact payoff and locally calibrated directional gains',
           ['day-index','hour','wind-HSL-proxy-MW','lagged-wind-proxy-MW','rival-request-MW',
            'realized-price-USD-MWh','report-deviation-MW','exact-gain-USD','directional-local-gain-USD',
            'true-over-weight','true-withhold-weight','proxy-over-weight','proxy-withhold-weight'],rows,meta,
           ['Counterfactual proportional allocation K=156.95 MW; actual HSL is treated as truthful availability; rival requests and prices fixed.',
            'Historical realized price and contemporaneous upstream simulated rival requests are retrospective scenario proxies, not verified pre-report information.',
            'The exact gain uses price as margin (zero marginal-cost proxy); signs and saturation are retained.',
            'Directional weights truncate losses; local gain ignores losing opposite-sign actions and need not approximate large deviations.',
            'Proxy weights use previous-hour focal HSL (zero at hour 0), not the current focal HSL; no claim of calibrated or public true weights.'])


if __name__=='__main__': main()
