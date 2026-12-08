"""Finite-horizon fleet experiments; independent Slurm entry points."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]

def main(number, name):
    parser = argparse.ArgumentParser(description=name)
    parser.add_argument('--runs', type=int, default=50 if number == 78 else 100)
    parser.add_argument('--seed', type=int, default=20261210)
    parser.add_argument('--output', type=Path, default=ROOT/'results'/f'{number}-{name}.dat')
    args = parser.parse_args()
    if args.runs < 1 or not 0 <= args.seed < 2**32:
        parser.error('positive runs and uint32 seed required')
    node = shutil.which('node')
    if not node:
        parser.error('Node.js >=18 required')
    payload = json.loads(subprocess.check_output([node, str(ROOT/'multi_generator'/'fleet.cjs'),
        str(number), str(args.runs), str(args.seed)], text=True))
    rows = payload['summary']
    cols = ['id','unrecovered','raw','net','violation','audits','falseAlarm','unused','distortion','surplus','changes','certificate','p95','fine','over','under','mixed','compliantAudits','auditBel','bound','loose']
    lines = [f'# experiment {number} seed {args.seed} runs {args.runs}']
    lines += [f"# arm {r['id']} {r['policy']} {r['defense']} {r['scenario']} H={r['horizon']} B={r['budget']} F={r['fine']}" for r in rows]
    lines += ['# block 0 episode means']
    lines += [f'# column {i+1} {c}' for i,c in enumerate(cols)]
    for row in rows:
        lines.append(' '.join(str(row[c]) if row[c] is not None else 'NaN' for c in cols))
    lines += ['', '', '# block 1 time path', '# column 1 id', '# column 2 window', '# column 3 unrecovered', '# column 4 violation', '# column 5 over', '# column 6 under', '# column 7 mixed', '# column 8 auditBel', '# column 9 audits']
    for row in rows:
        lines += [' '.join(map(str,[row['id'],*v])) for v in row['path']]
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text('\n'.join(lines)+'\n')
    args.output.with_suffix('.json').write_text(json.dumps(dict(experiment=number,seed=args.seed,runs=args.runs,**payload),indent=2,allow_nan=False)+'\n')
    print(f'Wrote {args.output} and JSON sidecar')
