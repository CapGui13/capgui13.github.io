from itertools import combinations
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'base'/'Maniements'))
from engine import TargetSolver,RANKS
k=1<<RANKS.index('K')
count=0
for nl in combinations('234567',2):
 for sl in combinations([c for c in '234567' if c not in nl],2):
  for flip in (0,1):
   a,b='QJ'+''.join(nl),'A'+''.join(sl)
   if flip:a,b=b,a
   e=TargetSolver(a,b,max_seconds=8)
   wet=0
   for i in range(e.N):
    w=sum(1<<r for j,r in enumerate(e.mr) if i>>j&1);z=e.m^w
    front,back=(z,w) if flip else (w,z)
    if front&k or back==k or front.bit_count()==3:wet|=1<<i
   vals=e.tf(e.root,3);best=max(map(e.weight,vals))
   assert Fraction(best,e.denom)==Fraction(7173830,10400600),(a,b,best)
   assert wet in vals and e.weight(wet)==best,(a,b)
   assert wet in e.tbranch(e.root,0 if flip else 2,RANKS.index('A'),3),(a,b)
   count+=1
print('PASS',count,'oriented native TargetSolver certificates')
