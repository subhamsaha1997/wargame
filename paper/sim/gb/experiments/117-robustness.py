"""Sensitivity of a single uniform audit to the price path and game parameters."""
from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from core.data import ROOT,read,rates,save
from core.learning import play


def calendar(year):
    table=read(ROOT/'data/rates.dat')
    table=table[table.year==year].set_index('block')
    times=pd.date_range(f'{year}-01-01',f'{year+1}-01-01',freq='2h',inclusive='left',tz='UTC')
    keys=times.strftime('%Y-%m-%dT%H:%MZ')
    assert table.index.isin(keys).all() and table.index.is_unique
    return table.reindex(keys,fill_value=0)[['gbp_mwh_1','gbp_mwh_2']].to_numpy()


def run(year,runs,seed,out):
    path=rates(year)
    rows=[]
    archive={}
    def record(scenario,label,reference,stats):
        for key in ('overstatement','deviation','exposure_gbp'):
            x=stats[key]
            archive[f'{scenario}_{label}_{key}']=x
            if reference!='-':
                x=x-archive[f'{scenario}_{reference}_{key}']
            half=1.96*x.std(ddof=1)/np.sqrt(runs)
            rows.append([scenario,label,reference,key,len(prices),x.mean(),x.mean()-half,x.mean()+half])
    for scenario,prices,settings in [('positive_margins',path,dict(margins=(50,50))),
                                      ('double_fine',path,dict(fine=2400)),
                                      ('calendar_zero',calendar(year),{}),
                                      ('order',path,{})]:
        print(year,scenario,flush=True)
        for rule in ('energy','reported'):
            stats,_=play(runs,seed,prices,rule,1,**settings)
            record(scenario,rule,'-',stats)
            if rule=='reported':
                record(scenario,rule,'energy',stats)
        if scenario=='order':
            # Each episode gets an independent permutation of intact two-hour blocks.
            rng=np.random.default_rng(seed+100)
            perm=np.stack([rng.permutation(path,axis=0) for _ in range(runs)],axis=1)
            stats,_=play(runs,seed,perm[:,:,None,:],'reported',1)
            record(scenario,'shuffled','-',stats)
            record(scenario,'shuffled','reported',stats)
    prefix=out/f'117-robustness-{year}'
    save(prefix.with_suffix('.dat'),pd.DataFrame(rows,columns=
         'scenario arm reference metric windows mean low high'.split()),[
          f'year={year} runs={runs} seed={seed}. One uniform inspection. Fractions and fleet GBP totals.',
          'Paired contrasts. Calendar_zero assumes no compensation outside retained blocks.',
          'Order preserves hourly pairs but permutes whole windows independently in each episode.'])
    np.savez_compressed(prefix.with_suffix('.npz'),**archive)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--runs',type=int,default=100)
    p.add_argument('--year',type=int,choices=[2024,2025])
    p.add_argument('--seed',type=int,default=20261226)
    p.add_argument('--output-dir',type=Path,default=ROOT/'results')
    a=p.parse_args()
    if a.runs<2:
        p.error('need at least two episodes')
    for y in ([a.year] if a.year else [2024,2025]):
        run(y,a.runs,a.seed+y-2024,a.output_dir)
