"""Create compact, reproducible plot inputs and key paired contrasts for 90--92."""
import argparse
import json
from pathlib import Path
import numpy as np

STEMS = ('90-fleet-enforcement-risk','91-fleet-rival-prediction','92-fleet-decision-quality')
KEYS = ('violation','greedy_violation','raw','unrecovered','settlement','greedy_regret','crps','coverage90','exact','selected_risk','avoided_risk','risk_sqerr')
PAIRS = {90: ((1,2),(7,8),(7,9),(7,10),(7,11),(7,13)), 91: ((1,2),(10,11),(13,14),(16,17),(19,20)), 92: ((4,12),(8,12),(24,28),(12,14),(4,5),(10,11),(14,15),(28,29))}

def line(row):
    return ' '.join(format(float(x),'.6f') for x in row)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,default=Path('results'))
    p.add_argument('--output-dir',type=Path,default=Path('results/learning-extension'))
    args=p.parse_args(); args.output_dir.mkdir(parents=True,exist_ok=True)
    docs={int(stem[:2]):json.loads((args.input_dir/(stem+'.json')).read_text()) for stem in STEMS}
    assert all(d['runs']==100 and d['seed']==20261211 for d in docs.values()), 'Pinned summaries require the registered confirmatory configuration.'
    arms={n:{a['arm']:a for a in d['arms']} for n,d in docs.items()}
    def val(n,a,k): return arms[n][a]['summary'][k][0]
    header='# experiment arm '+' '.join(KEYS)
    lines=[header]
    for n in docs:
        for a in arms[n]: lines.append(line([n,a,*[val(n,a,k) for k in KEYS]]))
    (args.output_dir/'summary.dat').write_text('\n'.join(lines)+'\n')
    # Ten-window means; full paths are preserved in the original experiment DATs.
    d=np.loadtxt(args.input_dir/(STEMS[0]+'.dat')); lines=['# arm last_window violation greedy_violation selected_risk avoided_risk']
    for a in range(7,12):
        x=d[d[:,0]==a]; assert len(x)==200
        for k in range(0,200,10): lines.append(line([a,k+10,*x[k:k+10][:,[2,3,13,14]].mean(axis=0)]))
        lines.extend(['',''])
    (args.output_dir/(STEMS[0]+'.dat')).write_text('\n'.join(lines)+'\n')
    lines=['# arm capacity censored_fraction crps mae coverage90']
    for m in range(3):
        for a in range(m,15,3): lines.append(line([a,arms[91][a]['config'][1],1-val(91,a,'exact'),val(91,a,'crps'),val(91,a,'mae'),val(91,a,'coverage90')]))
        lines.extend(['',''])
    (args.output_dir/(STEMS[1]+'.dat')).write_text('\n'.join(lines)+'\n')
    lines=['# arm capacity crps greedy_regret settlement violation']
    for k in (0,16):
        for a in range(k,k+16,4): lines.append(line([a,arms[92][a]['config'][1],val(92,a,'crps'),val(92,a,'greedy_regret'),val(92,a,'settlement'),val(92,a,'violation')]))
        lines.extend(['',''])
    (args.output_dir/(STEMS[2]+'.dat')).write_text('\n'.join(lines)+'\n')
    result={'runs':100,'seed':20261211,'difference':'b minus a; normal-approximation 95% paired episode-level Monte Carlo intervals','contrasts':[]}
    for n, pairs in PAIRS.items():
        for a,b in pairs:
            x=np.array(arms[n][b]['episode_samples'])-np.array(arms[n][a]['episode_samples']); m=x.mean(0); e=1.96*x.std(0,ddof=1)/np.sqrt(len(x))
            keys=('violation','greedy_violation','greedy_regret','selected_risk','avoided_risk') if n==90 else ('crps','greedy_regret','settlement','violation')
            result['contrasts'].append({'experiment':n,'a':a,'b':b,'metrics':{k:[round(float(v),6) for v in (m[j],m[j]-e[j],m[j]+e[j])] for k in keys for j in [docs[n]['columns'].index(k)]}})
    (args.output_dir/'contrasts.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

if __name__=='__main__': main()
