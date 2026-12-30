import json,gzip,base64,re,itertools,sys
from pathlib import Path
D=10400600; R='AKQJT98765432'; low='234567'; trans=str.maketrans('RDVX','KQJT')
def tables(path):
 s=Path(path).read_text();return tuple(json.loads(re.search(r'^const '+n+r'=(.*);$',s,re.M)[1]) for n in ('BOUNDARY_TABLE','BOUNDARY_ALL100'))
def decode(v):
 b=base64.b64decode(v);rows={};i=0
 while i<len(b):
  a=int.from_bytes(b[i:i+3],'big');n=b[i+3];i+=4
  for _ in range(n):
   code=int.from_bytes(b[i:i+2],'big');i+=2;assert code not in rows;rows[code]=a
 assert i==len(b);return rows
def signature(a,b):
 def one(x,y):
  n=s=0;out=''
  for r in R:
   if r in x:n+=1
   elif r in y:s+=1
   else:
    if n or s:out+=f'{n:x}{s:x}'
    n=s=0;out+='z'
  if n or s:out+=f'{n:x}{s:x}'
  return out
 return min(one(a,b),one(b,a))
def unpack(key):
 n,s=key.split('|');return set(n.replace('x','').replace('-','').translate(trans)),set(s.replace('x','').replace('-','').translate(trans)),n.count('x'),s.count('x')
def decode_hand(n,s,code,nx,sx):
 a={r for i,r in enumerate(low) if (code>>i)&1};b={r for i,r in enumerate(low) if (code>>(i+6))&1};assert not a&b and len(a)==nx and len(b)==sx;return n|a,s|b
old,old100=tables(sys.argv[1]);new,new100=tables(sys.argv[2]);curves=json.load(gzip.open(sys.argv[3]))['curves'];counts={'old_rows':0,'old_variants':0,'new_rows':0,'new_variants':0,'guarantees':0,'guarantee_allocations':0}
for key,rows in old.items():
 for t,encoded in rows.items():
  oldrow=decode(encoded);newrow=decode(new[key][t]);assert all(newrow[k]==v for k,v in oldrow.items());counts['old_rows']+=1;counts['old_variants']+=len(oldrow)
for key,rows in new.items():
 n,s,nx,sx=unpack(key)
 for t,encoded in rows.items():
  oldrow=decode(old[key][t]) if t in old.get(key,{}) else {};newrow=decode(encoded)
  if not oldrow:counts['new_rows']+=1
  for k,v in newrow.items():
   if k in oldrow:continue
   a,b=decode_hand(n,s,k,nx,sx);assert curves[signature(a,b)][int(t)-1]==v;counts['new_variants']+=1
for key,v in old100.items():assert new100[key]>=v
for key,v in new100.items():
 if v==old100.get(key,0):continue
 n,s,nx,sx=unpack(key);counts['guarantees']+=1
 for a in itertools.combinations(low,nx):
  for b in itertools.combinations([c for c in low if c not in a],sx):
   row=curves[signature(n|set(a),s|set(b))];assert row[v-1]==D;counts['guarantee_allocations']+=1
print(counts)
