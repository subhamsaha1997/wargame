import numpy as np,pandas as pd,warnings
from concurrent.futures import ProcessPoolExecutor
from stress_engine import episode
from pathlib import Path
P=Path(__file__).parent; arms=[]
for scenario in ['stationary','policy-switch','censored']:
 for p in ['bayes-private','bayes-public','empirical']:
  for f in [1.,.90]:
   arms.append((scenario,p,'D0',1 if scenario!='censored' else 10,f,1.))
for scenario in ['stationary','policy-switch']:
 for n in ([1,10] if scenario=='stationary' else [1]):
  for f in [1.,.90]:
   for mf in [1.,.90]: arms.append((scenario,'bayes-private','q-bayes',n,f,mf))
def run(a):
 idx,rep=a;sc,p,m,n,f,mf=arms[idx];v,path,d=episode((p,m,sc,50,50,1200),rep,20261211,nlearn=n,exactscore=True,forgetting=f,monitor_forgetting=mf);d=np.array(d)
 return dict(scenario=sc,policy=p,monitor=m,n=n,forgetting=f,monitor_forgetting=mf,rep=rep,exposure=v[1],post_exp=d[25:,7].sum(),crps=np.nanmean(d[:,1]),post_crps=np.nanmean(d[25:,1]),late_crps=np.nanmean(d[-10:,1]),q_mae=np.nanmean(d[:,5]),post_q_mae=np.nanmean(d[25:,5]),owner0=d[:,15].sum(),owner0viol=d[:,16].mean(),audits=v[4])
if __name__=='__main__':
 warnings.filterwarnings('ignore',category=RuntimeWarning);runs=12;rows=[]
 with ProcessPoolExecutor(max_workers=5) as e:
  for i,r in enumerate(e.map(run,[(j,r) for j in range(len(arms)) for r in range(runs)],chunksize=2)):
   rows.append(r)
   if (i+1)%runs==0: pd.DataFrame(rows).to_csv(P/'recency_results.csv',index=False);print(i+1,flush=True)
