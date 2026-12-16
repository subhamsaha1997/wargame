"""Build vector figures exclusively from the annotated DAT summaries and traces."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
BLUE, TEAL, ORANGE, GRAY = '#235392', '#087869', '#be4a16', '#5f6570'
plt.rcParams.update({'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False,
                     'lines.linewidth': 1.5, 'axes.axisbelow': True, 'pdf.fonttype': 42,
                     'axes.labelcolor': '#202b39', 'axes.edgecolor': '#718095',
                     'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'legend.fontsize': 7})


def rows(root, stem):
    for row in (root / (stem + '.dat')).read_text().splitlines():
        if row and not row.startswith('#'):
            yield row.split()


def summary(root, stem):
    return {(a, b, m): np.array([v, lo, hi], float)
            for a, b, m, v, lo, hi in rows(root, stem)}


def series(root, stem, metric):
    out = {}
    for a, k, m, value in rows(root, stem + '.trace'):
        if m == metric:
            out.setdefault(a, []).append(float(value))
    return out


def finish(fig, target):
    for ax in fig.axes:
        ax.grid(axis='y', color='#dce3ea', linewidth=.5)
    fig.savefig(target, metadata={'CreationDate': None, 'ModDate': None})
    plt.close(fig)


def learning(root, dest):
    fig, (left, right) = plt.subplots(1, 2, figsize=(6.95, 2.17), layout='constrained')
    paths = series(root, '65-discovery', 'wrong')
    for arm, name, color, style in [('e0', '0%', GRAY, ':'), ('e0.02', '2%', BLUE, '-'),
                                     ('e0.1', '10%', ORANGE, '--')]:
        y = paths[arm]
        left.plot(np.arange(len(y))+1, y, style, color=color, label=name)
    left.set(xlabel='Round (log scale)', ylabel='Mean mass on wrong law', xscale='log', ylim=(-.04, 1.04))
    left.legend(title='Exploration', title_fontsize=7, loc='center left', frameon=False)
    data = summary(root, '93-information')
    capacities = [100, 125, 150, 175, 200]
    for arm, name, color, style in [('empirical', 'Empirical', ORANGE, 's--'),
                                    ('prior', 'Frozen prior', GRAY, '^:'),
                                    ('bayes', 'Updated', BLUE, 'o-')]:
        y = [data[f'{k}-{arm}', '-', 'crps'][0] for k in capacities]
        right.plot(capacities, y, style, ms=3.5, color=color, label=name)
    right.set(xlabel='Shared capacity (MW)', ylabel='Mean CRPS (MW)', xticks=capacities, ylim=(5, 39))
    right.legend(loc='upper left', frameon=False)
    finish(fig, dest/'feedback.pdf')


def dynamics(root, dest):
    fig, (left, right) = plt.subplots(1, 2, figsize=(6.95, 2.23), layout='constrained')
    def curve(ax, y, name, color, style):
        blocks = np.array_split(y, min(20, len(y)))
        ax.plot(np.cumsum([len(b) for b in blocks]), [100*np.mean(b) for b in blocks],
                style, color=color, label=name)
    paths = series(root, '90-enforcement', 'violation')
    for key, label, color, style in [('known', 'Known', GRAY, ':'), ('pooled', 'Pooled', TEAL, '-.'),
                                      ('beta', 'Beta', BLUE, '--'), ('ema', 'Exponential', ORANGE, '-')]:
        curve(left, paths[key], label, color, style)
    paths = series(root, '97-memory', 'violation')
    for key, label, color, style in [('d0', '0%', ORANGE, '-'), ('d0.01', '1%', BLUE, '--'),
                                      ('d0.05', '5%', TEAL, '-.'), ('d0.2', '20%', GRAY, ':')]:
        curve(right, paths[key], label, color, style)
    for ax, title in [(left, 'Risk estimator'), (right, 'Idle shrinkage')]:
        ax.set(xlabel='Last window in block', ylabel='Deviations (%)', ylim=(0, 103))
        ax.legend(title=title, title_fontsize=7, loc='upper center', bbox_to_anchor=(.5, -.25),
                  ncol=4, frameon=False, handlelength=1.6, columnspacing=.9, handletextpad=.4)
    finish(fig, dest/'dynamics.pdf')


def ranking(root, dest):
    data = summary(root, '83-replay')
    fig, ax = plt.subplots(figsize=(3.34, 1.92), layout='constrained')
    comparisons = [('uniform', 'D0', 'Random − binary'), ('omnibus-risk', 'D0', 'Norm − binary'),
                   ('D1', 'D0', 'Margin − binary'), ('D2', 'D0', 'Learned − binary'),
                   ('D2', 'omnibus-risk', 'Learned − norm'), ('D2', 'D1', 'Learned − margin')]
    ax.axvline(0, color=GRAY, lw=.8, ls='--')
    for i, (a, b, _) in enumerate(comparisons):
        v, lo, hi = data[a, b, 'exposure_usd']/1000
        ax.errorbar(v, i, xerr=[[v-lo], [hi-v]], fmt='o', ms=3.1,
                    capsize=2, color=TEAL if i < 4 else ORANGE)
    ax.set(yticks=range(len(comparisons)), yticklabels=[x[2] for x in comparisons],
           xlabel='Exposure difference (thousand USD)', ylim=(5.6, -.6))
    finish(fig, dest/'ranking.pdf')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results', type=Path, default=ROOT/'results'/'short')
    p.add_argument('--output-dir', type=Path)
    args = p.parse_args()
    dest = args.output_dir or args.results/'figures'
    dest.mkdir(exist_ok=True, parents=True)
    from theory_plots import budgets, trajectories
    from paid_plots import compensation_plots
    for plot in (learning, dynamics, ranking, budgets, trajectories, compensation_plots):
        plot(args.results, dest)
