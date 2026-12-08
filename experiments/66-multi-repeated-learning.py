"""Independent repeated-game learning and frozen-policy diagnostics."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'multi_generator'))
from runner import main

if __name__ == '__main__':
    main(66, 'multi-repeated-learning')
