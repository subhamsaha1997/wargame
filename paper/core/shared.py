"""Shared reproducible IO and statistical helpers for manuscript figures."""
import argparse
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
ALPHA = 0.05
TARGET = 0.80
MU = norm.isf(ALPHA) + norm.ppf(TARGET)


def options(description, stem):
    p = argparse.ArgumentParser(description=description)
    p.add_argument('--draws', type=int, default=20000, help='independent Monte Carlo draws per comparison')
    p.add_argument('--runs', type=int, default=200, help='independent learning histories (experiment 50)')
    p.add_argument('--seed', type=int, default=20261207)
    p.add_argument('--output', type=Path, default=ROOT/'results'/f'{stem}.dat')
    p.add_argument('--figure', type=Path, default=ROOT/'figures'/f'{stem}.pdf')
    a = p.parse_args()
    if a.draws < 100 or a.runs < 2: p.error('--draws must be at least 100 and --runs at least 2')
    a.rng = np.random.default_rng(a.seed)
    return a


def save(a, columns, rows, notes, fig):
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.figure.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open('w', encoding='utf-8') as f:
        f.write(f'# script={Path(__import__("sys").argv[0]).name} seed={a.seed} draws={a.draws} runs={a.runs}\n')
        f.write(f'# numpy={np.__version__} alpha={ALPHA} target_power={TARGET}\n')
        for n in notes: f.write('# '+n+'\n')
        for i, c in enumerate(columns, 1): f.write(f'# column {i}: {c}\n')
        for row in rows: f.write(' '.join(f'{float(v):.12g}' for v in row)+'\n')
    fig.savefig(a.figure, bbox_inches='tight')
    plt.close(fig)
    print(f'{a.output}\n{a.figure}')


def interval(events):
    """Wilson score interval, 95% nominal coverage, for independent draws."""
    n=len(events); p=float(np.mean(events)); z=norm.ppf(.975)
    den=1+z*z/n; mid=(p+z*z/(2*n))/den
    half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return p,min(p,max(0.,mid-half)),max(p,min(1.,mid+half))


def screen_power(delta, weight, cov):
    sd=float(np.sqrt(weight@cov@weight))
    if sd < 1e-14: return 0.
    return float(norm.sf(norm.isf(ALPHA)-weight@delta/sd))


def evasion(c, weight, cov, upper):
    """Exact bounded linear-program evasion for a one-sided aligned screen."""
    sd=float(np.sqrt(weight@cov@weight))
    if sd < 1e-14: return upper*np.ones_like(c), upper*float(np.sum(c))
    result=linprog(-c, A_ub=[weight], b_ub=[MU*sd], bounds=[(0,upper)]*len(c), method='highs')
    if not result.success: raise RuntimeError(result.message)
    return result.x, float(c@result.x)


def style():
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                         'pdf.fonttype':42,'axes.grid':True,'grid.alpha':.2,
                         'legend.frameon':False})
