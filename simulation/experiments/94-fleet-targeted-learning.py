"""Paired fleet learning follow-up."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'multi-generator'))
from learning_followup import main

if __name__ == '__main__':
    main(94)
