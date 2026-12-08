"""Slurm-compatible entry point for the reproducible learning kernels."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main(number, name):
    parser = argparse.ArgumentParser(description=f'Experiment {number}: {name}')
    parser.add_argument('--runs', type=int, default=100 if number < 68 else 60)
    parser.add_argument('--seed', type=int, default=20261208 if number < 68 else 20261209)
    parser.add_argument('--output', type=Path, default=ROOT/'results'/f'{number}-{name}.dat')
    args = parser.parse_args()
    if args.runs < 1 or not 0 <= args.seed < 2**32:
        parser.error('positive runs and uint32 seed required')
    node = shutil.which('node')
    if not node:
        parser.error('Node.js >=18 is required for experiments 64--70; install nodejs in the job environment')
    result = subprocess.run(
        [node, str(ROOT/'multi_generator'/'numbered.cjs'), str(number),
         str(args.runs), str(args.seed)], check=True, stdout=subprocess.PIPE, text=True)
    payload = json.loads(result.stdout)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(payload['data'], encoding='utf-8')
    sidecar = args.output.with_suffix('.json')
    if sidecar == args.output:
        sidecar = args.output.with_name(args.output.name + '.json')
    sidecar.write_text(json.dumps({'experiment': number, 'seed': args.seed,
                                   'runs': args.runs, 'summary': payload['summary'],
                                   'tables': payload['tables']}, indent=2,
                                  allow_nan=False) + '\n', encoding='utf-8')
    print(f'Wrote {args.output} and {sidecar}')
