"""Finite action monitoring, randomized audits and a small sequential game."""
import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm


def alarm(mu, alpha=0.05):
    return norm.cdf(np.asarray(mu)-norm.isf(alpha))


def deterrence_policy(fine, theta=0., alpha=.05, sigma=2., n=1201):
    """Minimize compliant audit probability on an explicit finite action grid."""
    mu = np.linspace(.05, 6., n)
    gain = sigma*mu
    beta = alarm(mu, alpha)
    sanction = (1+theta)*gain+fine
    constraints = -np.column_stack((beta*sanction, (1-beta)*sanction))
    # Audit after an alarm at least as often as after no alarm.
    result = linprog([alpha, 1-alpha], A_ub=np.vstack([constraints, [-1, 1]]),
                     b_ub=np.r_[-gain, 0.], bounds=[(0, 1), (0, 1)], method='highs')
    if not result.success:
        return None
    return result.x, float(result.fun)


def continuous_residual(p_a, p_n, fine, theta=0., alpha=.05, sigma=2.):
    """Numerically check the maximum residual; a dense scan is not a proof."""
    from scipy.optimize import minimize_scalar
    def residual(mu):
        b = alarm(mu, alpha)
        return sigma*mu - (p_n+(p_a-p_n)*b)*((1+theta)*sigma*mu+fine)
    grid = np.linspace(.05, 6., 3001)
    vals = np.array([residual(m) for m in grid])
    candidates = [vals[0], vals[-1]]
    for i in range(1, len(grid)-1):
        if vals[i] >= vals[i-1] and vals[i] >= vals[i+1]:
            opt = minimize_scalar(lambda x: -residual(x), bounds=(grid[i-1], grid[i+1]),
                                  method='bounded')
            candidates.append(-opt.fun)
    return max(candidates)


def sequential(horizon, budget, p_a, p_n, gain=1., sanction=4., alpha=.05, mu=1.):
    """Backward induction under a fixed committed policy; audit costs are not in payoff.

    Finite actions: comply (gain 0, alarm alpha) or violate (gain, alarm beta).
    Audit perfectly verifies a violation. Tie-breaking favors compliance.
    Return value, action, and expected audits for every state.
    """
    value = np.zeros((horizon+1, budget+1))
    audits = np.zeros_like(value)
    action = np.zeros_like(value, dtype=int)
    for n in range(1, horizon+1):
        for m in range(budget+1):
            choices = []
            for violate, flag_rate in [(0, alpha), (1, float(alarm(mu, alpha)))]:
                p = (p_n + (p_a-p_n)*flag_rate) if m else 0.
                continuation = ((1-p)*value[n-1,m] + p*value[n-1,max(0,m-1)])
                util = violate*(gain-p*sanction)+continuation
                cost = p + (1-p)*audits[n-1,m]+p*audits[n-1,max(0,m-1)]
                choices.append((util, -violate, cost))
            util, neg_action, count = max(choices, key=lambda x: (x[0], x[1]))
            value[n,m], action[n,m], audits[n,m] = util, -neg_action, count
    return value, action, audits
