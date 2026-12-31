"""Independent parsing of the rendered first-trick fork and exact
certificate validation. No reliance on the JS proposal's rules/score."""
import sys,json,re,collections,math
from fractions import Fraction
from time import perf_counter
sys.path.insert(0,'baseline-site/Maniements')
from engine import JointSolver,materialize,observed_rank,frcard
rows=[json.loads(l)['body'] for l in open('render-corpus.jsonl') if json.loads(l).get('body')]
by={(x['north'],x['south']):x for x in rows}
counts=collections.Counter()
def success(c,e,t):
 if t['fraction']=='1':return e.all
 assert c and c['front_seat'] in (1,3)
 missing=set(e.mr);assert set(c['missing'])==missing
 worlds=0;weight=0
 for bits in range(e.N):
  W={r for i,r in enumerate(e.mr) if bits>>i&1};E=missing-W
  front,back=(W,E) if c['front_seat']==3 else (E,W)
  def atom(a):
   h=front if a.get('side')=='front' else back
   if a['kind']=='split':return sorted(a['counts'])==sorted([len(front),len(back)])
   if a['kind']=='position':return a['rank'] in h
   if a['kind']=='count':return len(h)==a['count']
   if a['kind']=='short':return set(a['ranks'])==h
   raise Exception(a)
  if c.get('clauses'):
   match=any(all(atom(a) for a in clause) for clause in c['clauses'])
  else:
   low={r for r in front if r<=5};high=front-low
   match=any(g['count']==len(front) and set(g['high'])==high and g['low_count']==len(low) and (g['all_low'] or any(set(x)==low for x in g['low_options'])) for g in c['groups'])
  if match:
   worlds|=1<<bits;weight+=math.comb(26-len(missing),13-len(W))
 assert Fraction(weight,e.denom)==Fraction(t['fraction'])
 if c.get('world_count') is not None:assert worlds.bit_count()==c['world_count']
 return worlds
for change in json.load(open('changes.json')):
 n,s,target=change['n'],change['s'],change['target'];j=by[n,s];t=next(t for t in j['curve'] if t['target']==target)
 a,b=materialize(n,s)[0][0];e=JointSolver(a,b,max_states=800000,max_frontier=40000,max_pairs=6000000,max_seconds=20)
 root=t.get('first_action') or t.get('witness_first_action');seat=0 if root[0]=='N' else 2;rr=observed_rank(root[2])
 hand=e.n if seat==0 else e.s;other=e.s if seat==0 else e.n
 m=re.fullmatch(r'Au premier tour, jouer (?:le ([2-7])|petit) vers la fourchette (10|[ARDV2-9])-(10|[ARDV2-9])\.(?: (.*))?',change['new'])
 assert m,change
 card,upper,lower,exception=m.groups();hi,lo=map(observed_rank,(upper,lower));assert hi>lo>rr and other&(1<<hi) and other&(1<<lo)
 assert any(lo<r<hi for r in e.mr)
 if card:assert observed_rank(card)==rr
 else:
  eligible=[r for r in range(6) if hand&(1<<r)];assert eligible[-1]-eligible[0]+1==len(eligible)
 smallest=min(r for r in range(13) if other&(1<<r))
 # All observed defenses must be unambiguous. For the changed cohort the
 # only exception is a chicane, which requires the lowest card.
 if exception:assert exception=='Si le premier adversaire défausse : fournir la plus petite carte.',change
 expected={observed_rank(x):observed_rank(y) for x,y in t['first_replies']}
 assert set(expected)==set(e.mr)|{-1}
 for d in expected:
  choice=smallest if d==-1 and exception else lo if d<lo else hi if d<hi else smallest
  assert expected[d]==choice,(change,d,choice,expected[d])
 mask=success(t.get('success_conditions'),e,t)
 assert e.weight(mask)*Fraction(t['fraction']).denominator==e.denom*Fraction(t['fraction']).numerator
 root_state,gain=e.advance(e.root,seat,rr);assert not gain
 for opp,rank,legal in e.defender_moves(root_state,e.all):
  reply=expected[rank]
  mid,gain=e.advance(root_state,opp,rank);assert not gain
  child,gain=e.advance(mid,2-seat,reply);assert not gain
  need=mask&legal
  e.deadline=perf_counter()+10
  assert e.feasible(child,target,need),(change,rank,reply)
  counts['defender_replies']+=1;counts['winning_worlds_by_reply']+=need.bit_count();counts['voids']+=rank<0;counts['losing_or_unneeded_branches']+=not need
 counts['goals']+=1;counts['worlds']+=e.N;counts['winning_worlds']+=mask.bit_count()
print(dict(counts))
