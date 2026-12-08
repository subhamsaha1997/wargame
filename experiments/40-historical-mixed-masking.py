"""Explore mixed-sign masking with a shared noisy reference."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
import numpy as np
from scipy.stats import norm
from common import args, output
from market_game import windows, slopes, candidates, exact_gain, best_response


def joint_power(actions, plus, minus, noise, sigma, alpha):
    """Bonferroni tails using the same reference-noise sample."""
    z=norm.isf(alpha/2)
    flags=np.zeros((len(actions),len(noise)),dtype=bool)
    for weight,sign in ((plus,1.),(minus,-1.)):
        scale=sigma*np.linalg.norm(weight)
        if scale<1e-12: continue
        shifts=sign*(actions@weight)/scale
        errors=sign*(noise@weight)/scale
        flags |= (shifts[:,None]-errors[None,:]>z)
    return flags.mean(axis=1)


def main():
    a=args(__doc__); a.sigma_unit='MW'; data,meta=windows(a.input_dir,a.tolerance); rows=[]
    # Multiple common random numbers reduce comparison noise; the chosen action
    # is independently checked to expose finite-sample selection error.
    count=max(1000,a.runs); holdout=max(4000,a.runs)
    for w in data:
        actions=candidates(w['q'],mixed=True)
        gain=exact_gain(w,actions)
        plus,minus=slopes(w['proxy'],w['other'],w['margin'])
        noise=a.rng.normal(0,a.sigma,(count,4))
        power=joint_power(actions,plus,minus,noise,a.sigma,a.alpha)
        valid=(power<=a.target_power)&np.any(actions>1e-9,axis=1)&np.any(actions< -1e-9,axis=1)
        candidates_blind=np.flatnonzero(valid)
        best_blind=int(candidates_blind[np.argmax(gain[candidates_blind])]) if candidates_blind.size else None
        if best_blind is not None and gain[best_blind]<=0: best_blind=None
        blind=float(gain[best_blind]) if best_blind is not None else 0.
        i,utility,audit=best_response(gain,power,actions,a.audit_p,a.fine)
        independent=a.rng.normal(0,a.sigma,(holdout,4))
        check=float(joint_power(actions[i:i+1],plus,minus,independent,a.sigma,a.alpha)[0])
        witness=(float(power[best_blind]),
                 float(joint_power(actions[best_blind:best_blind+1],plus,minus,independent,a.sigma,a.alpha)[0]),
                 *actions[best_blind]) if best_blind is not None else (float('nan'),)*6
        rows.append((w['day_index'],w['start'],int(valid.sum()),blind,gain[i],utility,
                     float(actions[i].sum()),float(np.maximum(actions[i],0).sum()),
                     float(np.maximum(-actions[i],0).sum()),power[i],check,audit,*witness))
    output(a,'Mixed-sign generator response to two-tail screening',
           ['day-index','window-start-hour','mixed-grid-profiles-below-target','largest-mixed-blind-gain-USD',
            'selected-exact-gain-USD','selected-expected-utility-USD','net-report-deviation-MW',
            'selected-overstatement-MW','selected-withholding-MW','selected-training-alarm',
            'selected-holdout-alarm','selected-audit-prob','mixed-witness-training-alarm',
            'mixed-witness-holdout-alarm','mixed-witness-delta1-MW','mixed-witness-delta2-MW',
            'mixed-witness-delta3-MW','mixed-witness-delta4-MW'],rows,meta,
           [f'Mixed actions use {{-10,-5,0,5,10,20}} MW per interval, clipped at zero reports; target={a.target_power}.',
            f'Two Bonferroni tails share the same Gaussian reference; {count} training draws and {holdout} independent holdout draws per window.',
            f'Lagged proxy weights; audit after alarm={a.audit_p}; fine={a.fine} plus positive exact gain.',
            'Gain retains economic losses; the action grid and Monte Carlo search are approximations and can overfit the training draw.',
            'Historical prices and rival requests are retrospective fixed scenario inputs; no claim of globally optimal mixed-sign screening.',
            'The mixed evasion value and best-response utility are different quantities; tau=0.',
            'Appended witness is the positive-gain mixed profile maximizing training blind gain, with independent holdout power; NaN means no such profile.'])


if __name__=='__main__': main()
