'use strict';
const fs=require('node:fs'),path=require('node:path');
const dir=process.argv[2]||path.join(__dirname,'..','..','results','multi-generator');
const s=JSON.parse(fs.readFileSync(path.join(dir,'coupled-summary.json'),'utf8'));
const blocks=[
 ['# arm raw_gain unrecovered greedy_violation_pct actual_violation_pct final_truth_pct gap label_rmse',...s.arms.map((a,i)=>[i,a.rawGain,a.unrecovered,a.tailGreedyViolation*100,a.violation*100,a.finalTruth/a.runs*100,a.tailGap,a.weightRMSE].join(' '))],
 ['# weight_min uniform_fine',[.2,s.robust].join(' '),[.36,s.guardThreshold].join(' '),[.5,s.thresholds[1]].join(' ')],
 ['# estimator first_hour second_hour',[0,s.validation.target0,s.validation.target1].join(' '),[1,s.validation.naive0,s.validation.naive1].join(' '),[2,s.validation.ipw0,s.validation.ipw1].join(' '),[3,s.validation.ht0,s.validation.ht1].join(' ')]
];
fs.writeFileSync(path.join(dir,'coupled-plot.dat'),blocks.map(b=>b.join('\n')).join('\n\n\n')+'\n');
