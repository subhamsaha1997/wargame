import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fractions import Fraction as Q
from itertools import product
from core.grids import grid
from core.settlement import settle, expected


def rows():
    q = Q(20)
    for rule,s,c in product(('energy','reported','verified'),(5,10,20),(0,30,60,100)):
        cash = settle(q,q,s,30,50,c,rule)[3]
        menu = []
        for r in range(15,41,5):
            a,x,h,v = settle(q,Q(r),s,30,50,c,rule)
            net = expected(v-cash,Q(1,20)) if r!=q else 0
            menu.append((r,a,x,h,v,v-cash,net))
        peak = max(row[-1] for row in menu)
        for r,*values in menu:
            yield rule,s,c,r,*map(float,values),int(values[-1]==peak)


if __name__ == '__main__':
    grid('104-compensation','One hour q=20 K=30 M=50. p=.05 F=1200. Best includes ties.',
         'rule rivals_MW rate report_MW award_MW delivery_MW eligible_MWh cash_USD gain_USD expected_gain_USD best',rows)
