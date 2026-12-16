import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.runner import run
from core.history import load, tape, simulate as replay, FIELDS, N


def simulate(runs, seed, horizon):
    q, prices = load()
    draws = tape(runs, seed, horizon)
    for design in ('D0', 'uniform', 'omnibus-risk', 'D1', 'D2'):
        arm = ('belief', design, horizon//2, 1200)
        rows, _ = replay(q[:horizon], prices[:horizon], arm, draws)
        values = dict(zip(FIELDS, rows.T))
        metrics = dict(exposure_usd=values['exposure'], raw_usd=values['raw'],
                       violation=values['violations']/(N*horizon), audits=values['audits'],
                       unused_mwh=values['unused'])
        yield design, metrics, {}, 'D0' if design != 'D0' else None


if __name__ == '__main__':
    run(83, 'replay', simulate, 'Five farms. B=H/2. Totals per episode, violation per owner-window. D0 binary, D1 margin, D2 adaptive.')
