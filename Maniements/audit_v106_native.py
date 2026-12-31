import sys,json,collections
sys.path.insert(0,'baseline-site/Maniements')
from engine import Dictionary,materialize,observed_rank,frcard
D=Dictionary.__new__(Dictionary)
allrows=[json.loads(l)['body'] for l in open('render-corpus.jsonl') if json.loads(l).get('body')]
results=[];counts=collections.Counter()
for j in allrows:
 n,s=j['north'],j['south']
 a,b=materialize(n,s)[0][0];missing=[frcard(r) for r in range(13) if r not in {observed_rank(c) for c in a+b}]
 if not missing:continue
 for d in j.get('curve',[]):
  root=d.get('first_action') or d.get('witness_first_action')
  if not root or not d.get('first_replies') or not (d.get('percent') is not None and 0<d['percent']<100):continue
  t=d['target'];lead=0 if root[0]=='N' else 2;rr=frcard(observed_rank(root[2]));replies=dict(d['first_replies'])
  if set(replies)!=set(missing)|{'chicane'}:continue
  branch=[]
  for side in (0,1):
   states=[]
   for r in missing:
    first,last=('chicane',r) if side==0 else (r,'chicane')
    hist=[[lead,rr],[(lead+1)%4,first],[(lead+2)%4,replies[first]],[(lead+3)%4,last]]
    x=D.playguide(n,s,t,hist)
    states.append(x['objective_status']=='impossible' and x.get('best_fraction','0')=='0')
    counts['states']+=1
   branch.append(all(states))
  results.append({'n':n,'s':s,'target':t,'branch':branch,'lines':(d.get('teaching') or {}).get('lines'),'title':d.get('advice')})
  counts['goals']+=1;counts['both']+=all(branch);counts['either']+=any(branch)
print(dict(counts));json.dump(results,open('void-findings.json','w'),ensure_ascii=False)
