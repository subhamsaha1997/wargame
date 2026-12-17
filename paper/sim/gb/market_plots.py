"""Plot all market checks directly from annotated summaries."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from core.data import ROOT,read

NAVY='#163b54'
TEAL='#007a71'
GOLD='#b5511e'
COLORS=[NAVY,TEAL,GOLD,'#726593']
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.labelcolor':NAVY,'axes.titlecolor':NAVY,'pdf.fonttype':42,
                     'axes.titleweight':'bold','legend.frameon':False})


def data(n):
    return read(next((ROOT/'results').glob(f'{n}*.dat')))


def figure():
    f,axes=plt.subplots(1,2,figsize=(7.05,2.55),layout='constrained')
    for ax in axes:
        ax.grid(axis='y',alpha=.2)
        ax.set_axisbelow(True)
    return f,axes


def finish(f,name):
    (ROOT/'figures').mkdir(exist_ok=True)
    f.savefig(ROOT/f'figures/{name}.pdf',metadata={'CreationDate':None})
    plt.close(f)


def review():
    f,(a,b)=figure()
    d=data(124)
    for policy,name,color,m in zip(['uniform','volume','recent','oracle'],
            ['Uniform','Volume','Recent × rate','Hindsight'],COLORS,'os^D'):
        x=d[d.policy==policy]
        a.plot(x.budget,100*x.weighted_share,marker=m,color=color,label=name,ms=4)
    a.set(xticks=[1,3,5,10],xlabel='Units reviewed per day',ylabel='Weighted gap captured (%)',ylim=(0,62))
    a.set_title('A    Review on 42 held-out dates',loc='left',fontsize=10)
    a.legend(fontsize=7.6,loc='upper left',ncol=1)
    x=data(125).query("period=='test'")
    for j,(s,name) in enumerate([('known','Observed total'),('forecast','Fitted total')]):
        v=x[x['mode']==s].set_index('rule').loc[['proportional','merit','local']]
        bars=b.bar(np.arange(3)+.18*(2*j-1),v.relative,width=.35,color=COLORS[j],label=name)
        b.bar_label(bars,fmt='%.2f',fontsize=7.5,padding=2)
    b.set(xticks=range(3),xticklabels=['Pro rata','Bid order','Two limits'],
          ylim=(0,2.17),ylabel='Absolute MWh error / observed MWh')
    b.set_title('B    Dispatch on five held-out dates',loc='left',fontsize=10)
    b.legend(fontsize=8,loc='upper right')
    finish(f,'market')


def forecasts():
    f,(a,b)=figure()
    for i,(s,name) in enumerate([('rolling_pool','Pool'),('frozen_unit','Fixed unit'),('rolling_unit','Rolling unit')]):
        x=data(120).iloc[:12]
        a.plot(range(1,13),x[s],'.-',color=COLORS[i],label=name)
    a.set(xlabel='Month in 2025',ylabel='Absolute error (£/MWh)',xticks=[1,3,6,9,12],ylim=(0,50))
    a.set_title('Accepted payment rates',loc='left')
    a.legend(fontsize=8,ncol=1)
    for i,(model,name) in enumerate([('pool','Pool'),('own','Unit'),('bands','Unit and schedule band')]):
        x=data(122).query('model==@model')
        b.plot(x.days,x.mse_reduction*100,'.-',color=COLORS[i],label=name)
        b.fill_between(x.days,x.lo*100,x.hi*100,color=COLORS[i],alpha=.1)
    b.axhline(0,color='grey',lw=.7)
    b.set(xlabel='History (days)',ylabel='MSE reduction vs zero (%)',xticks=[3,7,14,28,56])
    b.legend(fontsize=7,loc='center right')
    b.set_title('Schedule error forecasts',loc='left')
    finish(f,'forecasts')


def trends():
    f,(a,b)=figure()
    for month,ax in zip(['2024-08','2025-02'],[a,b]):
        for j,label in enumerate(['Lower initial error','Higher initial error']):
            x=data('123-monitoring').query('guidance==@month and high==@j')
            ax.plot(x.offset,x.mwh_mw_day,'.-',color=COLORS[j],label=label)
        ax.axvline(0,ls='--',lw=1,color=GOLD)
        ax.set(xlabel='Months from guidance',ylabel='Reductions (MWh/MW/day)',ylim=(0,3.8))
        ax.set_title(month+'   •   accepted reductions',loc='left')
        ax.legend(fontsize=7)
    finish(f,'guidance')


def uncertainty():
    f,(a,b)=figure()
    for j,(label,name) in enumerate([('signed','Signed'),('absolute','Absolute')]):
        x=data(121).query("term=='interaction' and outcome==@label")
        a.errorbar(np.arange(3)+.07*(2*j-1),x.beta,yerr=1.96*x.se_two_way,fmt='o',
                   capsize=3,label=name,color=COLORS[j])
    a.axhline(0,color='grey',lw=.7)
    a.set(xticks=range(3),xticklabels=['All','Own rate','Below limit'],ylabel='Interaction (pp)',ylim=(-.19,.23))
    a.legend(fontsize=8,ncol=2,loc='lower center')
    a.set_title('Price × peer reductions',loc='left')
    x=data(126).query("shortfall==0 and basis=='reported'")
    for j,(s,label) in enumerate([('gain_width','Any gain unknown'),('ambiguous','Decision ambiguous')]):
        counts=(x.states*(x[s]>1e-8)).groupby(x.rule).sum()
        bars=b.bar(np.arange(3)+.18*(2*j-1),counts.loc[['proportional','merit','local']],.35,
                   color=COLORS[j],label=label)
        b.bar_label(bars,padding=2)
    b.set(xticks=range(3),xticklabels=['Pro rata','Bid order','Two limits'],ylabel='Cases out of 108',ylim=(0,55))
    b.legend(fontsize=7)
    b.set_title('Simulated truthful feedback',loc='left')
    finish(f,'signals')


if __name__=='__main__':
    review()
    forecasts()
    trends()
    uncertainty()
