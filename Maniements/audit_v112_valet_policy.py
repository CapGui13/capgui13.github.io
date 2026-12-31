"""Independent complete public-history certificate of the seven-card Valet exception.
All low-card realizations: two top honors in long hand, third and 10 in short.
No calls to the app or solver. Rotating both holdings exchanges E/W.
"""
import itertools
from functools import lru_cache
from fractions import Fraction
from math import comb
RANKS='23456789TJQKA'
bit=lambda c:1<<RANKS.index(c)
bits=lambda m:[i for i in range(13) if m>>i&1]
mask=lambda s:sum(bit(c) for c in s)
low=lambda m:min(bits(m)) if m else -1
high=lambda m:max(bits(m)) if m else -1
FULL=(1<<13)-1
def evaluate(n,s,w,e,hon,kind,upper,lower,lone):
    # State is four physical hands and public observations. The declarer
    # policy below receives N/S and observations only, never actual E/W.
    @lru_cache(None)
    def visit(hands,seen,voids,leader,pos,current,winner):
        n,e,s,w = hands
        if not (n or s) and not pos: return 0
        def step(seat,r):
            hs=list(hands);v=voids;ob=seen;top=current;win=winner
            if r>=0:
                assert hs[seat]>>r&1
                hs[seat]^=1<<r
                if seat%2:ob|=1<<r
                if r>top:top=r;win=seat
            else:
                assert not hs[seat]
                if seat%2:v|=1<<seat
            if pos==3:return int(win%2==0)+visit(tuple(hs),ob,v,0,0,-1,-1)
            return visit(tuple(hs),ob,v,seat if pos==0 else leader,pos+1,top,win)
        if pos and (leader+pos)%2:
            seat=(leader+pos)%4;return min(step(seat,r) for r in bits(hands[seat]) or [-1])
        seat,r=policy(n,s,seen,voids,leader,pos,current,hon,kind,upper,lower,lone)
        return step(seat,r)
    return visit((n,e,s,w),0,0,0,0,-1,-1)

def policy(n,s,seen,voids,leader,pos,current,hon,kind,upper,lower,lone):
    # Friendly holdings plus seen card/void history only, no defender holdings.
    seen_h=bool(seen&hon)
    if not pos:
        if n&upper:return 0,high(upper)
        if voids&(1<<3) and not seen_h and s&bit('T') and s&lone:
            return 0,low(n)
        if s&lone:return 2,high(lone)
        if seen_h and s&bit('T'):return 2,high(bit('T'))
        return (0,high(n)) if n else (2,high(s))
    seat=(leader+pos)%4;hand=n if seat==0 else s
    if seat==2 and leader==0 and voids&(1<<3) and not (n&upper) and not seen_h and s&bit('T') and s&lone:
        return seat,high(bit('T'))
    if seat==2 and leader==0 and voids&(1<<3) and current==high(hon) and s&lone:
        return seat,high(lone)
    return seat,low(hand)

def main():
    worlds=0;deals=0
    for lone,pair in [('A','KQ'),('K','AQ'),('Q','AK')]:
        for lows in itertools.combinations('234567',2):
            for other in [c for c in '234567' if c not in lows]:
                north=pair+''.join(lows);south=lone+'T'+other
                n,s,j=mask(north),mask(south),bit('J')
                missing=bits(FULL^n^s);num=0
                for split in range(1<<len(missing)):
                    w=sum(1<<r for i,r in enumerate(missing) if split>>i&1)
                    e=FULL^n^s^w;holder=w if w&j else e
                    good=evaluate(n,s,w,e,j,'J7',bit(pair[0]),bit(pair[1]),bit(lone))>=4
                    assert good==(holder.bit_count()<=3 or e.bit_count()==6),(north,south,w)
                    if good:num+=comb(26-len(missing),13-w.bit_count())
                    worlds+=1
                assert Fraction(num,comb(26,13))==Fraction(883,1610)
                deals+=1
    print(deals,'concrete families,',worlds,'allocations + rotation; exact 883/1610')
if __name__=='__main__':main()
