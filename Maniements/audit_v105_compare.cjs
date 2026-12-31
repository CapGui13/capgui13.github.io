const fs=require('fs'),{chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage(),q=await b.newPage(),errors=[];for(let page of [p,q])page.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:18876/baseline-site/Maniements/');await q.goto('http://127.0.0.1:18876/candidate-site/Maniements/');let rows=fs.readFileSync('render-corpus.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.body).map(x=>x.body);
const result=[];
for(let i=0;i<rows.length;i+=8){let batch=rows.slice(i,i+8),render=batch=>batch.map(j=>{
 n.value=j.north;s.value=j.south;let h=objectiveHTML(j);const wrapper=document.createElement('div');wrapper.innerHTML=h;return {h,goals:[...wrapper.querySelectorAll('.objective-goal')].map(e=>{const a=e.querySelector('.objective-advice');const rest=e.cloneNode(true),a2=rest.querySelector('.objective-advice');let first=null;
 if(a2){const p=a2.querySelector(':scope > p:first-child');if(p){first=p.textContent;p.remove();}const next=a2.firstElementChild;if(next?.matches('ul.suites-list')){first+=' '+next.textContent;next.remove()}}
 return {target:+e.dataset.goal,first,rest:rest.innerHTML}})};
});let a=await p.evaluate(render,batch),c=await q.evaluate(render,batch);for(let z=0;z<a.length;z++){
 assert.equal(a[z].goals.length,c[z].goals.length);
 for(let k=0;k<a[z].goals.length;k++){let x=a[z].goals[k],y=c[z].goals[k];assert.equal(x.target,y.target);assert.equal(x.rest,y.rest,[batch[z].north,batch[z].south,x.target]);if(x.first!==y.first){assert(y.first.length<x.first.length,[batch[z].north,batch[z].south,x.target,x.first,y.first]);result.push({n:batch[z].north,s:batch[z].south,target:x.target,old:x.first,new:y.first});}}
}}
assert.deepEqual(errors,[]);fs.writeFileSync('changes.json',JSON.stringify(result));console.log({payloads:rows.length,changes:result.length,old:result.reduce((a,x)=>a+x.old.length,0),now:result.reduce((a,x)=>a+x.new.length,0)});await b.close()})().catch(e=>{console.error(e);process.exit(1)});
