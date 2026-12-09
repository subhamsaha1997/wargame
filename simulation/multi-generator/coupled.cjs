'use strict';
// Coupled Bayesian learning and predictable audit-estimated screens.
function coupled(experiment=0,N=60,seed=20261209){
 const T=4000,tail=1000,K=30,M=50,sd=5,pN=.05,alpha=.025,z=1.959963984540054,eta=.02,hazard=.02;
 const allArms=[["equal",250,.03],["equal",600,.03],["naive",250,.03],["naive",600,.03],["ipw",250,.03],["ipw",600,.03],["ipw",1400,.03],["ipw",250,0],["guard",600,.03],["guard",600,0]];
 const arms=allArms.filter(([mode,f])=>experiment===0||experiment===69&&f===250||experiment===70&&f>=600);
 const types=[[10,10],[10,20],[20,10],[20,20]],acts=[[0,0],[0,10],[10,0],[10,10]],R=[10,20,30],probs=[[.8,.2],[.2,.8]];
 const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
 const rng=s=>{let x=s>>>0||1;return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296}};
 const Phi=x=>{let t=1/(1+.2316419*Math.abs(x)),p=1-Math.exp(-x*x/2)/Math.sqrt(2*Math.PI)*(.319381530*t-.356563782*t*t+1.781477937*t**3-1.821255978*t**4+1.330274429*t**5);return x>=0?p:1-p};
 const gain=(q,u,s)=>M*(Math.min(q,K*(q+u)/(q+u+s))-Math.min(q,K*q/(q+s)));
 const c=(q,s)=>q+s>K?M*K*s/(q+s)**2:0;
 const x=(q,u,s)=>Math.min(q,K*(q+u)/(q+u+s));
 const beta=(a,w)=>Phi((w*a[0]+(1-w)*a[1])/(sd*Math.hypot(w,1-w))-z);
 const lambda=(a,w)=>pN+(1-pN)*beta(a,w);
 const typep=probs.map(ps=>types.map(q=>q.reduce((p,v,t)=>p*(v===20?ps[t]:1-ps[t]),1)));
 const models=probs.map(ps=>ps.map(p=>[0,.5,1].flatMap(lo=>[0,.5,1].map(hi=>[(1-p)*(1-lo),(1-p)*lo+p*(1-hi),p*hi]))));
 const gains=types.map(q=>acts.map(a=>a.map((u,t)=>R.map(s=>gain(q[t],u,s)))));
 const argmax=v=>v.reduce((best,x,i)=>x>v[best]+1e-9?i:best,0);
 const utility=(k,a,d,w,f)=>a===0?0:(1-lambda(acts[a],w))*gains[k][a].reduce((s,g,t)=>s+g.reduce((v,gain,j)=>v+gain*d[t][j],0),0)-lambda(acts[a],w)*f;
 const policy=(d,w,f)=>types.map((q,k)=>argmax(acts.map((a,j)=>utility(k,j,d,w,f))));
 const distribution=(p,ctx,explore=0)=>[0,1].map(t=>R.map(s=>types.reduce((sum,q,k)=>sum+typep[ctx][k]*((1-explore)*+(q[t]+acts[p[k]][t]===s)+explore*avg(acts.map(a=>+(q[t]+a[t]===s)))),0)));
 const predict=(b,ctx,t)=>R.map((_,j)=>b.reduce((s,p,k)=>s+p*models[ctx][t][k][j],0));
 const obs=(l,s)=>l+s>K?s:-1;
 const update=(b,ctx,t,l,y)=>{let v=b.map((p,k)=>((1-hazard)*p+hazard/9)*models[ctx][t][k].reduce((s,p,j)=>s+(obs(l,R[j])===y?p:0),0));let z=v.reduce((s,x)=>s+x,0);if(!(z>0))throw Error("likelihood zero");return v.map(x=>x/z)};
 const uniform=()=>Array(9).fill(1/9);
 const estimate=(state)=>state.n.map(v=>v/state.d);
 const weight=(state,mode)=>{if(mode==="equal")return .5;let v=estimate(state),sum=v[0]+v[1];let lo=mode==="guard"?.36:.2;return Math.max(lo,Math.min(1-lo,sum>0?v[0]/sum:.5))};
 const target=(ctx,d)=>[0,1].map(t=>types.reduce((s,q,k)=>s+typep[ctx][k]*d[t].reduce((v,p,j)=>v+p*c(q[t],R[j]),0),0));
 const summary=[],rows=[],traces=[];
 let checks=0;
 function check(ok,msg){if(!ok)throw Error(msg);checks++}
 // Check scheduled observation and conditional false alarm, and likelihood normalization.
 check(obs(10,20)===-1&&obs(20,20)===20,"censoring");
 check(Math.abs(beta(acts[0],.2)-alpha)<1e-6,"level");
 check(Math.abs(update(uniform(),0,0,10,-1).reduce((a,b)=>a+b,0)-1)<1e-12,"posterior");
 // Exact maximum gain for each type/action, independent feasible rival reports.
 const worst=acts.map((a,j)=>Math.max(...gains.map(g=>g[j].reduce((s,h)=>s+Math.max(...h),0))));
 const thresholds=[.2,.5,.8].map(w=>Math.max(...acts.slice(1).map((a,j)=>worst[j+1]*(1/lambda(a,w)-1))));
 const robust=Math.max(...thresholds),guardThreshold=Math.max(...[.36,.64].flatMap(w=>acts.slice(1).map((a,j)=>worst[j+1]*(1/lambda(a,w)-1))));
 check(guardThreshold<600,"guard certificate");
 check(robust<1400&&thresholds[1]<600&&robust>600,"fine comparison");
 // Enumerate deterministic pure Bayesian equilibrium policies for each public context and fixed monitor.
 const allPolicies=Array.from({length:256},(_,k)=>Array.from({length:4},(_,j)=>(k>>2*j)&3));
 const fixedNE=[];
 for(let f of (experiment===0||experiment===69?[250,600,1400]:[]))for(let ctx=0;ctx<2;ctx++){
   const ds=allPolicies.map(p=>distribution(p,ctx)),br=ds.map(d=>types.map((_,k)=>acts.map((_,a)=>utility(k,a,d,.5,f))));
   const best=br.map(v=>v.map(a=>Math.max(...a)));
   const isBR=(p,j)=>p.every((a,k)=>br[j][k][a]>=best[j][k]-1e-8);
   let n=0,devs=[];
   for(let i=0;i<256;i++)for(let j=0;j<256;j++)if(isBR(allPolicies[i],j)&&isBR(allPolicies[j],i)){n++;devs.push(avg([i,j].map(k=>allPolicies[k].reduce((s,a,t)=>s+typep[ctx][t]*+(a>0),0))))}
   fixedNE.push({fine:f,context:ctx,pureBNE:n,minViolation:Math.min(...devs),maxViolation:Math.max(...devs)});
 }
 // Separate fixed-population estimator experiment: audit-selective labels vs IPW.
 // Generate observations with q type independent, rival truth/overstatement policy fixed; use actual selection.
 const validation=[];
 if(experiment===0||experiment===68)for(let rep=0;rep<N;rep++){
   let random=rng(seed+rep*1973+900001),sum=[0,0],na=[0,0],ip=[0,0],n=0,den=0;
   for(let t=0;t<10000;t++){let q=[random()<.8?20:10,random()<.2?20:10],s=[random()<.8?20:10,random()<.2?20:10],a=[q[0]===20?10:0,0],l=lambda(a,.5),aud=random()<l;
     for(let h=0;h<2;h++){let g=c(q[h],s[h]);sum[h]+=g;if(aud){na[h]+=g;ip[h]+=g/l}}
     if(aud){n++;den+=1/l}
   }
   validation.push({seed:rep,target0:sum[0]/10000,target1:sum[1]/10000,naive0:na[0]/n,naive1:na[1]/n,ipw0:ip[0]/den,ipw1:ip[1]/den,ht0:ip[0]/10000,ht1:ip[1]/10000,auditRate:n/10000});
 }
 const validationSummary={};
 if(validation.length)for(let k of ["target0","target1","naive0","naive1","ipw0","ipw1","ht0","ht1","auditRate"])validationSummary[k]=avg(validation.map(r=>r[k]));
 for(let [mode,f,explore] of arms){
   const id=mode+"_"+f+"_"+explore;
   for(let rep=0;rep<N;rep++){
     const random=rng(seed+rep*1973), beliefs=Array.from({length:2},()=>Array.from({length:2},()=>[uniform(),uniform()])),est=Array.from({length:2},()=>Array.from({length:2},()=>({n:[5,5],d:1})));
     let stats={violation:0,raw:0,unrecovered:0,alarm:0,audit:0,honestAlarm:0,honestN:0,net:0,regret:0,forecastBrier:0,informative:0},snap=[],lastSig=null,changes=0;
     for(let t=0;t<T;t++){
       let ctx=+(random()<.5),w=est.map(e=>weight(e[ctx],mode)),pred=beliefs.map(b=>[0,1].map(h=>predict(b[ctx][h],ctx,h))),pol=pred.map((d,i)=>policy(d,w[i],f));
       // all random draws generated for both agents before updates, including unused exploratory draws.
       let draws=[0,1].map(()=>Array.from({length:6},()=>random())),qidx=draws.map(d=>2*+(d[0]<probs[ctx][0])+ +(d[1]<probs[ctx][1])),q=qidx.map(k=>types[k]),a=qidx.map((k,i)=>draws[i][2]<explore?Math.floor(draws[i][3]*4):pol[i][k]),l=q.map((v,i)=>v.map((q,h)=>q+acts[a[i]][h]));
       let alarms=a.map((j,i)=>draws[i][4]<beta(acts[j],w[i])),aud=alarms.map((b,i)=>b||draws[i][5]<pN);
       // exact expected audit probability conditional on the full chosen profiles; the monitor uses it only after an audit reveals q.
       for(let i=0;i<2;i++){
         let j=1-i,gi=acts[a[i]].reduce((s,u,h)=>s+gain(q[i][h],u,l[j][h]),0),gross=q[i].reduce((s,v,h)=>s+M*x(v,acts[a[i]][h],l[j][h]),0);
         if(t>=T-tail){stats.violation+=+(a[i]>0);stats.raw+=gi;stats.unrecovered+=aud[i]?0:gi;stats.alarm+=+alarms[i];stats.audit+=+aud[i];stats.honestAlarm+=+(a[i]===0&&alarms[i]);stats.honestN+=+(a[i]===0);stats.net+=gross-(a[i]>0&&aud[i]?gi+f:0);let dtrue=distribution(pol[j],ctx,explore);stats.regret+=Math.max(...acts.map((_,k)=>utility(qidx[i],k,dtrue,w[i],f)))-utility(qidx[i],a[i],dtrue,w[i],f);for(let h=0;h<2;h++){stats.forecastBrier+=pred[i][h].reduce((s,p,k)=>s+(p-+(R[k]===l[j][h]))**2,0);stats.informative+=+(obs(l[i][h],l[j][h])!==-1)}}
         for(let h=0;h<2;h++)beliefs[i][ctx][h]=update(beliefs[i][ctx][h],ctx,h,l[i][h],obs(l[i][h],l[j][h]));
         let e=est[i][ctx],factor=aud[i]?(mode==="naive"?1:1/lambda(acts[a[i]],w[i])):0;
         e.d=(1-eta)*e.d+eta*factor;
         for(let h=0;h<2;h++)e.n[h]=(1-eta)*e.n[h]+eta*factor*(aud[i]?c(q[i][h],l[j][h]):0);
       }
       if(t>=T-tail&&(t+1)%50===0){
         let gaps=[],errs=[],wdev=[],sig=[],greedyViolation=0;
         for(let C=0;C<2;C++){
           let W=est.map(e=>weight(e[C],mode)),P=beliefs.map((b,i)=>policy([0,1].map(h=>predict(b[C][h],C,h)),W[i],f)),D=P.map(p=>distribution(p,C)),Da=P.map(p=>distribution(p,C,explore));
           for(let i=0;i<2;i++){let j=1-i,e=estimate(est[i][C]),g=target(C,Da[j]);errs.push(...e.map((v,h)=>(v-g[h])**2));let wt=g[0]+g[1]>0?Math.max(.2,Math.min(.8,g[0]/(g[0]+g[1]))):.5;wdev.push(Math.abs(W[i]-wt));
             gaps.push(types.reduce((s,_,k)=>s+typep[C][k]*(Math.max(...acts.map((_,a)=>utility(k,a,D[j],W[i],f)))-utility(k,P[i][k],D[j],W[i],f)),0));
             greedyViolation+=P[i].reduce((s,a,k)=>s+typep[C][k]*+(a>0),0)/4;
             sig.push(...P[i]);
           }
         }
         let signature=sig.join("");if(lastSig!==null&&signature!==lastSig)changes++;lastSig=signature;
         snap.push({round:t+1,gap:Math.max(...gaps),rmse:Math.sqrt(avg(errs)),weightError:avg(wdev),greedyViolation,signature});
         if(rep===0)traces.push({arm:id,...snap[snap.length-1]});
       }
     }
     let last=snap[snap.length-1],n=2*tail;
     rows.push({arm:id,mode,fine:f,explore,seed:rep,violation:stats.violation/n,rawGain:stats.raw/tail,unrecovered:stats.unrecovered/tail,alarm:stats.alarm/n,audit:stats.audit/n,honestAlarm:stats.honestN?stats.honestAlarm/stats.honestN:NaN,net:stats.net/tail,decisionRegret:stats.regret/n,brier:stats.forecastBrier/(2*n),exactFeedback:stats.informative/(2*n),tailGreedyViolation:avg(snap.map(x=>x.greedyViolation)),tailGap:avg(snap.map(x=>x.gap)),finalGap:last.gap,finalGreedyViolation:last.greedyViolation,policyChanges:changes,uniquePolicies:new Set(snap.map(x=>x.signature)).size,weightRMSE:avg(snap.map(x=>x.rmse)),weightError:avg(snap.map(x=>x.weightError))});
   }
   let a=rows.filter(r=>r.arm===id),out={arm:id,mode,fine:f,explore,runs:a.length};
   for(let k of ["violation","rawGain","unrecovered","alarm","audit","honestAlarm","net","decisionRegret","brier","exactFeedback","tailGreedyViolation","tailGap","finalGap","finalGreedyViolation","policyChanges","uniquePolicies","weightRMSE","weightError"])out[k]=avg(a.map(r=>r[k]).filter(Number.isFinite));
   out.finalGapBelow1=a.filter(r=>r.finalGap<=1).length;out.stablePolicy=a.filter(r=>r.policyChanges===0).length;out.finalTruth=a.filter(r=>r.finalGreedyViolation===0).length;
   summary.push(out);
 }
 if(experiment===0||experiment===70)check(summary.find(r=>r.arm==="ipw_1400_0.03").finalTruth===N,"robust truth");
 if(experiment===0||experiment===70)check(summary.find(r=>r.arm==="equal_600_0.03").finalTruth===N,"equal truth");
 if(experiment===0||experiment===70)check(summary.filter(r=>r.mode==="guard").every(r=>r.finalTruth===N&&r.tailGreedyViolation===0),"guard truth");
 return {summary:{seed,N,T,tail,K,M,sd,pN,pA:1,alpha,eta,hazard,weightBounds:[.2,.8],guardBounds:[.36,.64],guardThreshold,worst,thresholds,robust,fixedNE,validation:validationSummary,arms:summary,checks},tables:{coupled_runs:rows,coupled_trace:traces,audit_validation:validation}};
}
module.exports={coupled};
if(require.main===module){
const fs=require('node:fs'),path=require('node:path');const out=process.argv[2]||path.join(__dirname,'..','..','results','multi-generator');fs.mkdirSync(out,{recursive:true});const {summary,tables}=coupled();fs.writeFileSync(path.join(out,'coupled-summary.json'),JSON.stringify(summary,null,2)+'\n');for(const [name,rows] of Object.entries(tables)){const keys=Object.keys(rows[0]);fs.writeFileSync(path.join(out,name.replaceAll('_','-')+'.csv'),keys.join(',')+'\n'+rows.map(r=>keys.map(k=>r[k]).join(',')).join('\n')+'\n');}console.log(JSON.stringify(summary,null,2));
}
