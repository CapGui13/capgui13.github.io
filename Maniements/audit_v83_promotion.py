"""Independent seeded regression, reference V82 and cache migration. Pass old engine path and rust payload NDJSON."""
import sys,json,time,random,importlib.util,concurrent.futures,collections
from pathlib import Path
import engine as new
from fractions import Fraction
spec=importlib.util.spec_from_file_location('reference',sys.argv[1]);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def query(m,n,s,seed=None):
 m._cache=m.WebCache();m._dict=m.Dictionary(m._cache)
 if seed:
  r=json.loads(m.web_call(json.dumps(dict(action='hybrid-seed',n=n,s=s,seed=seed))))
  if r['status']==200:return r['body'],True
  assert r['status']==409 and not m._cache.data
 r=json.loads(m.web_call(json.dumps(dict(action='combination',n=n,s=s))))
 assert r['status']==200,r
 return r['body'],False
def result(body):
 details={r['target']:r for r in body.get('rows',body['curve'])}
 return {r['target']:(None if r.get('fraction') is None else Fraction(r['fraction']),details.get(r['target'],{}).get('safety',{}).get('guaranteed',0)) for r in body['curve']}
def check(x):
 n,s=x['n'],x['s'];t=time.monotonic()
 a,_=query(old,n,s);o=old.cache_export()
 b,fast=query(new,n,s,{'layouts':x['layouts'],'result':x['targets']})
 ra,rb=result(a),result(b)
 for k,v in ra.items():
  if v[0] is not None:
   assert v[0]==rb[k][0],(n,s,k,v,rb[k])
   assert rb[k][1]>=v[1],(n,s,k,v,rb[k])
   if rb[k][1]>v[1]:
    row=next(i for i in b.get('rows',b['curve']) if i['target']==k);a1,b1,flip=new.canonical(*new.materialize(n,s)[0][0]);e=old.JointSolver(a1,b1,max_seconds=8,max_states=500000);cert=row['safety'];assert e.joint(e.root,int(cert['need'])),(n,s,k,cert)
 # Old cache is restored under original keys, without invalidating old proofs.
 new._cache=new.WebCache();new._dict=new.Dictionary(new._cache);new.cache_restore(o)
 c=json.loads(new.web_call(json.dumps(dict(action='combination',n=n,s=s))))['body']
 assert all((v[0] is None or v[0]==result(c)[k][0]) and result(c)[k][1]>=v[1] for k,v in result(a).items()),(n,s,'cache')
 # Assert exact rotation of the complete probabilities and safety guarantees.
 d=json.loads(new.web_call(json.dumps(dict(action='combination',n=s,s=n))))['body']
 assert all((v[0] is None or v[0]==result(d)[k][0]) and result(d)[k][1]>=v[1] for k,v in result(c).items()),(n,s,'rotation')
 return {'n':n,'s':s,'seeded':fast,'goals':len(ra),'unresolved':sum(v[0] is None for v in ra.values()),'improved':sum(rb[k][1]>v[1] for k,v in ra.items()),'sec':round(time.monotonic()-t,3)}
if __name__=='__main__':
 cases=[json.loads(l) for l in open(sys.argv[2])]
 assert all('targets' in x for x in cases)
 errors=0
 with concurrent.futures.ProcessPoolExecutor(max_workers=5) as pool:
  for future in concurrent.futures.as_completed([pool.submit(check,x) for x in cases]):
   try:print(json.dumps(future.result()),flush=True)
   except Exception as e:
    errors+=1;print(json.dumps({'error':str(e)}),flush=True)
 if errors:raise SystemExit(1)
