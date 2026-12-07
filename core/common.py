"""Common command line, Monte Carlo sampling and gnuplot output."""
from pathlib import Path
import argparse
import sys
import numpy as np
import scipy
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]

def setup(title):
    p = argparse.ArgumentParser(description=title)
    p.add_argument('--days', type=int, default=30)
    p.add_argument('--hours-per-day', type=int, default=24)
    p.add_argument('--window-hours', type=int, default=4)
    p.add_argument('--runs', type=int, default=100)
    p.add_argument('--seed', type=int, default=20261207)
    p.add_argument('--output', type=Path, default=None)
    a = p.parse_args()
    if min(a.days, a.hours_per_day, a.window_hours, a.runs) < 1 or a.hours_per_day % a.window_hours:
        p.error('positive values required; window-hours must divide hours-per-day')
    a.windows = a.days * (a.hours_per_day // a.window_hours)
    a.rng = np.random.default_rng(a.seed)
    if a.output is None:
        a.output = ROOT / 'results' / (Path(sys.argv[0]).stem + '.dat')
    return a

def output(a, title, columns, rows, notes=()):
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open('w', encoding='utf-8') as f:
        f.write('# ' + title + '\n')
        f.write(f'# script={Path(sys.argv[0]).name} numpy={np.__version__} scipy={scipy.__version__}\n')
        f.write('# synthetic example unless explicitly identified otherwise; see docs/claims.md for scope.\n')
        f.write(f'# seed={a.seed} runs={a.runs} days={a.days} hours-per-day={a.hours_per_day} window-hours={a.window_hours} windows-per-run={a.windows}\n')
        for line in notes:
            f.write('# ' + line + '\n')
        for i, name in enumerate(columns, 1):
            f.write(f'# column {i}: {name}\n')
        for row in rows:
            f.write(' '.join(f'{float(x):.10g}' for x in row) + '\n')
    print(a.output)

def estimate(a, probability):
    """Independent monthly proportions; SE describes variation across months."""
    samples = a.rng.binomial(a.windows, np.clip(probability, 0, 1), size=a.runs) / a.windows
    return samples.mean(), samples.std(ddof=1) / np.sqrt(a.runs) if a.runs > 1 else np.nan

def score(a, mean, std, cutoff):
    return estimate(a, norm.sf((cutoff - mean) / std))

def frontier(c, cov, tau=.1, alpha=.05, q=.8):
    sigma = float(np.sqrt(c @ cov @ c))
    mu = norm.isf(alpha) + norm.ppf(q)
    return tau * np.sum(c) + sigma * mu, sigma, mu
