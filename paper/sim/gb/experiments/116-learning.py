"""Replay Scottish prices in the stylized repeated generator-monitor game."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from core.learning import play
from core.data import ROOT,rates,save


def interval(x):
    mean=x.mean()
    half=1.96*x.std(ddof=1)/np.sqrt(len(x))
    return mean,mean-half,mean+half


def scenarios(path):
    for b in (1,2,3):
        yield b,'energy','energy',path,False,None
        yield b,'reported','reported',path,False,'energy'
        yield b,'verified','verified',path,False,'reported'
        yield b,'adaptive','reported',path,True,'reported'
        if b==1:
            yield b,'constant','reported',np.full_like(path,path.mean()),False,'reported'


def simulate(year,runs,seed,horizon,out):
    path=rates(year)
    if horizon and not 1<=horizon<=len(path):
        raise ValueError('horizon exceeds available two-hour windows')
    path=path[:horizon]
    samples={}
    table=[]
    trace=[]
    for b,arm,rule,prices,adaptive,ref in scenarios(path):
        stats,x=play(runs,seed,prices,rule,b,adaptive=adaptive)
        assert np.all(stats['audits']==b*len(path))
        for key,v in stats.items():
            samples[f'{b}_{arm}_{key}']=v
            table.append([b,arm,'-',key,*interval(v)])
            if ref:
                delta=v-samples[f'{b}_{ref}_{key}']
                table.append([b,arm,ref,key,*interval(delta)])
        for start in range(0,len(path),50):
            block=x[:,start:start+50]
            trace.append([b,arm,start+block.shape[1],*interval(block.mean(1))])
        print(year,b,arm,stats['overstatement'].mean(),stats['exposure_gbp'].mean(),flush=True)
    prefix=out/f'116-learning-{year}'
    notes=[f'year={year} seed={seed} runs={runs} windows={len(path)} K=125 F=1200 GBP margins=(50,-15)',
           'Episode means and paired differences (arm minus reference). Normal 95% Monte Carlo intervals.',
           'Ten synthetic generators. Overstatement means either hour above capability. Late is last decile.',
           'GBP exposures and gains, audits and MWh are fleet totals. All frequencies are fractions.',
           'Uniform except adaptive. Constant uses the unweighted mean of hourly proxy rates.']
    save(prefix.with_suffix('.dat'),pd.DataFrame(table,columns=
         'slots arm reference metric mean low high'.split()),notes)
    save(prefix.with_suffix('.trace.dat'),pd.DataFrame(trace,columns=
         'slots arm end_window mean low high'.split()),notes+['Deviation fractions by 50-window block.'])
    np.savez_compressed(prefix.with_suffix('.npz'),**samples)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--runs',type=int,default=100)
    p.add_argument('--seed',type=int,default=20261226)
    p.add_argument('--horizon',type=int)
    p.add_argument('--year',type=int,choices=[2024,2025])
    p.add_argument('--output-dir',type=Path,default=ROOT/'results')
    a=p.parse_args()
    if a.runs<2:
        p.error('need at least two episodes')
    for y in ([a.year] if a.year else [2024,2025]):
        simulate(y,a.runs,a.seed+y-2024,a.horizon,a.output_dir)
