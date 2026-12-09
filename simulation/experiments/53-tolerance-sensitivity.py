"""Tolerance and honest-point alarm sensitivity."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from manuscript import main

if __name__ == '__main__':
    main(53)
