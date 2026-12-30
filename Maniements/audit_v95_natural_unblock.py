from itertools import product
from functools import lru_cache
import json
D='23456789TV DRA'.replace(' ','')
def policy(a,b,m,unblock=False):
 a,b=list(a),list(b); lead=[]; top=max(m,default=-1)
 while a or b:
  x,y=(a,b) if (a[-1] if a else -1)>(b[-1] if b else -1) else (b,a)
  if unblock and y and y[0]>top and x[0]<y[-1]: x,y=y,x
  r=x.pop();f=y.pop(0) if y else -1
  assert r>f, (a,b,r,f) if not unblock else None
  lead.append(r)
 return lead
# Any match of losses in the first min(m,L) rounds can be completed by unused cards.
# max matching on a threshold graph: sort the relevant leading ranks, match smallest sufficient missing rank.
def lower(lead,m):
 m=list(m);loss=0
 for r in sorted(lead[:len(m)]):
  x=next((x for x in m if x>r),None)
  if x is not None:m.remove(x);loss+=1
 return len(lead)-loss

def name(a):return ''.join(D[x] for x in reversed(a)) or '-'
changed=[];examples=[];cnt=0;bad=0;delta={};variable={}
for assignment in product(range(3),repeat=13):
 a,b,m=([i for i,v in enumerate(assignment) if v==k] for k in range(3))
 if not a or not b or a>b:continue
 cnt+=1
 p=policy(a,b,m);q=policy(a,b,m,True)
 if p==q:continue
 x,y=lower(p,m),lower(q,m)
 if y<=x:continue
 delta[y-x]=delta.get(y-x,0)+1
 changed.append((name(a),name(b),x,y,p,q,m))
 if len(examples)<10:examples.append(changed[-1][:4])
 # Generalized patterns (wildcards on ALL small ranks): is the new floor uniform?
# Verify independent exhaustive worlds for changed cases; each fixed lead must actually follow legal cards.
@lru_cache(None)
def exhaustive(lead,missing):
 n=len(missing);full=(1<<n)-1
 @lru_cache(None)
 def recurse(i,w,e):
  if i==len(lead):return 0
  if not w and not e:return len(lead)-i
  cs=lambda mask:[(1<<k,missing[k]) for k in range(n) if mask>>k&1] or [(0,-1)]
  return min(int(lead[i]>max(r,s))+recurse(i+1,w^x,e^y) for x,r in cs(w) for y,s in cs(e))
 return min(recurse(0,w,full^w) for w in range(full+1))
for a,b,x,y,p,q,m in changed:
 assert exhaustive(tuple(p),tuple(m))==x,(a,b,x)
 assert exhaustive(tuple(q),tuple(m))==y,(a,b,y)
print(json.dumps({'oriented_unordered':cnt,'changed':len(changed),'delta':delta,'examples':examples,'world_checks':sum(1<<len(z[-1]) for z in changed)}))
open('natural-changed.json','w').write(json.dumps(changed))
