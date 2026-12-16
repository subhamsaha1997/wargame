"""Forward the same options to each experiment, from any working directory."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

if __name__ == '__main__':
    for script in sorted((ROOT/'experiments').glob('*.py')):
        subprocess.run([sys.executable, str(script), *sys.argv[1:]], check=True,
                       env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
