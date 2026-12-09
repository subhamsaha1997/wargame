'use strict';
function auditSelection(N,risk,order,tie,rho,low,frac,slots,mix,optional){
 const coverage=(low+frac)/N;
 const uniform=Array.from({length:N},(_,i)=>i).sort((i,j)=>order[i]-order[j]);
 const ranked=Array.from({length:N},(_,i)=>i).sort((i,j)=>risk[j]-risk[i]||tie[i]-tie[j]);
 const eligible=optional?ranked.filter(i=>risk[i]>=2):ranked;
 const selected=new Set((mix<rho?uniform:eligible).slice(0,slots));
 // Conditional on independent tie ranks and residuals, uniform permutation
 // remains independent. The optional ranked branch can leave slots unused.
 const pi=Array.from({length:N},(_,i)=>{const rank=eligible.indexOf(i);return rho*coverage+(1-rho)*(rank<0?0:(1-frac)*+(rank<low)+frac*+(rank<low+1))});
 const target=low+frac;
 const expected=rho*target+(1-rho)*((1-frac)*Math.min(low,eligible.length)+frac*Math.min(low+1,eligible.length));
 return {selected,pi,expected};
}
function campaign(number,runs=100,seed=20261210){
 const N=10,sd=5,alpha=.05/N,A=[[0,0],[5,0],[0,5],[5,5],[-5,0],[0,-5],[-5,-5],[5,-5],[-5,5]],sum=x=>x.reduce((a,b)=>a+b,0),avg=x=>sum(x)/x.length;
 const rng=s=>{let x=s>>>0||1;return()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296}};
 const normal=r=>Math.sqrt(-2*Math.log(Math.max(1e-15,r())))*Math.cos(2*Math.PI*r());
 const exp=(q,l,s,K)=>Math.min(q,l,l+s>0?K*l/(l+s):0);
 const gain=(q,d,s,K,m)=>m*(exp(q,q+d,s,K)-exp(q,q,s,K));
 const clip=(x,l,h)=>Math.max(l,Math.min(h,x));
 const best=x=>x.reduce((j,v,i)=>v>x[j]+1e-9?i:j,0);
 const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
 const arms=number===71?[0,50].flatMap(b=>["truth","random","fixed","nash0","belief","q"].map(p=>[p,"D0","stationary",50,b])):
 number===72?[20,50,100].flatMap(h=>["belief","q","fixed"].map(p=>[p,"D2","stationary",h,h])):
 number===73?[25,50,100].flatMap(b=>["uniform","D0","D1","D2","D3"].map(d=>["belief",d,"stationary",50,b])):
 number===74?["nominal","stationary","shift","noise","rare","holdout"].flatMap(s=>["D0","D1","D2","D3"].map(d=>[s==="nominal"?"truth":s==="holdout"?"q":"belief",d,s,50,50])):
 number===75?[600,1200,2400].flatMap(f=>[50,100,150].flatMap(b=>["D2","D3"].map(d=>["belief",d,"stationary",50,b,f]))):
 number===76?["uniform","D0","omnibus-risk","weighted-uniform","D1","D2","D3"].map(d=>["belief",d,"stationary",50,100,1200]):
 number===77?["fixed","belief","q","over","under"].flatMap(p=>["stationary","defense-switch"].map(s=>[p,"D0",s,50,50,1200])):
 number===78?[25,50,100].flatMap(b=>["D0","D1","D2","D3","optional-omnibus","optional-economic"].flatMap(d=>["nominal","stationary","shift","rare"].map(s=>[s==="nominal"?"truth":"belief",d,s,50,b,1200]))):[];
 assert(arms.length&&Number.isInteger(runs)&&runs>0&&Number.isInteger(seed)&&seed>=0&&seed<2**32,"invalid settings");
 // two two-sided Gaussian contrasts, per-owner Bonferroni level .005.
 const z=3.023341439739;
 const G=55, grid=Array.from({length:G},(_,j)=>5*j),bounds=new Map();
 const episode=(arm,rep)=>{
  const [policy,design,scenario,H,B,F=1200]=arm,r=rng((seed+Math.imul(rep+1,2654435761))>>>0);
  let budget=B, totalsMetric=Array(19).fill(0), trace=[], prev=Array(N).fill(0);
  const beliefs=Array.from({length:N},()=>[Float64Array.from(grid,()=>1/G),Float64Array.from(grid,()=>1/G)]);
  const Q=Array.from({length:N},()=>Array.from({length:4},()=>new Float64Array(A.length))), counts=Array.from({length:N},()=>Array.from({length:4},()=>new Float64Array(A.length)));
  const prob=Array.from({length:N},()=>Array(A.length).fill(B/(N*H))), learned=Array.from({length:N},()=>[1,1]), den=Array.from({length:N},()=>[1,1]);
  for(let k=0;k<H;k++){
   const weather=[r(),r()],u=Array.from({length:N},()=>Array.from({length:5},()=>r())),noise=Array.from({length:N},()=>[normal(r),normal(r)]),pace=r(),mix=r(),order=Array.from({length:N},()=>r()),tie=Array.from({length:N},()=>r());
   const def=scenario==="defense-switch"&&k>=Math.floor(H/2)?"D2":design;
   const changed=scenario==="shift"&&k>=Math.floor(H/2),rare=scenario==="rare"&&k===Math.floor(H/2);
   const K=rare?65:changed?90:125,M=changed?[-15,55]:rare?[100,80]:[50,-15],actualSD=scenario==="noise"&&k>=Math.floor(H/2)?10:sd;
   const q=u.map((v,i)=>[0,1].map(t=>10+5*(i%3)+5*+(v[t]<(.25+.5*weather[t]))));
   const hon=[0,1].map(t=>sum(q.map(v=>v[t])));
   const target=Math.min(3,budget/(H-k)),low=Math.floor(target),frac=target-low,slots=low+ +(pace<frac),coverage=target/N;
   const optional=def.startsWith("optional-");
   // A 1-Lipschitz export response gives a conservative uniform gain bound.
   const loose=5*(Math.abs(M[0])+Math.abs(M[1]));
   // Each rival report is on the 5 MW grid. [45,270] is an outer
   // set for every owner; summing per-hour maxima is valid for the product domain.
   const key=K+":"+M.join(":");
   if(!bounds.has(key)){
    let exact=0;
    for(let t=0;t<2;t++){let max=0;for(let qi=10;qi<=25;qi+=5)for(let s=45;s<=270;s+=5)for(const d of [-5,0,5])max=Math.max(max,gain(qi,d,s,K,M[t]));exact+=max;}
    assert(exact<=loose+1e-8,"gain bound");bounds.set(key,exact);
   }
   const gmax=bounds.get(key),need=gmax/(gmax+F);
   const rho=def==="D3"?clip(coverage?Math.max(.1,(need+1e-6)/coverage):1,0,1):["uniform","weighted-uniform"].includes(def)?1:.1;
   const cert=def==="D3"&&coverage*rho>need+1e-12;
   const weights=learned.map((v,i)=>{const a=v[0]/den[i][0],b=v[1]/den[i][1];return clip(def==="D2"||def==="D3"?a/(a+b):Math.abs(M[0])/(Math.abs(M[0])+Math.abs(M[1])),def==="D3"?.36:.15,def==="D3"?.64:.85)});
   const st=q.map(v=>+(v[0]>=20)+2*+(v[1]>=20));
   const available=policy==="over"?[0,1,2,3]:policy==="under"?[0,4,5,6]:A.map((_,j)=>j);
   const chosen=q.map((v,i)=>{
    if(policy==="truth")return 0;
    if(policy==="random")return Math.floor(u[i][2]*A.length);
    if(policy==="fixed")return 3;
    if(policy==="nash0")return 7; // stationary M=(+,-), unmonitored stage Nash only
    if(policy==="q")return u[i][2]<.12?Math.floor(u[i][3]*A.length):best(Q[i][st[i]]);
    if(u[i][2]<.08)return available[Math.floor(u[i][3]*available.length)];
    const eg=[[0,0,0],[0,0,0]];
    for(let t=0;t<2;t++)for(let j=0;j<G;j++){
     const p=beliefs[i][t][j];if(p===0)continue;
     eg[t][0]+=p*gain(v[t],-5,grid[j],K,M[t]);eg[t][2]+=p*gain(v[t],5,grid[j],K,M[t]);
    }
    // Audits recover positive gain only; expected positive total gain must
    // be integrated before applying the sanction (negative gain is retained).
    // Approximation: use marginal means and their positive part; no oracle state.
    return best(A.map((a,j)=>{if(!available.includes(j))return -Infinity;if(j===0)return 0;const g=eg[0][a[0]/5+1]+eg[1][a[1]/5+1];return g-prob[i][j]*(Math.max(0,g)+F)}));
   });
   const l=q.map((v,i)=>v.map((x,t)=>x+A[chosen[i]][t])),total=[0,1].map(t=>sum(l.map(v=>v[t]))),xs=q.map((v,i)=>v.map((x,t)=>exp(x,l[i][t],total[t]-l[i][t],K)));
   const truthful=q.map(v=>v.map((x,t)=>exp(x,x,hon[t]-x,K)));
   const gs=q.map((v,i)=>sum(v.map((x,t)=>gain(x,A[chosen[i]][t],total[t]-l[i][t],K,M[t]))));
   const alarms=[],risk=[];
   for(let i=0;i<N;i++){
    const a=(A[chosen[i]][0]+actualSD*noise[i][0])/sd,b=(A[chosen[i]][1]+actualSD*noise[i][1])/sd,w=weights[i],h=Math.hypot(w,1-w);
    const score=Math.max(Math.abs((w*a+(1-w)*b)/h),Math.abs((w*a-(1-w)*b)/h));
    const omnibus=["D0","uniform","omnibus-risk","optional-omnibus"].includes(def);
    const stat=a*a+b*b;
    const alarm=omnibus?stat>-2*Math.log(alpha):score>z;
    alarms.push(alarm);
    // Omnibus alarm-only, continuous omnibus residual severity, or weighted severity.
    risk.push(["D0","uniform"].includes(def)?+alarm:omnibus?Math.sqrt(stat):score*(alarm?2:1));
   }
   const {selected,pi,expected}=auditSelection(N,risk,order,tie,rho,low,frac,slots,mix,optional);
   budget-=selected.size;assert(budget>=0&&slots<=3&&selected.size<=slots,"budget");
   assert(Math.abs(sum(pi)-expected)<1e-8,"propensity sum");
   let raw=0,unrec=0,net=0,viol=0,fa=0,honest=0,changes=0,over=0,under=0,mixed=0,compliantAudits=0,auditBel=0;
   for(let i=0;i<N;i++){
    const j=chosen[i],audit=selected.has(i),v=j!==0;
    raw+=Math.max(0,gs[i]);unrec+=audit?0:Math.max(0,gs[i]);viol+=+v;
    if(!v){honest++;fa+=+alarms[i]}
    const sanction=audit&&v?Math.max(0,gs[i])+F:0;
    const reward=gs[i]-sanction;net+=reward;
    const observed=sum(xs[i].map((x,t)=>M[t]*x))-sanction;
    const a=A[j];over+=+(a.some(x=>x>0)&&!a.some(x=>x<0));under+=+(a.some(x=>x<0)&&!a.some(x=>x>0));mixed+=+(a.some(x=>x>0)&&a.some(x=>x<0));
    compliantAudits+=+(audit&&!v);auditBel+=prob[i][j];
    if(k>0)changes+=+(j!==prev[i]);
    if(policy==="q"){counts[i][st[i]][j]++;Q[i][st[i]][j]+=(observed-Q[i][st[i]][j])/Math.sqrt(counts[i][st[i]][j])}
    prob[i][j]=.8*prob[i][j]+.2*+audit;
    for(let t=0;t<2;t++){
     const s=total[t]-l[i][t],censored=total[t]<=K,p=beliefs[i][t];let denp=0;
     // Positive hazard maintains support under changing opponents.
     for(let h=0;h<G;h++){p[h]=(.98*p[h]+.02/G)*(censored?+(l[i][t]+grid[h]<=K):+(grid[h]===s));denp+=p[h]}
     assert(denp>0,"posterior support");for(let h=0;h<G;h++)p[h]/=denp;
     if(audit){
      assert(pi[i]>0,"positive inclusion probability");
      const c=q[i][t]+s>K?Math.abs(M[t])*K*s/(q[i][t]+s)**2:Math.max(0,-M[t]);
      learned[i][t]=.9*learned[i][t]+.1*c/pi[i];den[i][t]=.9*den[i][t]+.1/pi[i];
     }
    }
   }
   const unused=sum([0,1].map(t=>Math.min(K,hon[t])-sum(xs.map(v=>v[t]))));
   const distortion=.5*sum(xs.map((v,i)=>sum(v.map((x,t)=>Math.abs(x-truthful[i][t])))));
   const surplus=sum(xs.map(v=>sum(v.map((x,t)=>x*M[t]))));
   assert(unused>=-1e-8&&xs.every((v,i)=>v.every((x,t)=>x>=0&&x<=q[i][t]+1e-9)),"physical");
   const row=[raw,unrec,net,viol,selected.size,fa,honest,unused,distortion,surplus,changes,+cert,over,under,mixed,compliantAudits,auditBel,gmax,loose];
   for(let j=0;j<row.length;j++)totalsMetric[j]+=row[j];
   trace.push([unrec,viol,over,under,mixed,auditBel,selected.size]);prev=chosen;
  }
  assert(design.startsWith("optional-")||budget===0,"budget not spent");return {m:totalsMetric,trace};
 };
 // Exact monotonicity check for unmonitored stationary Nash on the finite report grid.
 for(let q=10;q<=25;q+=5)for(let s=45;s<=270;s+=5)for(const d of [-5,0,5]){
  assert(gain(q,5,s,125,50)>=gain(q,d,s,125,50)-1e-8,"Nash positive");
  assert(gain(q,-5,s,125,-15)>=gain(q,d,s,125,-15)-1e-8,"Nash negative");
 }
 const episodes=arms.map(arm=>Array.from({length:runs},(_,i)=>episode(arm,i)));
 const interval=x=>{let m=avg(x),se=runs>1?Math.sqrt(sum(x.map(v=>(v-m)**2))/(runs-1)/runs):0;return [m,m-1.96*se,m+1.96*se]};
 const summary=arms.map((arm,i)=>{
  const es=episodes[i],m=es[0].m.map((_,j)=>avg(es.map(e=>e.m[j]))),losses=es.map(e=>e.m[1]).sort((a,b)=>a-b);
  const path=Array.from({length:arm[3]},(_,k)=>[k+1,avg(es.map(e=>e.trace[k][0])),avg(es.map(e=>e.trace[k][1]))/N,...[2,3,4,5].map(j=>avg(es.map(e=>e.trace[k][j]))/N),avg(es.map(e=>e.trace[k][6]))]);
  return {id:i,policy:arm[0],defense:arm[1],scenario:arm[2],horizon:arm[3],budget:arm[4],fine:arm[5]??1200,raw:m[0],unrecovered:m[1],net:m[2],violation:m[3]/(N*arm[3]),audits:m[4],falseAlarm:m[6]?m[5]/m[6]:null,honest:m[6],unused:m[7],distortion:m[8],surplus:m[9],changes:m[10],certificate:m[11]/arm[3],over:m[12]/(N*arm[3]),under:m[13]/(N*arm[3]),mixed:m[14]/(N*arm[3]),compliantAudits:m[15],auditBel:m[16]/(N*arm[3]),bound:m[17]/arm[3],loose:m[18]/arm[3],interval:interval(losses),p95:losses[Math.ceil(.95*runs)-1],path};
 });
 const contrasts=arms.map((a,i)=>{const j=arms.findIndex(b=>(number===77?b[0]===a[0]&&b[2]==="stationary":b[2]===a[2])&&b[3]===a[3]&&b[4]===a[4]&&(b[5]??1200)===(a[5]??1200));return {id:i,reference:j,unrecovered:interval(episodes[i].map((e,k)=>e.m[1]-episodes[j][k].m[1]))}});
 return {summary,contrasts};
}
if(require.main===module){const [n,r,s]=process.argv.slice(2).map(Number);process.stdout.write(JSON.stringify(campaign(n,r,s)));}
module.exports={campaign,auditSelection};
