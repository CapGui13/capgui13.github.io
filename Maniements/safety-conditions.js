/* Pedagogical projection of an existing, verified joint safety certificate.
   No solver calls or new numeric claims. World bits are in the canonical
   orientation; conditions are expressed relative to that policy's first
   defender, and the displayed seat is derived from the oriented action. */
const SAFETY_DEN=10400600;
const safetyRanks=['2','3','4','5','6','7','8','9','10','V','D','R','A'];
const safetyWireRanks='23456789TJQKA';
const safetyConditionCache=new Map();
function safetyChoose(n,k){if(k<0||k>n)return 0;let v=1;for(let i=1;i<=k;i++)v=v*(n-i+1)/i;return Math.round(v)}
function safetyPop(n){let c=0;for(;n;n&=n-1)c++;return c}
function safetyBits(n){let c=0;for(;n;n&=n-1n)c++;return c}
function safetyExactHolding(h){
 if(h==='-'||h==='')return [];
 if(typeof h!=='string')return null;
 const parts=h.match(/10|[ARDV2-9]/g)||[];
 if(parts.join('')!==h||new Set(parts).size!==parts.length)return null;
 return parts.map(r=>safetyRanks.indexOf(r));
}
function safetyMaskConditions(s,t,j){
 try{
  if(!s||s.version!==1||!Number.isInteger(t.target)||s.target!==t.target||!Number.isInteger(s.guaranteed)||!Number.isInteger(s.intrinsic)||s.intrinsic<0||s.guaranteed<=s.intrinsic||s.guaranteed>=t.target||!(0<t.percent&&t.percent<100))return null;
  const n=safetyExactHolding(j.north),h=safetyExactHolding(j.south),action=typeof s.first_action==='string'&&s.first_action.match(/^([NS]):([AKQJT2-9])$/);
  if(!n||!h||new Set([...n,...h]).size!==n.length+h.length||!action||!Array.isArray(s.lead)||s.lead.length!==2||![0,2].includes(s.lead[0])||s.lead[1]!==safetyWireRanks.indexOf(action[2])||!(action[1]==='N'?n:h).includes(s.lead[1]))return null;
  const m=safetyRanks.map((_,i)=>i).filter(i=>!n.includes(i)&&!h.includes(i)),M=Math.max(n.length,h.length),N=1<<m.length,full=(1n<<BigInt(N))-1n;
  if(t.target>M||typeof s.need!=='string'||s.need.length>38000||!/^\d+$/.test(s.need))return null;
  const need=BigInt(s.need);
  if(need<=0n||need>>BigInt(M*N)||((need>>BigInt((s.guaranteed-1)*N))&full)!==full)return null;
  const cert=(need>>BigInt((t.target-1)*N))&full;if(!cert||cert===full)return null;
  const key=JSON.stringify([j.north,j.south,s.need,s.first_action,s.lead,t.target,t.percent,t.fraction||'']);
  if(safetyConditionCache.has(key))return safetyConditionCache.get(key);
  // A West assignment is encoded by the world index. Before the orientation
  // flip, the first defender is West after South's lead, East after North's.
  // Using relative first-defender cards avoids accidentally rotating worlds.
  const westFirst=s.lead[0]===2,actualFront=action[1]==='S'?3:1;
  let weight=0,worldCount=0,bit=1n;
  const counts=Array(m.length+1).fill(0n),owners=Array(13).fill(0n),groups=new Map();
  const low=m.filter(r=>r<=5);
  for(let w=0;w<N;w++,bit<<=1n){
   const f=westFirst?w:(N-1)^w,number=safetyPop(f);
   counts[number]|=bit;
   const ranks=m.filter((_,k)=>f&(1<<k));
   for(const r of ranks)owners[r]|=bit;
   if(!(cert&bit))continue;
   weight+=safetyChoose(26-m.length,13-safetyPop(w));worldCount++;
   const high=ranks.filter(r=>r>=6).reverse(),small=ranks.filter(r=>r<=5).reverse(),k=JSON.stringify([number,high,small.length]);
   if(!groups.has(k))groups.set(k,{count:number,high,low_count:small.length,options:[]});
   groups.get(k).options.push(small);
  }
  // Reject any stale or mismatched certificate (also after orientation or
  // pattern changes). The optimal threshold is checked with exact weights.
  if(Math.abs(100*weight/SAFETY_DEN-t.percent)>1e-8)return null;
  if(typeof t.fraction==='string'&&/^\d+(?:\/\d+)?$/.test(t.fraction)){
   const [num,den='1']=t.fraction.split('/');
   if(BigInt(weight)*BigInt(den)!==BigInt(num)*BigInt(SAFETY_DEN))return null;
  }
  let finesse=-1;
  // Only an explicit forced-reply proof can certify the term "placé".
  if(s.lead[1]<=5&&s.forced_replies&&m.every(r=>Number.isInteger(s.forced_replies[String(r)]))){
   const replies=m.map(r=>s.forced_replies[String(r)]),q=Math.min(...replies);
   if(q>=6&&m.some(r=>r<q)&&m.every(r=>r<q?s.forced_replies[String(r)]===q:s.forced_replies[String(r)]>r))finesse=q;
  }
  const meta={version:1,front_seat:actualFront,relative:true,finesse,missing:[...m].reverse()};
  // Find a small exact cover, not a heuristic suggestion: every selected
  // clause is a subset of the certified mask and their union must equal it.
  const atoms=new Map(),add=(mask,a)=>{if(mask&&mask!==full&&(mask&cert)){const old=atoms.get(mask);if(!old||JSON.stringify(a).length<JSON.stringify(old).length)atoms.set(mask,a)}};
  for(let k=0;k<=Math.floor(m.length/2);k++)add(counts[k]|counts[m.length-k],{kind:'split',counts:[m.length-k,k]});
  for(let k=0;k<=m.length;k++)add(counts[k],{kind:'count',count:k,side:'front'});
  for(const r of [...m].reverse()){
   for(const side of ['front','back']){
    const mask=side==='front'?owners[r]:full^owners[r];
    add(mask,{kind:'position',rank:r,side});
    add(mask&counts[side==='front'?1:m.length-1],{kind:'short',ranks:[r],side});
   }
  }
  const high=m.filter(r=>r>=6);
  for(let i=0;i<high.length;i++)for(let k=i+1;k<high.length;k++){
   const a=high[i],b=high[k];
   add(owners[a]&owners[b]&counts[2],{kind:'short',ranks:[a,b],side:'front'});
   add((full^owners[a])&(full^owners[b])&counts[m.length-2],{kind:'short',ranks:[a,b],side:'back'});
  }
  const entries=[...atoms],clauses=new Map(),mixed=new Map(),bitCounts=new Map(),sizeOf=x=>{if(!bitCounts.has(x))bitCounts.set(x,safetyBits(x));return bitCounts.get(x)},offer=(mask,parts)=>{
   if(!mask||(mask&cert)!==mask)return;
   const prev=clauses.get(mask),cost=p=>p.length*1000+JSON.stringify(p).length;
   if(!prev||cost(parts)<cost(prev))clauses.set(mask,parts);
  };
  if(m.length<=9){
   for(const [mask,a] of entries)offer(mask,[a]);
   for(let i=0;i<entries.length;i++)for(let k=i+1;k<entries.length;k++){
    const [ma,a]=entries[i],[mb,b]=entries[k],hit=ma&mb;
    if(!hit||hit===ma||hit===mb||!(hit&cert))continue;
    if((hit&cert)===hit)offer(hit,[a,b]);else if(!mixed.has(hit))mixed.set(hit,[a,b]);
   }
   let budget=18000;
   const prefixes=[...mixed].sort((a,b)=>sizeOf(b[0]&cert)-sizeOf(a[0]&cert));
   outer:for(const [mask,parts] of prefixes)for(const [other,part] of entries){if(--budget<0)break outer;offer(mask&other,[...parts,part])}
  }
  let out=null;
  const emit=selected=>{
   if(!selected.length)return null;let union=0n;
   const result=[];
   for(const mask of selected){const parts=clauses.get(mask);let verified=full;for(const atom of parts){const pair=entries.find(x=>x[1]===atom);if(!pair)return null;verified&=pair[0]}
    if(verified!==mask||(verified&cert)!==verified)return null;
    union|=verified;result.push(parts);
   }
   return union===cert?{...meta,clauses:result}:null;
  };
  if(clauses.has(cert))out=emit([cert]);
  else if(clauses.size){
   const costs=new Map(),clauseCost=q=>{if(!costs.has(q))costs.set(q,clauses.get(q).length*1000+JSON.stringify(clauses.get(q)).length);return costs.get(q)};
   const order=[...clauses.keys()].sort((a,b)=>sizeOf(b)-sizeOf(a)||clauseCost(a)-clauseCost(b)).slice(0,400),options=[];
   for(const first of [null,...order.slice(0,12)]){
    let left=cert,selected=[];if(first!==null){selected=[first];left&=~first}
    while(left&&selected.length<4){
     let best=null,score=0;for(const q of order){const hit=sizeOf(q&left);if(hit>score||(hit&&hit===score&&best!==null&&clauseCost(q)<clauseCost(best))){best=q;score=hit}}
     if(best===null)break;selected.push(best);left&=~best;
    }
    if(!left)options.push(selected);
   }
   options.sort((a,b)=>a.length-b.length||a.reduce((n,x)=>n+clauseCost(x),0)-b.reduce((n,x)=>n+clauseCost(x),0));
   if(options.length)out=emit(options[0]);
  }
  // Exhaustive grouping fallback for complex masks. Compression is valid
  // only when the exact low-card count exhausts all such possibilities.
  if(!out)out={...meta,groups:[...groups.values()].sort((a,b)=>a.count-b.count||JSON.stringify(b.high).localeCompare(JSON.stringify(a.high))).map(g=>{
   const all_low=g.options.length===safetyChoose(low.length,g.low_count);
   return {count:g.count,high:g.high,low_count:g.low_count,all_low,...(all_low?{}:{low_options:g.options})};
  }),world_count:worldCount};
  if(safetyConditionCache.size>=24)safetyConditionCache.delete(safetyConditionCache.keys().next().value);
  safetyConditionCache.set(key,out);return out;
 }catch(_){return null}
}
