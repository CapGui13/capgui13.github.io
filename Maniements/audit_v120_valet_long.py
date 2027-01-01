"""Independently verify the explicit short-honor, probe, conditional-finesse policy.
No hidden cards influence the policy; the adversaries select all legal replies.
Run in the Maniements directory, optionally with --workers N.
"""
import engine
import sys
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
from fractions import Fraction
from itertools import combinations
from functools import lru_cache
from math import comb
# 0 long, 2 short. 1 immediately after long (behind the long hand
# when leading towards it from short), 3 in front of long.
def fixed(top_short, low_long, low_short, w, e, allow_finesse=True):
    l=frozenset(set("AKQ")-{top_short}|{'T',low_long}); s=frozenset({top_short,*low_short})
    def rank(r):return engine.RANKS.index(r) if r else -1
    V='J'
    @lru_cache(None)
    def play(l,s,w,e,trick,missed_e,valet_gone):
        if not l and not s:return 0
        # lead and exact opposite response. N=0, E=1, S=2, W=3.
        if trick==0:lead=2; card=top_short
        elif trick==1:lead=0; card=max(l,key=rank)
        elif trick==2:
            lead=2 if allow_finesse and missed_e and not valet_gone else 0
            card=min(s,key=rank) if lead==2 else max(l,key=rank)
        else:lead=0;card=max(l,key=rank)
        hands=[l,e,s,w]
        def branch(pos,seen,hands):
            if pos==4:
                winner=max(seen,key=lambda k:rank(k[1]))[0]
                played={r for p,r in seen}
                return int(winner in (0,2))+play(hands[0],hands[2],hands[3],hands[1],trick+1,missed_e or any(p==1 and not r for p,r in seen),valet_gone or V in played)
            seat=(lead+pos)%4; h=hands[seat]
            if not h:options=['']
            elif pos==0:options=[card]
            elif seat in (1,3):options=sorted(h,key=rank)
            elif trick==2 and lead==2:
                # only remaining long honor and 10; interposed V is covered
                # by honor, else 10 (including a chicane ahead).
                front=seen[-1][1]
                options=[max(h,key=rank) if front==V else min(h,key=rank)]
            else:options=[min(h,key=rank)]
            values=[]
            for r in options:
                nxt=list(hands)
                if r:assert r in h;nxt[seat]=h-{r}
                values.append(branch(pos+1,seen+[(seat,r)],nxt))
            return min(values)
        return branch(0,[],hands)
    return play(l,s,w,e,0,False,False)

def verify_policy(case):
    short,lowlong,lowshort=case
    long=''.join(r for r in 'AKQ' if r!=short)+'T'+lowlong;s=short+''.join(lowshort)
    miss=''.join(r for r in engine.RANKS if r not in long+s)
    opt=Fraction(1961,3220);wins=0;cash_wins=0
    for mask in range(64):
        w=frozenset(r for i,r in enumerate(miss) if mask>>i&1);e=frozenset(miss)-w
        won=fixed(short,lowlong,lowshort,w,e)==4
        expected=(len(w)<=3 or len(w)>=5) if 'J' in w else len(e)<=3
        assert won==expected,(long,s,w,e,won,expected)
        wins+=comb(20,13-len(w))*won
        cash_wins+=comb(20,13-len(w))*(fixed(short,lowlong,lowshort,w,e,False)==4)
    assert Fraction(wins,comb(26,13))==opt
    assert Fraction(cash_wins,comb(26,13))==Fraction(871,1610)
    return long,s

def verify(case):
    long,s=verify_policy(case);short=case[0];opt=Fraction(1961,3220)
    for a,b in [(long,s),(s,long)]:
        t=engine.TargetSolver(a,b,max_seconds=60)
        vals=t.tf(t.root,4)
        prob=Fraction(max(map(t.weight,vals)),t.denom)
        assert prob==opt,(a,b,prob)
        seat=0 if a==s else 2
        assert Fraction(max(map(t.weight,t.tbranch(t.root,seat,engine.RANKS.index(short),4))),t.denom)==opt
    return long,s

if __name__=='__main__':
    cases=[(short,lowlong,lowshort) for short in 'AKQ' for lowlong in '234567' for lowshort in combinations([r for r in '234567' if r!=lowlong],2)]
    start=perf_counter();workers=int(sys.argv[sys.argv.index('--workers')+1]) if '--workers' in sys.argv else 1
    if workers==1:
        for i,case in enumerate(cases,1):
            verify(case)
            if i%30==0:print(i*2,'orientations,',i*64,'allocations',flush=True)
    else:
        with ProcessPoolExecutor(workers) as executor:
            for i,_ in enumerate(executor.map(verify,cases,chunksize=1),1):
                if i%30==0:print(i*2,'orientations,',i*64,'allocations',flush=True)
    print('PASS',len(cases)*2,'native orientations,',len(cases)*64,'independent allocations and rotation,',round(perf_counter()-start,2),'seconds')
    extended=[(short,lowlong,lowshort) for short in 'AKQ' for lowlong in '23456789' for lowshort in combinations([r for r in '23456789' if r!=lowlong],2) if any(r in '89' for r in (lowlong,*lowshort))]
    for case in extended:verify_policy(case)
    print('PASS all',len(cases)+len(extended),'fixed-policy families,',(len(cases)+len(extended))*64,'allocations; including 8/9 only when runtime fraction is exact 1961/3220')
