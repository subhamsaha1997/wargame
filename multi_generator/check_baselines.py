"""Verify default-run numerical output against archived DAT fingerprints.

Use this after reproducing the original seeds and run counts. Each fingerprint
covers every numeric data row (including fleet time paths), rounded to 1e-5;
comments and textual formatting do not affect the comparison.
"""
import argparse
from pathlib import Path
from python_checks import fingerprint

BASELINE = {
    64:'4209afa0',65:'4cf4211f',66:'2a20d4a9',67:'3c394128',68:'8dfae5d6',
    69:'bae194f5',70:'b5d79ace',71:'d7c88c18',72:'5f074b5e',73:'82b2314c',
    74:'dbc35e15',75:'45cd826b',76:'db889bbd',77:'bcbc64a4',78:'2b0aae5a',
}


def read_rows(path):
    return [[None if v=='NaN' else float(v) for v in line.split()]
            for line in path.read_text().splitlines()
            if line.strip() and not line.startswith('#')]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--suite', choices=('all','multi','fleet'), default='all')
    args=parser.parse_args()
    numbers=range(64,79) if args.suite=='all' else range(64,71) if args.suite=='multi' else range(71,79)
    failed=[]
    for n in numbers:
        candidates=sorted(args.directory.glob(f'{n}-*.dat'))
        if len(candidates)!=1:
            failed.append(n); print(f'{n}: expected exactly one DAT, found {len(candidates)}'); continue
        h=fingerprint(read_rows(candidates[0])); ok=h==BASELINE[n]
        print(f'{n}: {"PASS" if ok else "DIFF"} ({h}, reference {BASELINE[n]})')
        if not ok: failed.append(n)
    if failed: raise SystemExit(f'Baseline comparison failed: {failed}')


if __name__=='__main__':
    main()
