"""Finite-horizon fleet experiments; independent Python Slurm entry points."""
import argparse
import json
from pathlib import Path
from fleet import campaign

ROOT = Path(__file__).resolve().parents[2]
COLS = ['id','unrecovered','raw','net','violation','audits','falseAlarm','unused','distortion','surplus','changes','certificate','p95','fine','over','under','mixed','compliantAudits','auditBel','bound','loose']


def main(number, name):
    parser = argparse.ArgumentParser(description=name)
    parser.add_argument('--runs', type=int, default=50 if number == 78 else 100)
    parser.add_argument('--seed', type=int, default=20261210)
    parser.add_argument('--output', type=Path, default=ROOT/'results'/f'{number}-{name}.dat')
    args = parser.parse_args()
    if args.runs < 1 or not 0 <= args.seed < 2**32:
        parser.error('positive runs and uint32 seed required')
    payload = campaign(number,args.runs,args.seed)
    rows = payload['summary']
    lines = [f'# experiment {number} seed {args.seed} runs {args.runs}']
    lines += [f"# arm {r['id']} {r['policy']} {r['defense']} {r['scenario']} H={r['horizon']} B={r['budget']} F={r['fine']}" for r in rows]
    lines += ['# block 0 episode means']
    lines += [f'# column {i+1} {c}' for i,c in enumerate(COLS)]
    for row in rows:
        lines.append(' '.join(str(row[c]) if row[c] is not None else 'NaN' for c in COLS))
    lines += ['', '', '# block 1 time path', '# column 1 id', '# column 2 window', '# column 3 unrecovered', '# column 4 violation', '# column 5 over', '# column 6 under', '# column 7 mixed', '# column 8 auditBel', '# column 9 audits']
    for row in rows:
        lines += [' '.join(map(str,[row['id'],*v])) for v in row['path']]
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text('\n'.join(lines)+'\n')
    args.output.with_suffix('.json').write_text(json.dumps(dict(experiment=number,seed=args.seed,runs=args.runs,**payload),indent=2,allow_nan=False)+'\n')
    print(f'Wrote {args.output} and JSON sidecar')
