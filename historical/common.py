"""Validate and analyze matched upstream dispatch records."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import numpy as np
import scipy
from scipy.stats import norm

FOCAL = 'ANCHOR_WIND2'
CASES = ('compliant', 'floor_removed')


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def args(title):
    parser = argparse.ArgumentParser(description=title)
    parser.add_argument('--input-dir', type=Path, default=Path(os.environ.get(
        'WARGAME_HISTORICAL_INPUT', 'results/historical/baseline')))
    parser.add_argument('--output', type=Path, default=Path('results')/(Path(sys.argv[0]).stem+'.dat'))
    parser.add_argument('--seed', type=int, default=20261207)
    parser.add_argument('--runs', type=int, default=100)
    parser.add_argument('--sigma', type=float, default=1.)
    parser.add_argument('--alpha', type=float, default=.05)
    parser.add_argument('--tolerance', type=float, default=1e-5)
    parser.add_argument('--fine', type=float, default=50.)
    parser.add_argument('--audit-cost', type=float, default=1.)
    parser.add_argument('--day', default=None, help='ISO date for the trajectory figure')
    parser.add_argument('--audit-p', type=float, default=.5)
    parser.add_argument('--report-reward', type=float, default=2.)
    parser.add_argument('--target-power', type=float, default=.8)
    a = parser.parse_args()
    if a.runs < 1 or a.sigma <= 0 or not 0 < a.alpha < 1 or a.tolerance < 0 or a.fine < 0 or a.audit_cost < 0 or not 0 <= a.audit_p <= 1 or a.report_reward < 0 or not a.alpha < a.target_power < 1:
        parser.error('runs and sigma must be positive, alpha in (0,1), tolerance nonnegative')
    a.rng = np.random.default_rng(a.seed)
    return a


def load(input_dir, tolerance):
    source = input_dir/'hourly.csv'
    meta = json.loads((input_dir/'manifest.json').read_text())
    if sha256(source) != meta['hourly_sha256']:
        raise ValueError('Input hash does not match manifest.json; prepare a new dataset')
    by_key = {}
    required = {'day','case','farm','hour','soc','net','deficit','converged'}
    with source.open(newline='') as f:
        reader = csv.DictReader(f)
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Required upstream columns are missing')
        for r in reader:
            if r['case'] not in CASES:
                continue
            key = (r['day'][:10], r['farm'], int(r['hour']), r['case'])
            if key in by_key:
                raise ValueError(f'Duplicate record: {key}')
            if r['converged'].lower() != 'true':
                raise ValueError(f'Nonconverged dispatch: {key}')
            vals = (float(r['soc']), float(r['net']), float(r['deficit']))
            if not np.isfinite(vals).all() or vals[2] < 0:
                raise ValueError(f'Non-finite or negative deficit: {key}')
            by_key[key] = vals
    pairs = {}
    for (day, farm, hour, case), vals in by_key.items():
        pair = pairs.setdefault((day, farm, hour), {})
        pair[case] = vals
    if not pairs or any(set(v) != set(CASES) for v in pairs.values()):
        raise ValueError('Missing compliant or floor-removed paired records')
    days = sorted({k[0] for k in pairs})
    farms = sorted({k[1] for k in pairs})
    if len(farms) != 5 or FOCAL not in farms:
        raise ValueError('Expected the five-farm Anchor benchmark including WIND2')
    for day in days:
        for farm in farms:
            if {h for d,f,h in pairs if d==day and f==farm} != set(range(24)):
                raise ValueError(f'Incomplete 24-hour day for {day} {farm}')
    focal = []
    for day in days:
        for hour in range(24):
            good, bad = (pairs[(day,FOCAL,hour)][case] for case in CASES)
            if good[2] > tolerance:
                raise ValueError(f'Compliant reference has reserve shortfall at {day} {hour}')
            focal.append((day, hour, good[0], bad[0], bad[2], bad[1]-good[1]))
    meta['day_index_mapping'] = days
    return pairs, days, farms, focal, meta


def output(a, title, columns, rows, meta, notes=()):
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open('w', encoding='utf-8') as f:
        f.write(f'# {title}\n# script={Path(sys.argv[0]).name} numpy={np.__version__} scipy={scipy.__version__}\n')
        f.write(f'# upstream_commit={meta["upstream_commit"]} mode={meta["mode"]} verified={meta["verified"]}\n')
        f.write(f'# upstream_dirty={json.dumps(meta["dirty"])} hourly_sha256={meta["hourly_sha256"]}\n')
        if meta.get('day_index_mapping'):
            f.write('# day-index: '+', '.join(f'{i}={d}' for i,d in enumerate(meta['day_index_mapping'],1))+'\n')
        for name, digest in sorted(meta.get('files', {}).items()):
            f.write(f'# input={name} sha256={digest}\n')
        f.write(f'# seed={a.seed} runs={a.runs} sigma_{getattr(a, 'sigma_unit', 'MWh')}={a.sigma} alpha={a.alpha} tolerance_MWh={a.tolerance} fine={a.fine} audit_cost={a.audit_cost}\n')
        f.write('# Historical-input counterfactual; no real misconduct or measured detection rate is inferred.\n')
        for note in notes:
            f.write('# '+note+'\n')
        for i, column in enumerate(columns,1):
            f.write(f'# column {i}: {column}\n')
        for row in rows:
            f.write(' '.join(f'{float(x):.10g}' for x in row)+'\n')
    print(a.output)


def detection_summary(focal, rng, runs, sigma, alpha, tolerance, conceal):
    deficit = np.array([r[4] for r in focal])
    affected = deficit > tolerance
    # Independent reference noise around the selected scenario's simulated SOC.
    shift = np.where(affected, deficit, 0.) if conceal else np.zeros_like(deficit)
    alarms = shift[None,:] - rng.normal(0,sigma,(runs,len(focal))) > norm.isf(alpha)*sigma
    return (float(affected.mean()), float(alarms.mean()),
            float(alarms[:,affected].mean()) if affected.any() else np.nan,
            float(alarms[:,~affected].mean()) if (~affected).any() else np.nan)


def summary_table(input_dir, name):
    """Read a prepared daily summary after checking its manifest hash."""
    meta = json.loads((input_dir/'manifest.json').read_text())
    path = input_dir/name
    if sha256(path) != meta['files'][name]:
        raise ValueError(f'{name} hash does not match manifest')
    with path.open(newline='') as f:
        return list(csv.DictReader(f)), meta
