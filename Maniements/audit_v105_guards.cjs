const fs=require('fs'),{chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage();await p.goto('http://127.0.0.1:18878/candidate-site/Maniements/');
const changes=JSON.parse(fs.readFileSync('changes.json')),rows=fs.readFileSync('render-corpus.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.body).map(x=>x.body);
const records=changes.map(x=>({change:x,j:rows.find(j=>j.north===x.n&&j.south===x.s)}));let total={invalid:0,generic:0,rounds:0};
for(let i=0;i<records.length;i+=8){
 const r=await p.evaluate(batch=>{
  let invalid=0,generic=0,rounds=0;
  const check=(d,j)=>{const w=legacyPublicWitness(d,j);return !!(w?.observations&&w.rootCandidates.length===1&&firstRoundTeachingObservations(d,j))};
  for(let {change,j} of batch){
   const initial=j.curve.find(d=>d.target===change.target),d={...initial,first_action:initial.first_action||initial.witness_first_action,title:initial.advice,guide_target:change.target};if(!check(d,j))throw Error('valid proof not accepted');
   const variants=[];
   let x=structuredClone(d);x.suites.first.pop();variants.push(x);
   x=structuredClone(d);x.suites.first[0].cards.push(x.suites.first[0].cards[0]);variants.push(x);
   x=structuredClone(d);x.first_replies[0][1]='A';if(x.first_replies[0][1]!==d.first_replies[0][1])variants.push(x);
   x=structuredClone(d);x.first_action=(x.first_action[0]==='N'?'S':'N')+x.first_action.slice(1);variants.push(x);
   x=structuredClone(d);x.suites.second[0].conditions[0].pairs.pop();variants.push(x);
   x=structuredClone(d);x.suites.second[0].conditions[0].pairs.push(x.suites.second[0].conditions[0].pairs[0]);variants.push(x);
   for(const v of variants){if(check(v,j))throw Error('invalid proof accepted');invalid++;}
   const fake={...j,pattern:{...j.pattern,generic:true}};const h=objectiveAdvice(d,fake,d.target);
   if(/Au premier tour, jouer le [2-7] vers la fourchette/.test(h))throw Error('concretized x in summary');generic++;
   if(d.teaching?.lines?.some(l=>l.includes(' puis ')))rounds++;
  }
  return {invalid,generic,rounds};
 },records.slice(i,i+8));for(let k in total)total[k]+=r[k];
}
console.log(total);await b.close()})().catch(e=>{console.error(e);process.exit(1)});
