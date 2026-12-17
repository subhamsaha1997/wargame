"""Finite support calculation with fixed, annually calibrated compensation rates."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fractions import Fraction as Q
from math import ceil
import pandas as pd
from core.data import ROOT,annual,save
from core.observations import fleet,requirements,ambiguity,FLEET,TYPES


def calculate():
    table=[]
    for year,price in annual().items():
        for k in (125,175,200):
            for rule in ('energy','reported','verified'):
                rate=Q(str(round(price,2))) if rule!='energy' else Q(0)
                groups=fleet(k,rate,rule)
                totals=[sum(x*FLEET.count(b) for x,b in zip(col,TYPES))
                        for col in zip(*(requirements(g) for g in groups))]
                for b in (0,1,2,3):
                    prob=sum(ambiguity(group,Q(b,10))[2:]*FLEET.count(t)/10
                             for group,t in zip(groups,TYPES))
                    table.append([year,k,rule,float(rate),b,*map(float,totals),
                                  *map(ceil,totals),*prob])
    save(ROOT/'results/115-quotas.dat',pd.DataFrame(table,columns=
        ('year k_mw rule gbp_mwh uniform_slots sum_id sum_safe sum_deter b_id b_safe b_deter '
         'uncertain_best ambiguous strict_split ambiguous_profitable').split()),[
        'Annual matched positive rate rounded to pennies, common to both hours. F=1200 GBP.',
        'Quotas allow nonuniform fixed marginals. ID identifies profit, safe preserves ID at higher risks.',
        'Last four fractions use p=uniform_slots/10, uniform rivals and a uniform focal owner.'])


if __name__=='__main__':
    calculate()
