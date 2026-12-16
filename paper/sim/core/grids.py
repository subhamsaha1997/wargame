"""Exact deterministic sweeps. Do not treat grid points as Monte Carlo trials."""
from pathlib import Path
import argparse


def grid(name, description, columns, rows):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--profile', choices=('short', 'paper', 'long'), default='short')
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args()
    out = args.output_dir or Path(__file__).resolve().parents[1]/'results'/args.profile
    out.mkdir(parents=True, exist_ok=True)
    path = out/(name+'.dat')
    with path.open('w') as stream:
        print('#', description, file=stream)
        print('# Exact finite enumeration. Identical across profiles. NA means infeasible.', file=stream)
        print('#', columns, file=stream)
        for row in rows():
            print(*('NA' if v is None else v for v in row), file=stream)
    print(path, flush=True)
