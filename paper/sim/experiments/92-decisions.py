import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from core.owners import campaign_arm, COLS


def simulate(runs, seed, horizon):
    for capacity in (125, 175):
        for corrected in (False, True):
            tag = f'{capacity}-' + ('integrated' if corrected else 'plugin')
            for method in ('empirical', 'bayes'):
                x = campaign_arm(runs, seed, horizon, capacity, method, 'known', .1, .08, corrected)
                data = dict(zip(COLS, x.transpose(2, 0, 1)))
                metrics = {k: data[k].mean(1) for k in ('crps', 'greedy_regret', 'violation', 'settlement')}
                baseline = f'{tag}-empirical' if method == 'bayes' else None
                yield f'{tag}-{method}', metrics, {}, baseline


if __name__ == '__main__':
    run(92, 'decisions', simulate, 'MW-objective-method. CRPS MW, greedy regret USD per owner-window, settlement USD per fleet-window.')
