import json,time,concurrent.futures,sys

import engine as e

def check(x):
 if not x.get('targets') or any(r.get('interrupted') for r in x['targets']):return []
 a,b,flip=e.canonical(x['n'],x['s'])
 try:eng,masks=e.rust_seed_masks(a,b,{'result':x['targets'],'layouts':x['layouts']},(x['n'],x['s']))
 except (ValueError,e.ComplexityLimit):return []
 out=[]
 for t,mask in sorted(masks.items(),reverse=True):
  if not mask or t<=e.natural_cash_guarantee(eng.n,eng.s):continue
  eng.deadline=time.perf_counter()+8
  try:
   W=eng.witness_joint(mask<<((t-1)*eng.N),max_depth=12,prefer_short_master=True)
   P=W['policy'];ns={0:tuple(e.rankbits(eng.n)),2:tuple(e.rankbits(eng.s))};missing=set(eng.mr)
   for h in P:
    if len(h) not in (0,4):continue
    q=e.one_turn(P,h,ns,missing)
    if not q:continue
    played={r for p,r in h if r>=0}
    left=[sorted(set(ns[p])-played) for p in (0,2)]
    lead=q['lead'];owner=lead[0]//2;r=lead[1]
    if not q['replies']:continue
    if r not in left[owner]:continue
    out.append({'input':[a,b],'target':t,'turn':len(h)//4+1,'history':h,'w':{'owner':owner,'holdings':left,'missing':sorted(missing-played),'rootCandidates':[r],'replies':q['replies']},'frac':str(e.Fraction(eng.weight(mask),eng.denom))})
  except (e.ComplexityLimit,AssertionError):pass
 return out
if __name__=='__main__':
 cases=[json.loads(l) for l in open(sys.argv[1])]
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
  for rs in pool.map(check,cases):
   for r in rs:print(json.dumps(r,ensure_ascii=False),flush=True)
