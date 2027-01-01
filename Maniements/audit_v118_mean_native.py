"""Generate native references for ordinary mean projection, not probabilities."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import engine

def call(action,a,b,t=0,h=None,vac=None):
 q={'action':action,'n':a,'s':b,'target':t}
 if h is not None:q['history']=h
 if vac is not None:q['vacancies']=vac
 r=json.loads(engine.web_call(json.dumps(q)));assert r['status']==200,r;return r['body']

cases=[]
for a,b in [('ARV','4'),('R9','A107654'),('RD32','A1045'),('ADV10987','-'),('AR1098765','-'),('ARDV109','87'),('RDV','A10'),('A9876','R54')]:
 for x,y in [(a,b),(b,a)]:
  root=call('combination',x,y);ref=call('playguide',x,y,h=[]);g={'n':root['north'],'s':root['south'],'target':0,'safety':False,'vacancies':None}
  assert ref['complete'],(x,y,ref)
  paths=[]
  for start in [next(c for c in ref['choices'] if c['quality']=='optimal')]+[c for c in ref['choices'] if c['quality']=='worse'][:1]:
   for void in [False,True]:
    h=[];last=ref;steps=[]
    for pos in range(8):
     if last['finished']:break
     if pos==0:c=start
     elif last['phase']=='defender':c=next((v for v in last['choices'] if (v['card']=='chicane')==void),last['choices'][0])
     else:c=next((v for v in last['choices'] if v.get('quality')=='optimal'),last['choices'][0])
     h=h+[[c['seat'],c['card']]];nxt=call('playguide',x,y,h=h);steps.append({'history':h,'prior':last,'result':nxt});last=nxt
    paths.append(steps)
  cases.append({'input':[x,y],'g':g,'root':root,'reference':ref,'paths':paths})
  print(x,y,ref['best_fraction'],root.get('mean_fraction'),root.get('partial'),len(paths),file=sys.stderr,flush=True)
json.dump(cases,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'))
