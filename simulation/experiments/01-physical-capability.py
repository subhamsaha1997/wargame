import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
from economics import capability
import numpy as np

a = setup('Wind and storage capability')
rows = []
for run in range(a.runs):
    soc = 40.
    for t in range(a.days * a.hours_per_day):
        wind = np.clip(22 + 10*np.sin(2*np.pi*t/24) + a.rng.normal(0, 4), 0, 40)
        up, down = capability(soc, wind)
        power = np.clip(a.rng.normal(0, 3), -min(20., (80-soc)/.9), min(20., .9*soc, 40-wind))
        rows.append((run+1, t+1, wind, soc, up, down, min(20.,40-wind), power))
        soc += .9*max(-power,0) - max(power,0)/.9
output(a, 'Physical capability', ['run','hour','wind-MW','soc-MWh','up-MW','down-MW','line-only-up-MW','battery-power-MW'], rows, ['Hourly snapshots: zero battery baseline for reserve; one-hour full activation.', 'Battery power describes subsequent physical operation, not simultaneous reserve activation.'])
