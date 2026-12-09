'use strict';
// Dependency-free synthetic benchmark; run with node >=18.
function run(experiment=0,N=100,seed=20261208){
 const eps=1e-8;
 const rng=s=>{let x=(s>>>0)||1;return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296}};
 const argmax=a=>a.reduce((b,v,i)=>v>a[b]+1e-10?i:b,0);
 const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
 const max=a=>Math.max(...a);
 const Phi=x=>{let t=1/(1+.2316419*Math.abs(x)),p=1-Math.exp(-x*x/2)/Math.sqrt(2*Math.PI)*( .319381530*t-.356563782*t*t+1.781477937*t**3-1.821255978*t**4+1.330274429*t**5);return x>=0?p:1-p};
 const z=1.959963984540054,K=30,q=20,M=50;
 const output=(l,s)=>Math.min(q,l,K*l/(l+s));
 const exactGain=(l,s)=>M*(output(l,s)-output(q,s));
 const stage=(actions,fee,overflow,screen=false,fine=0)=>actions.map(l=>actions.map(s=>{let g=exactGain(l,s),b=Phi((l-q)/5-z);return M*output(l,s)-fee*Math.max(l-q,0)-overflow*Math.max(l+s-K,0)/2-(screen&&l>q?b*(g+fine):0)}));
 const enumerate=(a,U)=>{let n=a.length,br=Array.from({length:n},(_,j)=>argmax(U.map(r=>r[j]))),ne=[],joint=-Infinity,jointProfiles=[];for(let i=0;i<n;i++)for(let j=0;j<n;j++){if(U[i][j]>=U[br[j]][j]-eps&&U[j][i]>=U[br[i]][i]-eps)ne.push([a[i],a[j]]);let v=U[i][j]+U[j][i];if(v>joint+eps){joint=v;jointProfiles=[]}if(Math.abs(v-joint)<eps)jointProfiles.push([a[i],a[j]])}return {actions:a,payoffs:U,br:br.map(i=>a[i]),ne,joint,jointProfiles}};
 const A=[20,25,30,35,40],B=[10,15,20,25,30,35,40],UA=stage(A,12,0),UB=stage(B,0,100);
 const games={free:enumerate(A,stage(A,0,0)),charge:enumerate(A,UA),congestion:enumerate(B,UB)};
 const cycle=(map,start)=>{let seen=new Map,seq=[],s=start;while(!seen.has(s)){seen.set(s,seq.length);seq.push(s);s=map(s)}return {path:seq,cycle:seq.slice(seen.get(s))}};
 const summary={seed,parameters:{K,q,M,A,B,reportCharge:12,overflowCharge:100,alphaOwner:.025,referenceSD:5,fine:600}},tables={};
 const assert=(x,m)=>{if(!x)throw Error(m)};
 if(experiment===0||experiment===64){
 const nB=B.length,brB=Array.from({length:nB},(_,j)=>argmax(UB.map(r=>r[j])));
 const sync=s=>brB[s%nB]*nB+brB[Math.floor(s/nB)],async=s=>{let i=brB[s%nB];return i*nB+brB[i]};
 const brRows=[];for(let s=0;s<nB*nB;s++)for(let [name,map] of [["simultaneous",sync],["sequential",async]]){let c=cycle(map,s);brRows.push({method:name,initial_i:B[Math.floor(s/nB)],initial_j:B[s%nB],period:c.cycle.length,transient:c.path.length-c.cycle.length,cycle:c.cycle.map(v=>[B[Math.floor(v/nB)],B[v%nB]].join(":")).join("|")})}
 const brSummary=Object.fromEntries(["simultaneous","sequential"].map(m=>{let r=brRows.filter(x=>x.method===m);return [m,{fixed:r.filter(x=>x.period===1).length,cycling:r.filter(x=>x.period>1).length,maxPeriod:max(r.map(x=>x.period))}]}));
 assert(games.charge.ne.length===1&&games.charge.ne[0][0]===30&&games.charge.ne[0][1]===30,"charge NE");
 assert(games.congestion.ne.length===3,"congestion NE");assert(cycle(sync,2*nB+2).cycle.length===2,"cycle");
 Object.assign(summary,{games,brSummary});tables.best_response=brRows;
 }
 if(experiment===0||experiment===65){
 // Exact/censored feedback under two stationary distributions over rival requests 10 and 20.
 const obs=(l,s)=>l+s>K?s:-1;
 const H=[[.9,.1],[.1,.9]],R=[10,20],bPrior=.95,train=2000,learnRows=[];
 const eu=(l,p)=>{let j=B.indexOf(l);return (1-p)*UB[j][B.indexOf(10)]+p*UB[j][B.indexOf(20)]};
 const trueOpt=max(B.map(l=>eu(l,.1)));
 for(let explore of [0,.02,.1])for(let rep=0;rep<N;rep++){
   let random=rng(seed+rep*1009),b=bPrior,reg=0,tail=0,inform=0,first=null;
   for(let t=0;t<train;t++){
     let p=.1+.8*b,l=B[argmax(B.map(a=>eu(a,p)))];let e=random(),draw=random(),s=random()<.9?10:20;if(e<explore)l=B[Math.floor(draw*B.length)];
     let y=obs(l,s),L=H.map(h=>h.reduce((sum,v,j)=>sum+(obs(l,R[j])===y?v:0),0));if(Math.abs(L[0]-L[1])>eps)inform++;
     let a=b*L[1],d=(1-b)*L[0]+a;b=a/d; if(b<.05&&first===null)first=t+1;
     let gap=trueOpt-eu(l,.1);reg+=gap;if(t>=train-200)tail+=gap;
   }
   let final=B[argmax(B.map(l=>eu(l,.1+.8*b)))];learnRows.push({exploration:explore,seed:rep,posterior_wrong:b,informative:inform,first_correct:first??-1,mean_regret:reg/train,last200_regret:tail/200,final_action:final,final_policy_regret:trueOpt-eu(final,.1)});
 }
 const learnSummary=[0,.02,.1].map(e=>{let r=learnRows.filter(x=>x.exploration===e);return {exploration:e,runs:r.length,correct:r.filter(x=>x.posterior_wrong<.05).length,meanWrong:avg(r.map(x=>x.posterior_wrong)),meanInformative:avg(r.map(x=>x.informative)),meanRegret:avg(r.map(x=>x.mean_regret)),tailRegret:avg(r.map(x=>x.last200_regret)),finalPolicyRegret:avg(r.map(x=>x.final_policy_regret))}});
 assert(learnSummary[0].meanInformative===0&&Math.abs(learnSummary[0].meanWrong-.95)<1e-9,"censoring");
 summary.learning={trueOpt,summary:learnSummary};tables.censored_learning=learnRows;
 }
 if(experiment===0){
 // Independent tabular learning, exact finite repeated-game deviation diagnostic.
 const n=A.length,states=n*n,neValue=UA[2][2],qRows=[];
 function assess(pol,discount){
   const nxt=s=>pol[0][s]*n+pol[1][s],c=cycle(nxt,0),realized=c.cycle.map(s=>nxt(s));
   const earn=i=>realized.map(s=>i===0?UA[Math.floor(s/n)][s%n]:UA[s%n][Math.floor(s/n)]);
   let means=[avg(earn(0)),avg(earn(1))],gap=0;
   // Value under frozen policy and best unilateral Markov response, using full public previous profile.
   for(let i=0;i<2;i++){
     let v=new Float64Array(states),w=new Float64Array(states);
     for(let it=0;it<700;it++){let vv=new Float64Array(states),ww=new Float64Array(states),err=0;for(let s=0;s<states;s++){let a=pol[i][s],o=pol[1-i][s],ns=i===0?a*n+o:o*n+a;vv[s]=UA[a][o]+discount*v[ns];let best=-Infinity;for(let j=0;j<n;j++){let ns2=i===0?j*n+o:o*n+j;best=Math.max(best,UA[j][o]+discount*w[ns2])}ww[s]=best;err=Math.max(err,Math.abs(vv[s]-v[s]),Math.abs(ww[s]-w[s]));}v=vv;w=ww;if(err<1e-8)break}
     for(let s of c.cycle)gap=Math.max(gap,(1-discount)*(w[s]-v[s]));
   }
   let neStates=realized.filter(s=>Math.floor(s/n)===2&&s%n===2).length;
   let robust=0;for(let s=0;s<states;s++){let cc=cycle(nxt,s);if(cc.cycle.every(v=>{let j=nxt(v);return j===2*n+2}))robust++}
   return {period:c.cycle.length,mean_i:means[0],mean_j:means[1],joint:means[0]+means[1],ne_fraction:neStates/realized.length,discounted_gap:gap,both_above_ne:means.every(v=>v>neValue+eps),joint_above_ne:means[0]+means[1]>2*neValue+eps,ne_basin:robust/states,cycle:realized.map(s=>A[Math.floor(s/n)]+":"+A[s%n]).join("|")};
 }
 function qlearn(rep,memory,discount,steps){
   let random=rng(seed+rep*1009+71011),Q=[new Float64Array(states*n),new Float64Array(states*n)],state=0;
   function greedy(i,s){let a=0;for(let j=1;j<n;j++)if(Q[i][s*n+j]>Q[i][s*n+a]+1e-12)a=j;return a}
   for(let t=0;t<steps;t++){
     let st=memory?state:0,e=.02+.98*Math.exp(-t/(steps/5)),a=random()<e?Math.floor(random()*n):greedy(0,st),b=random()<e?Math.floor(random()*n):greedy(1,st),ns=a*n+b,nt=memory?ns:0;
     let va=UA[a][b]/1000+discount*Q[0][nt*n+greedy(0,nt)],vb=UA[b][a]/1000+discount*Q[1][nt*n+greedy(1,nt)];
     Q[0][st*n+a]+=.10*(va-Q[0][st*n+a]);Q[1][st*n+b]+=.10*(vb-Q[1][st*n+b]);state=ns;
   }
   let p=[0,1].map(i=>Array.from({length:states},(_,s)=>greedy(i,memory?s:0)));
   return assess(p,discount);
 }
 const configs=[{name:"memoryless",memory:false,discount:.95,steps:50000,runs:N},{name:"memory_one_myopic",memory:true,discount:0,steps:50000,runs:N},{name:"memory_one",memory:true,discount:.95,steps:50000,runs:N},{name:"memory_one_long",memory:true,discount:.95,steps:200000,runs:Math.min(50,N)}];
 for(let cfg of configs)for(let rep=0;rep<cfg.runs;rep++)qRows.push({method:cfg.name,seed:rep,steps:cfg.steps,discount:cfg.discount,...qlearn(rep,cfg.memory,cfg.discount,cfg.steps)});
 const qSummary=configs.map(cfg=>{let r=qRows.filter(x=>x.method===cfg.name);return {method:cfg.name,runs:r.length,steps:cfg.steps,fixed:r.filter(x=>x.period===1).length,cycling:r.filter(x=>x.period>1).length,ne:r.filter(x=>x.ne_fraction===1).length,bothAbove:r.filter(x=>x.both_above_ne).length,jointAbove:r.filter(x=>x.joint_above_ne).length,bothAboveAndGapBelow1:r.filter(x=>x.both_above_ne&&x.discounted_gap<=1).length,meanJoint:avg(r.map(x=>x.joint)),meanGap:avg(r.map(x=>x.discounted_gap)),meanNEBasin:avg(r.map(x=>x.ne_basin)),maxPeriod:max(r.map(x=>x.period))}});
 summary.qLearning={nashPerOwner:neValue,jointOptimum:games.charge.joint,summary:qSummary};tables.repeated_learning=qRows;
 }
 if(experiment===0||experiment===67){
 // Two-hour monitoring ablation. Four reporting profiles, no report surcharge. Exact expected settlement and sampled audit rewards.
 const P=[[20,20],[20,30],[30,20],[30,30]],F=600,monRows=[],monMatrices={};
 for(let mode of ["both_hours","missing_hour"]){
   function metrics(a,b){let l=P[a],s=P[b],g=l.reduce((v,li,t)=>v+exactGain(li,s[t]),0),gross=l.reduce((v,li,t)=>v+M*output(li,s[t]),0),u=l.map(li=>li-q),beta=Phi((mode==="both_hours"?(u[0]+u[1])/(5*Math.sqrt(2)):u[0]/5)-z);return {gain:g,gross,beta,net:gross-(a===0?0:beta*(g+F)),unrecovered:(1-beta)*g}}
   const U=P.map((_,i)=>P.map((_,j)=>metrics(i,j).net));
   const en=enumerate([0,1,2,3],U);
   let maxExcess=-Infinity;for(let i=1;i<4;i++)for(let j=0;j<4;j++)maxExcess=Math.max(maxExcess,U[i][j]-U[0][j]);
   monMatrices[mode]={profiles:P,...en,maxViolationUtility:maxExcess};
   for(let rep=0;rep<N;rep++){
      let random=rng(seed+rep*1009+5521),Q=[new Float64Array(4),new Float64Array(4)],cnt=[new Float64Array(4),new Float64Array(4)],steps=30000;
      for(let t=0;t<steps;t++){let e=.03+.97*Math.exp(-t/(steps/5)),a=random()<e?Math.floor(random()*4):argmax(Q[0]),b=random()<e?Math.floor(random()*4):argmax(Q[1]);let ma=metrics(a,b),mb=metrics(b,a),ra=ma.gross-(random()<ma.beta&&a!==0?ma.gain+F:0),rb=mb.gross-(random()<mb.beta&&b!==0?mb.gain+F:0);cnt[0][a]++;cnt[1][b]++;let lr0=1/Math.pow(cnt[0][a],.65),lr1=1/Math.pow(cnt[1][b],.65);Q[0][a]+=lr0*(ra-Q[0][a]);Q[1][b]+=lr1*(rb-Q[1][b]);}
      let a=argmax(Q[0]),b=argmax(Q[1]),ma=metrics(a,b),mb=metrics(b,a);monRows.push({mode,seed:rep,profile_i:a,profile_j:b,truthful_owners:+(a===0)+ +(b===0),second_hour_overstaters:+(P[a][1]>q)+ +(P[b][1]>q),mean_alarm:(ma.beta+mb.beta)/2,raw_gain:ma.gain+mb.gain,unrecovered:ma.unrecovered+mb.unrecovered,gap:Math.max(max(U.map(r=>r[b]))-U[a][b],max(U.map(r=>r[a]))-U[b][a])});
   }
 }
 const monSummary=["both_hours","missing_hour"].map(mode=>{let r=monRows.filter(x=>x.mode===mode);return {mode,runs:r.length,bothTruth:r.filter(x=>x.truthful_owners===2).length,bothSecond:r.filter(x=>x.second_hour_overstaters===2).length,meanRawGain:avg(r.map(x=>x.raw_gain)),meanUnrecovered:avg(r.map(x=>x.unrecovered)),meanAlarm:avg(r.map(x=>x.mean_alarm)),meanGap:avg(r.map(x=>x.gap))}});
 // Discrete one-hour robust fixed fine across rival reports, compared with continuous envelope.
 const req=[];for(let s of A)for(let l of A.slice(1)){let g=exactGain(l,s),b=Phi((l-q)/5-z);req.push({report:l,rival:s,required:g*(1/b-1)})}
 const fineGrid=req.reduce((a,b)=>b.required>a.required?b:a),env=18.75*5*6.43259093182;
 assert(monMatrices.both_hours.maxViolationUtility<0&&monMatrices.missing_hour.maxViolationUtility>0,"screen ablation");
 assert(fineGrid.required<=env,"envelope");
 summary.monitor={matrices:monMatrices,summary:monSummary};summary.fine={discrete:fineGrid,continuousEnvelope:env};tables.monitor_learning=monRows;
 }
 if(experiment===0)summary.checks=6;
 return {summary,tables};
}
module.exports={run};
if(require.main===module){
const fs=require('node:fs'),path=require('node:path');
const out=process.argv[2]||path.join(__dirname,'..','..','results','multi-generator');fs.mkdirSync(out,{recursive:true});
const {summary,tables}=run();fs.writeFileSync(path.join(out,'summary.json'),JSON.stringify(summary,null,2)+'\n');for(const [name,rows] of Object.entries(tables)){const keys=Object.keys(rows[0]);fs.writeFileSync(path.join(out,name.replaceAll('_','-')+'.csv'),keys.join(',')+'\n'+rows.map(r=>keys.map(k=>r[k]).join(',')).join('\n')+'\n');}console.log(JSON.stringify(summary,null,2));
}
