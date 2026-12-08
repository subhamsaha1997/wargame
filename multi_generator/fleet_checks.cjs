'use strict';
const {campaign,auditSelection}=require('./fleet.cjs');
let state=42;const rng=()=>{state^=state<<13;state^=state>>>17;state^=state<<5;return(state>>>0)/4294967296};
const N=10, M=50000;
for(const optional of [false,true]){
 const actual=Array(N).fill(0),expected=Array(N).fill(0);
 for(let k=0;k<M;k++){
  const rho=.37,low=1,frac=.6,slots=low+ +(rng()<frac),mix=rng(),order=Array.from({length:N},()=>rng()),tie=Array.from({length:N},()=>rng());
  const x=auditSelection(N,[3,3,3,1,1,0,0,0,0,0],order,tie,rho,low,frac,slots,mix,optional);
  if(x.selected.size>slots)throw Error('quota');
  for(let i=0;i<N;i++){actual[i]+=+x.selected.has(i);expected[i]+=x.pi[i]}
 }
 const error=Math.max(...actual.map((v,i)=>Math.abs(v-expected[i])/M));
 if(error>.012)throw Error('propensity '+error);
 console.log('maximum conditional propensity error',optional,error);
}
for(let n=71;n<=78;n++){
 const a=campaign(n,1,42),b=campaign(n,1,42);
 if(JSON.stringify(a)!==JSON.stringify(b))throw Error('non-reproducible '+n);
 for(const r of a.summary){
  if(r.audits>r.budget||r.unrecovered>r.raw+1e-8||r.unused< -1e-8)throw Error('metric invariant');
  if(Math.abs(r.over+r.under+r.mixed-r.violation)>1e-10)throw Error('violation partition');
 }
}
