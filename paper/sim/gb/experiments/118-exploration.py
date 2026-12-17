"""Two rival laws from Theorem 4. Exact error probabilities for a fixed trial count."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from math import comb
import pandas as pd
from core.data import ROOT,annual,save


def calculate():
    rows=[]
    for year,price in annual().items():
        for hours in (.5,1):
            for theta in (.25,.85):
                bonus=.95*price*25/7*hours
                gap=theta*bonus-60
                for n in (0,1,15):
                    # Commit to 25 MW iff the empirical expected net gain is strictly positive.
                    # With no observations default to truth, even if prior odds favor 25 MW.
                    pick=sum(comb(n,k)*theta**k*(1-theta)**(n-k)
                             for k in range(n+1) if k*bonus>60*n)
                    err=1-pick if gap>0 else pick
                    regret=200*max(0,gap)-(n+(200-n)*pick)*gap
                    rows.append([year,hours,price,theta,gap,n,pick,err,regret])
    save(ROOT/'results/118-exploration.dat',pd.DataFrame(rows,columns=
        'year hours gbp_mwh theta gap_gbp probes choose_25 error regret_gbp'.split()),[
         'H=200 q=20 r=20 or 25 K=30 p=.05 F=1200 GBP.',
         'Hypothetical fixed rate from matched annual cash/MWh. Rival 10 MW with probability theta else 5.',
         'Binomial probabilities. Zero probes defaults to 20 MW. Gap is expected payoff of 25 minus 20.'])


if __name__=='__main__':
    calculate()
