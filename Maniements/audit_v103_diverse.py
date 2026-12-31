"""Generate ordinary exact states from the unmodified solver and enumerate
compatible ownership independently for projected defender turns."""
import sys,json,random,itertools,os
from fractions import Fraction
from time import perf_counter
sys.path.insert(0,sys.argv[1] if len(sys.argv)>1 else 'baseline-site/Maniements')
from engine import TargetSolver, ComplexityLimit,materialize,frcard,observed_rank
from collections import Counter
rng=random.Random(310126)
ranks='23456789TJQKA'
F=lambda x:frcard(x)
def oracle(a,b,h):
 own=[set(a),set(b)]
 outside=set(ranks)-set(a)-set(b)
 obs={1:set(),3:set()};voids=set()
 for s,r in h:
  w='-' if r=='chicane' else {'R':'K','D':'Q','V':'J','10':'T'}.get(r,r)
  if s%2==0:
   if w!='-':own[s//2].remove(w)
  elif w=='-':voids.add(s)
  else:obs[s].add(w)
 possible={1:set(),3:set()};canvoid={1:False,3:False};count=0
 missing=outside-obs[1]-obs[3]
 for mask in range(1<<len(missing)):
  W={r for i,r in enumerate(sorted(missing)) if mask>>i&1}
  E=missing-W
  if (3 in voids and W) or (1 in voids and E):continue
  count+=1
  possible[1]|=E;possible[3]|=W
  if not E:canvoid[1]=True
  if not W:canvoid[3]=True
 return {str(k):[F(ranks.index(r)) for r in reversed(ranks) if r in v] for k,v in possible.items()},canvoid,count,own,sorted(voids)
def response(e,st,won,h,t,values=True):
 belief=e.belief(*st[2:6]);den=e.weight(belief)
 if st[7]: phase='declarer' if (st[6]+st[7])%2==0 else 'defender';seat=(st[6]+st[7])%4
 else:phase='declarer';seat=None
 possible={str(s):[F(r) for r in range(12,-1,-1) if e.m&(1<<r) and not (st[2]|st[3])&(1<<r) and belief&owners[r]] for s,owners in ((1,e.ecards),(3,e.owner))}
 result=dict(interactive=True,history=h,won=won,finished=False,possible=possible,choices=[],voids=[s for s in (1,3) if st[5 if s==1 else 4]],objective_status='achieved' if won>=t else 'impossible' if t-won>max(st[0].bit_count(),st[1].bit_count())+bool(st[7]) else 'unknown',phase=phase,seat=seat)
 if phase=='declarer':
  vals=[]
  for s,r,grp in e.decl_moves(st):
   ns,g=e.advance(st,s,r)
   v=Fraction(max(map(e.weight,e.tf(ns,t-won-g))),den)
   for rr in grp:vals.append((s,rr,v))
  best=max(v for _,_,v in vals)
  result.update(complete=True,best_fraction=str(best))
  if won<t:result['objective_status']='impossible' if best==0 else 'possible'
  result['choices']=[dict(seat=s,card=F(r),fraction=str(v),quality='optimal' if v==best else 'worse') for s,r,v in vals]
 else:
  result['choices']=[dict(seat=s,card=F(r)) for s,r,_ in e.defender_moves(st,belief)]
  result['best_fraction']=str(Fraction(max(map(e.weight,e.tf(st,t-won))),den))
 return result
pairs=[('AV975','84'),('84','AV975'),('R9','AX7654'),('AX7654','R9'),('ARD1032','4'),('D9','V87532'),('A','-'),('-','A'),('AR','DV10876'),('ARDV1098765432','-'),('A43','RDV10987652')]
# Additional random small-outside holdings make the complete frontiers tractable;
# include unbalanced, both orientations, and fully known long suits.
for i in range(48):
 cards=list(ranks);rng.shuffle(cards);k=rng.randrange(7,14);n=rng.randrange(0,k+1)
 a,b=''.join(sorted(cards[:n],key=ranks.index,reverse=True)),''.join(sorted(cards[n:k],key=ranks.index,reverse=True))
 pairs.append((a or '-',b or '-'))
rows=[];counts=Counter();seen=set()
for rawA,rawB in pairs:
 try:a,b=materialize(rawA,rawB)[0][0]
 except ValueError:continue
 if (a,b) in seen:continue
 seen.add((a,b));start=len(rows);e=TargetSolver(a,b,max_states=500000,max_frontier=40000,max_pairs=3000000,max_seconds=8)
 # Generate separate trajectories per target; use actual nonrepresentative
 # equivalent card choices as well as both hands, and real void observations.
 for t in range(1,e.M+1):
  for mode in range(3):
   st=e.root;won=0;h=[]
   for _ in range(e.M*4):
    if not (st[0]|st[1]) and st[7]==0:break
    e.deadline=perf_counter()+0.8;e.pairs=0
    try:p=response(e,st,won,h,t)
    except ComplexityLimit:counts['budget']+=1;break
    if not p['choices']:break
    if p['phase']=='declarer':
     if st[7] in (0,2):
      for c in p['choices']:
       if len(rows)-start>=400:break
       s,r=c['seat'],observed_rank(c['card']);ns,g=e.advance(st,s,r)
       e.deadline=perf_counter()+0.8
       try:expected=response(e,ns,won+g,h+[[s,c['card']]],t)
       except ComplexityLimit:counts['budget']+=1;continue
       assert not g and expected['phase']=='defender'
       assert c['fraction']==expected['best_fraction'],(a,b,t,h,c,expected)
       possible,can,worlds,own,voids=oracle(a,b,expected['history'])
       assert expected['possible']==possible and expected['voids']==voids
       assert {x['card'] for x in expected['choices']}==set(possible[str(expected['seat'])])|({'chicane'} if can[expected['seat']] else set())
       assert expected['objective_status']==('achieved' if won>=t else 'impossible' if t-won>max(map(len,own))+1 else 'unknown')
       gdata=dict(n=''.join(F(ranks.index(r)) for r in a) or '-',s=''.join(F(ranks.index(r)) for r in b) or '-',target=t,safety=False,vacancies=None,last=p,confirmed=h,observed=expected['history'])
       rows.append(dict(g=gdata,expected=expected,worlds=worlds))
       counts['worlds']+=worlds;counts['rows']+=1;counts['void']+=bool(voids);counts['forced_void']+=c['card']=='chicane';counts['chicane_excluded']+=not can[expected['seat']];counts['zero']+=c['fraction']=='0';counts['one']+=c['fraction']=='1';counts['fractional']+=c['fraction'] not in ('0','1');counts['worse']+=c['quality']=='worse';counts['seat'+str(s)]+=1
     c=(rng.choice(p['choices']) if mode else p['choices'][0])
    else:
     c=(next((c for c in p['choices'] if c['card']=='chicane'),p['choices'][0]) if mode==1 else rng.choice(p['choices']))
    st,g=e.advance(st,c['seat'],observed_rank(c['card']));won+=g;h=h+[[c['seat'],c['card']]]
    if len(rows)-start>=400:break
   if len(rows)-start>=400:break
  if len(rows)-start>=400:break
print(json.dumps(dict(counts,holdings=len(seen)),indent=2))
with open('oracle-diverse.json','w') as f:json.dump(rows,f,separators=(',',':'))
