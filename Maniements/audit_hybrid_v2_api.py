import sys,json,time,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import engine as m
cases=[json.loads(l) for l in open(sys.argv[1])];
def call(action,n,s,**kwargs):return json.loads(m.web_call(json.dumps(dict(action=action,n=n,s=s,**kwargs))))
for i in [180,181,182,0,6,12,30,36,60,66,90,120,150,179]:
 x=cases[i];n,s=x['n'],x['s'];seed={'layouts':x['layouts'],'result':x['targets']};m._cache=m.WebCache();m._dict=m.Dictionary(m._cache);r=call('hybrid-seed',n,s,seed=seed)
 if r['status']==409:
  assert not m._cache.data;print('Fallback clean',n,s,flush=True);continue
 assert r['status']==200,r;body=r['body']; assert body['pattern']['total']==1;print('Accepted',n,s,flush=True)
 for row in body['curve']:
  if row.get('percent') and row.get('advice'):
   t=row['target'];g=call('guide',n,s,target=t,observed=[]);assert g['status']==200,(n,s,t,g)
   play=call('playguide',n,s,target=t,history=[],warm=True);assert play['status']==200,(n,s,t,play)
   if row.get('safety'):
    g=call('guide',n,s,target=t,observed=[],safety=True);assert g['status']==200,(n,s,t,g)
    play=call('playguide',n,s,target=t,history=[],safety=True,warm=True);assert play['status']==200,(n,s,t,play)
 saved=m.cache_export();m._cache=m.WebCache();m._dict=m.Dictionary(m._cache);m.cache_restore(saved);restored=call('combination',n,s);assert restored['status']==200 and restored['body']['curve']==body['curve'];print('Guide, sécurité et cache OK',n,s,flush=True)
 if i in (180,181):
  mean=call('joint',n,s);assert mean['status']==200 and mean['body']['mean']>0;print('Moyenne à la demande OK',mean['body']['mean'],flush=True)
print('PASS')
