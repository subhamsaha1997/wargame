"""Compatibility entry point for the canonical manuscript experiments."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from canonical import calculate, SEED

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed',type=int,default=SEED)
    p.add_argument('--draws',type=int,default=20000)
    p.add_argument('--output-dir',type=Path,default=Path(__file__).parent/'results')
    a=p.parse_args()
    print(json.dumps(calculate(a.output_dir,a.seed,a.draws),indent=2,default=float))
