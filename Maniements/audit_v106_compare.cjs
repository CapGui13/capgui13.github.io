const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage(),q=await b.newPage();await p.goto('http://127.0.0.1:18881/baseline-site/Maniements/');await q.goto('http://127.0.0.1:18881/candidate-site/Maniements/');const rows=fs.readFileSync('render-corpus.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.body).map(x=>x.body),findings=JSON.parse(fs.readFileSync('void-findings.json'));let result=[];for(let i=0;i<rows.length;i+=8){
 const batch=rows.slice(i,i+8),render=batch=>batch.map(j=>{n.value=j.north;s.value=j.south;let t=performance.now();return {h:objectiveHTML(j),ms:performance.now()-t}});let old=await p.evaluate(render,batch),now=await q.evaluate(render,batch);for(let z=0;z<old.length;z++){
 if(old[z].h===now[z].h)continue;
 const j=batch[z],split=h=>h.split(/(?=<div class="goal objective-goal)/),a=split(old[z].h),c=split(now[z].h);assert.equal(a.length,c.length);assert.equal(a[0],c[0]);
 for(let k=1;k<a.length;k++){if(a[k]===c[k])continue;let target=+a[k].match(/data-goal="(\d+)"/)[1],x=findings.find(x=>x.n===j.north&&x.s===j.south&&x.target===target);assert(x?.branch.some(Boolean),{j,target});assert(c[k].includes('hors d’atteinte'));result.push({n:j.north,s:j.south,target,old:a[k],now:c[k],branch:x.branch});}
 }
}
fs.writeFileSync('changes.json',JSON.stringify(result));console.log({payloads:rows.length,changes:result.length});await b.close()})().catch(e=>{console.error(e);process.exit(1)});
