import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from core.observations import ambiguity, fleet, CAPS, RATES
from core.grids import grid


def rows():
    for rule in ('reported','verified'):
        for k in CAPS:
            for c in RATES:
                stats = [ambiguity(g) for g in fleet(k,c,rule)]
                yield rule,k,c,int(sum(x[0] for x in stats)),int(sum(x[1] for x in stats)),*np.average(stats,axis=0,weights=[4,3,3])[2:]


if __name__ == '__main__':
    grid('109-settlement','p=.1 F=1200. Counts sum once per base. Probabilities average over owners and independent uniform rival actions. Strict excludes zero-vs-positive. Positive is joint with ambiguity.',
         'rule K rate signals split_signals uncertain_best_gain ambiguous strict_ambiguous ambiguous_positive',rows)
