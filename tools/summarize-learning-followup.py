"""Export compact plot tables and principal paired contrasts from 93--96."""
import argparse
import json
from pathlib import Path
import numpy as np

STEMS=('93-fleet-information','94-fleet-targeted-learning','95-fleet-counterfactual-regret','96-fleet-learning-population')
METHODS=('track','empirical','prior','unconditioned','bayes','public','frozen')
POLICIES=('uniform','D0','D2')
OPPONENTS=('truth','random','strategic')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,default=Path('results'))
    p.add_argument('--output-dir',type=Path,default=Path('results/learning-followup'))
    args=p.parse_args(); args.output_dir.mkdir(parents=True,exist_ok=True)
    documents=[json.loads((args.input_dir/(stem+'.json')).read_text()) for stem in STEMS]
    if any((d['runs'],d['seed'],d['horizon'])!=(100,20261212,200) or len(d['arms'])!=n for d,n in zip(documents,(30,24,24,38))):
        raise ValueError('compact tables require the complete registered confirmatory campaign')
    def write(stem,header,blocks):
        lines=['# '+header]
        for block in blocks:
            lines += [' '.join(f'{float(v):.8f}' for v in row) for row in block]+['','']
        (args.output_dir/(stem+'.dat')).write_text('\n'.join(lines)+'\n')
    def mean(a,k): return a['summary'][k][0]
    a,b,c,d=[doc['arms'] for doc in documents]
    write(STEMS[0],'arm capacity censored crps mae coverage width pit0 ... pit9',[
        [[x['arm'],x['config']['K'],1-mean(x,'exact'),*[mean(x,k) for k in ('crps','mae','coverage90','width90')],*np.mean(x['pit_histogram'],axis=0)] for x in a if x['config']['method']==m] for m in METHODS[:6]])
    write(STEMS[1],'arm capacity policy predictor crps violation raw recovered unrecovered settlement recovered_fraction exact coverage',[
        [[x['arm'],x['config']['K'],POLICIES.index(x['config']['policy']),i,*[mean(x,k) for k in ('crps','violation','raw','recovered','unrecovered','settlement','recovered_fraction','exact','coverage90')]] for x in b if x['config']['method']==m] for i,m in enumerate(('track','empirical','bayes','public'))])
    write(STEMS[2],'arm capacity policy predictor corrected crps actual_regret greedy_regret settlement violation exposure',[
        [[x['arm'],K,POLICIES.index(policy),i,int(x['config']['corrected']),mean(x,'crps'),x['oracle']['summary']['regret'][0],x['oracle']['summary']['greedy_regret'][0],mean(x,'settlement'),mean(x,'violation'),mean(x,'unrecovered')] for x in c if x['config']['K']==K and x['config']['policy']==policy and x['config']['method']==m] for K in (125,175) for policy in ('D0','D2') for i,m in enumerate(('track','empirical','bayes'))])
    write(STEMS[3],'arm capacity method opponents learners focal_frozen focal_crps focal_greedy_regret focal_settlement fleet_settlement raw recovered fines unused',[
        [[x['arm'],x['config']['K'],METHODS.index(x['config']['method']),OPPONENTS.index(x['config'].get('opponents','random')),x['config']['learners'],int(x['config'].get('focal_frozen',False)),*[mean(x,k) for k in ('focal_crps','focal_greedy_regret','focal_settlement','settlement','raw','recovered','fines','unused')]] for x in d if x['arm'] in ids] for ids in (range(0,8),range(8,13),range(13,18),range(18,23),range(23,28),range(28,33),range(33,38))])
    pairs={93: [(1,4),(19,22),(20,22),(21,22),(22,23),(25,28),(26,28),(28,29)],94:[(1,2),(5,6),(9,10),(13,14),(17,18),(21,22),(22,23),(2,10),(14,22)],95:[(2,4),(8,10),(14,16),(20,22)],96:[(0,3),(2,3),(4,7),(6,7),(23,8),(27,12),(28,13),(32,17),(33,18),(37,22),(8,12),(18,22)]}
    cols={93:('crps','coverage90','width90'),94:('crps','violation','unrecovered','settlement'),95:('crps','violation','unrecovered','settlement','greedy_regret'),96:('focal_crps','focal_greedy_regret','focal_settlement','settlement')}
    comparisons=[]
    for doc in documents:
        n=doc['experiment']; arms=doc['arms']
        for i,j in pairs[n]:
            a,b=arms[i],arms[j]; metrics={}
            for k in cols[n]:
                if n==95 and k=='greedy_regret':
                    x=np.array(b['oracle']['samples'])[:,1]-np.array(a['oracle']['samples'])[:,1]
                else: x=np.array(b['episode_samples'][k])-np.array(a['episode_samples'][k])
                m=x.mean(); e=1.96*x.std(ddof=1)/np.sqrt(len(x)); metrics[k]=[round(float(y),8) for y in (m,m-e,m+e)]
            comparisons.append(dict(experiment=n,a=i,b=j,metrics=metrics))
    (args.output_dir/'contrasts.json').write_text(json.dumps(dict(runs=100,seed=20261212,horizon=200,difference='b minus a; paired normal-approximation 95% Monte Carlo interval',contrasts=comparisons),indent=2)+'\n')
    # Covariance controls remain a separate, fully specified evaluation.
    cov=json.loads((args.input_dir/(STEMS[2]+'.covariance.json')).read_text())
    (args.output_dir/'covariance.json').write_text(json.dumps(cov,indent=2)+'\n')

if __name__=='__main__': main()
