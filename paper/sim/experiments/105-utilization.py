import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fractions import Fraction as Q
from core.grids import grid
from core.settlement import settle


def rows():
    for s in (5,10,20):
        for d in range(0,21):
            q = Q(20)
            r = q+d
            a,x,h,u = settle(q,r,s,30,50,30)
            v = settle(q,r,s,30,50,30,'verified')[2]
            rival = settle(Q(s),Q(s),r,30,50,30)[1]
            truth = settle(q,q,s,30,50,30)[3]
            yield s,d,*map(float,(u-truth,h-v,x,rival,x+rival,min(30,q+s)-x-rival))


if __name__ == '__main__':
    grid('105-utilization','One hour q=20 K=30 M=50 rate=30. Rival reports truth. Gain before audits.',
         'rivals_MW extra_MW gain_USD excess_eligible_MWh own_MWh rival_MWh total_MWh lost_MWh',rows)
