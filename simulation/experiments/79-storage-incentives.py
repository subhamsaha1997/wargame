"""Paired two-period reporting and dispatch benchmark with ideal storage."""
import argparse
import json
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean, stdev
from math import sqrt

ROOT = Path(__file__).resolve().parents[2]
ACTIONS = [(0, 0)] + [a for a in product((-5, 0, 5), repeat=2) if a != (0, 0)]


def export(q, report, rivals, capacity=125):
    return min(q, report, capacity * report / (report + rivals)) if report + rivals else 0.


def optimum(q, rivals, margins, energy, actions):
    # Lossless charging from own wind in hour 1, discharging in hour 2.
    # One-hour intervals, zero initial/terminal SOC, 10 MW power limit.
    best = (-float('inf'), 0, (0, 0))
    for charge in range(0, min(energy, q[0], 10) + 1, 5):
        net = (q[0] - charge, q[1] + charge)
        for d in actions:
            if any(v + a < 0 for v, a in zip(net, d)):
                continue
            payoff = sum(m * export(v, v + a, s) for m, v, a, s in zip(margins, net, d, rivals))
            # Prefer truthful reporting, then smaller storage throughput on ties.
            if payoff > best[0] + 1e-9 or (abs(payoff-best[0]) <= 1e-9 and (d != (0,0), charge) < (best[2] != (0,0), best[1])):
                best = (payoff, charge, d)
    return best


def campaign(runs, seed):
    rng = Random(seed)
    draws = [(tuple(rng.choice((10, 15, 20, 25)) for _ in range(2)),
              tuple(rng.randrange(85, 151, 5) for _ in range(2))) for _ in range(runs)]
    records = []
    for regime, margins in enumerate(((-15, 50), (50, -15))):
        baseline = []
        for energy in (0, 5, 10):
            truthful, strategic, charge, violation, fixed_schedule_gain = [], [], [], [], []
            for q, s in draws:
                v, c, _ = optimum(q, s, margins, energy, [(0,0)])
                w, cs, d = optimum(q, s, margins, energy, ACTIONS)
                assert w >= v - 1e-8 and 0 <= c <= energy and 0 <= cs <= energy
                truthful.append(v); strategic.append(w); charge.append(c)
                violation.append(d != (0,0))
                net = (q[0]-cs, q[1]+cs)
                fixed_schedule_gain.append(w-sum(m*export(x,x,r) for m,x,r in zip(margins,net,s)))
            gains = [w-v for v,w in zip(truthful,strategic)]
            if energy == 0:
                baseline = gains
            paired = [g-b for g,b in zip(gains,baseline)]
            se = stdev(paired)/sqrt(runs) if runs > 1 else 0.
            records.append(dict(regime=regime,energy=energy,truthful=mean(truthful),
                                strategic=mean(strategic),gain=mean(gains),charge=mean(charge),
                                violation=mean(violation),same_schedule_gain=mean(fixed_schedule_gain),
                                paired_delta=mean(paired),paired_se=se))
    return records


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runs',type=int,default=1000); p.add_argument('--seed',type=int,default=20261210)
    p.add_argument('--output',type=Path,default=ROOT/'results/79-storage-incentives.dat')
    a=p.parse_args()
    if a.runs < 1: p.error('--runs must be positive')
    rows=campaign(a.runs,a.seed); cols=list(rows[0])
    a.output.parent.mkdir(parents=True,exist_ok=True)
    lines=[f'# experiment 79 seed {a.seed} runs {a.runs}', '# regime 0: margins -15,50; regime 1: 50,-15', '# no audits; fixed rival claims; battery dispatch optimized jointly with reporting']
    lines += [f'# column {i+1} {c}' for i,c in enumerate(cols)]
    lines += [' '.join(str(row[c]) for c in cols) for row in rows]
    a.output.write_text('\n'.join(lines)+'\n')
    a.output.with_suffix('.json').write_text(json.dumps(dict(seed=a.seed,runs=a.runs,summary=rows),indent=2)+'\n')
    print(f'Wrote {a.output}')


if __name__ == '__main__': main()
