"""Independent vacant-slot enumeration, weighted targets and guide checks."""
import itertools,math,json
import engine as m
from fractions import Fraction as F
from collections import Counter
# independent enumeration of assignments to abstract known vacant slots
count=0
for w in range(8):
 for e in range(8):
  for missing in range(min(6,w+e)+1):
   d=Counter()
   for west in itertools.combinations(range(w+e),w):d[sum(1<<j for j in west if j<missing)]+=1
   assert all(d[i]==m.vacant_choose(w+e-missing,w-i.bit_count()) for i in range(1<<missing))
   count+=1
print('PASS',count,'independent exhaustive vacant slot count cases',flush=True)
cases=[('R9','A107654',5,[(13,13,'377/460'),(7,11,'55/68'),(11,7,'55/68'),(0,13,'0'),(13,0,'0')]),('AV32','R654',3,[(13,13,'399/460'),(7,11,'149/204'),(11,7,'1177/1224'),(0,13,'0'),(13,0,'1')]),('A976','D543',2,[(13,13,'447/460'),(11,7,'1213/1224')])]
def api(action,a,b,t,v,**kw):
 return json.loads(m.web_call(json.dumps(dict(action=action,n=a,s=b,target=t,vacancies=list(v),**kw))))
for a,b,t,scenarios in cases:
 for w,e,expected in scenarios:
  x=api('vacancies',a,b,t,(w,e));y=api('vacancies',b,a,t,(e,w))
  assert x['status']==y['status']==200,(x,y)
  x,y=x['body'],y['body']; assert F(x['fraction'])==F(y['fraction'])==F(expected),(a,b,w,e,x,y)
  rows={r['action']:r['fraction'] for r in x['rows']};rev={m.flip_action(r['action']):r['fraction'] for r in y['rows']}
  assert rows==rev,(a,b,w,e,rows,rev)
  a1,b1=m.materialize(a,b)[0][0];ts=m.VacantTargetSolver(a1,b1,vacancies=(w,e),max_seconds=8)
  for seat,r,grp in ts.decl_moves(ts.root):
   expectedrow=F(max(map(ts.weight,ts.tbranch(ts.root,seat,r,t))),ts.denom)
   assert all(F(rows[m.safety_action(seat,rr)])==expectedrow for rr in grp)
  q=api('playguide',a,b,t,(w,e),history=[])['body']
  assert F(q['best_fraction'])==F(x['fraction'])
  if w==0:assert q['possible']['3']==[]
  if e==0:assert q['possible']['1']==[]
  if (w,e)==(13,13):
   base=m.TargetSolver(a1,b1,max_seconds=8)
   f=F(max(map(base.weight,base.tf(base.root,t))),base.denom);assert f==F(x['fraction'])
  print('PASS',a,b,w,e,t,x['fraction'],flush=True)
for v in [(-1,13),(14,0),(0,0),(1.2,13),(True,13)]:
 assert api('vacancies','R9','A107654',5,v)['status']==400
assert api('playguide','R9','A107654',5,(0,13),history=[[2,'4'],[3,'D']])['status']==400
print('PASS validation + impossible world excluded',flush=True)
