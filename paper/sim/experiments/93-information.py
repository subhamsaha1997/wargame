import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from core.prediction import forecast


def simulate(runs, seed, horizon):
    for capacity in (100, 125, 150, 175, 200):
        for method in ('prior', 'empirical', 'unconditioned', 'bayes'):
            x = forecast(runs, seed, horizon, capacity, method)
            metrics = dict(crps=x[:, :, 0].mean(1), censored=x[:, :, 1].mean(1))
            yield f'{capacity}-{method}', metrics, {}, f'{capacity}-prior' if method != 'prior' else None


if __name__ == '__main__':
    run(93, 'information', simulate, 'Capacity MW and forecast. Common exogenous reports. CRPS MW and fraction censored per owner-hour.')
