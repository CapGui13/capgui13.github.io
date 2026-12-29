"""Independent validation of the natural floor underlying MS indicators.

Compare the worst-case fixed cash/establishment line when all adverse
cards are in one hand against ALL allocations between two defenders,
with mandatory following. No engine import; only the solver payload
is used for the known holdings and its already-proved guarantees.

Usage: python audit_natural_floor.py corpus1.jsonl [corpus2.jsonl ...]
"""
from functools import lru_cache
import sys, json, re

ranks = '23456789TV DRA'.replace(' ', '')
def card_rank(c):
    return {'10':8,'V':9,'D':10,'R':11,'A':12}.get(c, int(c)-2 if c.isdigit() else -1)
def parse(h):
    return sorted(card_rank(c) for c in re.findall(r'10|[ARDV2-9]',h))

def proof(n,s):
    a,b=parse(n),parse(s)
    present=set(a+b);missing=sorted(set(range(13))-present)
    assert len(present)==len(a)+len(b)
    leads=[]
    while a or b:
        lead,other=(a,b) if (a[-1] if a else -1)>(b[-1] if b else -1) else (b,a)
        leads.append(lead.pop())
        if other:other.pop(0)
    full=(1<<len(missing))-1
    @lru_cache(None)
    def worst(i,w,e):
        if i==len(leads):return 0
        if not w and not e:return len(leads)-i
        # The opponent must follow if holding any remaining card.
        choices=lambda m: [(1<<k,missing[k]) for k in range(len(missing)) if m&(1<<k)] if m else [(0,-1)]
        return min(int(leads[i]>max(wr,er))+worst(i+1,w^wb,e^eb)
                   for wb,wr in choices(w) for eb,er in choices(e))
    one_side=worst(0,full,0)
    exhaustive=min(worst(0,w,full^w) for w in range(full+1))
    return one_side,exhaustive,full+1,worst.cache_info().currsize

if __name__=='__main__':
    count=allocs=states=shown=0
    for filename in sys.argv[1:]:
        for line in open(filename):
            if not line.startswith('RESULT '):continue
            rec=json.loads(line[7:]);j=rec.get('body',{})
            if rec.get('status')!=200 or not j.get('curve'):continue
            if 'north' not in j or 'south' not in j:continue
            a,b,w,q=proof(j['north'],j['south'])
            assert a==b,(rec['input'],a,b)
            guaranteed=max([x['target'] for x in j['curve'] if x.get('percent')==100] or [0])
            # All reported guarantees at/above the natural floor are exact
            # in these concrete samples; the independent baseline is weaker.
            if guaranteed>=a:shown+=sum(1 for x in j['curve'] if x.get('percent')==100 and x['target']>a)
            else:
                bad=[x for x in j['curve'] if x.get('target')==a and x.get('percent') is not None and x['percent']<100]
                assert not bad,(rec['input'],a,guaranteed,bad)
            count+=1;allocs+=w;states+=q
    print('PASS',{'combinations':count,'allocations':allocs,'states':states,'actual_100_above_natural_floor':shown})
