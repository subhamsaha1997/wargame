"""Adaptive generators observe their own settlements. Only audits update priorities."""
import numpy as np
from .identification import ACTIONS, capabilities, N, F, M
from .settlement import settle
from . import history


def play(runs,seed,horizon,rate,rule,slots,adaptive=False,replay=False):
    n = history.N if replay else N
    if not 0 <= slots <= n:
        raise ValueError('infeasible inspection quota')
    if replay:
        caps,prices = history.load()
        if horizon>len(prices):
            raise ValueError('historical horizon exceeded')
    k = history.K if replay else 125
    cap,explore,pick,mix,rank = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(5)]
    owner = np.arange(n)[None,:]
    ep = np.arange(runs)[:,None]
    score = np.zeros((runs,n,4,len(ACTIONS)))
    priority = np.zeros((runs,n))
    trace = np.zeros((runs,horizon))
    stats = {key:np.zeros(runs) for key in ('exposure_usd','gain_usd','excess_mwh','delivery_gap_mwh',
                                            'overstatement','audits')}
    for t in range(horizon):
        if replay:
            q = np.broadcast_to(caps[t],(runs,n,2))
            m = prices[t]
        else:
            q = capabilities(cap,runs)
            m = np.asarray(M)
        ctx = int(m[0]<0)+2*int(m[1]<0)
        feasible = (q[:,:,None,:]+ACTIONS>=0).all(-1)
        greedy = np.where(feasible,score[:,:,ctx],-np.inf).argmax(-1)
        sampled = np.argmax(np.where(feasible,pick.random(feasible.shape),-1.),axis=-1)
        j = np.where(explore.random((runs,n))<.08,sampled,greedy)
        d = ACTIONS[j]
        r = q+d
        rivals = r.sum(1,keepdims=True)-r
        a,x,h,cash = settle(q,r,rivals,k,m,rate,rule)
        # Prior scores only. Sample without replacement and break ties uniformly.
        order = rank.random((runs,n))
        learn = (mix.random((runs,1))>=.2) & adaptive
        top = np.where(learn,priority,0.)
        idx = np.lexsort((order,-top),axis=1)
        audited = np.zeros((runs,n),bool)
        audited[ep,idx[:,:slots]] = True
        # Counterfactuals accessible to settlement authority and evaluator only.
        gain = (cash-settle(q,q,rivals,k,m,rate,rule)[3]).sum(-1)
        positive = np.maximum(gain,0)
        bill = audited*(j!=0)*(F+positive)
        observed = cash.sum(-1)-bill-(q*m).sum(-1)
        score[ep,owner,ctx,j] += .1*(observed-score[ep,owner,ctx,j])
        if adaptive:
            priority[audited] += .2*(positive[audited]-priority[audited])
        trace[:,t] = (j!=0).mean(1)
        stats['audits'] += audited.sum(1)
        stats['overstatement'] += (d>0).any(-1).mean(1)
        stats['exposure_usd'] += ((~audited)*positive).sum(1)
        stats['gain_usd'] += positive.sum(1)
        if rule=='reported':
            stats['excess_mwh'] += (h-np.maximum(np.minimum(q,r)-a,0)).sum((1,2))
        stats['delivery_gap_mwh'] += (np.minimum(q.sum(1),k)-x.sum(1)).sum(1)
    stats['overstatement'] /= horizon
    stats['deviation'] = trace.mean(1)
    stats['late'] = trace[:,-max(1,horizon//10):].mean(1)
    return stats, trace
