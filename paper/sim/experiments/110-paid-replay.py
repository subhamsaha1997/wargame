import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.paid_learning import play
from core.runner import run


def simulate(runs,seed,horizon):
    for name,rule,c in [('energy','energy',0),('reported30','reported',30),
                        ('reported100','reported',100),('verified100','verified',100)]:
        stats,_ = play(runs,seed,horizon,c,rule,1,replay=True)
        base = {'energy':None,'verified100':'reported100'}.get(name,'energy')
        yield name,stats,{},base


if __name__ == '__main__':
    run(110,'paid-replay',simulate,'Five-farm simulated reports. One uniform audit/window. Fleet episode totals except deviation, late (last decile) and overstatement (any positive component), which are owner-window fractions.')
