from functools import lru_cache
from itertools import combinations
from math import comb
from fractions import Fraction
RANKS='23456789TJQKA'; FULL=(1<<13)-1
bit=lambda c:1<<RANKS.index(c)
bits=lambda m:[i for i in range(13) if m>>i&1]
low=lambda m:min(bits(m)) if m else -1
high=lambda m:max(bits(m)) if m else -1
mask=lambda h:sum(bit(c) for c in h)
A,K,Q,J=map(bit,'AKQJ')
def evaluate(n,s,w,e,greedy=False):
 # N has DVxx, S Axx. Each new lead may come from either hand.
 @lru_cache(None)
 def visit(hands,seen,leader,pos,current,winner,won):
  if won>=3:return True
  n,e,s,w=hands
  if not(n or s) and not pos:return False
  def step(seat,r):
   hs=list(hands);o=seen;top=current;win=winner
   if r>=0:
    assert hs[seat]>>r&1
    hs[seat]^=1<<r
    if seat%2:o|=1<<r
    if r>top:top=r;win=seat
   else:assert not hs[seat]
   if pos==3:return visit(tuple(hs),o,0,0,-1,-1,won+int(win%2==0))
   return visit(tuple(hs),o,seat if pos==0 else leader,pos+1,top,win,won)
  if pos and (leader+pos)%2:
   seat=(leader+pos)%4;return all(step(seat,r) for r in bits(hands[seat]) or [-1])
  if not pos:
   if s&A:return step(2,high(A))
   if seen&K:
    seat=0 if high(n)>high(s) else 2
    return step(seat,high(hands[seat]))
   if s and n&(Q|J): return step(2,low(s))
   seat=0 if high(n)>high(s) else 2
   return step(seat,high(hands[seat]))
  seat=(leader+pos)%4
  h=n if seat==0 else s
  if leader==2 and seat==0 and current!=high(A) and n&(Q|J):
   if current==high(K):
    r=low(n) if not greedy else low(n&(Q|J))
   else:r=low(n&(Q|J))
  else:r=low(h)
  return step(seat,r)
 return visit((n,e,s,w),0,0,0,-1,-1,0)

def main():
 failures=[];worlds=0;badgreedy=[]
 for nl in combinations('234567',2):
  for sl in combinations([c for c in '234567' if c not in nl],2):
   north='QJ'+''.join(nl);south='A'+''.join(sl);n,s=mask(north),mask(south);m=FULL^n^s;missing=bits(m);num=0
   for split in range(1<<len(missing)):
    w=sum(1<<r for i,r in enumerate(missing) if split>>i&1);e=m^w
    # S leads, W plays second, K is placed W. K singleton behind E or split 3/3.
    expected=bool(w&K or e==K or w.bit_count()==3)
    actual=evaluate(n,s,w,e)
    if actual!=expected:failures.append((north,south,w,e,expected,actual))
    if actual:num+=comb(26-len(missing),13-w.bit_count())
    if actual and not evaluate(n,s,w,e,greedy=True):badgreedy.append((north,south,w,e))
    worlds+=1
   assert Fraction(num,comb(26,13))==Fraction(7173830,10400600),(north,south,num)
 # Concrete witness: letting the interposed king win without wasting
 # D/V matters even against Kx in front and 10-9-8-7 behind.
 n,s=mask('QJ23'),mask('A45')
 assert evaluate(n,s,mask('K6'),mask('T987'))
 assert not evaluate(n,s,mask('K6'),mask('T987'),greedy=True)
 assert not failures and worlds==5760 and len(badgreedy)==1890
 print('PASS',worlds,'allocations + rotation; greedy failures',len(badgreedy),'; target fraction 7173830/10400600')
if __name__=='__main__':main()
