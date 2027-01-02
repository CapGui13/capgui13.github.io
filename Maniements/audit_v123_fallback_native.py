"""Check supplemental curves on every concrete realization, then bounded native scans."""
import engine,json,gzip,sys,time,contextlib,os
from pathlib import Path
root=Path(__file__).parent
legacy=json.loads((root/'rank-proofs-v1.json').read_text())
extra=json.loads((root/'rank-proofs-v3-fallback.json').read_text())
archive=json.loads(gzip.decompress((root/'rank-scan-v3.bin').read_bytes()))
assert extra['denominator']==archive['denominator']==legacy['denominator']==10400600
assert len(extra['curves'])==236 and not set(extra['curves'])&set(legacy['curves'])
for k,v in extra['curves'].items():assert archive['curves'][k]==v
merged={**legacy,'curves':{**extra['curves'],**legacy['curves']}}
assert engine.rank_proofs_install(json.dumps(merged))
cases=json.loads(Path(sys.argv[1]).read_text())
seen=set();count=0
for row in cases:
 for n,s in [(row['n'],row['s']),(row['s'],row['n'])]:
  for a,b in engine.materialize(n,s)[0]:
   sig=engine.comparison_rank_signature(a,b)
   key=''.join('z' if x<0 else format(x,'x')+format(y,'x') for x,y in sig)
   if key not in extra['curves']:continue
   expected=[100*v/10400600 for v in archive['curves'][key]]
   assert engine.rank_proof_curve(sig,max(len(a),len(b)))==expected
   seen.add(key);count+=1
assert seen==set(extra['curves'])
print('Native archive parity:',len(seen),'signatures,',count,'oriented realizations')
for n,s in [('R9xxx','V'),('9x','D10xx'),('AD108x','-'),('9','RVx'),('R109xx','-'),('RV9x','x')]:
 for mode,data in [('base',legacy),('candidate',merged)]:
  engine._cache.data.clear();assert engine.rank_proofs_install(json.dumps(data))
  t=time.monotonic()
  with open(os.devnull,'w') as sink, contextlib.redirect_stdout(sink):
   q=engine._dict.scan_objectives(n,s,quick=True)
  print(n,s,mode,round(time.monotonic()-t,2),q['total'],q['curve_counts'],q['curve'],flush=True)
