import json,time,concurrent.futures
import engine as eng

def check(x):
 if not x.get('targets') or any(r.get('interrupted') for r in x['targets']): return []
 a,b,flip=eng.canonical(x['n'],x['s'])
 try:e,masks=eng.rust_seed_masks(a,b,{'result':x['targets'],'layouts':x['layouts']},(x['n'],x['s']))
 except (ValueError,eng.ComplexityLimit):return []
 out=[]
 for t,mask in sorted(masks.items(),reverse=True):
  if not mask or t<=eng.natural_cash_guarantee(e.n,e.s):continue
  e.deadline=time.perf_counter()+8
  try:
   w=e.witness_joint(mask<<((t-1)*e.N),max_depth=12,prefer_short_master=True)
   ctx=eng.condition_context(w,e,t); o={'success_conditions':eng.exact_success_description(e,*ctx) if ctx else None}
   if o.get('success_conditions'):out.append({'input':[a,b],'target':t,'fraction':str(eng.Fraction(e.weight(mask),e.denom)),'conditions':o['success_conditions'],'mask':str(mask)})
  except eng.ComplexityLimit:pass
 return out
if __name__=='__main__':
 cases=[json.loads(l) for l in open(__import__("sys").argv[1])]
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
  for rs in pool.map(check,cases):
   for r in rs:print(json.dumps(r,ensure_ascii=False),flush=True)
