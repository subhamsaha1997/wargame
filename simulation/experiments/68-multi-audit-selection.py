"""Audit selection bias and inverse-probability weighting."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'multi-generator'))
from runner import main

if __name__ == '__main__':
    main(68, 'multi-audit-selection')
