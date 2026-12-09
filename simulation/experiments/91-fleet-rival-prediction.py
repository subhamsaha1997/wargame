"""Controlled owner-learning experiment 91."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'multi-generator'))
from extended_learning import main

if __name__ == '__main__':
    main(91)
