const {chromium}=require('playwright'),assert=require('assert/strict'),fs=require('fs');
const {snapshot,records}=JSON.parse(fs.readFileSync(process.env.FIXTURE||'fixture.json','utf8'));
const urls=[process.env.BASELINE_URL,process.env.CANDIDATE_URL],raw=[];
const metadata=(key,mixed=false)=>{const r=records[key];return {action:'root',n:r.n,s:r.s,targets:mixed?r.targets:[],certificates:r.certificates}};
const allTasks=[metadata('Q4/987532'),metadata('Q9/A76532'),metadata('KJ832/T7'),metadata('K9/AT7654'),metadata('Q4/987532',true),metadata('Q962/3',true),
 {action:'scan',n:'D4',s:'98753x'},{action:'scan',n:'R9',s:'A10765x'},{action:'scan',n:'AR10987',s:'x'}];
const tasks=process.env.SCAN_ONLY?allTasks.filter(q=>q.action==='scan'):process.env.META_ONLY?allTasks.filter(q=>q.action==='root'):allTasks;
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});const pages=[],errors=[];
for(const url of urls){
 const context=await browser.newContext(),p=await context.newPage();pages.push(p);p.on('pageerror',e=>errors.push(e.message));
 await p.goto(new URL('/blank.html',url).href);
 await p.evaluate(async snapshot=>{const db=await new Promise((ok,err)=>{const r=indexedDB.open('maniements-v9-trivial-16-web',1);r.onupgradeneeded=()=>r.result.createObjectStore('cache');r.onsuccess=()=>ok(r.result);r.onerror=()=>err(r.error)});await new Promise((ok,err)=>{const tx=db.transaction('cache','readwrite');tx.objectStore('cache').put(snapshot,'snapshot');tx.oncomplete=ok;tx.onerror=err});db.close()},snapshot);
 await p.addInitScript(()=>{window.workerTrace=[];const Native=window.Worker;let serial=0;window.Worker=class extends Native{constructor(...a){super(...a);this.serial=++serial;this.url=String(a[0]);this.addEventListener('message',e=>{const m=e.data;if(m?.type==='ready'||m?.type==='progress'||m?.type==='result')workerTrace.push({id:this.serial,dir:'in',type:m.type,cache:typeof m.cache==='string'?new TextEncoder().encode(m.cache).length:0,hasCache:Object.hasOwn(m,'cache'),time:performance.now(),seconds:m.seconds??null})})}postMessage(m,...rest){workerTrace.push({id:this.serial,dir:'out',type:m.type,cache:typeof m.cache==='string'?new TextEncoder().encode(m.cache).length:0,disposable:m.disposable??null,reportProgress:m.reportProgress??null,action:m.payload?.action??null,time:performance.now()});return super.postMessage(m,...rest)}}});
 await p.goto(url);await p.waitForFunction(async()=> (await (await apiFetch('/api/status')).json()).ready,null,{timeout:30000});await p.waitForTimeout(500);
}
async function run(p,q){return p.evaluate(async q=>{const before=workerTrace.length,start=performance.now();const r= q.action==='root'?await backgroundRootMetadata(q.n,q.s,q.targets,{},q.certificates):await backgroundScan(q.n,q.s);return {status:r.status,body:await r.json(),ms:performance.now()-start,trace:workerTrace.slice(before)}},q)}
let removed=0,oldMs=[],newMs=[],plans=0,legacy=0,scans=0,oldOut=0,newOut=0,oldIn=0,newIn=0;
for(let i=0;i<tasks.length;i++){
 const q=tasks[i],r=[];for(const j of i%2?[1,0]:[0,1])r[j]=await run(pages[j],q);
 assert.equal(r[0].status,200);assert.deepEqual(r[0].body,r[1].body,JSON.stringify(q));assert.equal(r[0].status,r[1].status);
 const [a,b]=r,init=z=>z.trace.find(x=>x.type==='init'),res=z=>z.trace.filter(x=>x.dir==='in'&&x.type==='result'),bytes=(z,dir)=>z.trace.filter(x=>x.dir===dir).reduce((n,x)=>n+x.cache,0);
 assert(res(a).length&&res(b).length);assert(init(b).disposable);assert.equal(bytes(b,'in'),0);assert(res(b).every(x=>!x.hasCache));
 if(q.action==='root'&&!q.targets.length){assert.equal(init(b).cache,0);assert(a.body.plans?.length);plans+=a.body.plans.length}else {assert.equal(init(a).cache,init(b).cache);if(q.action==='root'){assert(a.body.curve.length);legacy+=a.body.curve.length;}else {assert(a.body.curve_counts.every(x=>x===a.body.total));scans++}}
 oldMs.push(a.ms);newMs.push(b.ms);oldOut+=bytes(a,'out');newOut+=bytes(b,'out');oldIn+=bytes(a,'in');newIn+=bytes(b,'in');
 console.log(JSON.stringify({q:[q.action,q.n,q.s,q.targets?.length],a:a.ms,b:b.ms,init:[init(a).cache,init(b).cache],returned:[bytes(a,'in'),bytes(b,'in')],plans:a.body.plans?.length,legacy:a.body.curve?.length,progress:[a.trace.filter(t=>t.type==='progress').length,b.trace.filter(t=>t.type==='progress').length]}));
}
// Primary worker retains normal numerical snapshots and exact payloads.
const states=[];
for(const p of pages){states.push(await p.evaluate(async()=>{const before=workerTrace.length;const r=await apiFetch('/api/combination?n=R9&s=A107654&generation=2');return {status:r.status,payload:await r.json(),trace:workerTrace.slice(before)}}))}
assert.deepEqual(states[0].payload,states[1].payload);assert.equal(states[1].status,200);assert(states[1].trace.some(x=>x.type==='result'&&x.hasCache&&x.cache>0));
assert.deepEqual(errors,[]);
const median=a=>a.slice().sort((x,y)=>x-y)[a.length>>1];
console.log(JSON.stringify({tasks:tasks.length,plans,legacy,scans,oldOut,newOut,oldIn,newIn,removed:oldOut+oldIn-newOut-newIn,median:[median(oldMs),median(newMs)],errors}));
await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
