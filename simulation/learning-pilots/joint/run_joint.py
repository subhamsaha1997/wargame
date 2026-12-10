import argparse,csv,json,time
from pathlib import Path
import numpy as np
from scipy.stats import t
import pilot_engine, fleet
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
POL=['belief','empirical','bayes-private','bayes-public','q','truth']
MON=['uniform','D0','D2','q-fixed','q-mle','q-bayes','q-value']
def run(arg):
    mode,policy,design,rep,seed=arg
    arm=(policy,design,'stationary',50,50,1200)
    m,path,d=pilot_engine.episode(arm,rep,seed,focal=mode=='fixed-rivals');d=np.array(d)
    if mode=='homogeneous' and policy in ('belief','q','truth') and design in ('D0','D2','uniform'):
        orig,op=fleet.episode(arm,rep,seed); assert m==orig and path==op,(policy,design,rep)
    row=dict(mode=mode,policy=policy,monitor=design,rep=rep,exposure=m[1],raw=m[0],recovered=m[0]-m[1],violations=m[3]/500,unused=m[7],gross_margin=m[9],settlement=d[:,3].sum(),own_violation=d[:,4].mean(),generator_crps=d[:,1].mean(),q_mae=d[:,5].mean(),violation_brier=d[:,6].mean(),audit_yield=1-m[15]/m[4],audits=m[4],early_violation=d[:10,11].mean()/10,late_violation=d[-10:,11].mean()/10,early_q_mae=d[:10,5].mean(),late_q_mae=d[-10:,5].mean())
    trace=[dict(mode=mode,policy=policy,monitor=design,rep=rep,window=k+1,generator_crps=v[1],settlement=v[3],own_violation=v[4],q_mae=v[5],violation_brier=v[6],exposure=v[7],raw=v[8],compliant_audits=v[9],audits=v[10],violations=v[11]/10) for k,v in enumerate(d)]
    return row,trace

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--runs',type=int,default=20);ap.add_argument('--seed',type=int,default=20261209);ap.add_argument('--workers',type=int,default=4);a=ap.parse_args(); rows=[]; traces=[]
    args=[(m,p,d,r,a.seed) for m in ('homogeneous','fixed-rivals') for p in POL for d in MON for r in range(a.runs)]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for i,(row,trace) in enumerate(ex.map(run,args,chunksize=5)):
            rows.append(row);traces.extend(trace)
            if (i+1)%a.runs==0: print(i+1,len(args),row['mode'],row['policy'],row['monitor'],flush=True)
    for name,data in [('seed_results.csv',rows),('trajectories.csv',traces)]:
        with (P/name).open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    def stats(v):
        x=np.asarray(v);x=x[np.isfinite(x)]
        if not len(x):return None
        mu=float(x.mean());hw=float(t.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))) if len(x)>1 else 0
        return [mu,mu-hw,mu+hw]
    keys=list(rows[0])[4:];summary={}
    for mode in ('homogeneous','fixed-rivals'):
        summary[mode]={}
        for pol in POL:
            g={d:[r for r in rows if r['mode']==mode and r['policy']==pol and r['monitor']==d] for d in MON}
            summary[mode][pol]={d:{k:stats([r[k] for r in g[d]]) for k in keys} for d in MON}
            summary[mode][pol]['paired']={f'{d}-{base}':{k:stats([x[k]-y[k] for x,y in zip(g[d],g[base])]) for k in keys} for d,base in [('q-bayes','q-fixed'),('q-mle','q-fixed'),('q-bayes','q-mle'),('q-bayes','D0'),('q-bayes','D2'),('q-value','q-fixed')]}
    (P/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
if __name__=='__main__':main()
