"""Run the five standalone manuscript numerical experiments."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--draws',type=int,default=20000)
    p.add_argument('--runs',type=int,default=200)
    p.add_argument('--seed',type=int,default=20261207)
    a=p.parse_args()
    for path in sorted((ROOT/'experiments').glob('[0-9][0-9]-*.py')):
        print('Running',path.name,flush=True)
        subprocess.run([sys.executable,str(path),'--draws',str(a.draws),
                        '--runs',str(a.runs),'--seed',str(a.seed)],check=True)


if __name__=='__main__':main()
