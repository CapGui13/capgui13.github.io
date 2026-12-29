import gzip,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
oldbytes=(p/'rank-scan-v1.bin').read_bytes();old=json.loads(gzip.decompress(oldbytes))['curves'];db=dict(old)
new=json.load(gzip.open(p/'rank-scan-v2.bin'))['curves'];cert=json.load(open(p/'rank-scan-v2-provenance.json'))
assert hashlib.sha256(oldbytes).hexdigest()==cert['base']
D=cert['denominator'];R='AKQJT98765432';L=R[7:];checks=0
def sig(h):
 def encode(a,b):
  out='';n=s=0
  for r in R:
   if r in a:n+=1
   elif r in b:s+=1
   else:
    if n or s:out+=f'{n:x}{s:x}'
    n=s=0;out+='z'
  if n or s:out+=f'{n:x}{s:x}'
  return out
 return min(encode(*h),encode(*h[::-1]))
def curve(k,h):
 assert sig(h)==k
 if k in db:return db[k]
 cards=set(''.join(h));n=len(cards)
 if n==1 or set(R[:n])<=cards:return [D if 'A' in cards else 0]*max(map(len,h))
 raise AssertionError((k,h))
def replay(h,swaps):
 h=[set(x) for x in h]
 for i in swaps:
  assert 0<=i<5
  a,b=L[i:i+2]
  x=next((j+1 for j in range(2) if a in h[j]),0);y=next((j+1 for j in range(2) if b in h[j]),0)
  assert x!=y and y!=0
  if x:h[x-1].remove(a);h[x-1].add(b)
  h[y-1].remove(b);h[y-1].add(a)
  global checks;checks+=1
 return [''.join(r for r in R if r in hand) for hand in h]
for r in cert['native']:
 assert sig(r['hands'])==r['key']
 assert all(0<=v<=D and isinstance(v,int) for v in r['curve']) and len(r['curve'])==max(map(len,r['hands']))
 assert r['status']=='ok';db[r['key']]=r['curve']
for r in cert['inferred']:
 h=r['hands'];k=r['key'];v=r['curve'];assert sig(h)==k
 for i in range(len(v)):
  l,u=r['low'][i],r['high'][i]
  assert curve(l['key'],l['hands'])[i]==curve(u['key'],u['hands'])[i]==v[i]
  assert replay(l['hands'],l['swaps'])==h
  assert replay(h,u['swaps'])==u['hands']
 db[k]=v
for r in cert['independent_checks']:assert db[r['key']]==r['curve']
assert db==new
print('PASS replay',checks,'swaps;',len(cert['inferred']),'curves; native',len(cert['native']),'; independent confirmations',len(cert['independent_checks']))
