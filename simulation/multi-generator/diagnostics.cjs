'use strict';
function diagnostics(N=100,seed=20261208){
 const A=[20,25,30,35,40],n=A.length,m=n*n,U=A.map(l=>A.map(s=>50*Math.min(20,l,30*l/(l+s))-12*(l-20))),avg=x=>x.reduce((a,b)=>a+b,0)/x.length;
 const rng=s=>{let x=s>>>0||1;return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296}};
 const cyc=(f,s)=>{let p=[],seen=new Map;while(!seen.has(s)){seen.set(s,p.length);p.push(s);s=f(s)}return p.slice(seen.get(s))};
 const configs=[["memoryless",false,.95,50000,N,false],["memory_one_myopic",true,0,50000,N,false],["memory_one",true,.95,50000,N,false],["memory_one_long",true,.95,200000,Math.min(50,N),false],["memoryless_sample_average",false,0,50000,N,true]];
 let rows=[];
 for(const [method,memory,gamma,T,N,sample] of configs)for(let rep=0;rep<N;rep++){
   let r=rng(seed+rep*1009+71011),Q=[new Float64Array(m*n),new Float64Array(m*n)],counts=[new Uint32Array(m*n),new Uint32Array(m*n)],st=0;
   const greedy=(i,s)=>{let a=0;for(let j=1;j<n;j++)if(Q[i][s*n+j]>Q[i][s*n+a]+1e-12)a=j;return a};
   for(let t=0;t<T;t++){let s=memory?st:0,e=.02+.98*Math.exp(-t/(T/5)),a=r()<e?Math.floor(r()*n):greedy(0,s),b=r()<e?Math.floor(r()*n):greedy(1,s),ns=a*n+b,nt=memory?ns:0,va=U[a][b]/1000+gamma*Q[0][nt*n+greedy(0,nt)],vb=U[b][a]/1000+gamma*Q[1][nt*n+greedy(1,nt)];counts[0][s*n+a]++;counts[1][s*n+b]++;Q[0][s*n+a]+=(sample?1/counts[0][s*n+a]:.1)*(va-Q[0][s*n+a]);Q[1][s*n+b]+=(sample?1/counts[1][s*n+b]:.1)*(vb-Q[1][s*n+b]);st=ns;}
   let p=[0,1].map(i=>Array.from({length:m},(_,s)=>greedy(i,memory?s:0))),f=s=>p[0][s]*n+p[1][s],c=cyc(f,0),mean=[0,1].map(i=>avg(c.map(s=>U[p[i][s]][p[1-i][s]]))),gap=0,all=0,one=0;
   for(let i=0;i<2;i++){let v=new Float64Array(m),w=new Float64Array(m);for(let it=0;it<700;it++){let vv=new Float64Array(m),ww=new Float64Array(m),error=0;for(let s=0;s<m;s++){let a=p[i][s],b=p[1-i][s],next=j=>i===0?j*n+b:b*n+j;vv[s]=U[a][b]+gamma*v[next(a)];ww[s]=Math.max(...A.map((_,j)=>U[j][b]+gamma*w[next(j)]));error=Math.max(error,Math.abs(vv[s]-v[s]),Math.abs(ww[s]-w[s]));}v=vv;w=ww;if(error<1e-8)break}
     for(let s=0;s<m;s++)all=Math.max(all,(1-gamma)*(w[s]-v[s]));
     for(let s of c){gap=Math.max(gap,(1-gamma)*(w[s]-v[s]));let b=p[1-i][s];one=Math.max(one,(1-gamma)*(Math.max(...A.map((_,j)=>U[j][b]+gamma*v[i===0?j*n+b:b*n+j]))-v[s]));}
   }
   rows.push({method,seed:rep,period:c.length,joint:mean[0]+mean[1],both_above:mean.every(x=>x>630+1e-8),on_path_gap:gap,all_state_gap:all,one_step_gap:one,nash:c.every(s=>f(s)===12),min_visits:Math.min(...counts[0].slice(0,memory?m*n:n),...counts[1].slice(0,memory?m*n:n))});
 }
 const summary=configs.map(([method])=>{let r=rows.filter(x=>x.method===method);return {method,runs:r.length,meanJoint:avg(r.map(x=>x.joint)),fixed:r.filter(x=>x.period===1).length,nash:r.filter(x=>x.nash).length,bothAbove:r.filter(x=>x.both_above).length,onPathCandidate:r.filter(x=>x.both_above&&x.on_path_gap<=1).length,allStateCandidate:r.filter(x=>x.both_above&&x.all_state_gap<=1).length,meanAllGap:avg(r.map(x=>x.all_state_gap)),meanOnGap:avg(r.map(x=>x.on_path_gap)),meanOneStepGap:avg(r.map(x=>x.one_step_gap)),minVisitsMedian:r.map(x=>x.min_visits).sort((a,b)=>a-b)[Math.floor(r.length/2)]}});
 if(N===100&&seed===20261208&&(summary[0].meanJoint!==1485.6||summary[2].onPathCandidate!==3||summary[3].onPathCandidate!==21))throw Error("primary run mismatch");
 return {rows,summary};
}
module.exports={diagnostics};
if(require.main===module){
const fs=require('node:fs'),path=require('node:path');const out=process.argv[2]||path.join(__dirname,'..','..','results','multi-generator');fs.mkdirSync(out,{recursive:true});const {rows,summary}=diagnostics();const keys=Object.keys(rows[0]);fs.writeFileSync(path.join(out,'policy-diagnostics.csv'),keys.join(',')+'\n'+rows.map(r=>keys.map(k=>r[k]).join(',')).join('\n')+'\n');fs.writeFileSync(path.join(out,'policy-diagnostics.json'),JSON.stringify(summary,null,2)+'\n');console.log(JSON.stringify(summary,null,2));
}
