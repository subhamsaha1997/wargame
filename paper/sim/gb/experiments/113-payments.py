"""Rebuild the Scottish price proxies from pinned public data."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare import summarize
from core.panel import legacy

if __name__=='__main__':
    summarize(legacy())
