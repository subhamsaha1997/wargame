import argparse,csv,json
from pathlib import Path
import numpy as np
from scipy.stats import t
import fleet,pilot_engine
P=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--runs',type=int,default=30); ap.add_argument('--seed',type=int,default=20261209); args=ap.parse_args()
    policies=['belief','empirical','bayes-private','bayes-public','q','truth']; rows=[]; trajectories=[]
    for mode in ['homogeneous','fixed-rivals']:
        for policy in policies:
            for rep in range(args.runs):
                arm=(policy,'D0','stationary',50,50,1200)
                m,path,d=pilot_engine.episode(arm,rep,args.seed,focal=mode=='fixed-rivals'); d=np.array(d)
                if mode=='homogeneous' and policy in ('belief','q','truth'):
                    om,op=fleet.episode(arm,rep,args.seed); assert m==om and path==op,policy
                row=dict(mode=mode,policy=policy,rep=rep,exposure=m[1],violations=m[3]/500,unused=m[7],gross_margin=m[9],settlement=d[:,3].sum(),own_violation=d[:,4].mean(),mae=d[:,0].mean(),crps=d[:,1].mean(),exact=d[:,2].mean(),early_violation=d[:10,4].mean(),late_violation=d[-10:,4].mean(),early_crps=d[:10,1].mean(),late_crps=d[-10:,1].mean()); rows.append(row)
                for k,(a,b,c,sett,v) in enumerate(d): trajectories.append(dict(mode=mode,policy=policy,rep=rep,window=k+1,mae=a,crps=b,exact=c,settlement=sett,violation=v))
            print(mode,policy,'done',flush=True)
    for name,data in [('seed_results.csv',rows),('trajectories.csv',trajectories)]:
        with (P/name).open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader();w.writerows(data)
    def stat(vals):
        a=np.asarray(vals); a=a[np.isfinite(a)]
        if not len(a): return None
        mean=float(a.mean()); half=float(t.ppf(.975,len(a)-1)*a.std(ddof=1)/np.sqrt(len(a))) if len(a)>1 else 0
        return [mean,mean-half,mean+half]
    summary={}
    for mode in ['homogeneous','fixed-rivals']:
        groups={p:[r for r in rows if r['mode']==mode and r['policy']==p] for p in policies}
        summary[mode]={p:{k:stat([r[k] for r in g]) for k in list(g[0])[3:]} for p,g in groups.items()}
        summary[mode]['paired_differences']={f'{a} minus {b}':{k:stat([ra[k]-rb[k] for ra,rb in zip(groups[a],groups[b])]) for k in ('settlement','own_violation','exposure','unused','mae','crps')} for a,b in [('bayes-private','belief'),('bayes-public','bayes-private'),('bayes-private','empirical'),('bayes-private','q')]}
    (P/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
if __name__=='__main__': main()
