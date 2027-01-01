import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import engine
out=[]
for a,b in [('ARD10987','-'),('-','ARD10987')]:
 for target,vac in [(7,[3,3]),(0,None)]:
  q={'action':'playguide','n':a,'s':b,'target':target};g={'n':a if a!='-' else '', 's':b if b!='-' else '', 'target':target,'safety':False,'vacancies':vac};hist=[];steps=[]
  if vac:q['vacancies']=vac
  get=lambda h:json.loads(engine.web_call(json.dumps(dict(q,history=h))))
  r=get(hist);assert r['status']==200,r;last=r['body']
  for i in range(5):
   c=next((x for x in last['choices'] if x.get('quality')=='optimal'),last['choices'][0]);h=hist+[[c['seat'],c['card']]];nxt=get(h);assert nxt['status']==200,nxt;steps.append({'history':h,'prior':last,'result':nxt['body']});hist=h;last=nxt['body']
  out.append({'g':g,'steps':steps})
print(json.dumps(out,ensure_ascii=False))
