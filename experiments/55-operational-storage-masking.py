"""Long-horizon feasible generator-storage reporting and window monitoring."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from operational import save, validate


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--horizon',type=int,default=168,help='hours; positive multiple of 24')
    p.add_argument('--window-hours',type=int,default=4,help='monitoring window; divides horizon')
    p.add_argument('--runs',type=int,default=100,help='independent synthetic operating trajectories')
    p.add_argument('--draws',type=int,default=100,help='Gaussian draws per window and observation model')
    p.add_argument('--seed',type=int,default=20261207)
    p.add_argument('--sigma',type=float,default=1.,help='observation SD in each channel own units')
    p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]/'results/55-operational-storage-masking.dat')
    a=p.parse_args()
    try: validate(a.horizon,a.window_hours,a.runs,a.draws,a.seed,a.sigma)
    except ValueError as exc: p.error(str(exc))
    print(save(a.output,a.horizon,a.window_hours,a.runs,a.draws,a.seed,a.sigma))


if __name__=='__main__': main()
