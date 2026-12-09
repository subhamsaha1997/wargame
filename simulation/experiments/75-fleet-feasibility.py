"""Operational fleet experiment 75."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'multi-generator'))
from fleet_runner import main

if __name__ == '__main__':
    main(75, 'fleet-feasibility')
