"""Run each claim experiment with consistent reproducibility settings."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--days', type=int, default=30)
    parser.add_argument('--runs', type=int, default=100)
    parser.add_argument('--seed', type=int, default=20261207)
    parser.add_argument('--hours-per-day', type=int, default=24)
    parser.add_argument('--window-hours', type=int, default=4)
    parser.add_argument('--output-dir', type=Path, default=ROOT/'results')
    parser.add_argument('--historical-input', type=Path, help='prepared upstream dataset; enables experiments 29–47')
    parser.add_argument('--paper-only', action='store_true', help='run manuscript experiments 48–55 only')
    parser.add_argument('--paper-runs', type=int, default=20000, help='reference-noise draws for experiments 48–54 (>=100)')
    parser.add_argument('--operational-horizon', type=int, default=168, help='hours for experiment 55; multiple of 24')
    parser.add_argument('--operational-draws', type=int, default=100, help='reference draws per window/model for experiment 55')
    args = parser.parse_args()
    if args.paper_runs < 100:
        parser.error('--paper-runs must be >=100')
    scripts = sorted((ROOT/'experiments').glob('[0-9][0-9]-*.py'))
    if not scripts:
        raise SystemExit('No experiment scripts found.')
    if args.paper_only:
        scripts = [s for s in scripts if 48 <= int(s.name[:2]) <= 55]
    elif args.historical_input is None:
        scripts = [s for s in scripts if not 29 <= int(s.name[:2]) <= 47]
    for script in scripts:
        print(f'Running {script.name}', flush=True)
        number = int(script.name[:2])
        runs = args.paper_runs if 48 <= number <= 54 else args.runs
        cmd = [sys.executable, str(script), '--runs', str(runs), '--seed', str(args.seed),
               '--output', str(args.output_dir/(script.stem+'.dat'))]
        if number <= 28:
            cmd += ['--days', str(args.days), '--hours-per-day', str(args.hours_per_day),
                    '--window-hours', str(args.window_hours)]
        elif 29 <= number <= 47:
            cmd += ['--input-dir', str(args.historical_input.resolve())]
        elif number == 55:
            cmd += ['--horizon', str(args.operational_horizon), '--window-hours', str(args.window_hours),
                    '--draws', str(args.operational_draws)]
        subprocess.run(cmd, cwd=ROOT, check=True)
    print(f'Completed {len(scripts)} experiments.')


if __name__ == '__main__':
    main()
