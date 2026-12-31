const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const source=fs.readFileSync('candidate-site/Maniements/index.html','utf8');
const part=(a,b)=>{let i=source.indexOf(a),j=source.indexOf(b,i);assert(i>=0&&j>i);return source.slice(i,j)};
const context=vm.createContext({console,DOMException,seq:1,requests:0,guideWarm:null,guideState:null,guideResumes:new Map(),guidePending:new Map(),requestGuide(g){context.requests++;return new Promise((resolve,reject)=>context.pending={resolve,reject});}});
vm.runInContext(part('function guideKey(g)','function guideURL(g')+part('function guideMemoKey(g)','function syncGuideButtons()')+part('function resumeGuideKey(g)','function showGuideModal(box,g)'),context);
(async()=>{let n=0;const check=(x,m)=>{assert(x,m);n++};const run=s=>vm.runInContext(s,context);
run("g={n:'R9',s:'A107654',target:5,safety:false,observed:[[0,'R']],confirmed:[],last:null,memo:new Map()};guideState=g; a=getGuideResponse(g); b=getGuideResponse({...g,memo:g.memo});");check(context.requests===1,'duplicate');
const result={interactive:true,history:[[0,'R']],phase:'defender',choices:[],best_fraction:'1/2'};
context.pending.resolve({ok:true,j:result});await Promise.all([context.a,context.b]);check(run("guidePending.size===0&&g.memo.size===1"),'success retained');
run("rememberGuideProgress(g,null); guideState=null;");check(run("guideResumes.get(resumeGuideKey(g)).memo===g.memo"),'retained memo reference');
for(const [key,payload] of [['wrong history',{...result,history:[]}],['partial',{...result,phase:'declarer',complete:false}],['no fraction',{...result,best_fraction:null}],['bad fraction',{...result,best_fraction:'2/1'}],['invalid safety',{...result,safety_status:'unknown'}]]){
 context.payload=payload;context.key=key;check(!run("cacheableGuide({...g,safety:key==='invalid safety'},payload,guideMemoKey(g))"),key);}
run("g.observed=[[0,'9']]; c=getGuideResponse(g);");context.pending.reject(new Error('interrupted'));await assert.rejects(context.c);check(run("guidePending.size===0&&g.memo.size===1"),'retry not poisoned');
run("d=getGuideResponse(g);seq++;");context.pending.resolve({ok:true,j:{...result,history:[[0,'9']]}});await context.d;check(run("g.memo.size===1&&guidePending.size===0"),'old generation response not retained');
run("for(let i=0;i<30;i++){const x={...g,n:String(i),observed:[[0,'R']],memo:new Map(),last:null,confirmed:[]};for(let k=0;k<64;k++)x.memo.set(String(k),{});rememberGuideProgress(x,null);}");
check(run("guideResumes.size===20"),'20 saved histories');check(run("[...guideResumes.values()].reduce((s,e)=>s+e.memo.size,0)<=128"),'128 total states');check(run("[...guideResumes.values()].every(e=>e.observed.length===1)"),'progress preserved');
run("x={...g,n:'active',memo:new Map()};guideState=x;for(let i=0;i<70;i++)rememberExactGuide(x,JSON.stringify([[0,String(i)]]),{...payload,history:[[0,String(i)]],phase:'defender',best_fraction:'1/2'});");
check(run("x.memo.size===64"),'64 per guide');check(run("[...guideResumes.values()].reduce((s,e)=>s+e.memo.size,0)+x.memo.size<=128"),'active counted');
console.log(JSON.stringify({assertions:n,requests:context.requests,resumes:run("guideResumes.size"),memo:run("x.memo.size")}));
})().catch(e=>{console.error(e);process.exit(1)});
