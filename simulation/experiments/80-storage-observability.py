"""Terminal-neutral, feasible component-report ambiguity with Gaussian references."""
import argparse
import json
from math import sqrt
from pathlib import Path
from random import Random
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[2]


def campaign(runs, seed):
    # True wind (20,20), no battery movement. Alternative claims: wind
    # (20+d,20-d), signed battery (-d,d). Both have identical net injection
    # and zero terminal SOC. Alternative is a feasible *claimed* schedule,
    # not a physical dispatch of the true wind. No gain is assigned to it.
    rng=Random(seed); sigma=5.; alpha=.05; normal=NormalDist(); z=normal.inv_cdf(1-alpha)
    noise=[rng.gauss(0,1) for _ in range(runs)]
    null=sum(x>z for x in noise)/runs
    rows=[]
    for d in (0,5,10):
        wind=(20+d,20-d); battery=(-d,d); soc=(d,0)
        assert all(0<=q<=30 for q in wind) and all(abs(b)<=10 for b in battery)
        assert all(0<=s<=10 for s in soc) and soc[-1]==0
        assert tuple(q+b for q,b in zip(wind,battery))==(20,20)
        shifts=((0,0),(0,0,0),(0,0,d,0),(d,-d,-d,d))
        for model, shift in enumerate(shifts):
            # Known-direction scalar score; use any fixed unit direction if the
            # shift is zero. Standard-normal score noise is exact, and shared
            # across arms for a paired marginal-power comparison.
            mu=sqrt(sum((v/sigma)**2 for v in shift))
            power=1-normal.cdf(z-mu)
            mc=sum(x+mu>z for x in noise)/runs
            rows.append(dict(amplitude=d,model=model,noncentral_mean=mu,power=power,mc=mc,null_mc=null,mc_se=sqrt(mc*(1-mc)/runs)))
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runs',type=int,default=10000); p.add_argument('--seed',type=int,default=20261210)
    p.add_argument('--output',type=Path,default=ROOT/'results/80-storage-observability.dat')
    a=p.parse_args()
    if a.runs<1: p.error('--runs must be positive')
    rows=campaign(a.runs,a.seed); cols=list(rows[0]); a.output.parent.mkdir(parents=True,exist_ok=True)
    lines=[f'# experiment 80 seed {a.seed} runs {a.runs}', '# models 0 aggregate, 1 aggregate+terminal SOC, 2 aggregate+SOC path, 3 separate components', '# known-direction one-sided level .05; SD 5 in each channel own units; no assumed gain']
    lines += [f'# column {i+1} {c}' for i,c in enumerate(cols)]
    lines += [' '.join(str(row[c]) for c in cols) for row in rows]
    a.output.write_text('\n'.join(lines)+'\n')
    a.output.with_suffix('.json').write_text(json.dumps(dict(seed=a.seed,runs=a.runs,summary=rows),indent=2)+'\n')
    print(f'Wrote {a.output}')


if __name__ == '__main__': main()
