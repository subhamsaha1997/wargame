"""Render four vector figures from the annotated summaries."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from core.data import ROOT,read

NAVY='#132f48'
GRAY='#577187'
TEAL='#007a71'
GOLD='#c65119'
BLUE='#2966a7'
YEARS=(2024,2025)
plt.rcParams.update({'font.size':9,'text.color':NAVY,'axes.labelcolor':NAVY,
    'axes.titlecolor':NAVY,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#a7bac6','xtick.color':GRAY,'ytick.color':GRAY,
    'axes.axisbelow':True,'pdf.fonttype':42,'legend.frameon':False})


def learning(year):
    return read(ROOT/f'results/116-learning-{year}.dat')


def threshold(ax):
    data=read(ROOT/'results/114-threshold.dat')
    for y,color in zip(YEARS,[BLUE,TEAL]):
        d=data[(data['sample']=='matched')&(data.fine_gbp==1200)&(data.year==y)&(data.hours==.5)]
        ax.plot(100*d.p,100*d.row_share,'o-',label=str(y),color=color,ms=4)
    ax.legend(ncol=2)
    ax.set(xlabel='Inspection probability (%)',ylabel='Records above threshold (%)',
           ylim=(-3,103),xticks=[1,5,10,15,20,25])
    ax.grid(axis='y',color='#dde7eb')


def behavior(ax):
    labels=['Energy only','Reported, fixed mean','Reported, hourly','Verified, hourly']
    pos=np.arange(4)
    for y,offset,col in zip(YEARS,[-.17,.17],[BLUE,TEAL]):
        d=learning(y)
        d=d[(d.slots==1)&(d.reference=='-')&(d.metric=='overstatement')].set_index('arm')
        estimates=d.loc[['energy','constant','reported','verified']]
        ax.barh(pos+offset,estimates['mean']*100,.31,label=str(y),color=col,
                xerr=100*(estimates.high-estimates['mean']),capsize=2,error_kw={'lw':1})
    ax.set(yticks=pos,yticklabels=labels,xlabel='Owner-windows with overstatement (%)',xlim=(0,47))
    ax.invert_yaxis()
    ax.legend(loc='upper right',ncol=2)
    ax.grid(axis='x',color='#dde7eb')


def monitor(ax):
    for y,offset,col in zip(YEARS,[-.06,.06],[BLUE,TEAL]):
        d=learning(y)
        d=d[(d.arm=='adaptive')&(d.reference=='reported')&(d.metric=='exposure_gbp')]
        ax.errorbar(d.slots+offset,d['mean']/1000,yerr=(d.high-d['mean'])/1000,fmt='o',
                    color=col,capsize=4,label=str(y))
    ax.axhline(0,color=GRAY,lw=1)
    ax.set(xticks=[1,2,3],xlim=(.6,3.4),xlabel='Inspections per window',
           ylabel='Adaptive minus uniform (£000)')
    ax.legend(loc='lower right',ncol=2)
    ax.grid(axis='y',color='#dde7eb')


def dynamics(ax):
    d=read(ROOT/'results/116-learning-2025.trace.dat')
    for arm,name,col in [('reported','Reported',GOLD),('adaptive','Reported, adaptive',BLUE),
                         ('energy','Energy only',GRAY),('verified','Verified',TEAL)]:
        x=d[(d.slots==1)&(d.arm==arm)]
        ax.plot(x.end_window,x['mean']*100,label=name,color=col,lw=1.2)
    ax.set(xlabel='End of 50-window block',ylabel='All deviations (%)',ylim=(0,100))
    ax.grid(axis='y',color='#dde7eb')
    ax.legend(ncol=2,fontsize=8,loc='upper right')


if __name__=='__main__':
    for fn in [threshold,behavior,monitor,dynamics]:
        fig,ax=plt.subplots(figsize=(6.7,2.55),layout='constrained')
        fn(ax)
        fig.savefig(ROOT/f'figures/{fn.__name__}.pdf',metadata={'CreationDate':None})
        plt.close(fig)
