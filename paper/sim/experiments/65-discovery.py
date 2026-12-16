import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from core.fleet import RNG


def simulate(runs, seed, horizon):
    reports = np.arange(10, 41, 5)[:, None]
    rivals = np.array([10, 20])
    award = np.minimum(reports, 30 * reports / (reports + rivals))
    payoff = 50 * (np.minimum(20, award) - np.maximum(0, reports + rivals - 30))
    true_payoff = payoff @ np.array([.9, .1])
    for epsilon in (0, .02, .1):
        streams = [RNG(seed + rep*1009) for rep in range(runs)]
        log_odds = np.full(runs, np.log(19.))
        wrong, gap = [], []
        for _ in range(horizon):
            p = .1 + .8 * np.exp(-np.logaddexp(0, -log_odds))
            scores = np.stack([1-p, p], axis=1) @ payoff.T
            greedy = scores.argmax(axis=1)
            u, v, s = np.array([(r(), r(), r()) for r in streams]).T
            action = np.where(u < epsilon, (7*v).astype(int), greedy)
            # The 10 MW report gives a full award under either rival outcome.
            log_odds += (action != 0) * np.where(s < .9, -np.log(9.), np.log(9.))
            wrong.append(np.exp(-np.logaddexp(0, -log_odds)))
            gap.append(true_payoff.max() - true_payoff[action])
        path = dict(wrong=np.array(wrong).T, gap_usd=np.array(gap).T)
        metrics = dict(identified=path['wrong'][:, -1] < .05, gap_usd=path['gap_usd'].mean(1))
        yield f'e{epsilon:g}', metrics, path, 'e0' if epsilon else None


if __name__ == '__main__':
    run(65, 'discovery', simulate, 'e = uniform exploration probability. Identified if final wrong mass < .05. Gap per round.')
