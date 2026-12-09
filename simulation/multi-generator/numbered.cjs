'use strict';
// Each experiment runs only its own numerical protocol.
const names={
 64:'multi-stage-games',65:'multi-censored-learning',66:'multi-repeated-learning',
 67:'multi-monitor-coverage',68:'multi-audit-selection',69:'multi-coupled-learning',
 70:'multi-safe-screen'
};
function format(number,runs,seed,result){
 const s=result.summary,blocks=[];
 const add=(name,cols,rows)=>blocks.push({name,cols,rows});
 if(number===64){
   add('update-dynamics',['method','fixed','cycling'],Object.values(s.brSummary).map((v,i)=>[i,v.fixed,v.cycling]));
   add('best-responses',['rival_report','best_response'],s.games.congestion.actions.map((v,i)=>[v,s.games.congestion.br[i]]));
 }else if(number===65){
   add('regret',['exploration','mean_regret','final_policy_regret','correct_fraction'],s.learning.summary.map(v=>[v.exploration,v.meanRegret,v.finalPolicyRegret,v.correct/v.runs]));
 }else if(number===66){
   add('frozen-policy',['algorithm','mean_joint','nash_fraction','both_above_fraction','on_path_fraction','all_state_fraction','fixed_fraction','mean_all_gap'],s.map((v,i)=>[i,v.meanJoint,v.nash/v.runs,v.bothAbove/v.runs,v.onPathCandidate/v.runs,v.allStateCandidate/v.runs,v.fixed/v.runs,v.meanAllGap]));
 }else if(number===67){
   add('coverage',['screen','raw_gain','unrecovered_gain','alarm','truth_fraction'],s.monitor.summary.map((v,i)=>[i,v.meanRawGain,v.meanUnrecovered,v.meanAlarm,v.bothTruth/v.runs]));
 }else if(number===68){
   let v=s.validation;
   add('audit-selection',['estimator','hour1','hour2'],[[0,v.target0,v.target1],[1,v.naive0,v.naive1],[2,v.ipw0,v.ipw1],[3,v.ht0,v.ht1]]);
 }else if(number===69||number===70){
   add('arms',['arm','raw_gain','unrecovered_gain','greedy_violation','actual_violation','final_truth','stage_gap','weight_rmse','policy_changes'],s.arms.map((v,i)=>[i,v.rawGain,v.unrecovered,v.tailGreedyViolation,v.violation,v.finalTruth/v.runs,v.tailGap,v.weightRMSE,v.policyChanges]));
   if(number===70)add('certificate',['min_weight','fine'],[[.2,s.robust],[.36,s.guardThreshold],[.5,s.thresholds[1]]]);
 }
 if(!blocks.length||blocks.some(b=>!b.rows.length||b.rows.some(row=>row.length!==b.cols.length||row.some(v=>!Number.isFinite(v)))))throw Error('invalid data');
 const meta='# experiment '+number+'-'+names[number]+'\n# seed '+seed+'\n# runs '+runs+'\n# summary '+JSON.stringify(s)+'\n';
 const data=blocks.map((b,i)=>(i===0?meta:'')+'# block '+i+': '+b.name+'\n'+b.cols.map((v,j)=>'# column '+(j+1)+': '+v).join('\n')+'\n'+b.rows.map(row=>row.join(' ')).join('\n')).join('\n\n\n')+'\n';
 return {data,summary:s,tables:result.tables};
}
function execute(number,runs,seed,engines){
 if(!names[number]||!Number.isSafeInteger(runs)||runs<1||!Number.isSafeInteger(seed)||seed<0||seed>4294967295)throw Error('invalid experiment, runs or seed');
 const {run,diagnostics,coupled,pairedContrasts}=engines;
 const r=number===66?(()=>{let d=diagnostics(runs,seed);return {summary:d.summary,tables:{policy_diagnostics:d.rows}}})():number>=68?coupled(number,runs,seed):run(number,runs,seed);
 if(number===69||number===70)r.summary.contrasts=pairedContrasts(r.tables.coupled_runs);
 return format(number,runs,seed,r);
}
module.exports={execute,format};
if(require.main===module){
 const [number,runs,seed]=process.argv.slice(2).map(Number);
 const engines={...require('./benchmark.cjs'),...require('./diagnostics.cjs'),...require('./coupled.cjs'),...require('./coupled-contrasts.cjs')};
 process.stdout.write(JSON.stringify(execute(number,runs,seed,engines)));
}
