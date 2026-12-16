"""Figures for the compensation experiments, read from annotated tables only."""
import numpy as np
import matplotlib.pyplot as plt


def pair():
    return plt.subplots(1, 2, figsize=(6.95, 2.22), layout='constrained')


def compensation_plots(root, dest):
    from plot import BLUE, TEAL, ORANGE, GRAY, finish, rows, summary, series
    fig, (left, right) = pair()
    for rule, name, color, style in [('reported', 'Reported', BLUE, 'o-'),
                                     ('verified', 'Verified', ORANGE, 's--')]:
        x, y = zip(*[(int(r[3]), float(r[8])) for r in rows(root,'104-compensation')
                     if r[:3] == [rule,'10','30'] and int(r[3]) >= 20])
        left.plot(x, y, style, color=color, label=name, ms=4)
    left.set(xlabel='Own report (MW)', ylabel='Gross gain (USD)', xticks=x)
    left.legend(frameon=False)
    k, lo, hi = np.array([(r[0],r[7],r[8]) for r in rows(root,'106-ambiguity')
                          if float(r[1]) == .05], float).T
    right.fill_between(k, lo, hi, color=TEAL, alpha=.17)
    right.plot(k, hi, color=TEAL, label='Maximum')
    right.plot(k, lo, '--', color=BLUE, label='Minimum')
    right.axhline(0, color=GRAY, lw=.8)
    right.set(xlabel='Shared limit (MW)', ylabel='Expected net gain (USD)')
    right.legend(frameon=False, loc='upper right')
    finish(fig,dest/'compensation.pdf')

    fig, (left, right) = pair()
    table = [r for r in rows(root,'109-settlement') if r[0]=='reported' and r[2]=='100']
    x = np.arange(len(table))
    for j, name, color in [(5,'Best gain unknown',GRAY),(6,'Decision ambiguous',BLUE),
                           (8,'Ambiguous and profitable',ORANGE)]:
        left.bar(x+(j-6 if j<8 else 1)*.24, [100*float(r[j]) for r in table],
                 width=.23, color=color, label=name)
    left.set(xticks=x, xticklabels=[r[1] for r in table], xlabel='Shared limit (MW)',
             ylabel='Owner-windows (%)')
    left.legend(frameon=False,loc='upper left')
    for rule, col, name, color, style in [('reported',9,'Deter, reported',BLUE,'o-'),
                                          ('reported',8,'Identify at all higher risks',ORANGE,'s--'),
                                          ('verified',9,'Deter, verified',TEAL,'^:')]:
        x,y = zip(*[(int(r[2]),float(r[col])) for r in rows(root,'108-budget')
                    if r[0]==rule and r[1]=='125' and r[3]=='10'])
        right.plot(x,y,style,color=color,label=name,ms=3)
    right.set(xlabel='Compensation (USD/MWh)',ylabel='Expected audits per window',ylim=(-.15,4.7))
    right.legend(frameon=False,loc='upper left')
    finish(fig,dest/'identification.pdf')

    fig, (left, right) = pair()
    data = summary(root,'111-paid-learning')
    for rate,color,style in [(0,GRAY,'o:'),(60,TEAL,'s--'),(100,BLUE,'^-')]:
        y,lo,hi = 100*np.array([data[f'c{rate}-b{b}-uniform','-','late'] for b in range(5)]).T
        left.errorbar(range(5),y,yerr=[y-lo,hi-y],fmt=style,color=color,
                      label=f'{rate} USD/MWh',ms=3,capsize=2)
    left.set(xlabel='Uniform audits per window',xticks=range(5),ylabel='Late deviations (%)',ylim=(0,105))
    left.legend(frameon=False)
    paths = series(root,'111-paid-learning','deviation')
    time = [int(t) for a,t,m,y in rows(root,'111-paid-learning.trace') if a=='c100-b1-uniform']
    for b,mode,color,style in [(1,'uniform',BLUE,'-'),(1,'adaptive',ORANGE,'--'),
                               (4,'uniform',TEAL,'-'),(4,'adaptive',GRAY,':')]:
        right.plot(time,100*np.array(paths[f'c100-b{b}-{mode}']),style,color=color,label=f'{b} {mode}')
    right.set(xlabel='Window at end of block',ylabel='Deviations (%)',ylim=(0,105))
    right.legend(frameon=False,ncol=2,loc='upper right')
    finish(fig,dest/'paid-learning.pdf')
