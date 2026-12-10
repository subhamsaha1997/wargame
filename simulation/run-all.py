"""Run each claim experiment with consistent reproducibility settings."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--days', type=int, default=30)
    parser.add_argument('--runs', type=int, default=None)
    parser.add_argument('--seed', type=int, default=None)
    parser.add_argument('--hours-per-day', type=int, default=24)
    parser.add_argument('--window-hours', type=int, default=4)
    parser.add_argument('--output-dir', type=Path, default=ROOT/'results')
    parser.add_argument('--historical-input', type=Path, help='prepared upstream dataset; enables experiments 29–47 and 63')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--paper-only', action='store_true', help='run canonical manuscript experiments 56–62 only')
    group.add_argument('--supplementary-only', action='store_true', help='run supplementary experiments 48–54 only')
    group.add_argument('--multi-only', action='store_true', help='run multi-generator experiments 64--70 only')
    group.add_argument('--fleet-only', action='store_true', help='run fleet experiments 71--78 only')
    group.add_argument('--storage-only', action='store_true', help='run exploratory storage experiments 79--80 only')
    group.add_argument('--historical-fleet-only', action='store_true', help='run historical-input simultaneous fleet experiments 81--84 only')
    group.add_argument('--historical-window-only', action='store_true', help='run historical-input window scaling experiments 85--87 only')
    group.add_argument('--learning-ablation-only', action='store_true', help='run controlled learning experiments 88--89 only')
    group.add_argument('--extended-learning-only', action='store_true', help='run extended owner-learning experiments 90--92 only')
    group.add_argument('--learning-followup-only', action='store_true', help='run confirmatory information and learning experiments 93--96 only')
    parser.add_argument('--checkpoint-dir', type=Path, help='resume independent follow-up arms from this directory')
    parser.add_argument('--paper-runs', type=int, default=20000, help='reference-noise draws for experiments 48–54 and 56–62 (>=100)')
    args = parser.parse_args()
    args.output_dir = args.output_dir.resolve()
    if args.paper_runs < 100:
        parser.error('--paper-runs must be >=100')
    scripts = sorted((ROOT/'simulation'/'experiments').glob('[0-9][0-9]-*.py'))
    if not scripts:
        raise SystemExit('No experiment scripts found.')
    if not (args.historical_fleet_only or args.historical_window_only or args.learning_ablation_only or args.extended_learning_only or args.learning_followup_only):
        scripts = [s for s in scripts if int(s.name[:2]) <= 80]
    if args.learning_followup_only:
        scripts = [s for s in scripts if 93 <= int(s.name[:2]) <= 96]
    elif args.extended_learning_only:
        scripts = [s for s in scripts if 90 <= int(s.name[:2]) <= 92]
    elif args.learning_ablation_only:
        scripts = [s for s in scripts if 88 <= int(s.name[:2]) <= 89]
    elif args.historical_window_only:
        scripts = [s for s in scripts if 85 <= int(s.name[:2]) <= 87]
    elif args.historical_fleet_only:
        scripts = [s for s in scripts if 81 <= int(s.name[:2]) <= 84]
    elif args.paper_only:
        scripts = [s for s in scripts if 56 <= int(s.name[:2]) <= 62]
    elif args.supplementary_only:
        scripts = [s for s in scripts if 48 <= int(s.name[:2]) <= 54]
    elif args.multi_only:
        scripts = [s for s in scripts if 64 <= int(s.name[:2]) <= 70]
    elif args.fleet_only:
        scripts = [s for s in scripts if 71 <= int(s.name[:2]) <= 78]
    elif args.storage_only:
        scripts = [s for s in scripts if 79 <= int(s.name[:2]) <= 80]
    elif args.historical_input is None:
        scripts = [s for s in scripts if not (29 <= int(s.name[:2]) <= 47 or int(s.name[:2]) == 63)]
    for script in scripts:
        print(f'Running {script.name}', flush=True)
        number = int(script.name[:2])
        runs = args.paper_runs if 48 <= number <= 54 or 56 <= number <= 62 else (args.runs if args.runs is not None else (10000 if number == 80 else 1000 if number == 79 else 50 if number == 78 else 60 if 68 <= number <= 70 else 100))
        seed = args.seed if args.seed is not None else (20261212 if number >= 93 else 20261211 if number >= 90 else 20261210 if number >= 71 else 20261209 if number >= 68 else 20261208 if number >= 64 else 20261207)
        cmd = [sys.executable, str(script), '--runs', str(runs), '--seed', str(seed),
               '--output', str(args.output_dir/(script.stem+'.dat'))]
        if number <= 28:
            cmd += ['--days', str(args.days), '--hours-per-day', str(args.hours_per_day),
                    '--window-hours', str(args.window_hours)]
        elif 29 <= number <= 47 or number == 63:
            cmd += ['--input-dir', str(args.historical_input.resolve())]
        if 93 <= number <= 96 and args.checkpoint_dir is not None:
            cmd += ['--checkpoint', str(args.checkpoint_dir.resolve())]
        subprocess.run(cmd, cwd=ROOT, check=True)
    print(f'Completed {len(scripts)} experiments.')


if __name__ == '__main__':
    main()
