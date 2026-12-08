'use strict';
const fs=require('node:fs'),path=require('node:path');
const dir=process.argv[2]||path.join(__dirname,'results');
const raw=fs.readFileSync(path.join(dir,'coupled_runs.csv'),'utf8');
const [head,...lines]=raw.trim().split("\n"),keys=head.split(","),rows=lines.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[keys[i],i<2?v:+v])));
const pairs=[["ipw_250_0.03","equal_250_0.03"],["ipw_250_0.03","naive_250_0.03"],["ipw_600_0.03","equal_600_0.03"],["guard_600_0.03","ipw_600_0.03"],["guard_600_0.03","equal_600_0.03"],["ipw_250_0.03","ipw_250_0"],["guard_600_0.03","ipw_1400_0.03"]];
function rng(s){let x=s>>>0||1;return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return(x>>>0)/4294967296}}
const out=[];for(let [a,b] of pairs){let x=rows.filter(r=>r.arm===a),y=rows.filter(r=>r.arm===b);if(x.length!==y.length||x.some((r,i)=>r.seed!==y[i].seed))throw Error("unmatched seeds");for(let key of ["rawGain","unrecovered","net","tailGreedyViolation","tailGap","weightRMSE","decisionRegret"]){let d=x.map((r,i)=>r[key]-y[i][key]),rand=rng(20261209),boot=Array.from({length:5000},()=>d.reduce(s=>s+d[Math.floor(rand()*d.length)],0)/d.length).sort((a,b)=>a-b);out.push({treatment:a,reference:b,metric:key,mean:d.reduce((s,v)=>s+v,0)/d.length,lower:boot[125],upper:boot[4874]})}}
const header=Object.keys(out[0]);fs.writeFileSync(path.join(dir,'coupled_contrasts.csv'),header.join(',')+'\n'+out.map(r=>header.map(k=>r[k]).join(',')).join('\n')+'\n');
