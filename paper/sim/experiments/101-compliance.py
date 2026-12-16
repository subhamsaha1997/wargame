import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.identification import capabilities, awards, from_truth, net, ACTIONS, M, N, F
from core.frontier import frontier
from core.runner import run


def episode_batch(runs, seed, horizon, slots):
    cap, decision, audit = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(3)]
    p = slots/N
    delta = horizon**(-1/3)
    width = 650 + p*F
    eta = np.sqrt(8*np.log(len(ACTIONS))/(horizon*delta))/width
    weight = np.zeros((runs, N, len(ACTIONS)))
    rates = np.empty((runs, horizon))
    regret = np.zeros(runs)
    realized = np.zeros(runs)
    gamma = frontier(125, slots)['uniform_margin']
    for k in range(horizon):
        q = capabilities(cap, runs)
        probe = decision.random((runs, N)) < delta
        prob = np.exp(weight-weight.max(axis=-1, keepdims=True))
        prob /= prob.sum(-1, keepdims=True)
        u = decision.random((runs, N, 1))
        j = np.minimum((prob.cumsum(-1) < u).sum(-1), len(ACTIONS)-1)
        j[probe] = 0
        requests = q + ACTIONS[j]
        rivals = requests.sum(1, keepdims=True) - requests
        accepted = awards(requests, rivals, 125)
        # Only designated truthful probes enter the learning update.
        learned = from_truth(q[probe], accepted[probe], 125)
        weight[probe] += eta*net(learned, p)

        # Evaluator only. Counterfactual truth holds the realized rivals fixed.
        g = ((np.minimum(q, accepted)-awards(q, rivals, 125))*M).sum(-1)
        audited = audit.random((runs, N)).argsort(1).argsort(1) < slots
        charge = (j != 0)*(F+np.maximum(g, 0))
        regret += (p*charge-g).mean(1)
        realized += (audited*charge-g).mean(1)
        rates[:, k] = (j != 0).mean(1)
        if gamma > 0:
            assert np.all(p*charge-g >= gamma*(j != 0)-1e-8)
    tail = max(1, horizon//10)
    metrics = dict(violation=rates.mean(1), first=rates[:, :tail].mean(1),
                   last=rates[:, -tail:].mean(1), truth_gap_usd=regret/horizon,
                   realized_gap_usd=realized/horizon)
    return metrics, rates


def simulate(runs, seed, horizon):
    for slots in (1, 2, 3):
        metrics, rates = episode_batch(runs, seed, horizon, slots)
        yield f'b{slots}', metrics, {'violation': rates}, 'b1' if slots > 1 else None


if __name__ == '__main__':
    run(101, 'compliance', simulate,
        'Truth-probe exponential weights. b slots/window. Rates, first and last deciles, truth minus chosen payoff USD/owner-window.')
