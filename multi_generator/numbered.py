"""Original numbered experiment output contract, implemented in Python."""
import json
from math import isfinite
from benchmark import run
from coupled import coupled, paired_contrasts
from diagnostics import diagnostics

NAMES={64:'multi-stage-games',65:'multi-censored-learning',66:'multi-repeated-learning',67:'multi-monitor-coverage',68:'multi-audit-selection',69:'multi-coupled-learning',70:'multi-safe-screen'}


def blocks_for(number,s):
    if number==64:
        return [('update-dynamics',['method','fixed','cycling'],[[i,v['fixed'],v['cycling']] for i,v in enumerate(s['brSummary'].values())]),('best-responses',['rival_report','best_response'],list(zip(s['games']['congestion']['actions'],s['games']['congestion']['br'])))]
    if number==65:
        return [('regret',['exploration','mean_regret','final_policy_regret','correct_fraction'],[[v['exploration'],v['meanRegret'],v['finalPolicyRegret'],v['correct']/v['runs']] for v in s['learning']['summary']])]
    if number==66:
        return [('frozen-policy',['algorithm','mean_joint','nash_fraction','both_above_fraction','on_path_fraction','all_state_fraction','fixed_fraction','mean_all_gap'],[[i,v['meanJoint'],v['nash']/v['runs'],v['bothAbove']/v['runs'],v['onPathCandidate']/v['runs'],v['allStateCandidate']/v['runs'],v['fixed']/v['runs'],v['meanAllGap']] for i,v in enumerate(s)])]
    if number==67:
        return [('coverage',['screen','raw_gain','unrecovered_gain','alarm','truth_fraction'],[[i,v['meanRawGain'],v['meanUnrecovered'],v['meanAlarm'],v['bothTruth']/v['runs']] for i,v in enumerate(s['monitor']['summary'])])]
    if number==68:
        v=s['validation']
        return [('audit-selection',['estimator','hour1','hour2'],[[i,v[p+'0'],v[p+'1']] for i,p in enumerate(('target','naive','ipw','ht'))])]
    if number in (69,70):
        blocks=[('arms',['arm','raw_gain','unrecovered_gain','greedy_violation','actual_violation','final_truth','stage_gap','weight_rmse','policy_changes'],[[i,v['rawGain'],v['unrecovered'],v['tailGreedyViolation'],v['violation'],v['finalTruth']/v['runs'],v['tailGap'],v['weightRMSE'],v['policyChanges']] for i,v in enumerate(s['arms'])])]
        if number==70: blocks.append(('certificate',['min_weight','fine'],[[.2,s['robust']],[.36,s['guardThreshold']],[.5,s['thresholds'][1]]]))
        return blocks
    raise ValueError('invalid experiment')


def execute(number,runs,seed):
    if number not in NAMES or not isinstance(runs,int) or runs<1 or not 0<=seed<2**32:
        raise ValueError('invalid experiment, runs or seed')
    if number==66:
        d=diagnostics(runs,seed); result=dict(summary=d['summary'],tables=dict(policy_diagnostics=d['rows']))
    elif number>=68:
        result=coupled(number,runs,seed)
    else:
        result=run(number,runs,seed)
    s=result['summary']
    if number in (69,70): s['contrasts']=paired_contrasts(result['tables']['coupled_runs'])
    blocks=blocks_for(number,s)
    assert blocks and all(rows and all(len(row)==len(cols) and all(isfinite(v) for v in row) for row in rows) for _,cols,rows in blocks)
    meta=f'# experiment {number}-{NAMES[number]}\n# seed {seed}\n# runs {runs}\n# summary {json.dumps(s,separators=(",",":"),allow_nan=False)}\n'
    text=[]
    for i,(name,cols,rows) in enumerate(blocks):
        text.append((meta if i==0 else '')+f'# block {i}: {name}\n'+'\n'.join(f'# column {j+1}: {v}' for j,v in enumerate(cols))+'\n'+'\n'.join(' '.join(map(str,row)) for row in rows))
    return dict(data='\n\n\n'.join(text)+'\n',summary=s,tables=result['tables'])
