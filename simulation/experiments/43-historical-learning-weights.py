"""Learn a pre-report availability forecast from past randomly audited windows."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from common import args, output
from market_game import windows, slopes


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance)
    sums=np.zeros((len(data),5))
    for _ in range(a.runs):
        n=0; total_bias=0.; audits=0
        for i,w in enumerate(data):
            bias=total_bias/n if n else 0.
            true,_=slopes(w['q'],w['other'],w['margin'])
            fixed,_=slopes(w['proxy'],w['other'],w['margin'])
            predicted=np.maximum(0.,w['proxy']+bias)
            learned,_=slopes(predicted,w['other'],w['margin'])
            miss_fixed=np.sum((true>1e-10)&(fixed<1e-10))
            miss_learned=np.sum((true>1e-10)&(learned<1e-10))
            sums[i] += (audits,bias,np.mean(np.abs(true-fixed)),np.mean(np.abs(true-learned)),miss_fixed-miss_learned)
            # Audit choice is independent of the current observations. Update
            # only after all four predictions for this window are evaluated.
            if a.rng.random()<a.audit_p:
                total_bias += float(np.sum(w['q']-w['proxy']));n+=4;audits+=1
    rows=[]
    for w,vals in zip(data,sums/a.runs):rows.append((w['day_index'],w['start'],*vals))
    output(a,'Predictable weight learning from past randomized audits',
           ['day-index','window-start-hour','mean-prior-audits','mean-forecast-bias-MW',
            'fixed-lag-mean-absolute-weight-error','learned-mean-absolute-weight-error',
            'fixed-minus-learned-missed-profitable-intervals'],rows,meta,
           [f'At each window an independent audit occurs with probability {a.audit_p}; revealed availability updates only future windows.',
            'The learned forecast adds the running mean of previously audited actual-minus-lagged HSL to the lagged proxy.',
            'True and predicted weights use the same counterfactual proportional rule, price proxy and fixed rival requests.',
            'This retrospective ex-post simulation assumes audits reveal the truth and that the other scenario inputs are known before reporting.',
            'It does not establish calibration, improvement, strategic audit selection, identifiability or real-world deployability.'])


if __name__=='__main__': main()
