"""Render the five paper figures from numerical.py CSV outputs."""
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def render(data, out):
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 9, 'axes.spines.top':False, 'axes.spines.right':False})
    def read(name): return np.genfromtxt(data/(name+'.csv'),delimiter=',',names=True)
    def save(fig,name):
        fig.tight_layout(); fig.savefig(out/(name+'.png'),dpi=200,bbox_inches='tight'); plt.close(fig)
    a=read('01-incentives'); fig,axes=plt.subplots(2,2,figsize=(8,5),sharex=True)
    for k,ax in enumerate(axes.flat):
        d=a[a['regime']==k]
        for field,label in [('exact','Exact'),('signed','Signed local'),('truncated','Truncated directional')]:
            ax.plot(d['delta'],d[field],label=label)
        ax.axhline(0,color='.5',lw=.6); ax.axvline(0,color='.5',lw=.6)
        ax.set_title(('Congested' if k>=2 else 'Uncongested')+' / '+('positive' if k%2 else 'negative')+' margin')
        ax.set(xlabel='Report deviation (MW)',ylabel='Gain (modeled USD)')
    axes[0,0].legend(fontsize=7); save(fig,'01-incentives')
    a=read('02-power'); b=read('02-frontier'); c=read('02-cone'); fig,axes=plt.subplots(1,3,figsize=(10,3.2))
    for name in ('aligned','omnibus'):
        axes[0].plot(a['gain'],a[name],label=name.capitalize()); axes[0].errorbar(a['gain'][::5],a[name+'_mc'][::5],yerr=1.96*a[name+'_se'][::5],fmt='.',capsize=2)
    axes[0].axhline(.8,ls=':',color='.5'); axes[0].set(xlabel='Linear gain',ylabel='Rejection probability'); axes[0].legend(fontsize=8)
    for cap,ls in [(20,'-'),(2,'--')]:
        d=b[b['cap']==cap]
        for field,label in [('bounded_aligned','Aligned'),('bounded_omnibus','Omnibus')]: axes[1].plot(d['scale'],d[field],ls=ls,label=f'{label}, cap {cap}')
    d=b[b['cap']==20]; axes[1].plot(d['scale'],d['analytic_aligned'],':',color='k',label='Aligned formula')
    axes[1].set(xlabel='Reference SD multiplier',ylabel='Evasion value'); axes[1].legend(fontsize=7)
    for row,label in zip(c,['Unrestricted ray','Cone direction','Cone-screen LP']): axes[2].annotate('',xy=(row['d1'],row['d2']),xytext=(0,0),arrowprops={'arrowstyle':'->','color':'C'+str(int(row['kind']))}); axes[2].plot(row['d1'],row['d2'],'o',label=label)
    axes[2].axhline(0,color='.5',lw=.6); axes[2].axvline(0,color='.5',lw=.6); axes[2].set(xlabel='Deviation 1',ylabel='Deviation 2'); axes[2].legend(fontsize=7); save(fig,'02-frontier')
    a=read('03-weights'); fig,axes=plt.subplots(1,3,figsize=(10,3.2)); names=['Oracle','Envelope','Forecast','Missed regime']
    for k,name in enumerate(names):
        d=a[(a['width']==4)&(a['method']==k)]
        axes[0].plot(d['scale'],d['mean_ratio'],'o-',label=name); axes[1].plot(d['scale'],d['miss_rate'],'o-',label=name)
        axes[2].errorbar(d['scale'],d['false_alarm'],yerr=1.96*d['false_alarm_se'],fmt='o-',capsize=2,label=name)
    for width in (8,16):
        d=a[(a['width']==width)&(a['method']==1)]; axes[0].plot(d['scale'],d['mean_ratio'],'--',label=f'Envelope width {width}')
    axes[0].set(ylabel='Mean true-gain / oracle evasion'); axes[1].set(ylabel='Missed profitable-window fraction'); axes[2].axhline(.05,ls=':',color='.5'); axes[2].set(ylabel='Honest-point alarm rate')
    for ax in axes: ax.set_xlabel('Reference SD (MW)')
    axes[0].legend(fontsize=7); save(fig,'03-weights')
    a=read('04-utility'); b=read('04-response'); c=read('04-fine'); fig,axes=plt.subplots(1,3,figsize=(10,3.2))
    for p in np.unique(a['p']):
        d=a[(a['p']==p)&(a['fine']==8)]; axes[0].plot(d['mu'],d['utility'],label=f'p={p:g}')
        d=c[c['p']==p]; axes[2].plot(d['sigma'],d['fine'],'o-',label=f'p={p:g}')
    for fine in np.unique(b['fine']):
        d=b[b['fine']==fine]; axes[1].plot(d['p'],d['conditional_mu'],'o-',label=f'F={fine:g}'); axes[1].plot(d['p'],d['unconditional_mu'],'x--',color=axes[1].lines[-1].get_color())
    axes[0].axhline(0,color='.5',lw=.6); axes[0].set(xlabel='Violation intensity',ylabel='Utility (F=8)'); axes[1].set(xlabel='Audit probability',ylabel='Best intensity (solid: conditional)'); axes[2].set(xlabel='Gain-score uncertainty',ylabel='Deterrent fixed fine')
    axes[0].legend(fontsize=7); axes[1].legend(fontsize=7); save(fig,'04-enforcement')
    a=read('05-storage'); b=read('05-power'); fig,axes=plt.subplots(1,3,figsize=(10,3.2)); t=a['t']+1
    axes[0].plot(t,a['h'],'o-',label='Generator'); axes[0].plot(t,-a['h'],'s-',label='Storage'); axes[0].plot(t,t*0,':',label='Aggregate'); axes[0].set(xlabel='Hour',ylabel='Claim deviation (MW)'); axes[0].legend(fontsize=7)
    axes[1].plot(np.r_[0,t],np.r_[22,a['soc_nom']],'o-',label='Nominal'); axes[1].plot(np.r_[0,t],np.r_[22,a['soc_claim']],'s-',label='Claim'); axes[1].set(xlabel='Hour',ylabel='SOC (MWh)'); axes[1].legend(fontsize=7)
    for k,name in enumerate(['Aggregate','+ terminal SOC','+ full SOC','Components']):
        d=b[b['model']==k]; axes[2].plot(d['scale'],d['power'],'o-',label=name); axes[2].errorbar(d['scale'],d['mc'],yerr=1.96*d['se'],fmt='.',capsize=2,color=axes[2].lines[-1].get_color())
    axes[2].set(xlabel='Observation SD (own units)',ylabel='Rejection probability'); axes[2].legend(fontsize=7); save(fig,'05-storage')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--data',type=Path,default=Path('results/paper')); p.add_argument('--output-dir',type=Path,default=Path('results/paper/figures')); a=p.parse_args(); render(a.data,a.output_dir)
