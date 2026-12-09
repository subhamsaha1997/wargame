'use strict';
const fs=require('node:fs'),path=require('node:path');
const dir=process.argv[2]||path.join(__dirname,'..','..','results','multi-generator');
const s=JSON.parse(fs.readFileSync(path.join(dir,'summary.json'),'utf8'));
const d=JSON.parse(fs.readFileSync(path.join(dir,'policy-diagnostics.json'),'utf8'));
const blocks=[
  ['# update fixed cycle', ...Object.entries(s.brSummary).map(([k,v],i)=>[i,v.fixed,v.cycling].join(' '))],
  ['# exploration mean_regret final_policy_regret',...s.learning.summary.map(x=>[x.exploration,x.meanRegret,x.finalPolicyRegret].join(' '))],
  ['# algorithm joint_profit nash_fraction both_above_fraction onpath_fraction allstate_fraction',...d.map((x,i)=>[i,x.meanJoint,x.nash/x.runs,x.bothAbove/x.runs,x.onPathCandidate/x.runs,x.allStateCandidate/x.runs].join(' '))],
  ['# screen raw_gain unrecovered_gain mean_alarm',...s.monitor.summary.map((x,i)=>[i,x.meanRawGain,x.meanUnrecovered,x.meanAlarm].join(' '))]
];
fs.writeFileSync(path.join(dir,'plot-summary.dat'),blocks.map(x=>x.join('\n')).join('\n\n\n')+'\n');
