#!/usr/bin/env python3
"""Historical-input fleet experiment 84."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'historical'))
from historical_fleet import main

if __name__ == '__main__':
    main(84, 'historical-fleet-certification')
