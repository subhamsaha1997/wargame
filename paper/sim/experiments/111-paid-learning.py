import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.paid_learning import play
from core.runner import run


def simulate(runs,seed,horizon):
    for rate in (0,60,100):
        for b in (0,1,2,3,4):
            ref = f'c{rate}-b{b}-uniform'
            for mode in (['uniform','adaptive'] if b else ['uniform']):
                stats,path = play(runs,seed,horizon,rate,'reported',b,adaptive=mode=='adaptive')
                base = ref if mode=='adaptive' else (f'c{rate}-b0-uniform' if b else None)
                yield f'c{rate}-b{b}-{mode}',stats,{'deviation':path},base


if __name__ == '__main__':
    run(111,'paid-learning',simulate,'K=125. c compensation in USD/MWh, b audits/window. Fleet episode totals except owner-window fractions deviation, late (last decile) and overstatement (any positive component).')
