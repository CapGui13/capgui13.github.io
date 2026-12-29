"""Exact fixed first-two-round template, then certified continuation; no network."""
import engine as m
from fractions import Fraction as F

def proof(a,b,intermediate,duck=False):
 e=m.TargetSolver(a,b,max_seconds=8);lead=min(m.rankbits(e.n));K=m.RANKS.index('K');Q=m.RANKS.index('Q');A=m.RANKS.index('A');nine=m.RANKS.index(intermediate);V=m.RANKS.index('J');T=m.RANKS.index('T')
 def dfs(st,t,h):
  belief=e.belief(*st[2:6]);pos=st[7];leadseat=st[6]
  if t<=0:return (belief,)
  if len(h)>=8:return e.tf(st,t)
  if pos==0 or (leadseat+pos)%2==0:
   if len(h)==0:seat,rank=0,lead
   elif len(h)==2:seat,rank=2,min(m.rankbits(e.s)) if h[1][1]==K else Q
   elif len(h)==4:
    # If the Dame won, cash A. If the King was interposed, cash A
    # then the preserved Dame. If Dame was captured behind, attack A9.
    if h[2][1]==Q and h[3][1]==K:seat,rank=2,min(m.rankbits(st[1]))
    else:seat,rank=0,A
   elif len(h)==6:
    seat=(leadseat+2)%4
    if h[2][1]==Q and h[3][1]==K:
     r=h[5][1]
     rank=min(m.rankbits(st[0])) if duck and r>nine and r<A else A if r>nine and r<A else nine
    else:rank=min(m.rankbits(st[1]))
   else:raise AssertionError(h)
   ns,g=e.advance(st,seat,rank)
   return dfs(ns,t-g,h+((seat,rank),))
  out=(belief,)
  for seat,r,legal in e.defender_moves(st,belief):
   ns,g=e.advance(st,seat,r);z=dfs(ns,t-g,h+((seat,r),));unaffected=belief&~legal
   if legal in z:continue
   out=e.prune(x&(unaffected|v) for x in out for v in z)
   if out==(0,):break
  return out
 mask=max(dfs(e.root,2,()),key=e.weight)
 return F(e.weight(mask),e.denom),mask,e


from collections import Counter
for intermediate in '89TJ':
  pattern='A'+intermediate+'xx'
  stats=Counter()
  for a,b in m.materialize(pattern,'Dxxx')[0]:
   v,mask,e=proof(a,b,intermediate)
   opt=F(max(map(e.weight,e.tf(e.root,2))),e.denom)
   # classify single failing layout if the missing King is alone in West
   kbit=1<<e.mr.index(m.RANKS.index('K'))
   stats[(str(v),str(opt),e.all^mask==1<<kbit)]+=1
   # The specific failure allocations, ignoring interchangeable small ranks.
   failures=[]
   for world in m.rankbits(e.all^mask):
    west=''.join(m.RANKS[r] if r>=6 else 'x' for j,r in reversed(list(enumerate(e.mr))) if world&(1<<j))
    east=''.join(m.RANKS[r] if r>=6 else 'x' for j,r in reversed(list(enumerate(e.mr))) if not world&(1<<j))
    failures.append((west,east))
   known={'8':(('K','JT9x'),('KJT9','x'),('KJT9x','')),'9':(('K','JT8x'),),'J':()}
   if intermediate in known:assert tuple(sorted(failures))==known[intermediate],(a,b,failures)

  print(pattern,stats,flush=True)
  assert sum(stats.values())==60
  expected={'8':('85/92','85/92',False),'9':('447/460','447/460',True),'T':('447/460','1',True),'J':('1','1',False)}
  assert stats=={expected[intermediate]:60},(pattern,stats)
