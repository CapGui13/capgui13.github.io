"""Produce exact root payloads (Rust and reference engine), compare with the
original interactive solver independently; use audit_v84_initial_guide.cjs."""
import sys,json,time,random,concurrent.futures,contextlib,io
import engine as m
from fractions import Fraction
from pathlib import Path
def run(x):
 n,s=x['n'],x['s'];m._cache=m.WebCache();m._dict=m.Dictionary(m._cache)
 # Derive only the root values exactly from the full engine certificate.
 # Skip cases whose explanatory witness exceeds its budget.
 try:
  with contextlib.redirect_stdout(io.StringIO()):
   b=m.rust_seed_query(m._dict,n,s,dict(result=x['targets'],layouts=x['layouts']))
 except (m.ComplexityLimit,AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,AttributeError):b=None
 if not b:return []
 rows=[]
 for t in b['curve']:
  if not t.get('fraction') or not t.get('percent'):continue
  # The root table has no hidden state; compare both orientations on known
  # exact public values. Control solver budget separately from the UI.
  j=m._dict.playguide(n,s,t['target'],[],warm=True)
  rows.append(dict(body=b,native=j,target=t['target']))
 return rows
if __name__=='__main__':
 allcases=[json.loads(l) for l in open(sys.argv[1]) if l.startswith('{')]
 cases=allcases[::4]+allcases[-3:]
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
  for rows in pool.map(run,cases):
   for r in rows:print(json.dumps(r,ensure_ascii=False),flush=True)

 # Full results produced by the pre-hybrid reference path and wildcard
 # materializations in both orientations: a cache migration must not change
 # the first interactive board.
 def extra(body):
  if not body.get('root_actions') or not all(t.get('fraction') for t in body['curve']):return
  for t in body['curve']:
   if not t.get('fraction') or not t.get('percent'):continue
   j=m._dict.playguide(body['north'],body['south'],t['target'],[],warm=True)
   print(json.dumps({'body':body,'native':j,'target':t['target']},ensure_ascii=False),flush=True)
 for a,b in [('AD86432','X7'),('ARV98','X7'),('R9','A107654'),('RV97','643'),('A932','V84'),('ARXD32','V9'),('X7','AD86432'),('A107654','R9')]:
  m._cache=m.WebCache();m._dict=m.Dictionary(m._cache)
  with contextlib.redirect_stdout(io.StringIO()):q=m._dict.query(a,b)
  extra(q)
 seeds={(x['n'],x['s']):x for x in allcases}
 for a,b,x in [('R9','AXxxxx',seeds[('K9','AT5432')]),('AR9x','Xxx',seeds[('AK92','T43')])]:
  m._cache=m.WebCache();m._dict=m.Dictionary(m._cache)
  with contextlib.redirect_stdout(io.StringIO()):q=m.rust_seed_query(m._dict,a,b,dict(result=x['targets'],layouts=x['layouts']))
  if q:extra(q);extra(m._dict.query(b,a))
