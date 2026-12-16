"""Paired comparisons and run profiles shared by all standalone experiments."""
import argparse
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
# Seed, short horizon, reference horizon. Each row is a different experiment.
SETTINGS = {
    65: (20261208, 100, 2000),
    83: (20261210, 24, 240),
    88: (20261210, 20, 200),
    90: (20261211, 20, 200),
    92: (20261211, 20, 200),
    93: (20261212, 20, 200),
    97: (20261216, 20, 200),
    98: (20261217, 20, 200),
    101: (20261218, 50, 2000),
    102: (20261219, 50, 2000),
    103: (20261220, 24, 240),
    107: (20261221, 20, 200),
    110: (20261222, 24, 240),
    111: (20261223, 50, 2000),
    112: (20261224, 20, 2000),
}


def arguments(number, name):
    seed, short, full = SETTINGS[number]
    p = argparse.ArgumentParser(description=name)
    p.add_argument('--profile', choices=('short', 'paper', 'long'), default='short')
    p.add_argument('--runs', type=int, help='independent paired episodes')
    p.add_argument('--seed', type=int, default=seed)
    p.add_argument('--horizon', type=int, help='rounds or two-hour windows')
    p.add_argument('--output-dir', type=Path)
    args = p.parse_args()
    repeats = {'short': 5, 'paper': 100, 'long': 500}[args.profile]
    windows = {'short': short, 'paper': full, 'long': full if number in (83, 103, 110) else 5*full}[args.profile]
    if args.runs is None:
        args.runs = repeats
    if args.horizon is None:
        args.horizon = windows
    if args.runs < 2 or args.horizon < 1 or not 0 <= args.seed < 2**32:
        p.error('need >=2 runs, positive horizon and a uint32 seed')
    if number in (83, 103, 110) and (args.horizon > 240 or args.horizon % 2):
        p.error('historical replay needs an even number of windows from 2 to 240')
    if args.output_dir is None:
        tag = args.profile
        if (args.seed, args.runs, args.horizon) != (seed, repeats, windows):
            tag = f'custom-{number}-{args.seed}-{args.runs}-{args.horizon}'
        args.output_dir = ROOT / 'results' / tag
    args.output_dir.mkdir(parents=True, exist_ok=True)
    return args


def interval(x):
    mean = float(x.mean())
    radius = 1.96 * float(x.std(ddof=1)) / np.sqrt(len(x))
    return [mean, mean - radius, mean + radius]


def run(number, name, simulate, description):
    """simulate yields arm, episode metric vectors, optional time series, baseline."""
    args = arguments(number, name)
    prefix = args.output_dir / f'{number}-{name}'
    config = dict(number=number, seed=args.seed, runs=args.runs, horizon=args.horizon)
    head = ['# ' + description, '# ' + json.dumps(config),
            '# Episode means and paired differences (arm minus baseline).',
            '# Normal 95% Monte Carlo intervals over independent episodes. Short runs are diagnostic.',
            '# arm baseline metric estimate lower upper']
    lines = head.copy()
    trace = ['# ' + json.dumps(config), '# Across-episode mean by step, before time aggregation.',
             '# arm step metric mean']
    samples = {}
    for arm, metrics, path, baseline in simulate(args.runs, args.seed, args.horizon):
        if arm in samples:
            raise ValueError(f'duplicate arm {arm}')
        samples[arm] = {}
        references = [] if baseline is None else [baseline]
        if number == 83 and arm == 'D2':
            references.extend(['omnibus-risk', 'D1'])
        if number == 88 and arm == '111':
            references.append('101')
        if number == 103 and arm.endswith('-adaptive'):
            references.append(arm.replace('-adaptive', '-equal'))
        for key, values in metrics.items():
            x = np.asarray(values, dtype=float)
            if x.shape != (args.runs,) or not np.isfinite(x).all():
                raise ValueError((arm, key))
            samples[arm][key] = x
            for ref in ['-', *references]:
                y = x if ref == '-' else x - samples[ref][key]
                numbers = ' '.join(f'{v:.10g}' for v in interval(y))
                lines.append(f'{arm} {ref} {key} {numbers}')
        for key, values in path.items():
            if values.shape != (args.runs, args.horizon):
                raise ValueError(f'invalid path {arm} {key}')
            if number in (101, 102, 111):
                if len(trace) == 3:
                    trace.append('# Step denotes the last window of each consecutive block (up to 50 blocks).')
                blocks = np.array_split(values.mean(0), min(args.horizon, 50))
                for end, block in zip(np.cumsum([len(b) for b in blocks]), blocks):
                    trace.append(f'{arm} {end} {key} {block.mean():.9g}')
                continue
            for i, value in enumerate(values.mean(axis=0), 1):
                trace.append(f'{arm} {i} {key} {value:.9g}')
    prefix.with_suffix('.dat').write_text('\n'.join(lines) + '\n')
    if len(trace) > 3:
        prefix.with_suffix('.trace.dat').write_text('\n'.join(trace) + '\n')
    # Preserve original episode order so additional paired contrasts can be computed.
    np.savez_compressed(prefix.with_suffix('.npz'), **{
        f'{a}__{key}': x for a, m in samples.items() for key, x in m.items()})
    print(prefix, config, flush=True)
