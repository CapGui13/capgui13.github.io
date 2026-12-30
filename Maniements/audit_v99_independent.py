import json,itertools,functools,math,fractions,re
from collections import Counter
R='23456789TJQKA'
def ranks(h):return tuple(sorted(R.index(x) for x in h.replace('10','T').replace('R','K').replace('D','Q').replace('V','J')))
def cert(c,front,back):
 if c.get('clauses'):
  def atom(a):
   if a['kind']=='split':return sorted(a['counts'])==sorted([len(front),len(back)])
   h=front if a['side']=='front' else back
   if a['kind']=='count':return len(h)==a['count']
   if a['kind']=='position':return a['rank'] in h
   assert a['kind']=='short'
   return set(h)==set(a['ranks'])
  return any(all(atom(a) for a in cl) for cl in c['clauses'])
 hi=set(r for r in front if r>=6);lo=set(front)-hi
 return any(g['count']==len(front) and set(g['high'])==hi and g['low_count']==len(lo) and (g['all_low'] or any(set(x)==lo for x in g['low_options'])) for g in c['groups'])
@functools.lru_cache(None)
def worst(a,b,west,east):
 if not a and not b:return 0
 if (max(a,default=-1)>max(b,default=-1)): lead=max(a);a=tuple(x for x in a if x!=lead);b=b[1:]
 else:lead=max(b);b=tuple(x for x in b if x!=lead);a=a[1:]
 return min(int(lead>max(w,e))+worst(a,b,tuple(x for x in west if x!=w),tuple(x for x in east if x!=e)) for w in west or (-1,) for e in east or (-1,))
cnt=Counter()
data=json.load(open('compare.json'))
for v in data:
 for x in v['diff']:
  assert x['old'] is None and x['now']=='Tirer en tête.'
  n,s=ranks(v['n']),ranks(v['s']); missing=tuple(sorted(set(range(13))-set(n+s))); m=len(missing);weight=0
  mins=[]
  for k in range(m+1):
   for f in itertools.combinations(missing,k):
    b=tuple(i for i in missing if i not in f)
    value=worst(n,s,f,b);mins.append(value)
    succeed=cert(x['d']['success_conditions'],f,b)
    assert (value>=x['target'])==succeed,(v['n'],v['s'],x['target'],f,b)
    if succeed:weight+=math.comb(26-m,13-k)
    cnt['allocations']+=1
  assert fractions.Fraction(weight,10400600)==fractions.Fraction(x['d']['fraction'])
  cnt['proofs']+=1
  cnt['displayed']+=v['old']!=v['now']
  print(v['n'],v['s'],x['target'],min(mins),x['d']['fraction'])
print(cnt)
