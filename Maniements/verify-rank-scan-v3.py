"""Rebuild archive from V2 and independently certified interval endpoints.
Default: deterministic verification of signatures, weights and interval graph.
--replay: also recompute each native feasibility/upper certificate (slow).
--build: write the deterministic compressed archive; default checks existing.
"""
import argparse,gzip,hashlib,itertools,json
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import engine as e
R='AKQJT98765432';L=R[7:];D=10400600;FR={'R':'K','D':'Q','V':'J','10':'T'}
P=Path(__file__).resolve().parent

def sig(a,b):
 def encode(a,b):
  out='';n=s=0
  for r in R:
   if r in a:n+=1
   elif r in b:s+=1
   else:
    if n+s:out+=f'{n:x}{s:x}'
    n=s=0;out+='z'
  if n+s:out+=f'{n:x}{s:x}'
  return out
 return min(encode(a,b),encode(b,a))

def check_record(r):
 a,b=r['hands'];assert sig(a,b)==r['key'];assert len(set(a+b))==len(a+b) and set(a+b)<=set(R)
 row=r['curve'];masks=list(map(int,r['masks']));upper=r['upper'];M=max(len(a),len(b));assert len(row)==len(masks)==len(upper)==M
 s=e.FeasibleSolver(a,b,max_seconds=1,max_states=500000)
 assert all(type(v)==int and 0<=v<=D for v in row) and all(x>=y for x,y in zip(row,row[1:]))
 for i,(v,mask,proof) in enumerate(zip(row,masks,upper),1):
  assert 0<=mask<=s.all and s.weight(mask)==v
  assert len(set(proof))==len(proof) and set(proof)<={'denominator','individual','root','native','target'}
  assert ('denominator' in proof)==(v==D)
 return s

def replay(r):
 s=check_record(r);a,b=r['hands'];checks=Counter()
 for t,(v,mask,proof) in enumerate(zip(r['curve'],map(int,r['masks']),r['upper']),1):
  s.deadline=e.perf_counter()+15;assert s.feasible(s.root,t,mask),(a,b,t,'lower');checks['lower']+=1
  if not proof:continue
  kind=next(x for x in ('denominator','individual','root','native','target') if x in proof)
  s.deadline=e.perf_counter()+30
  if kind=='denominator':assert v==D
  elif kind=='individual':
   p=sum(1<<j for j in range(s.N) if s.feasible(s.root,t,1<<j));assert s.weight(p)==v,(a,b,t,kind)
  elif kind=='root':
   caps=[]
   for seat,rank,_ in s.decl_moves(s.root):
    st,g=s.advance(s.root,seat,rank);p=sum(1<<j for j in range(s.N) if s.feasible(st,t-g,1<<j));caps.append(s.weight(p))
   assert max(caps,default=0)<=v,(a,b,t,kind)
  elif kind=='native':
   solver=e.FeasibleSolver(a,b,max_seconds=30,max_states=500000);assert solver.weight(solver.optimize(t))==v,(a,b,t,kind)
  else:
   solver=e.TargetSolver(a,b,max_seconds=30,max_states=500000,max_frontier=20000,max_pairs=2500000);assert max(map(solver.weight,solver.tf(solver.root,t)))==v,(a,b,t,kind)
  checks[kind]+=1
 return checks

def derive(cert,base):
 records={r['key']:r for r in cert['records']};assert len(records)==len(cert['records'])
 for r in records.values():check_record(r)
 bounds={};edges=set();needed=set()
 for a,b in cert['families']:
  aa=''.join(FR.get(x,x) for x in a['cards']);bb=''.join(FR.get(x,x) for x in b['cards']);M=max(len(aa)+a['xs'],len(bb)+b['xs'])
  for p in itertools.product(range(3),repeat=6):
   if p.count(1)!=a['xs'] or p.count(2)!=b['xs']:continue
   h=(aa+''.join(c for c,v in zip(L,p) if v==1),bb+''.join(c for c,v in zip(L,p) if v==2));k=sig(*h)
   if k not in base:needed.add(k)
   if k not in bounds:
    if k in base:lo=hi=base[k]
    else:
     r=records[k];assert len(r['curve'])==M;lo=r['curve'];hi=[v if m else D for v,m in zip(lo,r['upper'])]
    bounds[k]=[list(lo),list(hi)]
   for i in range(5):
    x,y=p[i:i+2]
    if x==y or y==0:continue
    q=list(p);q[i],q[i+1]=y,x
    hh=(aa+''.join(c for c,v in zip(L,q) if v==1),bb+''.join(c for c,v in zip(L,q) if v==2));kk=sig(*hh);edges.add((k,kk))
 assert needed==set(records)
 iterations=0
 while True:
  changed=0
  for k,l in sorted(edges):
   a,b=bounds[k],bounds[l]
   for i in range(len(a[0])):
    if b[0][i]<a[0][i]:b[0][i]=a[0][i];changed+=1
    if a[1][i]>b[1][i]:a[1][i]=b[1][i];changed+=1
    assert a[0][i]<=a[1][i] and b[0][i]<=b[1][i],(k,l,i,a,b)
  for k,(lo,hi) in bounds.items():
   for i in range(1,len(lo)):
    if lo[i-1]<lo[i]:lo[i-1]=lo[i];changed+=1
    if hi[i]>hi[i-1]:hi[i]=hi[i-1];changed+=1
   assert all(a<=b for a,b in zip(lo,hi))
  if not changed:break
  iterations+=1
 new={k:lo for k,(lo,hi) in bounds.items() if lo==hi and k not in base}
 for k,v in new.items():assert v==records[k]['curve']
 return new,{'edges':len(edges),'iterations':iterations,'independent_upper':sum(bool(m) for r in records.values() for m in r['upper']),'certified_thresholds':sum(sum(l==h for l,h in zip(*bounds[k])) for k in records),'total_thresholds':sum(len(r['curve']) for r in records.values())}

def main():
 p=argparse.ArgumentParser();p.add_argument('--build',action='store_true');p.add_argument('--replay',action='store_true');args=p.parse_args()
 raw=(P/'rank-scan-v2.bin').read_bytes();cert=json.load(open(P/'rank-scan-v3-provenance.json'));assert cert['version']=='rank-proof-scan-v3-provenance' and cert['base']==hashlib.sha256(raw).hexdigest() and cert['denominator']==D
 base=json.loads(gzip.decompress(raw))['curves'];new,stats=derive(cert,base);assert not set(base)&set(new)
 data={'version':'rank-proof-scan-v3','denominator':D,'curves':{**base,**new}};packed=gzip.compress(json.dumps(data,separators=(',',':'),sort_keys=True).encode(),mtime=0)
 if args.build:(P/'rank-scan-v3.bin').write_bytes(packed)
 else:assert json.load(gzip.open(P/'rank-scan-v3.bin'))==data
 print('PASS archive',len(base),'+',len(new),stats,hashlib.sha256(packed).hexdigest(),len(packed),flush=True)
 if args.replay:
  count=Counter()
  with ProcessPoolExecutor(max_workers=4) as executor:
   for i,res in enumerate(executor.map(replay,cert['records']),1):
    count.update(res);print(i,dict(count),flush=True)
if __name__=='__main__':main()
