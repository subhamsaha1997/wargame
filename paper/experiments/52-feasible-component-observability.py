"""A fixed-mode feasible claim trajectory and its observation map."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from shared import options,save,style,interval,ALPHA,plt
import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm


def optimize(gain):
    # h is generator claim increase; battery claim changes by -h.
    # Battery discharge B-h in [0,6]; generator G+h in [0,10].
    n=6; initial=20.; battery=3.; cap=30.; cum=np.tril(np.ones((n,n)))
    baseline=initial-battery*np.arange(1,n+1)
    aub=np.vstack((cum,-cum)); bub=np.r_[cap-baseline,baseline]
    lp=linprog(-gain,A_ub=aub,b_ub=bub,A_eq=[np.ones(n)],b_eq=[0.],
               bounds=[(-3.,3.)]*n,method='highs')
    if not lp.success:raise RuntimeError(lp.message)
    h=lp.x; altered=baseline+cum@h
    if not (np.all(altered>=-1e-8) and np.all(altered<=cap+1e-8) and abs(h.sum())<1e-8):
        raise RuntimeError('SOC feasibility check failed')
    return h,baseline,altered


def main():
    a=options(__doc__,'52-feasible-component-observability');style()
    gain=np.array([1.,4.,2.,3.,1.,5.]);h,base,soc=optimize(gain)
    control,_,_=optimize(np.ones(6))
    if abs(control.sum())>1e-8 or abs(np.ones(6)@control)>1e-8:raise RuntimeError('control failed')
    interval_no=np.arange(1,7); net_delta=h-h;delta_soc=soc-base
    shifts=[net_delta,delta_soc,h]; sigmas=[1.,3.,3.]; labels=['Aggregate','SOC','Component']
    fig,axes=plt.subplots(1,3,figsize=(10.8,3.3))
    axes[0].plot(interval_no,h,'o-',label=r'Generator $h$')
    axes[0].plot(interval_no,-h,'s--',label=r'Battery $-h$')
    axes[0].plot(interval_no,net_delta,'k:',label='Aggregate')
    axes[0].set_xlabel('Hour');axes[0].set_ylabel('Claim deviation (MW)');axes[0].set_title('Aggregate-null reallocation');axes[0].legend(fontsize=8)
    axes[1].plot(np.arange(7),np.r_[20,base],'-o',label='Nominal SOC')
    axes[1].plot(np.arange(7),np.r_[20,soc],'--s',label='Alternative claimed SOC')
    axes[1].axhline(0,color='0.6',lw=.7);axes[1].axhline(30,color='0.6',lw=.7)
    axes[1].set_xlabel('Hour boundary');axes[1].set_ylabel('SOC (MWh)');axes[1].set_title('Fixed-mode SOC bounds');axes[1].legend(fontsize=8)
    rows=[]; z=norm.isf(ALPHA)
    for j,(shift,sd,label) in enumerate(zip(shifts,sigmas,labels)):
        dist=float(np.linalg.norm(shift)/sd)
        analytic=float(norm.sf(z-dist)) if dist else ALPHA
        # For the aggregate-null case use a fixed point-null directional test.
        e=a.rng.standard_normal(a.draws); null,low0,high0=interval(e>z)
        power,lo,hi=interval(e+dist>z)
        axes[2].errorbar(j,power,yerr=[[power-lo],[hi-power]],fmt='o',capsize=4,color=f'C{j}')
        axes[2].scatter(j,analytic,marker='_',s=140,color='black')
        for t in range(6):rows.append((j,t+1,h[t],-h[t],net_delta[t],base[t],soc[t],gain[t],gain@h,
                                        sd,analytic,power,lo,hi,null,low0,high0,np.ones(6)@control))
    axes[2].axhline(ALPHA,color='0.5',ls='--',lw=1,label=r'Level $\alpha$')
    axes[2].set_xticks(range(3),labels);axes[2].set_ylim(0,1.05);axes[2].set_ylabel('Rejection probability')
    axes[2].set_title('Fixed-direction matched screens');axes[2].legend(fontsize=8)
    fig.tight_layout()
    save(a,['observation-0-aggregate-1-SOC-2-component','hour','generator-delta-MW','battery-delta-MW',
            'aggregate-delta-MW','nominal-SOC-MWh','alternative-claimed-SOC-MWh','gain-difference-USD-MWh',
            'total-hypothetical-gain-USD','observation-noise-SD','analytic-power','MC-power','MC-low95','MC-high95',
            'MC-null','MC-null-low95','MC-null-high95','constant-gain-control'],rows,
         ['Synthetic six 1-hour discharge intervals; generator baseline 5 MW, battery baseline 3 MW, shared export 8 MW.',
          'Claim schedules constrained by generator [0,10] MW, battery discharge [0,6] MW, shared export <=8 MW and SOC [0,30] MWh.',
          'Efficiency=1, initial SOC=20 MWh, h generator and -h battery, terminal sum(h)=0. LP maximizes (cG-cB)^T h.',
          'Alternative is a feasible fixed-mode claim trajectory, not an observed dispatch, settlement or proof of real fraud.',
          'Independent normal telemetry: aggregate SD=1 MW, SOC SD=3 MWh, component SD=3 MW. Direction h fixed in advance for these comparisons.',
          'Power is analytic and independent Monte Carlo with 95% Wilson intervals; this matched test is not a composite-attack minimax solution.',
          'Constant gain difference is a terminal-neutral zero-gain control. The optimized nonconstant weights are assumed rather than estimated.'],fig)

if __name__=='__main__':main()
