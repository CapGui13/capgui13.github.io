const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
const h=fs.readFileSync(path.resolve(__dirname,'index.html'),'utf8');
const sandbox={};vm.createContext(sandbox);
vm.runInContext(h.slice(h.indexOf('function guideMemoKey'),h.indexOf('async function getGuideResponse')),sandbox);
const g={n:'R9',s:'A107654',target:6,safety:false,observed:[[0,'R']],memo:new Map()};
const key=sandbox.guideMemoKey(g);
const dec={interactive:true,history:g.observed,phase:'declarer',complete:true,best_fraction:'39/575',choices:[{fraction:'39/575',quality:'optimal'},{fraction:'0',quality:'worse'}]};
const defend={interactive:true,history:g.observed,phase:'defender',best_fraction:'39/575',choices:[{seat:1,card:'D'}]};
const good=(g,j)=>sandbox.cacheableGuide(g,j,key),bad=(g,j)=>assert.equal(good(g,j),false);
assert(good(g,dec));assert(good(g,defend));
for(const f of [null,undefined,'','-1','1/0','2/1','10/2','1.5','NaN','123456789012345678901']){bad(g,{...dec,best_fraction:f});bad(g,{...defend,best_fraction:f});bad(g,{...dec,choices:[{fraction:f,quality:'optimal'}]})}
bad(g,{...dec,complete:false});bad(g,{...dec,choices:[]});bad(g,{...dec,choices:[{fraction:'0',quality:'unknown'}]});
bad(g,{...dec,history:[[0,'9']]});bad(g,{...dec,interactive:false});bad(g,{...dec,phase:'unknown'});
bad({...g,safety:true},dec);for(const safety_status of ['unknown','missing']){bad({...g,safety:true},{...dec,safety_status});bad({...g,safety:true},{...defend,safety_status})}
for(const safety_status of ['available','lost','alternate','achieved'])assert(good({...g,safety:true},{...dec,safety_status}));
assert(good({...g,target:0},{...dec,best_fraction:'4/1',choices:[{fraction:'4',quality:'optimal'}]}));
assert(good({...g,target:0},{...defend,best_fraction:undefined}));
assert(good(g,{...dec,phase:'finished',finished:true,choices:[]}));
bad(g,{...dec,phase:'finished',finished:false});
sandbox.rememberExactGuide(g,key,dec);assert.equal(sandbox.rememberedGuide(g,key),dec);
sandbox.rememberExactGuide(g,key,{...dec,complete:false});assert.equal(sandbox.rememberedGuide(g,key),dec);
assert.equal(sandbox.rememberedGuide({...g,memo:new Map()},key),null);
for(let i=0;i<70;i++){const history=[[0,String(i)]];sandbox.rememberExactGuide(g,JSON.stringify(history),{...dec,history})}
assert.equal(g.memo.size,64);assert.equal(sandbox.rememberedGuide(g,key),null);
console.log('PASS exact only, target/mean/safety, history, incomplete retry, independent sessions, capped LRU');
