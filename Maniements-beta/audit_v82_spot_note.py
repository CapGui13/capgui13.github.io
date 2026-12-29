import importlib.util,itertools,subprocess,json,time,collections
from pathlib import Path
src=Path(__file__).with_name('engine.py');spec=importlib.util.spec_from_file_location('reference',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
A,K,Q,J,T,NINE,EIGHT,SEVEN=[m.RANKS.index(r) for r in 'AKQJT987']
def verify(a,b,score,mask):
 e=m.JointSolver(a,b,max_seconds=8,max_states=500000);mask=int(mask)
 assert 0<mask<=e.all and e.weight(mask)==score
 def check(st,t,need,h,optional):
  if not need or t<=0:return True
  if len(h)>=6:return e.feasible(st,t,need)
  if len(h)==4:
   obs=[h[1][1],h[3][1]]
   if not(optional and EIGHT in obs and any(0<=r<=5 for r in obs)):return e.feasible(st,t,need)
  if st[7]==0 or (st[6]+st[7])%2==0:
   if not h:seat,r=0,A
   elif len(h)==2:seat,r=2,min(m.rankbits(st[1]))
   elif len(h)==4:seat,r=2,T
   else:raise AssertionError(h)
   ns,g=e.advance(st,seat,r);return check(ns,t-g,need,h+((seat,r),),optional)
  for seat,r,legal in e.defender_moves(st,e.belief(*st[2:6])):
   sub=need&legal
   if sub:
    ns,g=e.advance(st,seat,r)
    if not check(ns,t-g,sub,h+((seat,r),),optional):return False
  return True
 return check(e.root,3,mask,(),False) and check(e.root,3,mask,(),True)

# Fixed expanded masks from suit-combination Apache-2.0 commit ed338dd7;
# weights and public feasibility independently validated below.
CERTIFICATES=[['AK97', 'T65', 7627322, '18381441879112646784', True, True], ['AK97', 'T64', 7627322, '18381441879112646784', True, True], ['AK97', 'T63', 7627322, '18381441879112646784', True, True], ['AK97', 'T62', 7627322, '18381441879112646784', True, True], ['AK97', 'T54', 7627322, '18381441879112646784', True, True], ['AK97', 'T53', 7627322, '18381441879112646784', True, True], ['AK97', 'T52', 7627322, '18381441879112646784', True, True], ['AK97', 'T43', 7627322, '18381441879112646784', True, True], ['AK97', 'T42', 7627322, '18381441879112646784', True, True], ['AK97', 'T32', 7627322, '18381441879112646784', True, True], ['AK96', 'T75', 7627322, '18381441879112646784', True, True], ['AK96', 'T74', 7627322, '18381441879112646784', True, True], ['AK96', 'T73', 7627322, '18381441879112646784', True, True], ['AK96', 'T72', 7627322, '18381441879112646784', True, True], ['AK95', 'T76', 7627322, '18381441879112646784', True, True], ['AK95', 'T74', 7618924, '18446629722755426304', True, True], ['AK95', 'T73', 7618924, '18446629722755426304', True, True], ['AK95', 'T72', 7618924, '18446629722755426304', True, True], ['AK94', 'T76', 7618924, '18446629722755426304', True, True], ['AK94', 'T75', 7618924, '18446629722755426304', True, True], ['AK94', 'T73', 7618924, '18446629722755426304', True, True], ['AK94', 'T72', 7618924, '18446629722755426304', True, True], ['AK93', 'T76', 7618924, '18446629722755426304', True, True], ['AK93', 'T75', 7618924, '18446629722755426304', True, True], ['AK93', 'T74', 7618924, '18446629722755426304', True, True], ['AK93', 'T72', 7618924, '18446629722755426304', True, True], ['AK92', 'T76', 7618924, '18446629722755426304', True, True], ['AK92', 'T75', 7618924, '18446629722755426304', True, True], ['AK92', 'T74', 7618924, '18446629722755426304', True, True], ['AK92', 'T73', 7618924, '18446629722755426304', True, True]]
if __name__=='__main__':
 for a,b,score,mask,_,_ in CERTIFICATES:assert verify(a,b,score,mask),(a,b)
 stats=collections.defaultdict(collections.Counter)
 for a,b in m.materialize('AR9x','Xxx')[0]:
  low=[z for z in '765432' if z not in a+b];s=min(b[1:])
  for other in low:
   category='7 détenu' if '7' in a+b else '7 tombe aussi' if other=='7' else '7 reste dehors'
   for f,l in [('8',other),(other,'8')]:
    out=json.loads(m.web_call(json.dumps({'action':'playguide','n':a,'s':b,'target':3,'history':[[0,'A'],[1,f],[2,s],[3,l]]})))['body']
    c=next(c for c in out['choices'] if c['card']=='10')
    stats[category]['optimal' if c['quality']=='optimal' else 'not optimal']+=1
 assert dict(stats)=={'7 détenu':{'optimal':180},'7 tombe aussi':{'optimal':36,'not optimal':24},'7 reste dehors':{'not optimal':120}},stats
 print('PASS 30 exact policies and 360 observations',stats)
