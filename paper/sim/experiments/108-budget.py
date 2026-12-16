import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from math import ceil
from fractions import Fraction as Q
from core.observations import fleet, requirements, intervals, FLEET, TYPES, CAPS, RATES
from core.grids import grid


def rows():
    for rule in ('reported','verified'):
        for k in CAPS:
            for c in RATES:
                groups = fleet(k,c,rule)
                required = [requirements(g) for g in groups]
                totals = [sum(v*FLEET.count(b) for v,b in zip(col,TYPES)) for col in zip(*required)]
                for b,g,(a,h,t) in zip(TYPES,groups,required):
                    bad = intervals(g)
                    flags = [int(any(l<=Q(i,10)<u for l,u in bad)) for i in range(11)]
                    yield rule,k,c,b,*map(float,(a,h,t,*totals)),*map(ceil,totals),len(bad),*flags


if __name__ == '__main__':
    grid('108-budget','Fixed probabilities. ID = identify any strict profit. Safe = ID for all higher probabilities. Fleet sums and ceilings repeated by owner type. Flags mark ambiguity at p=b/10.',
         'rule K rate base p_ID p_safe p_deter sum_ID sum_safe sum_deter b_ID b_safe b_deter intervals '+
         ' '.join(f'amb_b{i}' for i in range(11)),rows)
