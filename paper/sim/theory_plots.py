"""Figures for the capacity, monitoring and learning experiments."""


def budgets(root, dest):
    from plot import plt, rows, BLUE, TEAL, GRAY, ORANGE, finish
    fig, (left, right) = plt.subplots(1, 2, figsize=(6.95, 2.35), layout='constrained')
    data = list(rows(root, '100-deterrence'))
    for fine, color, style in [(600, ORANGE, '--'), (1200, BLUE, '-'), (2400, TEAL, '-.')]:
        curve = [(int(row[1]), float(row[7])) for row in data
                 if row[0] == '10' and int(row[2]) == fine and row[3] == '2']
        left.plot(*zip(*curve), style, color=color, label=f'USD {fine}')
    left.axvline(125, lw=.75, color=GRAY, ls=':')
    left.set(xlabel='Shared capacity (MW)', ylabel='Sum of required probabilities',
             yticks=[0, 1, 2, 3], ylim=(0, 3.45))
    left.legend(frameon=False, loc='upper right')
    data = list(rows(root, '103-adaptive-budget'))
    for label, color, style in [('random', GRAY, 'o:'), ('equal', TEAL, 's--'),
                                ('adaptive', BLUE, '^-')]:
        curve = [(int(a.split('-')[0]), float(v)/1000) for a, b, m, v, *rest in data
                 if a.endswith('-'+label) and m == 'exposure_usd' and b == '-']
        right.plot(*zip(*curve), style, ms=3, color=color, label=label.capitalize())
    right.set(xlabel='Replay audit budget', ylabel='Exposure (thousand USD)',
              xticks=[r[0] for r in curve])
    right.legend(frameon=False)
    finish(fig, dest/'budgets.pdf')


def trajectories(root, dest):
    from plot import plt, rows, BLUE, TEAL, ORANGE, GRAY, finish
    fig, axes = plt.subplots(1, 2, figsize=(6.95, 2.18), layout='constrained')
    panels = [('101-compliance', [('b1', '1 audit'), ('b2', '2 audits'), ('b3', '3 audits')]),
              ('102-below-threshold', [('known', 'Known'), ('beta', 'Beta'),
                                       ('ema', 'Exponential'), ('pooled', 'Pooled')])]
    for ax, (stem, arms) in zip(axes, panels):
        data = list(rows(root, stem+'.trace'))
        for (key, title), color, style in zip(arms, [BLUE, TEAL, ORANGE, GRAY], ['-', '--', '-.', ':']):
            curve = [(int(k), 100*float(v)) for a, k, m, v in data if a == key and m == 'violation']
            ax.plot(*zip(*curve), style, color=color, label=title)
        ax.set(xlabel='Last window in block', ylabel='Deviations (%)', ylim=(-3, 104))
        ax.legend(frameon=False, loc='center right')
    finish(fig, dest/'compliance.pdf')
