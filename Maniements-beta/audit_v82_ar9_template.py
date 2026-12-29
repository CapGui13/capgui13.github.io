"""Fixed two rounds with exact feasible continuations, independently proving
the proposed prose for all concrete small-card realisations."""
import importlib.util,itertools,concurrent.futures,collections,time,json
from fractions import Fraction
from pathlib import Path
src=Path(__file__).with_name('engine.py');spec=importlib.util.spec_from_file_location('reference',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
A,K,Q,J,T,NINE,EIGHT,SEVEN=[m.RANKS.index(r) for r in 'AKQJT987']
def proof(a,b,optional):
 e=m.TargetSolver(a,b,max_seconds=12,max_states=500000)
 def dfs(st,t,h):
  belief=e.belief(*st[2:6]);pos=st[7];leadseat=st[6]
  if t<=0:return (belief,)
  if len(h)>=8:return e.tf(st,t)
  if pos==0 or (leadseat+pos)%2==0:
   if len(h)==0:seat,rank=0,A
   elif len(h)==2:seat,rank=2,min(m.rankbits(st[1]))
   elif len(h)==4:
    obs=[h[1][1],h[3][1]]
    if any(r in (Q,J) for r in obs):seat,rank=0,K
    elif optional and SEVEN in set(m.rankbits(e.n|e.s)) and EIGHT in obs and any(0<=r<=5 for r in obs):seat,rank=2,T
    else:seat,rank=2,min(m.rankbits(st[1]))
   elif len(h)==6:
    seat=(leadseat+2)%4
    if h[4][1]==K:rank=min(m.rankbits(st[1]))
    elif h[4][1]==T:rank=K if h[5][1] in (Q,J) else min(m.rankbits(st[0]))
    else:rank=K if h[5][1] in (Q,J) else NINE
   else:raise AssertionError(h)
   assert rank in m.rankbits(st[0] if seat==0 else st[1]),h
   ns,g=e.advance(st,seat,rank)
   return dfs(ns,t-g,h+((seat,rank),))
  out=(belief,)
  for seat,r,legal in e.defender_moves(st,belief):
   ns,g=e.advance(st,seat,r);z=dfs(ns,t-g,h+((seat,r),));unaffected=belief&~legal
   if legal in z:continue
   out=e.prune(x&(unaffected|v) for x in out for v in z)
   if out==(0,):break
  return out
 mask=max(dfs(e.root,3,()),key=e.weight)
 opt=max(map(e.weight,e.tf(e.root,3)))
 return str(Fraction(e.weight(mask),e.denom)),str(Fraction(opt,e.denom)),mask
def run(x):
 a,b=x;c=proof(a,b,False);d=proof(a,b,True)
 if c[1]=='578/805' and '7' not in a+b:
  assert c[0]==c[1]
  e=m.TargetSolver(a,b,max_seconds=8);bad=0
  for w in range(e.N):
   east={m.RANKS[r] for i,r in enumerate(e.mr) if not w>>i&1}
   if len(east)>=4 and {'Q','J'}<=east or len(east)==2 and len({'Q','J'}&east)==1:bad|=1<<w
  assert e.all^c[2]==bad
 return [a,b,*c[:2],*d[:2],c[2]==d[2]]
if __name__=='__main__':
 pairs=m.materialize('AR9x','Xxx')[0];start=time.monotonic();print(len(pairs),flush=True)
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
  for row in pool.map(run,pairs):print('RESULT '+json.dumps(row),flush=True)
 print('elapsed',time.monotonic()-start,flush=True)
