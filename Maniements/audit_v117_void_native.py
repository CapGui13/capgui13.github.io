"""Independent native engine reference, both directions, for exact root and public transitions."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import engine

def call(action,a,b,t,history=None):
 q={'action':action,'n':a,'s':b,'target':t}
 if history is not None:q['history']=history
 r=json.loads(engine.web_call(json.dumps(q)));assert r['status']==200,r;return r['body']

cases=[]
for a,b,t in [('ARD10987','-',7),('AR1098765','-',8),('ADV98765','-',7),('ARV1098','-',6),('A10987','-',3),('ARV','4',3)]:
 for x,y in [(a,b),(b,a)]:
  root=call('combination',x,y,t); ref=call('playguide',x,y,t,[]);g={'n':root['north'],'s':root['south'],'target':t,'safety':False,'vacancies':None}
  assert ('' in (g['n'],g['s']))==('-' in (x,y));assert root['exact'] and not root.get('partial'),(x,y)
  lead=next(c for c in ref['choices'] if c['quality']=='optimal');worse=next((c for c in ref['choices'] if c['quality']=='worse'),None);paths=[]
  for start in [lead]+([worse] if worse else []):
   h=[];last=ref;steps=[]
   for pos in range(5):
    choice=start if pos==0 else next((c for c in last['choices'] if c.get('quality')=='optimal'),last['choices'][0])
    h=h+[[choice['seat'],choice['card']]];nxt=call('playguide',x,y,t,h);steps.append({'history':h,'prior':last,'result':nxt});last=nxt
    if last['finished'] or not last['choices']:break
   paths.append(steps)
  cases.append({'input':[x,y],'g':g,'root':root,'reference':ref,'paths':paths});print(x,y,t,'paths',[len(z) for z in paths],file=sys.stderr,flush=True)
json.dump(cases,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'))
