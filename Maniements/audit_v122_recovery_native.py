"""Generate genuine time-limited exact partial results and independent native references."""
import json,sys,engine
cases=[('ARV','4','first'),('4','ARV','first'),('R9','A107654','middle'),('A107654','R9','middle'),('ARD','2','vanish'),('2','ARD','vanish')]
results=[]
for n,s,kind in cases:
 a,b,flip=engine.canonical(*engine.materialize(n,s)[0][0])
 for i in range(12):
  engine._cache.data.clear()
  seconds=(.001,.005,.01,.025)[i%4] if kind in ('first','vanish') else (.012,.017,.021,.025,.03,.035)[i%6]
  p=engine.rotated(engine._dict.fast_targets(a,b,lambda:False,seconds=seconds,states=500000),flip)
  rows={r['target']:r['percent'] for r in p['curve']}
  if kind in ('first','vanish') and rows[3] is None and all(x in [None,100] for x in rows.values()):break
  if kind=='middle' and rows[6] is not None and rows[5] is None and rows[4]==100:break
 else:raise AssertionError((n,s,rows))
 p['pattern']={'generic':False,'tested':1,'total':1,'difference':False,'invariant':True}
 engine._cache.data.clear()
 def call(action,**kw):
  x=json.loads(engine.web_call(json.dumps(dict(action=action,n=n,s=s,**kw))));assert x['status']==200,x;return x['body']
 full=call('recover')
 if kind=='vanish':assert all(r['percent']==100 for r in full['curve'])
 for r in p['curve']:
  if r['percent'] is not None:assert r['fraction']==next(x['fraction'] for x in full['curve'] if x['target']==r['target'])
 dep=call('departures',targets=[r['target'] for r in full['curve'] if r['percent'] is not None])
 results.append(dict(n=n,s=s,kind=kind,partial=p,full=full,dep=dep))
 print(n,s,seconds,rows,[(x['target'],x['percent']) for x in full['curve']],flush=True)
json.dump(results,open(sys.argv[1],'w'),ensure_ascii=False)
