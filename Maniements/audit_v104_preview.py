"""Generate legal public histories independently, check feasible worlds against
the native solver, then export preview expectations (not strategic values)."""
import sys, random, json, itertools
from collections import Counter
sys.path.insert(0,'baseline-site/Maniements')
from engine import TargetSolver,VacantTargetSolver,frcard,observed_rank,materialize,Dictionary
rng=random.Random(104)
R=list(range(12,-1,-1));F=frcard
rows=[];counts=Counter()
pairs=[('D9','V87532'),('V87532','D9'),('AV975','84'),('84','AV975'),('R9','AX7654'),('AX7654','R9'),('A','-'),('-','A'),('ARDV1098765432','-')]
for _ in range(72):
 cards=rng.sample(R,13);k=rng.randrange(3,14);n=rng.randrange(k+1)
 pairs.append((''.join(map(F,sorted(cards[:n],reverse=True))) or '-',''.join(map(F,sorted(cards[n:k],reverse=True))) or '-'))
def oracle(a,b,h,v,target):
 own={0:set(a),2:set(b)};miss=set(R)-set(a)-set(b);observed={1:set(),3:set()};voids=set();won=0
 for i in range(0,len(h),4):
  trick=h[i:i+4]
  if len(trick)==4:won+=max((observed_rank(r),s) for s,r in trick)[1]%2==0
 for s,c in h:
  r=observed_rank(c)
  if s%2==0:
   if r>=0:own[s].remove(r)
  elif r<0:voids.add(s)
  else:observed[s].add(r)
 rem=miss-observed[1]-observed[3];possible={1:set(),3:set()};cnt=0
 for w in itertools.product((False,True),repeat=len(rem)):
  W={r for r,flag in zip(rem,w) if flag};E=rem-W
  if (W and 3 in voids) or (E and 1 in voids):continue
  if v and (len(W|observed[3])>v[0] or len(E|observed[1])>v[1]):continue
  cnt+=1;possible[1]|=E;possible[3]|=W
 assert cnt
 part=len(h)%4;seat=(h[-part][0]+part)%4 if part else None;finished=not part and not (own[0]|own[2])
 status='achieved' if target and won>=target else 'impossible' if target and target-won>max(map(len,own.values()))+bool(part) else 'unknown'
 return dict(history=h,possible={str(s):list(map(F,sorted(x,reverse=True))) for s,x in possible.items()},voids=sorted(voids),won=won,seat=seat,phase='finished' if finished else 'declarer' if seat is None or seat%2==0 else 'defender',finished=finished,choices=[],complete=False,objective_status=status),cnt
for rawA,rawB in pairs:
 a,b=materialize(rawA,rawB)[0][0];missing=13-len(a)-len(b)
 # materialize returns strings in wire rank order
 aa=[observed_rank(x) for x in a];bb=[observed_rank(x) for x in b]
 n=''.join(map(F,aa)) or '-';s=''.join(map(F,bb)) or '-'
 hypotheses=[None,(0,missing),(missing,0)]
 for _ in range(9):
  w=rng.randrange(14);e=rng.randrange(max(0,missing-w),14);hypotheses.append((w,e))
 for v in set(hypotheses):
  engine=TargetSolver(a,b) if v is None else VacantTargetSolver(a,b,vacancies=v)
  for _ in range(3):
   st=engine.root;h=[];won=0;t=rng.randrange(engine.M+1)
   for step in range(engine.M*4):
    if not (st[0]|st[1]) and not st[7]:break
    belief=engine.belief(*st[2:6]);seat=(st[6]+st[7])%4
    if not st[7] or seat%2==0:
     moves=[(seat,r) for seat,_,grp in engine.decl_moves(st) for r in grp]
    else:moves=[(seat,r) for seat,r,_ in engine.defender_moves(st,belief)]
    if not moves:break
    seat,rank=rng.choice(moves);st,gain=engine.advance(st,seat,rank);won+=gain
    old=h;h=h+[[seat,F(rank)]]
    expected,worlds=oracle(aa,bb,h,v,t)
    belief=engine.belief(*st[2:6]);assert belief.bit_count()==worlds
    actual={str(s):[F(r) for r in R if engine.m&(1<<r) and not (st[2]|st[3])&(1<<r) and belief&owners[r]] for s,owners in ((1,engine.ecards),(3,engine.owner))}
    assert actual==expected['possible'] and won==expected['won']
    prior,_=oracle(aa,bb,old,v,t)
    g=dict(n=n,s=s,target=t,vacancies=v,last={**prior,'best_fraction':'1/2','choices':[{'card':'A'}]},observed=h,confirmed=old)
    rows.append(dict(g=g,expected=expected))
    # Reverse the actual observation, forcing a fresh preview rather than
    # a cached exact history. Gray state must be restored in both hands.
    rows.append(dict(g={**g,'last':{**expected,'best_fraction':'1/2'},'observed':old,'confirmed':h},expected=prior))
    counts['states']+=2;counts['worlds']+=worlds;counts['vacant']+=2*bool(v);counts['forced_ownership']+=expected['possible']['1']!=expected['possible']['3'];counts['finished']+=expected['finished'];counts['mean']+=2*(t==0)
print(dict(counts), 'holdings',len(pairs))
json.dump(rows,open('preview-corpus.json','w'),separators=(',',':'))
