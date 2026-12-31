const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage();await p.goto('http://127.0.0.1:18881/candidate-site/Maniements/');const rows=fs.readFileSync('render-corpus.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.body).map(x=>x.body),findings=JSON.parse(fs.readFileSync('void-findings.json')),records=findings.map(x=>({x,j:rows.find(j=>j.north===x.n&&j.south===x.s)}));let total={exact:0,unknown:0,positive:0,invalid:0,ms:0};for(let i=0;i<records.length;i+=16){let r=await p.evaluate(batch=>{
 let exact=0,unknown=0,positive=0,invalid=0,ms=0;
 for(const {x,j} of batch){
 const d=j.curve.find(d=>d.target===x.target),t=performance.now(),actual=provedVoidImpossible(d,j,x.target);ms+=performance.now()-t;
 if(actual){if(JSON.stringify(actual)!==JSON.stringify(x.branch))throw Error(JSON.stringify({x,actual}));exact++;positive+=actual.some(Boolean);}else unknown++;
 const mutations=[{...d,first_action:'S:Z'},{...d,suites:{...d.suites,first:[]}}, {...d,first_replies:d.first_replies.slice(1)}, {...d,suites:{...d.suites,second:[]}}];for(const m of mutations){if(provedVoidImpossible(m,j,x.target)!==null)throw Error('invalid certificate');invalid++;}
 if(provedVoidImpossible(d,{...j,pattern:{generic:true}},x.target)!==null)throw Error('generic not excluded');invalid++;
 }
 return {exact,unknown,positive,invalid,ms};
},records.slice(i,i+16));for(let k in total)total[k]+=r[k]}
assert.equal(total.exact+total.unknown,616);console.log(total);await b.close()})().catch(e=>{console.error(e);process.exit(1)});
