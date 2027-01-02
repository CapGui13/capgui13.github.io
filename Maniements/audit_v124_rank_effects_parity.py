"""Compare complete and incomplete native scan outputs with V123."""
import engine,json,os,contextlib,sys
from pathlib import Path
if len(sys.argv)==3:
 a=list(map(json.loads,Path(sys.argv[1]).read_text().splitlines()))
 b=list(map(json.loads,Path(sys.argv[2]).read_text().splitlines()))
 assert len(a)==len(b)==14
 complete=0; shared=0
 for x,y in zip(a,b):
  assert (x['n'],x['s'],x['total'])==(y['n'],y['s'],y['total'])
  if all(v==x['total'] for v in x['curve_counts']+y['curve_counts']):
   assert x==y;complete+=1
  else:
   for i in range(len(x['curve'])):
    if x['curve_counts'][i]==x['total']==y['curve_counts'][i]:
     assert x['curve'][i]==y['curve'][i];shared+=1
 assert complete>=2 and shared>=10
 print('Complete payloads identical:',complete,'shared proved partial thresholds:',shared)
 sys.exit()
legacy=json.loads(Path('rank-proofs-v1.json').read_text());extra=json.loads(Path('rank-proofs-v3-fallback.json').read_text())
assert engine.rank_proofs_install(json.dumps({**legacy,'curves':{**extra['curves'],**legacy['curves']}}))
for n,s in [('R9','AXxxxx'),('AXxxxx','R9'),('A','D108xx'),('D108xx','A'),('D4','98753x'),('98753x','D4'),('9','RVx'),('RVx','9'),('AD108x','-'),('-','AD108x'),('9x','D10xx'),('D10xx','9x'),('R9xxx','V'),('V','R9xxx')]:
 engine._cache.data.clear()
 with open(os.devnull,'w') as sink, contextlib.redirect_stdout(sink): q=engine._dict.scan_objectives(n,s,quick=True)
 assert all(q['curve_counts'][t['target']-1]==q['total'] for r in q['rank_effects'] for t in r['targets'])
 print(json.dumps({'n':n,'s':s,**q}),flush=True)
