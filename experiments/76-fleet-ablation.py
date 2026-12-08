"""Operational fleet experiment 76."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'multi_generator'))
from fleet_runner import main

if __name__ == '__main__':
    main(76, 'fleet-ablation')
