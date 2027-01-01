'use strict';
const fs=require('fs'),assert=require('node:assert/strict');
const extract=(s,a,b)=>s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));
const src=fs.readFileSync(process.argv[2],'utf8'),refs=JSON.parse(fs.readFileSync(process.argv[3]));
const logic=new Function(`const RANKS_UI=['A','R','D','V','10','9','8','7','6','5','4','3','2'];const frac=v=>{let [a,b='1']=String(v).split('/').map(Number);return a/b;};`+extract(src,'function compareFraction(','function markAdvanced(')+extract(src,'function parseGuideHolding(','async function requestGuide(')+extract(src,'function exactDefenderAfterChoice(','function rememberedGuide(')+`;return {initialGuideFromRoot,exactDefenderAfterChoice};`)();
const isNew=src.includes('Mean mode can use');
const norm=j=>({...j,best_fraction:j.best_fraction??null,choices:j.choices.map(c=>[c.seat,c.card,c.quality||null,c.fraction||null]).sort()});
let roots=0,eligible=0,projection=0,total=0,guards=0;
for(const c of refs){
 const g={...c.g,observed:[]};
 const root=logic.initialGuideFromRoot(c.root,g);
 const n=c.g.n.match(/10|[ARDV2-9]/g)?.length||0,s=c.g.s.match(/10|[ARDV2-9]/g)?.length||0;
 if(c.root.mean_fraction&&Object.keys(c.root.root_actions||{}).length===n+s)eligible++;
 if(root){assert.deepEqual(norm(root),norm(c.reference),c.input.join('/'));roots++;}
 for(const path of c.paths)for(const step of path){
  if(step.prior.phase!=='declarer'||step.result.phase!=='defender')continue;
  const g={...c.g,observed:step.history,confirmed:step.history.slice(0,-1),last:step.prior};
  total++;
  const hit=logic.exactDefenderAfterChoice(g);
  if(hit){assert.deepEqual(norm(hit),norm(step.result),c.input.join('/')+JSON.stringify(step.history));projection++;}
  if(isNew){
   for(const field of [{safety:true},{vacancies:[7,7]},{target:-1},{observed:step.history.concat([[0,'A']])}]){assert.equal(logic.exactDefenderAfterChoice({...g,...field}),null);guards++;}
   const bad={...step.prior,choices:step.prior.choices.map(x=>({...x,fraction:'99'}))};assert.equal(logic.exactDefenderAfterChoice({...g,last:bad}),null);guards++;
  }
 }
 if(isNew&&root){
  for(const bad of [{mean_fraction:'100'},{mean_fraction:null},{mean:100},{root_actions:{}},{exact:false},{partial:true}]){assert.equal(logic.initialGuideFromRoot({...c.root,...bad},g),null);guards++;}
  for(const bad of [{safety:true},{vacancies:[7,7]},{observed:[[0,'A']]}]){assert.equal(logic.initialGuideFromRoot(c.root,{...g,...bad}),null);guards++;}
 }
}
assert.equal(roots,isNew?eligible:0);assert.equal(projection,isNew?total:0);
console.log(JSON.stringify({version:isNew?'candidate':'base',roots,eligible,projection,total,guards}));
