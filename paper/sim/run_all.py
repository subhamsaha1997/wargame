"""Forward the same options to each experiment, from any working directory."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

if __name__ == '__main__':
    for script in sorted((ROOT/'experiments').glob('*.py'), key=lambda p: int(p.name.split('-')[0])):
        args = sys.argv[1:]
        if script.name.startswith(('99-', '100-', '104-', '105-', '106-', '108-', '109-')):
            # Exact grids have no stochastic settings.
            import argparse
            grid = argparse.ArgumentParser(add_help=False)
            grid.add_argument('--profile', default='short')
            grid.add_argument('--output-dir')
            opts, _ = grid.parse_known_args(args)
            args = ['--profile', opts.profile]
            if opts.output_dir:
                args += ['--output-dir', opts.output_dir]
        subprocess.run([sys.executable, str(script), *args], check=True,
                       env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
