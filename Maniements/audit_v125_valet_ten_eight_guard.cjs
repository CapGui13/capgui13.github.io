const {chromium}=require('playwright'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const root=process.env.AUDIT_BASE||'http://127.0.0.1:18930';
const py=String.raw`
import engine,json,contextlib,sys
out=[]
for a,b,hit in [('AD102','R543',True),('R543','AD102',True),('AD108','R543',False),('AD109','R876',False),('AD102','R53',False),('AD64','R1032',False)]:
 with contextlib.redirect_stdout(sys.stderr):q=json.loads(engine.web_call(json.dumps({'action':'combination','n':a,'s':b})))
 assert q['status']==200
 j=q['body'];d=next(x for x in (j.get('rows') or j['curve']) if x['target']==4)
 out.append({'a':a,'b':b,'j':j,'d':d,'hit':hit,'kind':'native combination'})
 if hit:
  with contextlib.redirect_stdout(sys.stderr):r=json.loads(engine.web_call(json.dumps({'action':'recover','n':a,'s':b})))['body']
  p=next(x for x in r['curve'] if x['target']==4);assert p['fraction']=='399/460'
  j2={**j,**r,'partial':True,'curve':r['curve']};j2.pop('rows',None)
  out.append({'a':a,'b':b,'j':j2,'d':p,'hit':True,'kind':'native recovered partial'})
print(json.dumps(out,ensure_ascii=False))
`;
const cases=JSON.parse(execFileSync('python',['-c',py],{cwd:process.env.MANIEMENTS_NATIVE||'../../site/base',encoding:'utf8'}));
cases.push({...cases[0],d:{...cases[0].d,percent:50,fraction:'1/2'},hit:false,kind:'wrong-fraction safety guard'});
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});try{
 const results=[];for(const site of ['base','candidate']){const p=await browser.newPage();let errors=[];p.on('pageerror',e=>errors.push(String(e)));await p.goto(root+'/'+site+'/');results.push(await p.evaluate(cases=>cases.map(({d,j})=>objectiveAdvice({...d,title:d.title||d.advice,guide_target:d.guide_target??4},j,4)),cases));assert.deepEqual(errors,[]);await p.close();}
 for(let i=0;i<cases.length;i++){let [old,now]=results.map(x=>x[i]);let c=cases[i];if(c.hit){assert.notEqual(old,now);assert(now.includes('au plus troisième'));assert(now.includes('a défaussé au premier ou au deuxième tour'));}else assert.equal(old,now);console.log(c.a,c.b,c.kind,c.d.fraction,c.hit?'eligible':'unchanged');}
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
