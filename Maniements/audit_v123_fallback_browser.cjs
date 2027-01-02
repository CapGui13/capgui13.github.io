const {chromium}=require('playwright'),assert=require('node:assert/strict');
const root=process.env.AUDIT_BASE||'http://127.0.0.1:18923';
const cases=[['R9xxx','V'],['V','R9xxx'],['9x','D10xx'],['D10xx','9x'],['AD108x','-'],['-','AD108x'],['RV9','x'],['D4','98753x']];
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
try {
 const observed={base:[],candidate:[]},errors=[];
 for(const variant of ['base','candidate']){
  const c=await b.newContext({viewport:{width:375,height:800},serviceWorkers:'block'}),p=await c.newPage();p.on('pageerror',e=>errors.push(String(e)));
  const files=[];p.on('request',r=>{if(r.url().includes('rank-proofs'))files.push(r.url().split('/').pop())});
  await p.goto(root+'/'+variant+'/');assert.equal(files.length,0);
  const rows=await p.evaluate(async cases=>{
   const w=new Worker(new URL('worker.mjs',document.baseURI),{type:'module'});
   const reply=await new Promise((ok,no)=>{w.onmessage=e=>e.data.type==='ready'&&ok(e.data);w.onerror=no;w.postMessage({type:'init',cache:'',disposable:true})});
   const results=[];
   for(const [idx,[n,s]] of cases.entries()){
    const t=performance.now();const r=await new Promise((ok,no)=>{w.onmessage=e=>e.data.type==='result'&&ok(e.data);w.onerror=no;w.postMessage({type:'request',id:idx+1,generation:idx,payload:{action:'scan',n,s,quick:true,objectives_only:true}})});
    if(r.result.status!==200)throw Error(JSON.stringify(r));const q=r.result.body;results.push({n,s,ms:performance.now()-t,total:q.total,counts:q.curve_counts,curve:q.curve});
   }w.terminate();return results;
  },cases);observed[variant]=rows;assert(files.includes('rank-proofs-v1.json'));assert.equal(files.includes('rank-proofs-v3-fallback.json'),variant==='candidate');console.log(variant,JSON.stringify(rows),files);await c.close();
 }
 // At a fixed short budget, known curves are never estimated. Candidate
 // coverage must improve substantially across the entire targeted set.
 let gains=0;
 for(let i=0;i<cases.length;i++){const a=observed.base[i],c=observed.candidate[i];assert.equal(a.total,c.total);gains+=c.counts.reduce((p,x)=>p+x,0)-a.counts.reduce((p,x)=>p+x,0);
 for(let k=0;k<a.counts.length;k++)if(a.counts[k]===a.total&&c.counts[k]===c.total)assert.deepEqual(a.curve[k],c.curve[k]);}
 assert(gains>100);assert.deepEqual(errors,[]);console.log('coverage gain',gains);
 // Failure of the added archive must leave the independent old proof file
 // and actual solver functioning, not expose false values.
 const c=await b.newContext({serviceWorkers:'block'});await c.route('**/rank-proofs-v3-fallback.json',r=>r.fulfill({status:200,body:'invalid'}));const p=await c.newPage();await p.goto(root+'/candidate/');const q=await p.evaluate(async()=>await (await backgroundScan('D4','98753x')).json());assert.equal(q.total,2);assert(q.curve_counts.every(x=>x===2));console.log('corrupt supplement fallback',q.curve);await c.close();
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
