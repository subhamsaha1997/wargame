"""Five-farm historical-input application."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'historical'))
from five_farm import main

if __name__ == '__main__':
    main()
