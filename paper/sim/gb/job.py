"""Run one experiment in a private job directory, sharing read-only panel files."""
from pathlib import Path
import subprocess
import sys
import shutil
import argparse
import os

root=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('experiment',type=int,choices=range(113,127))
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--runs',type=int)
    args=parser.parse_args()
    dest=args.output_dir.resolve()
    script=next((root/'experiments').glob(f'{args.experiment}-*.py'))
    if args.runs is not None and (args.experiment not in (116,117,124) or args.runs<2):
        parser.error('--runs needs at least two runs and experiment 116, 117 or 124')
    dest.mkdir(parents=True,exist_ok=False)
    shutil.copytree(root/'core',dest/'core',ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy(root/'prepare.py',dest)
    for folder in ['experiments','results','data']:
        (dest/folder).mkdir()
    shutil.copy(script,dest/'experiments')
    for p in (root/'data').glob('*.csv.xz'):
        (dest/'data'/p.name).symlink_to(p)
    if args.experiment!=113:
        shutil.copy(root/'data/rates.dat',dest/'data')
    if args.experiment in (115,118):
        shutil.copy(root/'results/113-payments.dat',dest/'results')
    command=[sys.executable,str(dest/'experiments'/script.name)]
    if args.runs:
        command.extend(['--runs',str(args.runs)])
    subprocess.run(command,cwd=dest,check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1'))


if __name__=='__main__':
    main()
