import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from core.identification import capabilities, awards, from_truth, gain_vector, ACTIONS, N


def simulate(runs, seed, horizon):
    for capacity in (125, 175, 200):
        rng = np.random.default_rng(seed)
        error = np.zeros(runs)
        full = np.zeros(runs)
        sample = np.zeros((runs, len(ACTIONS)))
        for k in range(horizon):
            q = capabilities(rng, runs)
            rival = q[:, 1:] + ACTIONS[rng.integers(len(ACTIONS), size=(runs, N-1))]
            s = rival.sum(axis=1)
            own = q[:, 0]
            observed = awards(own, s, capacity)
            learned = from_truth(own, observed, capacity)
            oracle = gain_vector(own, s, capacity)
            error = np.maximum(error, np.abs(learned-oracle).max(axis=1))
            full += (observed == own).mean(1)
            sample += learned
        metrics = dict(max_error_usd=error, full=full/horizon,
                       best_fixed_sample_usd=sample.max(1)/horizon)
        yield f'K{capacity}', metrics, {}, None


if __name__ == '__main__':
    run(98, 'truthful-learning', simulate,
        'Owner 1 always truthful. Peak reconstruction error USD, full award share, in-sample best fixed gain USD/window.')
