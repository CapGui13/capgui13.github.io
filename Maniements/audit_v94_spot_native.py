import sys,json,time,importlib.util
from fractions import Fraction
from pathlib import Path
p=Path(sys.argv[1])/'engine.py';spec=importlib.util.spec_from_file_location('reference',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for line in open(sys.argv[2]):
 r=json.loads(line);b=r['best'];
 if not b:continue
 t=r['t'];ok=True;checked=[];start=time.monotonic()
 for k in ('a','b'):
  x=b[k];n,s=x['n'],x['s']
  try:
   e=m.TargetSolver(n,s,max_seconds=4,max_states=500000)
   values={}
   for seat,rank,group in e.decl_moves(e.root):
    v=max(map(e.weight,e.tbranch(e.root,seat,rank,t)))
    for rr in group:values[('N' if seat==0 else 'S')+':'+m.RANKS[rr]]=v
   optimum=max(values.values());scaled=Fraction(optimum,e.denom)*10400600
   best=sorted(k for k,v in values.items() if v==optimum);assert scaled==x['score'] and best==sorted(x['best']),(x,values,scaled,best)
   checked.append(dict(values=values,denom=e.denom,best=best));
  except Exception as exc:
   ok=False;checked.append({'error':str(exc)});break
 if not ok: raise AssertionError((r["family"],checked))
 print(json.dumps({**r,'verified':ok,'native':checked,'elapsed':time.monotonic()-start}),flush=True)
