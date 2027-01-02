"""Independent target DP for the real partial comparison; no synthetic scores."""
import engine,contextlib,json,math,os,sys
from pathlib import Path
root=Path(__file__).parent
legacy=json.loads((root/'rank-proofs-v1.json').read_text());extra=json.loads((root/'rank-proofs-v3-fallback.json').read_text())
assert engine.rank_proofs_install(json.dumps({**legacy,'curves':{**extra['curves'],**legacy['curves']}}))
# Exact independent score for every materialized holding, rather than relying
# on the scan's grouped curves or its previous output.
proof={}
for a,b in engine.materialize('R9xxx','V')[0]:
 solver=engine.TargetSolver(a,b,max_seconds=30,max_states=2500000)
 v=max(solver.weight(x) for x in solver.tf(solver.root,3))
 proof[a+'/'+b]=v*100/solver.denom
 print(a,b,v,solver.denom,flush=True)
assert len(proof)==20
assert len(set(proof.values()))>1
expected={}
for inv in [False,True]:
 n,s=('V','R9xxx') if inv else ('R9xxx','V')
 ex=engine.materialize(n,s)[0];buckets=[]
 for rank in engine.LOW:
  parts=[[],[],[]]
  for a,b in ex:
   v=proof[(b+'/'+a) if inv else (a+'/'+b)]
   parts[0 if rank in a else 1 if rank in b else 2].append(v)
  bounds=[{'range':[min(v),max(v)],'count':len(v)} if v else None for v in parts]
  if len({tuple(v['range']) for v in bounds if v})>1:buckets.append({'rank':rank,'target':3,'locations':bounds})
 expected[n+'/'+s]=buckets
 engine._cache.data.clear()
 with open(os.devnull,'w') as sink, contextlib.redirect_stdout(sink): q=engine._dict.scan_objectives(n,s,quick=True)
 print('scan',n,s,q['curve_counts'],q['rank_effects'],flush=True)
 if q['curve_counts'][2]==q['total']:
  actual=[{'rank':r['rank'],**t} for r in q['rank_effects'] for t in r['targets'] if t['target']==3]
  if 'V123' not in sys.argv:
   assert actual==buckets,(actual,buckets)
  else:
   if any(x<q['total'] for x in q['curve_counts']): assert not actual
 assert all(q['curve_counts'][t['target']-1]==q['total'] for r in q['rank_effects'] for t in r['targets'])
 assert q['curve'][2]==[min(proof.values()),max(proof.values())] if q['curve_counts'][2]==q['total'] else True
print(json.dumps(expected,ensure_ascii=False),flush=True)
