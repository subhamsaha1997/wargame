"""Exact and local reporting gain under three allocation regimes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from shared import options, save, style, plt
import numpy as np


def export(report, q, rivals, capacity):
    if report+rivals <= 0: return 0.
    return min(q,report,capacity*report/(report+rivals))


def main():
    a=options(__doc__,'48-reporting-incentives'); style()
    q=6.; cap=10.; cases=[('Congested, positive margin',8.,4.),
                           ('Congested, negative margin',8.,-4.),
                           ('Uncongested, negative margin',3.,-4.)]
    fig,axes=plt.subplots(1,3,figsize=(10,3.0),sharey=True); rows=[]
    for case,(name,s,m) in enumerate(cases):
        factor=cap*s/(q+s)**2 if q+s>cap else 0.
        right=m*factor; left=m*(factor if q+s>cap else 1.)
        cp=max(right,0.); cm=max(-left,0.)
        d=np.linspace(-5.5,7.,251)
        exact=np.array([m*(export(q+x,q,s,cap)-export(q,q,s,cap)) for x in d])
        signed=np.where(d>=0,right*d,left*d)
        truncated=cp*np.maximum(d,0)+cm*np.maximum(-d,0)
        for x,g,l,k in zip(d,exact,signed,truncated): rows.append((case,q,s,cap,m,x,g,l,k,right,left,cp,cm))
        ax=axes[case];ax.plot(d,exact,label='Exact gain',lw=2)
        ax.plot(d,signed,'--',label='Signed local approximation')
        ax.plot(d,truncated,':',label='Truncated directional gain')
        ax.axhline(0,color='0.5',lw=.6);ax.axvline(0,color='0.5',lw=.6)
        ax.set_title(name);ax.set_xlabel(r'Report deviation $\ell-\hat q$ (MW)')
    axes[0].set_ylabel('Gain (USD per interval)');axes[1].legend(fontsize=8,loc='lower right')
    fig.tight_layout()
    save(a,['regime','q-hat-MW','rival-S-MW','K-MW','margin-USD-MWh','report-deviation-MW',
            'exact-gain-USD','signed-local-USD','truncated-directional-USD','right-slope','left-slope','c-plus','c-minus'],rows,
         ['Synthetic one-hour proportional allocation; q-hat=6 MW, K=10 MW, one-hour energy convention.',
          'The signed piecewise local approximation retains losses; truncated directional gain omits losing directions.',
          'Marginal payoff changes across report-dependent allocation regimes; these are not historical outcomes.'],fig)

if __name__=='__main__': main()
