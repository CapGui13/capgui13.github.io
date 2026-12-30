const fs=require('fs'),{chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage();await p.goto('http://127.0.0.1:18854/candidate-site/Maniements/');
const examples=JSON.parse(fs.readFileSync('compare.json')).flatMap(x=>x.diff.map(t=>({n:x.n,s:x.s,...t})));
const result=await p.evaluate(examples=>{
 const stats={clause:0,grouped:0,reverse:0,wrong:0,weight:0,invalid:0,equalWeightWrong:0};
 for(const x of examples){
 const d=x.d,j={north:x.n,south:x.s},t=x.target,c=d.success_conditions;
 if(certifiedNaturalCash(d,j,t)!=='Tirer en tête.')throw Error('real false rejection');
 stats.clause++;
 const prof=pedagogicalCashProfile(j),missing=prof.missing,full=prof.values.length-1,groups=[];
 const groupFor=mask=>{const h=missing.filter((_,i)=>mask&(1<<i)),high=h.filter(r=>r>=6),low=h.filter(r=>r<=5);return {count:h.length,high,low_count:low.length,all_low:false,low_options:[low]}};
 const good=prof.values.flatMap((v,i)=>v.tricks>=t?[i]:[]);
 const toGroups=worlds=>{const map=new Map();for(const i of worlds){const g=groupFor(i),k=JSON.stringify([g.count,g.high,g.low_count]);if(map.has(k))map.get(k).low_options.push(...g.low_options);else map.set(k,g);}return [...map.values()]};
 const grouped={...c,clauses:undefined,groups:toGroups(good),world_count:good.length,missing:[...missing].reverse()};
 const run=(c,changes={})=>certifiedNaturalCash({...d,success_conditions:c,...changes},j,t);
 if(run(grouped)!=='Tirer en tête.')throw Error('grouped false rejection');stats.grouped++;
 if(run({...grouped,front_seat:grouped.front_seat===1?3:1})!=='Tirer en tête.')throw Error('orientation false rejection');stats.reverse++;
 if(run(grouped,{fraction:'1',percent:100})!==null)throw Error('bad fraction accepted');stats.weight++;
 const bad=structuredClone(grouped);bad.groups[0].count+=1;if(run(bad)!==null)throw Error('bad group accepted');stats.invalid++;
 if(run({...grouped,world_count:grouped.world_count+1})!==null)throw Error('bad count accepted');stats.invalid++;
 const wrong=structuredClone(c);wrong.clauses[0].push({kind:'unknown'});if(run(wrong)!==null)throw Error('unknown atom accepted');stats.invalid++;
 // Substitute a losing complementary pair of equal lengths, preserving mass
 // and symmetry, so that only full policy/world equivalence can reject it.
 const set=new Set(good);let done=false;for(const win of good){for(let loss=0;loss<=full;loss++){
 if(set.has(loss)||prof.values[win].count!==prof.values[loss].count||set.has(full^loss)||!set.has(full^win))continue;
 const worlds=good.filter(x=>x!==win&&x!==(full^win)).concat([loss,full^loss]);
 if(run({...grouped,groups:toGroups(worlds),world_count:worlds.length})!==null)throw Error('wrong equal-weight worlds accepted');stats.equalWeightWrong++;done=true;break;}if(done)break;}
 }
 return stats;
},examples);console.log(JSON.stringify(result));assert.equal(result.clause,22);assert.equal(result.grouped,22);await b.close()})().catch(e=>{console.error(e);process.exit(1)});
