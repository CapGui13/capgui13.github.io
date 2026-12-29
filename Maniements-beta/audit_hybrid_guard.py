import threading,http.server,pathlib,functools,json,time
from playwright.sync_api import sync_playwright
import os
root=str(pathlib.Path(__file__).resolve().parent.parent)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=root));threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/Maniements/'
cases=json.loads(pathlib.Path(__file__).with_name('audit_hybrid_fixtures.json').read_text())
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':320,'height':768},service_workers='block');errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.goto(base)
 page.evaluate("""(cases)=>{
  const byInput=new Map(cases.map(x=>[JSON.stringify(x.input),x.body]));
  const byWire=new Map(cases.map(x=>[JSON.stringify([x.body.north,x.body.south].map(v=>v.replace(/10/g,'T').replace('R','K').replace('D','Q').replace('V','J').replace('-',''))),x.body]));
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  window.testMode='race';window.mockCalls=[];
  window.fastRustObjectives=async(a,b,signal)=>{
   const j=byWire.get(JSON.stringify([a,b]));if(!j)return null;
   const first=j===cases[0].body;
   await sleep(first&&window.testMode==='race'?950:80); // deliberately ignore abort
   let result=j.curve.slice().sort((x,y)=>x.target-y.target).map(x=>({target:x.target,score:Math.round(x.percent/100*10400600),total:10400600,north:a,south:b}));
   if(window.testMode==='bad-score'){const row=result.slice().reverse().find(x=>x.score>0);row.score-=1;}
   if(window.testMode==='invalid')result.at(-1).total=1;
   return {ok:true,elapsed:20,result};
  };
  const old=window.apiFetch;
  window.apiFetch=async(path,opts)=>{
   const u=new URL(path,location.href),a=u.searchParams.get('n'),b=u.searchParams.get('s'),action=u.pathname.split('/').pop();
   if(action==='combination'||action==='recover'){
    const j=byInput.get(JSON.stringify([a,b]))||cases.map(x=>x.body).find(x=>x.north===a&&x.south===b);if(!j)return old(path,opts);
    const mode=window.testMode;window.mockCalls.push({a,b,action,mode});await sleep(action==='recover'?600:1300);
    if(mode==='error')return {ok:false,json:async()=>({error:'Erreur simulée'})};
    if(mode==='partial'&&action==='combination'){const q=JSON.parse(JSON.stringify(j));const t=q.curve.find(t=>t.percent>0&&t.percent<100);if(t){t.percent=null;t.fraction=null;}return {ok:true,json:async()=>q};}
    return {ok:true,json:async()=>JSON.parse(JSON.stringify(j))};
   }
   if(action==='status')return {ok:true,json:async()=>({ready:true,busy:false})};
   return old(path,opts);
  };
  scheduleGuideWarm=()=>{};prepareRootMetadata=()=>{};scheduleBackgroundComparison=()=>{};
  window.recentCombinations.get=async()=>null;window.recentCombinations.put=async()=>{};
 }""",cases)
 def enter(x):
  page.locator('#n').fill(x['input'][0]);page.locator('#s').fill(x['input'][1])
 def final():
  page.wait_for_function("()=>document.querySelector('#objectives') && !document.querySelector('[data-hybrid-preview]') && document.querySelector('#central-work').hidden && !document.querySelector('#out').classList.contains('pending-input')",timeout=10000)
 def metric():return page.evaluate("()=>hybridMetrics.at(-1)")
 enter(cases[0]);page.wait_for_function("()=>hybridMetrics.length===1");enter(cases[1]);page.wait_for_function("()=>hybridMetrics.length===2&&hybridMetrics.at(-1).fast==='shown'",timeout=5000)
 final();assert metric()['match'];assert page.evaluate('hybridMetrics[0].fast!=="shown"')
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');print('PASS stale combination discarded',metric(),flush=True)
 page.evaluate("testMode='partial'");enter(cases[0]);page.wait_for_function("()=>hybridMetrics.at(-1)?.recovery===true",timeout=5000);assert page.locator('[data-hybrid-preview]').count();final();assert metric()['match'];print('PASS partial recovery retained exact preview',metric(),flush=True)
 page.evaluate("testMode='error'");enter(cases[1]);page.wait_for_function("()=>document.querySelector('#central-work')?.innerText.includes('Erreur simulée')",timeout=5000);assert page.locator('[data-hybrid-preview]').count();assert 'Explications non disponibles' in page.locator('[data-hybrid-preview]').inner_text();print('PASS reference error, numeric preview retained',flush=True)
 page.evaluate("testMode='invalid'");enter(cases[0]);final();assert metric().get('fast')=='unavailable';print('PASS invalid accelerator payload rejected',flush=True)
 page.evaluate("testMode='bad-score'");enter(cases[1]);final();assert metric()['match'] is False;assert page.evaluate('hybridDisabled');print('PASS mismatch restores reference, disables accelerator',flush=True)
 assert not errors,errors;print('PASS all adversarial lifecycle tests at 320 px',flush=True);b.close()
