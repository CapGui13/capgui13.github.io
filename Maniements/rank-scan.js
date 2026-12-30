/* Exact, read-only acceleration using previously certified suit curves.
 * No new probability is estimated. A single missing signature falls back to
 * the existing isolated Python worker. The compressed proof archive is lazy. */
(()=>{
 'use strict';
 const RANKS=['A','R','D','V','10','9','8','7','6','5','4','3','2'];
 const DEN=10400600, HASH='1f9ad171fefaea403a366e3d64ce4dc9cff65e9c2b0c8fd88d464889cb9bf200';
 const digest=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');
 let proofPromise;
 function proofs(){
  if(!proofPromise)proofPromise=(async()=>{
   if(typeof DecompressionStream!=='function'||!globalThis.crypto?.subtle)return null;
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),3500);
   try{
    const response=await fetch(new URL('rank-scan-v3.bin',document.baseURI),{signal:controller.signal});if(!response.ok)return null;
    const data=await response.arrayBuffer();if(data.byteLength!==416553||await digest(data)!==HASH)return null;
    const decoded=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
    if(decoded.version!=='rank-proof-scan-v3'||decoded.denominator!==DEN||!decoded.curves||typeof decoded.curves!=='object')return null;
    return decoded.curves;
   }catch(_){return null;}finally{clearTimeout(timer);}
  })().then(db=>{if(!db)proofPromise=null;return db;});
  return proofPromise;
 }
 function signature(a,b){
  const encode=(x,y)=>{let out='',n=0,s=0;for(const r of RANKS){if(x.has(r))n++;else if(y.has(r))s++;else{if(n||s)out+=n.toString(16)+s.toString(16);out+='z';n=s=0;}}if(n||s)out+=n.toString(16)+s.toString(16);return out;};
  const x=encode(a,b),y=encode(b,a);return x<y?x:y;
 }
 function choose(xs,k,start=0,prefix=[]){if(!k)return [prefix];let out=[];for(let i=start;i<=xs.length-k;i++)out.push(...choose(xs,k-1,i+1,[...prefix,xs[i]]));return out;}
 const french=cards=>RANKS.filter(r=>cards.has(r)).join('')||'-';
 function compare(a,b,db){
  if(!db||!a||!b||a.error||b.error||!Number.isInteger(a.xs)||!Number.isInteger(b.xs)||a.xs<0||b.xs<0)return null;
  const top=new Set(a.cards),bottom=new Set(b.cards);if(top.size!==a.cards.length||bottom.size!==b.cards.length||[...top].some(x=>bottom.has(x)||!RANKS.includes(x))||[...bottom].some(x=>!RANKS.includes(x)))return null;
  const free=RANKS.slice(7).filter(r=>!top.has(r)&&!bottom.has(r));if(a.xs+b.xs>free.length)return null;
  const M=Math.max(top.size+a.xs,bottom.size+b.xs);if(!M||!a.xs&&!b.xs)return null;
  const records=[],keys=new Set();
  const valid=row=>Array.isArray(row)&&row.length===M&&!row.some((v,i)=>!Number.isInteger(v)||v<0||v>DEN||i&&v>row[i-1]);
  const lookup=(x,y)=>{const key=signature(x,y);let row=db[key];
   // Exactly the same simple deterministic cases as trivial_value in Python.
   if(!row){const known=new Set([...x,...y]),count=known.size;if(count===1||RANKS.slice(0,count).every(r=>known.has(r))){const value=RANKS.slice(0,count).every(r=>known.has(r))?M:0;row=Array.from({length:M},(_,i)=>i<value?DEN:0);}}
   return valid(row)?row:null;
  };
  // Dominance certificate: moving an allied card past an opposing rank can
  // only improve the camp winning a trick. Relabel the opposing allocations
  // bijectively and replay the same public policy. Allied-only crossings do
  // not affect the winning camp or usable entries. Thus the lowest and
  // highest possible set of unspecified cards bound EVERY realization.
  // Only an exactly identical lower/upper vector proves an invariant curve.
  const count=a.xs+b.xs,edge=cards=>lookup(new Set([...top,...cards.slice(0,a.xs)]),new Set([...bottom,...cards.slice(a.xs)]));
  const low=edge(free.slice(-count)),high=edge(free.slice(0,count));
  let invariant=low&&high&&low.every((v,i)=>v===high[i])?low:null;
  // When specific spots are already filled, a proved invariant of the
  // encompassing high-card/length family remains valid for every subset.
  if(!invariant&&free.length<6){
   const hi=RANKS.slice(0,7),spots=RANKS.slice(7),ht=new Set([...top].filter(r=>hi.includes(r))),hb=new Set([...bottom].filter(r=>hi.includes(r))),nt=top.size-ht.size+a.xs,nb=bottom.size-hb.size+b.xs;
   const edgeAll=cards=>lookup(new Set([...ht,...cards.slice(0,nt)]),new Set([...hb,...cards.slice(nt)]));
   const broadLow=edgeAll(spots.slice(-(nt+nb))),broadHigh=edgeAll(spots.slice(0,nt+nb));
   if(broadLow&&broadHigh&&broadLow.every((v,i)=>v===broadHigh[i]))invariant=broadLow;
  }
  for(const aa of choose(free,a.xs))for(const bb of choose(free.filter(r=>!aa.includes(r)),b.xs)){
   const x=new Set([...top,...aa]),y=new Set([...bottom,...bb]),key=signature(x,y),witness=lookup(x,y);
   // Any actual proof discrepancy invalidates the shortcut; do not mask it.
   if(invariant&&witness&&witness.some((v,i)=>v!==invariant[i]))return null;
   const row=witness||invariant;if(!row)return null;
   keys.add(key);records.push({x,y,row});
  }
  if(!records.length)return null;
  const total=records.length,pct=v=>v*100/DEN,curve=[],examples=[],effects=[];
  for(let i=0;i<M;i++){
   let lo=records[0],hi=records[0];for(const r of records){if(r.row[i]<lo.row[i])lo=r;if(r.row[i]>hi.row[i])hi=r;}
   curve.push([pct(lo.row[i]),pct(hi.row[i])]);examples.push([[french(lo.x),french(lo.y)],[french(hi.x),french(hi.y)]]);
  }
  for(const rank of RANKS.slice(7)){
   const targets=[];for(let i=0;i<M;i++){
    if(curve[i][0]===curve[i][1])continue;
    const buckets=[[],[],[]];for(const r of records)buckets[r.x.has(rank)?0:r.y.has(rank)?1:2].push(r.row[i]);
    const ranges=buckets.map(v=>v.length?{range:[Math.min(...v),Math.max(...v)],count:v.length}:null);
    if(new Set(ranges.filter(Boolean).map(v=>v.range.join('/'))).size>1)targets.push({target:i+1,locations:ranges.map(v=>v?{range:v.range.map(pct),count:v.count}:null)});
   }if(targets.length)effects.push({rank,targets});
  }
  return {curve,curve_counts:Array(M).fill(total),curve_examples:examples,total,tested:total,equivalence_groups:keys.size,rank_effects:effects,mean:null,mean_count:0,complete:false,invariant:!!invariant,proof_method:invariant?'equal-extremes':'all-curves'};
 }
 window.rankScanExact=compare;
 window.rankScanSignature=signature;
 window.fastRankScan=async(a,b,{signal}={})=>{
  try{if(signal?.aborted)return null;const db=await proofs();if(signal?.aborted)return null;return compare(a,b,db);}catch(_){return null;}
 };
})();
