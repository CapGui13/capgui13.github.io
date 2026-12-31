import sys,itertools,time
from fractions import Fraction
sys.path.insert(0,'base')
from engine import *
start=perf_counter();count=0
for lone,pair in [('A','KQ'),('K','AQ'),('Q','AK')]:
 for lows in itertools.combinations('234567',2):
  for other in [c for c in '234567' if c not in lows]:
   for flip in [False,True]:
    a=pair+''.join(lows);b=lone+'T'+other
    if flip:a,b=b,a
    e=TargetSolver(a,b,max_seconds=5)
    rank=1<<RANKS.index('J');mask=0
    for i in range(e.N):
     w=sum(1<<r for k,r in enumerate(e.mr) if i>>k&1);z=e.m^w
     holder=w if w&rank else z
     first=w if flip else z
     if holder.bit_count()<=3 or first.bit_count()==6:mask|=1<<i
    vals=e.tf(e.root,4);best=max(map(e.weight,vals))
    assert Fraction(best,e.denom)==Fraction(883,1610),(a,b,best)
    assert mask in vals and e.weight(mask)==best,(a,b,mask)
    seat=2 if flip else 0
    for r in pair:
     assert mask in e.tbranch(e.root,seat,RANKS.index(r),4),(a,b,r)
    count+=1
    if count%120==0:print(count,'elapsed',round(perf_counter()-start,2),flush=True)
print('PASS',count,'elapsed',round(perf_counter()-start,2))
