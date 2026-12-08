"""Canonical manuscript benchmark: canonical-hybrid-observability."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from canonical import main

if __name__=='__main__': main(62)
