"""Finite-horizon fleet experiment 71."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'multi_generator'))
from fleet_runner import main

if __name__ == '__main__':
    main(71, 'fleet-strategies')
