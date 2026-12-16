import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fractions import Fraction as Q
from core.grids import grid
from core.settlement import settle, expected


def rows():
    q,d,c = Q(20),5,30
    for k in range(25,51):
        states = [s for s in range(5,21) if q+s<=k]
        g = [settle(q,q+d,s,k,50,c)[3]-50*q for s in states]
        formula = c*(q+d)*max(0,q+d+max(states)-k)/(q+d+max(states))
        for p in [Q(0),Q(1,20),Q(1,10),Q(1,5)]:
            lo,hi = expected(min(g),p),expected(max(g),p)
            yield k,float(p),len(g),*map(float,(min(g),max(g),formula,(max(g)-min(g))/2,lo,hi)),int(lo<=0<hi)


if __name__ == '__main__':
    grid('106-ambiguity','Full awards only. q=20 d=5 M=50 rate=30 F=1200. s in 5..20 MW integer.',
         'K_MW p states min_gain max_gain predicted_max minimax_error min_net max_net decision_ambiguous',rows)
