import json,sys,importlib.util,os
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path
base=Path(sys.argv[1]); spec=importlib.util.spec_from_file_location('reference',base/'engine.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def opt(r): return {('N' if l['seat']=='North' else 'S')+':'+c:Fraction(l['score'],r['total']) for l in r['leads'] for c in l['cards']}
def valid(x):
 a,b=x.get('r1'),x.get('r2')
 if not a or not b or a.get('interrupted') or b.get('interrupted'):return False
 sa,sb=Fraction(a['score'],a['total']),Fraction(b['score'],b['total']);aa,bb=opt(a),opt(b)
 if not aa or not bb or sa!=max(aa.values()) or sb!=max(bb.values()) or abs(float((sb-sa)*100)-x['w'][0])>0.00006:return False
 return {k[0] for k,v in aa.items() if v==sa}.isdisjoint({k[0] for k,v in bb.items() if v==sb})
def run(x):
 out=[]
 try:
  for n,s,r in [(x['n1'],x['s1'],x['r1']),(x['n2'],x['s2'],x['r2'])]:
   e=m.TargetSolver(n,s,max_seconds=4,max_states=500000); vals={}
   for seat,rank,group in e.decl_moves(e.root):
    v=max(map(e.weight,e.tbranch(e.root,seat,rank,x['t'])))
    for rr in group:vals[('N' if seat==0 else 'S')+':'+m.RANKS[rr]]=Fraction(v,e.denom)
   assert vals==opt(r),(x['f'],x['t'],vals,opt(r)); best=sorted(k for k,v in vals.items() if v==max(vals.values()));out.append({'best':best,'score':str(max(vals.values())), 'values':{k:str(v) for k,v in vals.items()}})
  return {**x,'native':out,'ok':True}
 except Exception as e:return {**x,'ok':False,'error':str(e)}
if __name__=='__main__':
 done={(r["f"],r["t"],tuple(r["w"])) for p in sys.argv[3:] for r in map(json.loads,open(p))}
 data=[]
 for l in open(sys.argv[2]):
  try:x=json.loads(l)
  except:continue
  if (x["f"],x["t"],tuple(x["w"])) not in done and valid(x):data.append(x)
 with Pool(processes=4) as p:
  for x in p.imap_unordered(run,data):print(json.dumps(x),flush=True)
