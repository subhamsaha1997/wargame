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
    parser.add_argument('--historical-input', type=Path, help='prepared upstream dataset; enables experiments 29–35')
    args = parser.parse_args()
    scripts = sorted((ROOT/'experiments').glob('[0-9][0-9]-*.py'))
    if not scripts:
        raise SystemExit('No experiment scripts found.')
    if args.historical_input is None:
        scripts = [s for s in scripts if int(s.name[:2]) <= 28]
    for script in scripts:
        print(f'Running {script.name}', flush=True)
        cmd = [sys.executable, str(script), '--runs', str(args.runs), '--seed', str(args.seed),
               '--output', str(args.output_dir/(script.stem+'.dat'))]
        if int(script.name[:2]) <= 28:
            cmd += ['--days', str(args.days), '--hours-per-day', str(args.hours_per_day),
                    '--window-hours', str(args.window_hours)]
        else:
            cmd += ['--input-dir', str(args.historical_input.resolve())]
        subprocess.run(cmd, cwd=ROOT, check=True)
    print(f'Completed {len(scripts)} experiments.')


if __name__ == '__main__':
    main()
