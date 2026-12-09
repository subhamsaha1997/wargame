"""Generator response to a committed audit policy with a hard daily budget."""
import numpy as np
from market_game import candidates, slopes, exact_gain, aligned_power


def solve(day_windows, budget, audit_p, fine, sigma, alpha, audit_cost, pnone=0.):
    """Backward-induct over fixed 4-hour windows; no strategic state changes.

    All candidate actions, future scenario inputs and policy are known to the
    generator in this offline benchmark. Audits consume budget whether or not a
    violation occurred. Findings do not terminate the game; honesty wins ties.
    """
    n=len(day_windows); B=int(budget)
    # utility, gross, expected audits, verified violations, violation windows
    values=np.zeros((n+1,B+1,5)); chosen=np.zeros((n,B+1),dtype=int)
    actions=candidates(np.zeros(4))
    violation=np.any(actions>1e-9,axis=1)
    for t in range(n-1,-1,-1):
        w=day_windows[t]; proxy,_=slopes(w['proxy'],w['other'],w['margin'])
        gain=exact_gain(w,actions)
        power=aligned_power(actions,proxy,sigma,alpha)
        sanction=np.where(violation,fine+np.maximum(gain,0),0)
        for m in range(B+1):
            p=(pnone+(audit_p-pnone)*power if m else np.zeros_like(power))
            stay=values[t+1,m]; spent=values[t+1,max(0,m-1)]
            utility=gain-p*sanction+(1-p)*stay[0]+p*spent[0]
            top=float(utility.max()); idx=np.flatnonzero(utility>=top-1e-9)
            i=int(idx[np.argmin(np.sum(actions[idx],axis=1))]); chosen[t,m]=i
            pv=float(p[i]);continuation=(1-pv)*stay+pv*spent
            values[t,m]=continuation+np.array([gain[i]-pv*sanction[i],gain[i],pv,pv*violation[i],float(violation[i])])
    return values[0,B], chosen
