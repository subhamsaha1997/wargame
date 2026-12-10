import numpy as np,pandas as pd,warnings
from concurrent.futures import ProcessPoolExecutor
from stress_engine import episode
from pathlib import Path
P=Path(__file__).parent; arms=[]
def add(test,sc,ps,ms,ns=(10,),budget=50,**kw):
    for p in ps:
        for m in ms:
            for n in ns: arms.append((test,sc,p,m,n,budget,kw))
ms=['q-broad-fixed','q-broad-bayes','q-broad-mle']
add('broad','stationary',['bayes-private'],ms,(1,5,10),exactscore=True)
add('broad-support','stationary',['bayes-private'],ms,exactscore=True,supportshift=True)
add('broad-noise','noise',['bayes-private'],ms,exactscore=True)
add('frozen-actions','stationary',['random','nash0','truth'],['uniform','D0','D2','q-fixed','q-mle','q-bayes','q-broad-fixed','q-broad-bayes'])
add('risk-learn','stationary',['bayes-private'],['uniform'],(1,5,10),exactscore=True)
add('risk-known','stationary',['bayes-private'],['uniform'],(1,5,10),exactscore=True,known_uniform=True)
add('no-audits','stationary',['bayes-private'],['uniform'],(1,5,10),budget=0,exactscore=True,known_uniform=True)
add('frozen-uniform','stationary',['bayes-private'],['uniform'],(1,5,10),exactscore=True,frozen=True)
add('frozen-known','stationary',['bayes-private'],['uniform'],(1,5,10),exactscore=True,frozen=True,known_uniform=True)
# Compare truth focal with same other populations, using a focal-only override (handled in engine separately if needed)
def run(arg):
    idx,rep=arg;test,sc,p,m,n,b,kw=arms[idx]; a,path,d=episode((p,m,sc,50,b,1200),rep,20261211,nlearn=n,**kw);d=np.array(d);path=np.array(path)
    return dict(test=test,policy=p,monitor=m,n=n,rep=rep,exposure=a[1],raw=a[0],recovered=a[0]-a[1],violations=a[3]/500,unused=a[7],gross=a[9],audits=a[4],owner0=d[:,15].sum(),owner0viol=d[:,16].mean(),learner_avg=d[:,12].sum(),learner_viol=d[:,4].mean(),crps=np.nanmean(d[:,1]),exact=d[:,13].sum()/max(1,d[:,14].sum()),q_mae=np.nanmean(d[:,5]),brier=np.nanmean(d[:,6]),early_viol=d[:10,11].mean()/10,late_viol=d[-10:,11].mean()/10,early_risk=path[:10,5].mean()/10,late_risk=path[-10:,5].mean()/10,post_q_mae=np.nanmean(d[25:,5]),post_exp=d[25:,7].sum())
if __name__=='__main__':
    warnings.filterwarnings('ignore',category=RuntimeWarning);runs=12;rows=[];print(len(arms),flush=True)
    with ProcessPoolExecutor(max_workers=5) as e:
        for i,row in enumerate(e.map(run,[(j,r) for j in range(len(arms)) for r in range(runs)],chunksize=2)):
            rows.append(row)
            if (i+1)%runs==0:
                pd.DataFrame(rows).to_csv(P/'extra_results.csv',index=False);print(i+1,row['test'],row['policy'],row['monitor'],row['n'],flush=True)
