"""Experimental: independently check the editorial preference for a short
master. Run with reference V84 engine.py and one or more Rust seed NDJSONs.
The candidate chooses public moves; the original single-target solver verifies
all legal defence branches up to two complete rounds and the remaining mask.
No claim is made about combinations outside the corpus."""
import collections,concurrent.futures,importlib.util,json,sys,time
from pathlib import Path
import engine as m
spec=importlib.util.spec_from_file_location('reference',sys.argv[1]);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)

def check(x):
 a,b,flip=m.canonical(x['n'],x['s']);h=[a,b]
 if not any(len(k)==2 for k in h) or not x.get('targets') or any(r.get('interrupted') for r in x['targets']):return None
 try:e,masks=m.rust_seed_masks(a,b,{'result':x['targets'],'layouts':x['layouts']},(x['n'],x['s']))
 except (ValueError,m.ComplexityLimit):return None
 e.deadline=time.perf_counter()+12;oracle=ref.FeasibleSolver(a,b,max_seconds=12,max_states=500000);out=[]
 for t,mask in sorted(masks.items(),reverse=True):
  if not mask or t<=m.natural_cash_guarantee(e.n,e.s):continue
  need=mask<<((t-1)*e.N)
  try:
   old=e.witness_joint(need,max_depth=8);new=e.witness_joint(need,max_depth=8,prefer_short_master=True);P=new['policy']
   assert old['value']==new['value']==need and old['tails']==new['tails']
   if old['policy']==P:continue
   if mask!=e.all:
    assert old['policy'][()]==P[()]
    assert all(P[k]==v for k,v in old['policy'].items() if len(k)<4)
   history_count=0;world_count=0
   def walk(st,t,eligible,hist):
    nonlocal history_count,world_count
    if not eligible or t<=0:return
    if len(hist)==8 or (not(st[0]|st[1]) and not st[7]):
     assert oracle.feasible(st,t,eligible),(x['n'],x['s'],hist,t,eligible)
     history_count+=1;world_count+=eligible.bit_count();return
    if st[7]==0 or (st[6]+st[7])%2==0:
     seat,r=P[hist];assert any(seat==p and r in g for p,_,g in oracle.decl_moves(st))
     child,gain=oracle.advance(st,seat,r);walk(child,t-gain,eligible,hist+((seat,r),))
    else:
     for seat,r,legal in oracle.defender_moves(st,eligible):
      child,gain=oracle.advance(st,seat,r);walk(child,t-gain,legal,hist+((seat,r),))
   walk(oracle.root,t,mask,())
   # Explicitly enumerate every changed second lead and maintain the
   # first policy unless the all-world objective has a new opening.
   changed=sum(old['policy'].get(k)!=v for k,v in P.items() if len(k)==4)
   out.append(dict(target=t,histories=history_count,worlds=world_count,changed_second=changed,changed_root=P[()]!=old['policy'][()]))
  except (m.ComplexityLimit,ref.ComplexityLimit):out.append({'target':t,'unresolved':True})
 return {'n':x['n'],'s':x['s'],'rows':out} if out else None
if __name__=='__main__':
 cases=[json.loads(l) for f in sys.argv[2:] for l in open(f) if l.startswith('{')];cases=list({(x['n'],x['s']):x for x in cases if 'targets'in x}.values())
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
  for r in pool.map(check,cases):
   if r:print(json.dumps(r),flush=True)
