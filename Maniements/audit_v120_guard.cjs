const {chromium}=require('playwright'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
// Immutable real native result payloads isolate renderer comparisons from
// fast/hybrid/full arrival order (a different exact witness can be selected
// at different wall-clock times by the existing application).
const py=String.raw`
import engine,json,contextlib,sys
out=[]
for a,b in [('AD62','R103'),('AD102','R543'),('AD108','R53')]:
 with contextlib.redirect_stdout(sys.stderr):q=json.loads(engine.web_call(json.dumps({'action':'combination','n':a,'s':b})))
 assert q['status']==200
 r=q['body'];rows=r.get('rows') or r.get('curve');d=next(x for x in rows if x['target']==4)
 assert d.get('fraction')
 out.append({'a':a,'b':b,'j':r,'d':d})
print(json.dumps(out,ensure_ascii=False))
`;
const fixtures=JSON.parse(execFileSync('python',['-c',py],{cwd:'base-site/Maniements',encoding:'utf8'}));
const cases=fixtures.concat([{...fixtures[2],a:'AD108 (wrong fraction guard)',d:{...fixtures[2].d,fraction:'1/2',percent:50}}]);
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 const results=[];
 for(const site of ['base-site','candidate']){
  const p=await browser.newPage();let errors=[];p.on('pageerror',e=>errors.push(String(e)));
  await p.goto('http://127.0.0.1:18922/'+site+'/Maniements/');
  const out=await p.evaluate(cases=>cases.map(({d,j})=>objectiveAdvice({...d,title:d.title||d.advice,guide_target:d.guide_target??4},j,4)),cases);
  assert.deepEqual(errors,[]);results.push(out);await p.close();
 }
 for(let i=0;i<cases.length;i++){let [old,now]=results.map(x=>x[i]);let expected=i===2;
  if(expected){assert.notEqual(old,now);assert(now.includes('cinquième ou sixième en Ouest'));assert(now.includes('fourchette D-10'));}else assert.equal(old,now);
  console.log(cases[i].a,cases[i].b,cases[i].d.fraction,expected?'eligible':'unchanged');
 }
 await browser.close();
})().catch(err=>{console.error(err);process.exit(1)});
