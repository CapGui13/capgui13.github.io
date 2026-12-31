import sys,itertools,time
from fractions import Fraction
sys.path.insert(0,'base')
from engine import *
start=perf_counter();count=0;valid=0;invalid=0
for lone,pair in [('A','KQ'),('K','AQ'),('Q','AK')]:
 for lows in itertools.combinations('234567',2):
  for other in itertools.combinations([c for c in '234567' if c not in lows],2):
   for flip in [False,True]:
    a=lone+'T'+''.join(lows);b=pair+''.join(other)
    if flip:a,b=b,a
    e=TargetSolver(a,b,max_seconds=5)
    # First defender when leading from the two-honor hand toward the fork.
    # After A/K/Q, the last defender on that finesse must not hold J fourth+.
    front='W' if not flip else 'E'
    mask=0;j=1<<RANKS.index('J')
    for i in range(e.N):
     w=sum(1<<r for k,r in enumerate(e.mr) if i>>k&1);z=e.m^w
     last=z if front=='W' else w
     if not(last&j and last.bit_count()>=4):mask|=1<<i
    vals=e.tf(e.root,4);best=max(map(e.weight,vals))
    proven=Fraction(best,e.denom)==Fraction(399,460) and mask in vals and e.weight(mask)==best
    # The first available top card from the two-honor side must permit this certificate.
    seat=0 if flip else 2
    for r in pair:
     if proven:proven=mask in e.tbranch(e.root,seat,RANKS.index(r),4)
    if proven:valid+=1
    else:invalid+=1
    if not any(c in a+b for c in '89'):assert proven,(a,b,best)
    count+=1
    if count%420==0:print(count,valid,invalid,'elapsed',round(perf_counter()-start,2),flush=True)
print('PASS',count,valid,invalid,'elapsed',round(perf_counter()-start,2))
