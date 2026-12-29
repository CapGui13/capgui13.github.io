import sys,json,time,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import engine as m
from fractions import Fraction
cases=[json.loads(l) for l in open(sys.argv[1])];lookup={(x['n'],x['s']):x for x in cases};chosen=[cases[i] for i in [*range(0,180,9),180,181,182]]+[lookup[('KJ832','T7')],lookup[('AQ86432','T7')]]
checks=0;unknown=0;safety=0;count=0
for x in chosen:
 n,s=x['n'],x['s'];m._cache=m.WebCache();m._dict=m.Dictionary(m._cache);seed={'layouts':x['layouts'],'result':x['targets']};q={'action':'hybrid-seed','n':n,'s':s,'seed':seed};r=json.loads(m.web_call(json.dumps(q)))
 if r['status']==409: print('Fallback',n,s,flush=True);continue
 assert r['status']==200,r;body=r['body'];count+=1
 for row in body['curve']:
  t=row['target'];# use original exact TargetSolver per fixed root lead independently from Rust
  e=m.TargetSolver(n,s,max_seconds=4,max_states=450000,max_frontier=16000,max_pairs=3500000)
  for seat,rank,group in e.decl_moves(e.root):
   try:
    e.deadline=m.perf_counter()+2
    score=Fraction(max(map(e.weight,e.tbranch(e.root,seat,rank,t))),e.denom)
   except m.ComplexityLimit:
    unknown+=len(group);continue
   for c in group:
    label=m.safety_action(seat,c);assert Fraction(body['root_actions'][label][t])==score,(n,s,t,label,score,body['root_actions'][label][t]);checks+=1
  if row.get('safety'):
   g=json.loads(m.web_call(json.dumps({'action':'guide','n':n,'s':s,'target':t,'safety':True,'observed':[]})));assert g['status']==200,(n,s,t,g);safety+=1
 # Warm cache: exact rendered payload and root table preserved.
 saved=m.cache_export();m._cache=m.WebCache();m._dict=m.Dictionary(m._cache);m.cache_restore(saved);rest=json.loads(m.web_call(json.dumps({'action':'combination','n':n,'s':s})));assert rest['status']==200 and rest['body']==body,(n,s)
 print('PASS',n,s,checks,'unknown',unknown,'safety',safety,flush=True)
 if (n,s)==('K9','AT7654'):
  expected=body['root_actions'];updates=[];res=m._dict.departure_result(n,s,[4,5,6],lambda:False,lambda x:updates.append(x));assert updates and all(updates[0]['root_actions'][k][1:]==v[1:] for k,v in expected.items());assert all(res['root_actions'][k][1:]==v[1:] for k,v in expected.items());print('Root cache + mean table PASS',flush=True)
print('TOTAL',count,'root checks',checks,'unresolved independent',unknown,'security guides',safety,flush=True)
