import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from stress_engine import episode
from pathlib import Path
P=Path(__file__).parent
arms=[]
def add(test,scenario,pols,mons,nlearns=(10,),**kwargs):
    for p in pols:
        for m in mons:
            for n in nlearns:
                arms.append((test,scenario,p,m,n,kwargs))
ps=['belief','empirical','bayes-private','bayes-public','q']; ms=['uniform','D0','q-fixed','q-mle','q-bayes']
add('nominal','stationary',ps,ms)
add('nominal','stationary',['bayes-private'],['uniform','D0','q-fixed','q-bayes'],(1,5))
add('corrected','stationary',ps,['D0','q-fixed','q-bayes'],exactscore=True,equalexplore=True)
add('corrected','stationary',['bayes-private'],['uniform','q-fixed','q-bayes'],(1,5),exactscore=True,equalexplore=True)
add('corrected','stationary',['bayes-private'],['uniform'],(10,),exactscore=True,equalexplore=True)
add('censor','censored',ps[:4],['D0','q-fixed','q-bayes'],exactscore=True,equalexplore=True)
add('switch','policy-switch',ps[:4],['D0','q-fixed','q-bayes'],(1,),exactscore=True)
add('switch-control','stationary',ps[:4],['D0','q-fixed','q-bayes'],(1,),exactscore=True)
add('noise','noise',['bayes-private'],['D0','q-fixed','q-mle','q-bayes'],exactscore=True)
add('noise-aware','noise',['bayes-private'],['q-fixed','q-bayes'],exactscore=True,noiseaware=True)
add('weighted','stationary',['bayes-private'],['q-bayes'],(1,10),exactscore=True,weighted=True)
add('frozen','stationary',['bayes-private'],['D0','q-fixed','q-bayes'],(1,10),exactscore=True,frozen=True)
add('known-random','stationary',['bayes-private'],['uniform'],(1,5,10),exactscore=True,known_uniform=True)
add('persistent','stationary',ps[:4],['D0','q-fixed','q-bayes'],exactscore=True,persistent=True)
add('support','stationary',['bayes-private'],['D0','q-fixed','q-bayes'],exactscore=True,supportshift=True)
add('support-fallback','stationary',['bayes-private'],['q-fixed','q-bayes'],exactscore=True,supportshift=True,expanded=True)
add('corrected-truth','stationary',['bayes-private'],['D0','q-bayes'],(1,5),exactscore=True,rivals='truth')
add('corrected-nash','stationary',['bayes-private'],['D0','q-bayes'],(1,5),exactscore=True,rivals='nash0')
def run(args):
    idx,rep=args; test,sc,p,m,n,kw=arms[idx]
    a,path,d=episode((p,m,sc,50,50,1200),rep,20261211,nlearn=n,**kw); d=np.array(d)
    return dict(test=test,scenario=sc,policy=p,monitor=m,n=n,rep=rep,exposure=a[1],raw=a[0],recovered=a[0]-a[1],violations=a[3]/500,unused=a[7],gross=a[9],audits=a[4],owner0=d[:,15].sum(),owner0viol=d[:,16].mean(),learner_avg=d[:,12].sum(),learner_viol=d[:,4].mean(),crps=np.nanmean(d[:,1]),exact=d[:,13].sum()/max(1,d[:,14].sum()),q_mae=np.nanmean(d[:,5]),brier=np.nanmean(d[:,6]),early_viol=d[:10,11].mean()/10,late_viol=d[-10:,11].mean()/10,early_crps=np.nanmean(d[:10,1]),late_crps=np.nanmean(d[-10:,1]),post_crps=np.nanmean(d[25:,1]),post_q_mae=np.nanmean(d[25:,5]),post_exp=d[25:,7].sum(),post_owner0=d[25:,15].sum())
if __name__=='__main__':
    import sys,warnings
    warnings.filterwarnings('ignore',category=RuntimeWarning)
    runs=int(sys.argv[1]) if len(sys.argv)>1 else 12
    print('arms',len(arms),'runs',runs,flush=True)
    rows=[]
    with ProcessPoolExecutor(max_workers=5) as e:
        for i,row in enumerate(e.map(run,[(j,r) for j in range(len(arms)) for r in range(runs)],chunksize=2)):
            rows.append(row)
            if (i+1)%runs==0:
                pd.DataFrame(rows).to_csv(P/'stress_results.csv',index=False)
                print(i+1,row['test'],row['policy'],row['monitor'],row['n'],flush=True)
