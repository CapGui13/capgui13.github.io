"""Independent fixed public policy for four-four with two honors and ten together.
The V120 evaluator uses only declared own cards and public observations and
admits any legal defense; with three lows opposite, verify a distinct family.
"""
from audit_v120_valet_long import fixed
import engine,sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from fractions import Fraction
from math import comb
from time import perf_counter

def verify(case):
    lone,low,other=case
    a=''.join(r for r in 'AKQ' if r!=lone)+'T'+low;b=lone+''.join(other)
    missing=tuple(r for r in engine.RANKS if r not in a+b)
    successes=0;cash=0
    for mask in range(32):
        w=frozenset(r for i,r in enumerate(missing) if mask>>i&1);e=frozenset(missing)-w
        won=fixed(lone,low,other,w,e)==4
        expected='J' in w or ('J' in e and len(e)<=3)
        assert won==expected,(a,b,w,e,won,expected)
        successes+=comb(21,13-len(w))*won
        cash+=comb(21,13-len(w))*(fixed(lone,low,other,w,e,False)==4)
    assert Fraction(successes,comb(26,13))==Fraction(399,460)
    assert Fraction(cash,comb(26,13))<Fraction(399,460)
    for n,s in [(a,b),(b,a)]:
        t=engine.TargetSolver(n,s,max_seconds=60,max_states=2500000)
        values=t.tf(t.root,4);best=Fraction(max(map(t.weight,values)),t.denom)
        assert best==Fraction(399,460),(n,s,best)
        seat=0 if n==b else 2
        actual=Fraction(max(map(t.weight,t.tbranch(t.root,seat,engine.RANKS.index(lone),4))),t.denom)
        assert actual==best,(n,s,actual,best)
    return a,b,str(Fraction(cash,comb(26,13)))

if __name__=='__main__':
 cases=[(lone,low,other) for lone in 'AKQ' for low in '234567' for other in combinations([r for r in '234567' if r!=low],3)]
 start=perf_counter();workers=int(sys.argv[1]) if len(sys.argv)>1 else 1
 with ProcessPoolExecutor(workers) as e:
  cash=set()
  for i,(a,b,v) in enumerate(e.map(verify,cases,chunksize=1),1):
   cash.add(v)
   if i%30==0:print(i*2,'orientations,',i*32,'allocations',flush=True)
 print('PASS',len(cases)*2,'native orientations,',len(cases)*32,'independent allocations; optimum 399/460, cash',sorted(cash),'time',round(perf_counter()-start,2),flush=True)
