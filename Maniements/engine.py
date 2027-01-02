"""Exact suit-trick outcome frontier: all objectives and mean in one public-state DP.
No external data. A deterministic declarer sees only played cards; the defense
may select any legal card for its actual distribution. Entries assumed unlimited.
"""
from math import comb
from fractions import Fraction
from time import perf_counter
RANKS='23456789TJQKA'
FULL=(1<<13)-1
class ComplexityLimit(RuntimeError): pass
class Cancelled(RuntimeError): pass
class SeedExpired(RuntimeError): pass
_seed_deadline=None
def seed_budget():
 if _seed_deadline is not None and perf_counter()>_seed_deadline:raise SeedExpired()

def rankbits(mask):
 while mask:
  bit=mask&-mask;yield bit.bit_length()-1;mask^=bit

def parse(s):
 ans=0
 for c in s.upper().replace('10','T').replace(' ','').replace('-',''):
  k=1<<RANKS.index(c)
  if ans&k:raise ValueError('carte répétée')
  ans|=k
 return ans

class FrontierSolver:
 def __init__(self,north,south,max_states=500000,max_frontier=20000,max_pairs=2000000,max_seconds=60,cancelled=None):
  self.n=parse(north);self.s=parse(south)
  if self.n&self.s:raise ValueError('carte présente des deux côtés')
  self.m=FULL^self.n^self.s;self.mr=tuple(rankbits(self.m));self.N=1<<len(self.mr);self.all=(1<<self.N)-1;self.M=max(self.n.bit_count(),self.s.bit_count());self.denom=comb(26,13)
  # World index is the binary mask of West's missing ranks. Construct the
  # mapping incrementally; ownership masks are exact repeating bit blocks.
  weights_by_count=[comb(26-len(self.mr),13-k) for k in range(len(self.mr)+1)]
  self.weights=[weights_by_count[i.bit_count()] for i in range(self.N)]
  assert sum(self.weights)==self.denom
  self.world={0:1};owner=[0]*13
  for j,r in enumerate(self.mr):
   step=1<<j
   self.world.update({w|(1<<r):mask<<step for w,mask in self.world.items()})
   owner[r]=(self.all//((1<<step)+1))<<step
  self.owner=tuple(owner);self.ecards=tuple(self.all^x for x in self.owner)
  # All allocations with the same West card count have the same weight.
  # Build bytearrays first to avoid thousands of large integer updates.
  masks={}
  for i,w in enumerate(self.weights):
   row=masks.get(w)
   if row is None:row=masks[w]=bytearray((self.N+7)//8)
   row[i//8]|=1<<(i%8)
  self.weight_classes=tuple((w,int.from_bytes(row,'little')) for w,row in masks.items())
  self.rep=sum(1<<(i*self.N) for i in range(self.M));self.width=(1<<(self.N*self.M))-1
  self.cache={};self._belief_cache={};self._weight_cache={0:0};self.peakfront=0;self.pairs=0;self.calls=0
  self.cancelled=cancelled;self.deadline=perf_counter()+max_seconds;self.limit_states=max_states;self.limit_front=max_frontier;self.limit_pairs=max_pairs
  self.root=(self.n,self.s,0,0,False,False,0,0,-1,-1)

 def belief(self,ws,es,wv,ev):
  key=(ws,es,wv,ev);got=self._belief_cache.get(key)
  if got is not None:return got
  if wv: out=self.world.get(ws,0)
  elif ev:out=self.world.get(self.m^es,0)
  else:out=self.all
  for r in rankbits(ws):out&=self.owner[r]
  for r in rankbits(es):out&=self.ecards[r]
  if wv and ev and (ws|es)!=self.m:out=0
  self._belief_cache[key]=out;return out

 def weight(self,mask):
  got=self._weight_cache.get(mask)
  if got is not None:return got
  got=(sum(w*(mask&bits).bit_count() for w,bits in self.weight_classes) if mask.bit_count()>len(self.weight_classes) else sum(self.weights[i] for i in rankbits(mask)));self._weight_cache[mask]=got;return got

 def score(self,v):
  ans=0
  for k in range(self.M):ans+=self.weight(v&self.all);v >>=self.N
  return ans

 def check_budget(self):
  if self.cancelled and self.cancelled():raise Cancelled()
  if len(self.cache)>self.limit_states or perf_counter()>self.deadline:raise ComplexityLimit('calcul exact trop coûteux')

 def prune(self,seq):
  uniq=set()
  for i,v in enumerate(seq):
   uniq.add(v)
   if i&4095==0:self.check_budget()
   if len(uniq)>self.limit_pairs:raise ComplexityLimit('trop de vecteurs candidats')
  if len(uniq)<=1:return tuple(uniq)
  keep=[];ordered=sorted(uniq,key=int.bit_count,reverse=True)
  if len(uniq)<512:
   # Distinct equal-cardinality vectors cannot include one another. Keep
   # exactly the previous stable order, but compare only larger vectors.
   cutoff=0;last=None
   for i,x in enumerate(ordered):
    if i&255==0:self.check_budget()
    count=x.bit_count()
    if count!=last:cutoff=len(keep);last=count
    for j in range(cutoff):
     y=keep[j]
     if x|y==y:break
    else:keep.append(x)
    if len(keep)>self.limit_front:raise ComplexityLimit('frontière trop grande')
   return tuple(keep)
  # For large antichains, use an inverted bit index over previously kept
  # vectors. Equal cardinality distinct vectors cannot strictly dominate one another.
  index=[0]*max(x.bit_length() for x in ordered); start=0
  while start<len(ordered):
   count=ordered[start].bit_count();end=start+1
   while end<len(ordered) and ordered[end].bit_count()==count:end+=1
   added=[];allkept=(1<<len(keep))-1
   for i in range(start,end):
    if i&127==0:self.check_budget()
    x=ordered[i];poss=allkept
    # For nested threshold masks a stronger world requirement implies all
    # lower thresholds. Query those strongest bits first. Verify possible
    # dominators against the original full integer, so correctness does
    # not depend on nesting even if a future caller uses other vectors.
    z=x&~(x>>self.N)
    while poss and z:
     bit=z.bit_length()-1;poss&=index[bit];z^=1<<bit
    if poss and x>>self.N:
     while poss:
      low=poss&-poss;y=keep[low.bit_length()-1]
      if x|y==y:break
      poss^=low
    if not poss:added.append(x)
   if len(keep)+len(added)>self.limit_front:raise ComplexityLimit('frontière trop grande')
   if end==len(ordered):
    keep.extend(added);break
   for v in added:
    bit=1<<len(keep);keep.append(v)
    z=v
    while z:
     low=z&-z;r=low.bit_length()-1;index[r]|=bit;z^=low
   start=end
  return tuple(keep)

 def groups(self,hand,active):
  # The same rank runs, using only actual cards in the current hand.
  # A break occurs iff there is an active opposing rank between two cards.
  if not hand:return
  other=active&~hand
  group=[];previous=-1
  while hand:
   low=hand&-hand;r=low.bit_length()-1;hand^=low
   if group and other&(low-(1<<(previous+1))):yield tuple(group);group=[]
   group.append(r);previous=r
  yield tuple(group)

 def decl_moves(self,st):
  n,s,ws,es,wv,ev,leader,pos,high,win=st
  active=n|s|(self.m&~(ws|es))|((1<<high) if high>=0 else 0)
  seats=(0,2) if pos==0 else ((leader+pos)%4,)
  for seat in seats:
   hand=n if seat==0 else s
   if not hand:
    if pos:yield (seat,-1,(-1,))
   else:
    for grp in self.groups(hand,active):yield (seat,grp[-1] if grp[-1]>=11 else grp[0],grp)

 def defender_moves(self,st,b):
  n,s,ws,es,wv,ev,leader,pos,high,win=st;seat=(leader+pos)%4;seen=ws if seat==3 else es;owners=self.owner if seat==3 else self.ecards
  union=0
  for r in self.mr:
   if (seen>>r)&1:continue
   mask=b&owners[r]
   if mask:union|=mask;yield seat,r,mask
  if b&~union:yield seat,-1,b&~union

 def advance(self,st,seat,r):
  n,s,ws,es,wv,ev,leader,pos,high,win=st
  if r>=0:
   bit=1<<r
   if seat==0:n^=bit
   elif seat==2:s^=bit
   elif seat==3:ws|=bit
   else:es|=bit
   if r>high:high=r;win=seat
  elif seat==3:wv=True
  elif seat==1:ev=True
  if pos==0:leader=seat
  if pos==3:
   gain=win%2==0
   return (n,s,ws,es,wv,ev,0,0,-1,-1),gain
  return (n,s,ws,es,wv,ev,leader,pos+1,high,win),False

 def branch(self,st,seat,r):
  child,gain=self.advance(st,seat,r);vec=self.frontier(child)
  if gain:
   b=self.belief(*child[2:6]);return tuple(((x<<self.N)|b)&self.width for x in vec)
  return vec

 def frontier(self,st):
  got=self.cache.get(st)
  if got is not None:return got
  n,s,ws,es,wv,ev,leader,pos,high,win=st
  self.calls+=1
  if self.calls&1023==0:self.check_budget()
  b=self.belief(ws,es,wv,ev)
  if pos==0 and not(n|s):out=(0,)
  elif pos==0 or (leader+pos)%2==0:
   out=self.prune(v for seat,r,grp in self.decl_moves(st) for v in self.branch(st,seat,r))
  else:
   partial=(b*self.rep,)
   for seat,r,legal in self.defender_moves(st,b):
    branch=self.branch(st,seat,r);unaffected=(b&~legal)*self.rep
    pairs=len(partial)*len(branch);self.pairs+=pairs
    if pairs>self.limit_pairs:raise ComplexityLimit('combinaison de réponses adverses trop grande')
    partial=self.prune(a&(unaffected|v) for a in partial for v in branch)
   out=partial
  self.peakfront=max(self.peakfront,len(out));self.cache[st]=out;return out

 def fractions(self,v):
  return tuple(Fraction(self.weight((v>>(t*self.N))&self.all),self.denom) for t in range(self.M))

 def metric(self,vecs,target=None):
  if target is None:return max(self.score(v) for v in vecs)
  return max(self.weight((v>>((target-1)*self.N))&self.all) for v in vecs)

 def solve(self):
  start=perf_counter();f=self.frontier(self.root);best=max(f,key=lambda v:(self.score(v),tuple(reversed(self.fractions(v))),v));tails=self.fractions(best)
  dist={0:1-tails[0]} if tails else {0:1}
  for i,t in enumerate(tails,1):dist[i]=t-(tails[i] if i<len(tails) else 0)
  root_rows={}
  for seat,r,group in self.decl_moves(self.root):
   vs=self.branch(self.root,seat,r);row=[Fraction(self.metric(vs),self.denom)]+[Fraction(self.metric(vs,t),self.denom) for t in range(1,self.M+1)]
   for rr in group:root_rows[('N' if seat==0 else 'S')+':'+RANKS[rr]]=row
  return {'mean':Fraction(self.score(best),self.denom),'dist':dist,'curve':[Fraction(self.metric(f,t),self.denom) for t in range(1,self.M+1)],'root_rows':root_rows,'best_vector':best,'frontier_size':len(f),'peakfront':self.peakfront,'states':len(self.cache),'pairs':self.pairs,'seconds':perf_counter()-start}

 def preference(self,v,target=None):
  # Every Fraction in this ordering has the same positive denominator,
  # including the sum. Integer numerators preserve every tie-break exactly
  # and avoid constructing/reducing Fractions at each witness node.
  tails=tuple(self.weight((v>>(t*self.N))&self.all) for t in range(self.M));score=sum(tails)
  return ((tails[target-1],) if target else ())+(score,tails[::-1],v)

 def witness(self,target=None,first_action=None,max_depth=None,observed=None):
  """Produce one public-history strategy, with proof vector maintained through every branch.
  A target tie prefers the greatest mean, then higher survival tails; a mean tie
  prefers higher targets. Decisions use a public state and proof vector selected
  by prior public history only, never actual hidden distribution.
  """
  if first_action:
   seat=0 if first_action[0]=='N' else 2;r=RANKS.index(first_action.split(':')[1]);vectors=self.branch(self.root,seat,r)
  else:vectors=self.frontier(self.root)
  v=max(vectors,key=lambda x:self.preference(x,target));policy={};chosen={};proof={};bud=[0];reply_defaults={}
  seen=None if observed is None else tuple(observed_rank(x) for x in observed)
  def child_requirement(branch_vector,st,seat,r):
   nxt,gain=self.advance(st,seat,r)
   return nxt,(branch_vector>>self.N if gain else branch_vector)
  def dominates(v,need):return (v|need)==v
  def action_order(st,seat,r,hist):
   # Prefer highest sure winners as leads, otherwise low from shorter hand.
   n,s,ws,es,wv,ev,leader,pos,high,win=st
   if pos:
    if pos==2 and len(hist)==2 and hist[-1][1]<0 and target and target<self.M and r==12:
     return (-3,r)
    # On a void, prefer the response already selected against a low card,
    # if it still certifies the same public strategy; this avoids needless branches.
    if pos==2:
     prefix=hist[:-1];previous=reply_defaults.get(prefix)
     if previous:
      default=previous[1][1]
      if r==default:return (-1,r)
    return (0 if r<0 else 1,r)
   if len(hist)==4 and hist[0][1]<=5 and hist[2][1]>=6:
    if hist[1][1]<0 and hist[2][1]>=11 and seat==hist[2][0] and 0<=r<=5:return (-3,r,0)
    won=max(hist,key=lambda x:x[1])[0]%2==0
    if won and seat==hist[0][0] and 0<=r<=5:return (-2,r,0)
   if len(hist)==4 and hist[0][1]>=11 and r>=8 and r<12:
    unseen=self.m&~(ws|es);other=s if seat==0 else n
    if (unseen>>(r+1))&1 and (other>>(r+2)) and (other>>(r-1))&1:return (-1,-r,0)
   remaining=n|s|(self.m&~(ws|es));master=remaining.bit_length()-1
   hand=n if seat==0 else s;other=s if seat==0 else n
   if r==master or (r>=11 and not ((self.m&~(ws|es))>> (r+1))):return (0,-r,hand.bit_count())
   if r<=6:return (1 if other>hand else 2,hand.bit_count(),r)
   return (3,-r,hand.bit_count())
  def visit(st,need,hist,reply_only=False):
   if max_depth is not None and len(hist)>=max_depth:return
   bud[0]+=1
   if bud[0]&1023==0:self.check_budget()
   if bud[0]>100000:raise ComplexityLimit('témoin trop grand')
   n,s,ws,es,wv,ev,leader,pos,high,win=st
   if pos==0 and not(n|s):return
   b=self.belief(ws,es,wv,ev)
   if pos==0 or (leader+pos)%2==0:
    key=st,need,hist if len(hist)<8 else None
    choice=chosen.get(key)
    if choice is None:
     moves=[(seat,r) for seat,r,_ in self.decl_moves(st)]
     if not hist and first_action:moves=[(0 if first_action[0]=='N' else 2,RANKS.index(first_action.split(':')[1]))]
     moves.sort(key=lambda t:action_order(st,*t,hist))
     for seat,r in moves:
      options=[x for x in self.branch(st,seat,r) if dominates(x,need)]
      if options:
       vv=max(options,key=lambda x:self.preference(x,target));choice=(seat,r,vv);chosen[key]=choice;break
     if choice is None:raise AssertionError('no declarer proof')
    seat,r,vv=choice;policy[hist]=(seat,r)
    if pos==2 and hist[-1][1]>=0:
     entry=(hist[-1][1],(seat,r));prev=reply_defaults.get(hist[:-1]);reply_defaults[hist[:-1]]=min(entry,prev) if prev else entry
    if reply_only:return
    next_st,next_need=child_requirement(vv,st,seat,r);visit(next_st,next_need,hist+((seat,r),))
   else:
    # The guide needs one public trajectory, not the factorial tree.
    # Earlier sibling responses within this trick preserve the same tie
    # preference for low cards and a void without exploring their subtrees.
    idx=-1;moves=self.defender_moves(st,b)
    if seen is not None:
     idx=sum(p%2 for p,_ in hist)
     if idx>=len(seen):return
     moves=list(moves)
     if not any(r==seen[idx] for _,r,_ in moves):raise ValueError('Cette carte ne peut pas être jouée après les cartes déjà fournies.')
    for seat,r,legal in moves:
     if seen is not None and r!=seen[idx] and pos!=1:continue
     key=st,need,seat,r;vv=proof.get(key)
     if vv is None:
      req=need&(legal*self.rep);options=[x for x in self.branch(st,seat,r) if dominates(x,req)]
      if not options:raise AssertionError('no defender proof')
      vv=max(options,key=lambda x:self.preference(x,target));proof[key]=vv
     next_st,next_need=child_requirement(vv,st,seat,r)
     if seen is not None and r!=seen[idx]:
      visit(next_st,next_need,hist+((seat,r),),reply_only=True)
      continue
     visit(next_st,next_need,hist+((seat,r),))
     if seen is not None:break
  visit(self.root,v,());return {'policy':policy,'value':v,'tails':self.fractions(v),'mean':Fraction(self.score(v),self.denom),'nodes':bud[0]}


# Single-threshold exact game solver, using same public transitions as FrontierSolver.

from fractions import Fraction
from time import perf_counter
class TargetSolver(FrontierSolver):
 def __init__(self,*a,**kw):super().__init__(*a,**kw);self.tc={}
 def check_budget(self):
  super().check_budget()
  if len(self.tc)>self.limit_states:raise ComplexityLimit('trop d’états')
 def tbranch(self,st,seat,r,t):
  ns,g=self.advance(st,seat,r);return self.tf(ns,t-g)
 def tf(self,st,t):
  b=self.belief(*st[2:6]);n,s,ws,es,wv,ev,leader,pos,high,win=st
  if t<=0:return (b,)
  if t>max(n.bit_count(),s.bit_count())+bool(pos):return (0,)
  key=(st,t);got=self.tc.get(key)
  if got is not None:return got
  self.calls+=1
  if self.calls&1023==0:self.check_budget()
  if pos==0 or (leader+pos)%2==0:
   seq=[]
   for seat,r,grp in self.decl_moves(st):
    z=self.tbranch(st,seat,r,t)
    if b in z:out=(b,);break
    seq.extend(z)
   else:out=self.prune(seq) if seq else (0,)
  else:
   out=(b,)
   for seat,r,legal in self.defender_moves(st,b):
    z=self.tbranch(st,seat,r,t);unaffected=b&~legal
    if legal in z:continue
    out=self.prune(a&(unaffected|v) for a in out for v in z)
    if out==(0,):break
  self.tc[key]=out;self.peakfront=max(self.peakfront,len(out));return out
 def solve_targets(self):
  start=perf_counter();ans=[];roots={}
  for target in range(1,self.M+1):
   vals=self.tf(self.root,target);best=max(vals,key=self.weight)
   ans.append(Fraction(self.weight(best),self.denom));root={}
   for seat,r,group in self.decl_moves(self.root):
    p=Fraction(max(map(self.weight,self.tbranch(self.root,seat,r,target))),self.denom)
    for rr in group:root[('N' if seat==0 else 'S')+':'+RANKS[rr]]=str(p)
   roots[target]=root
  return ans,roots,perf_counter()-start

"""Exact weighted hitting set for proven infeasible public requirements.
Each returned bit is an excluded world/threshold. No score approximation.
"""
from functools import lru_cache


def pair_cover(cs,weights,check):
 # Pair-only components correspond to weighted vertex cover. A bipartite
 # graph has an exact min-cut formulation; never use it on a non-bipartite
 # component or any core of size >2.
 if any(len(c)>2 for c in cs):return None
 force={c[0] for c in cs if len(c)==1};edges=[c for c in cs if len(c)==2 and not any(i in force for i in c)]
 g={}
 for a,b in edges:g.setdefault(a,set()).add(b);g.setdefault(b,set()).add(a)
 color={}
 for v in g:
  if v in color:continue
  color[v]=0;todo=[v]
  while todo:
   x=todo.pop()
   for y in g[x]:
    if y not in color:color[y]=1-color[x];todo.append(y)
    elif color[y]==color[x]:return None
 if not g:return sum(1<<i for i in force)
 vertices=list(g);idx={v:i for i,v in enumerate(vertices)};src=len(vertices);sink=src+1;adj=[[] for _ in range(sink+1)];inf=sum(weights[i] for i in vertices)+1
 def edge(u,v,c):
  adj[u].append([v,len(adj[v]),c]);adj[v].append([u,len(adj[u])-1,0])
 for v in vertices:
  if color[v]==0:edge(src,idx[v],weights[v])
  else:edge(idx[v],sink,weights[v])
 for a,b in edges:
  if color[a]:a,b=b,a
  edge(idx[a],idx[b],inf)
 from collections import deque
 flow=0
 while True:
  check();lev=[-1]*len(adj);lev[src]=0;q=deque([src])
  while q:
   u=q.popleft()
   for v,rev,c in adj[u]:
    if c>0 and lev[v]<0:lev[v]=lev[u]+1;q.append(v)
  if lev[sink]<0:break
  it=[0]*len(adj)
  def push(u,f):
   if u==sink:return f
   while it[u]<len(adj[u]):
    e=adj[u][it[u]];v,rev,c=e
    if c and lev[v]==lev[u]+1:
     got=push(v,min(f,c))
     if got:e[2]-=got;adj[v][rev][2]+=got;return got
    it[u]+=1
   return 0
  while True:
   f=push(src,inf)
   if not f:break
   flow+=f
 selected=set(force)
 for v in vertices:
  if (color[v]==0 and lev[idx[v]]<0) or (color[v]==1 and lev[idx[v]]>=0):selected.add(v)
 assert all(any(v in selected for v in c) for c in cs)
 assert sum(weights[v] for v in selected-force)==flow
 return sum(1<<i for i in selected)

def weighted_cover(cores,weights,check):
 if not cores:return 0
 unique=set(cores)
 if all(c.bit_count()<=2 for c in unique):
  cut=pair_cover([tuple(rankbits(c)) for c in unique],weights,check)
  if cut is not None:return cut
 # A strict superset of an existing core adds no restriction.
 minimal=[];known=set();smaller=[];last=-1;group=[]
 for c in sorted(unique,key=int.bit_count):
  count=c.bit_count()
  if count!=last:smaller.extend(group);group=[];last=count
  if count<=8:
   sub=(c-1)&c;dom=False
   while sub:
    if sub in known:dom=True;break
    sub=(sub-1)&c
  else:dom=any((c&x)==x for x in smaller)
  if not dom:minimal.append(c);known.add(c);group.append(c)
 incid={}
 for j,c in enumerate(minimal):
  for i in rankbits(c):incid[i]=incid.get(i,0)|(1<<j)
 # If i's incidence set is included in j's, and j costs no more, i is never needed.
 # Keep exactly one representative for equal sets and weights.
 vertices=sorted(incid,key=lambda i:(weights[i],-incid[i].bit_count(),i));keep=[]
 for i in vertices:
  if not any((incid[i]&incid[j])==incid[i] for j in keep):keep.append(i)
 choices=[tuple(i for i in keep if c>>i&1) for c in minimal]
 assert all(choices)
 used=0;components=[]
 for j in range(len(minimal)):
  if used>>j&1:continue
  rem=1<<j;last=0
  while rem!=last:
   last=rem
   for i in keep:
    if incid[i]&rem:rem|=incid[i]
  components.append(rem);used|=rem
 calls=[0]
 @lru_cache(maxsize=250000)
 def solve(rem):
  if not rem:return 0,0
  calls[0]+=1
  if calls[0]&255==0:check()
  j=min(rankbits(rem),key=lambda j:(len(choices[j]),-sum((incid[i]&rem).bit_count() for i in choices[j])))
  best=(sum(weights[i] for i in keep)+1,0)
  for i in sorted(choices[j],key=lambda i:(weights[i]/(incid[i]&rem).bit_count(),weights[i],i)):
   sub=rem&~incid[i];cost,mask=solve(sub);cost+=weights[i]
   if cost<best[0]:best=(cost,mask|(1<<i))
  return best
 def large_component(rem):
  # The same exact branch-and-bound on compact incidence masks; no repeatedly
  # walking tuples of cores or recomputing candidate membership.
  minimum=[min(weights[i] for i in c) for c in choices]
  order=sorted(rankbits(rem),key=lambda j:(len(choices[j]),-minimum[j],j))
  bound_order=sorted(order,key=lambda j:(-minimum[j],len(choices[j]),j))
  # Encode the two existing static orders as compact bitsets. The first
  # remaining core is now one bit operation, and the same greedy disjoint
  # lower bound can skip every overlapping core in one operation.
  inc_order={};inc_bound={}
  for k,j in enumerate(order):
   for i in choices[j]:inc_order[i]=inc_order.get(i,0)|(1<<k)
  for k,j in enumerate(bound_order):
   for i in choices[j]:inc_bound[i]=inc_bound.get(i,0)|(1<<k)
  overlap_bound=[]
  for j in bound_order:
   m=0
   for i in choices[j]:m|=inc_bound[i]
   overlap_bound.append(m)
  compact=(1<<len(order))-1
  # A feasible greedy cover gives an exact upper cost (not a reported result).
  pending=rem;chosen=0;cost=0
  while pending:
   i=min((i for i in keep if incid[i]&pending),key=lambda i:(weights[i]/(incid[i]&pending).bit_count(),weights[i],i));chosen|=1<<i;cost+=weights[i];pending&=~incid[i]
  for i in sorted(rankbits(chosen),key=lambda i:-weights[i]):
   union=0
   for j in rankbits(chosen^(1<<i)):union|=incid[j]
   if union&rem==rem:chosen^=1<<i;cost-=weights[i]
  best=[cost,chosen];seen={};calls=0
  def rec(active,active_bound,removed,cost):
   nonlocal calls
   calls+=1
   if calls&255==0:check()
   if not active:
    if cost<best[0]:best[:]=cost,removed
    return
   if cost>=best[0]:return
   old=seen.get(active)
   if old is not None and old<=cost:return
   if len(seen)<500000:seen[active]=cost
   eligible=active_bound;lb=0
   while eligible:
    k=(eligible&-eligible).bit_length()-1;lb+=minimum[bound_order[k]]
    if cost+lb>=best[0]:return
    eligible&=~overlap_bound[k]
   # Any cover must hit the same smallest remaining core as before.
   j=order[(active&-active).bit_length()-1]
   for i in sorted(choices[j],key=lambda i:(weights[i]/(inc_order[i]&active).bit_count(),weights[i],i)):
    rec(active&~inc_order[i],active_bound&~inc_bound[i],removed|(1<<i),cost+weights[i])
  rec(compact,compact,0,0);return best[1]

 def bipartite_cover(rem):return pair_cover([choices[j] for j in rankbits(rem)],weights,check)

 ans=0
 for rem in components:
  cut=bipartite_cover(rem)
  ans|=cut if cut is not None else (solve(rem)[1] if rem.bit_count()<=12 else large_component(rem))
 assert all(ans&c for c in cores)
 return ans

"""Integer lower bound from doubled graph vertex cover and dualized hyperedges.
Exploratory; no external optimizer. Costs are scaled by 2 so every bound is exact.
"""
from collections import deque,defaultdict
from time import monotonic
from math import gcd
from functools import reduce



class PairLPGraph:
 """Fixed topology for the exact doubled-graph relaxation.

 Negative-cost variables are forced selected, just as in pair_lp; incident
 pair arcs are disabled. Reusing the immutable adjacency avoids constructing
 millions of Python edge objects during Lagrangian iterations.
 """
 def __init__(self,edges,n):
  self.n=n;self.source=2*n;self.sink=2*n+1
  adj=[[] for _ in range(self.sink+1)];to=[]
  def add(i,j):
   e=len(to);to.extend((j,i));adj[i].append(e);adj[j].append(e+1);return e
  self.left=[add(self.source,i) for i in range(n)]
  self.right=[add(i+n,self.sink) for i in range(n)]
  self.pairs=[(i,j,add(i,j+n),add(j,i+n)) for i,j in edges]
  self.adj=adj;self.to=to
 def solve(self,cost,check):
  n=self.n;source=self.source;sink=self.sink;adj=self.adj;to=self.to
  cap=[0]*len(to);base=0;inf=1
  for i,w in enumerate(cost):
   if w<0:base+=w
   else:
    cap[self.left[i]]=w;cap[self.right[i]]=w;inf+=2*w
  for i,j,a,b in self.pairs:
   if cost[i]>=0 and cost[j]>=0:cap[a]=cap[b]=inf
  flow=0
  while True:
   check();lev=[-1]*len(adj);lev[source]=0;q=deque([source])
   while q:
    i=q.popleft();level=lev[i]+1
    for e in adj[i]:
     j=to[e]
     if cap[e] and lev[j]<0:lev[j]=level;q.append(j)
   if lev[sink]<0:break
   cursor=[0]*len(adj)
   def dfs(i,f):
    if i==sink:return f
    edges=adj[i];k=cursor[i]
    while k<len(edges):
     e=edges[k];j=to[e];c=cap[e]
     if c and lev[j]==lev[i]+1:
      x=dfs(j,c if c<f else f)
      if x:cap[e]-=x;cap[e^1]+=x;return x
     k+=1;cursor[i]=k
    return 0
   while True:
    x=dfs(source,inf)
    if not x:break
    flow+=x
  sol=[2 if w<0 else int(lev[i]<0)+int(lev[i+n]>=0) for i,w in enumerate(cost)]
  assert all(sol[i]+sol[j]>=2 for i,j,a,b in self.pairs)
  assert sum(v*w for v,w in zip(sol,cost))==flow+2*base
  return flow+2*base,sol

def pair_lp(edges,cost,check):
 return PairLPGraph(edges,len(cost)).solve(cost,check)

def relax(edges,hyper,w,limit,check,iterations=25):
 # Lagrangian lower bound: for y>=0, any feasible integer cover has cost
 # >= sum(y)+min over pair constraints[(w-A^T y)*x].
 y=[0]*len(hyper);best=-1;bestsol=None;graph=PairLPGraph(edges,len(w))
 for k in range(iterations):
  c=list(w)
  for e,v in zip(hyper,y):
   if v:
    for i in e:c[i]-=v
  val,x=graph.solve(c,check);lb=val+2*sum(y)
  if lb>best:best=lb;bestsol=x
  if best>=2*limit:return best,bestsol
  g=[2-sum(x[i] for i in e) for e in hyper]
  # Only active variables or a positive violation can improve a dual.
  norm=sum(d*d for d,z in zip(g,y) if d>0 or z>0)
  if not norm:break
  # Polyak steps toward incumbent, with decreasing multiplier.
  step=max(1,(2*limit-lb)//max(1,norm*max(1,(k+4)//6)))
  new=[max(0,z+step*d) for z,d in zip(y,g)]
  if new==y:break
  y=new
 return best,bestsol

def integer_dual_cover(cores,weights,check,incumbent=None):
 verts=sorted({i for c in cores for i in rankbits(c)});idx={v:i for i,v in enumerate(verts)};w=[weights[i] for i in verts];cs=tuple(sorted({sum(1<<idx[i] for i in rankbits(c)) for c in cores},key=int.bit_count))
 # Initial cover: greedy ratio and remove redundant selected vertices.
 def greedy(edges):
  remain=list(edges);m=0
  while remain:
   freq=defaultdict(int)
   for e in remain:
    for i in rankbits(e):freq[i]+=1
   i=min(freq,key=lambda i:w[i]/freq[i]);m|=1<<i;remain=[x for x in remain if not x&(1<<i)]
  for i in sorted(rankbits(m),key=lambda i:-w[i]):
   x=m^(1<<i)
   if all(x&e for e in edges):m=x
  return m
 ans=greedy(cs) if incumbent is None else sum(1<<idx[i] for i in rankbits(incumbent) if i in idx);assert all(ans&c for c in cs)
 best=sum(w[i] for i in rankbits(ans));calls=0;seen={}
 def rec(edges,chosen,cost):
  nonlocal ans,best,calls
  calls+=1;check()
  # Unit propagation and subsumption.
  forced=0
  for e in edges:
   if not e:return
   if e.bit_count()==1:forced|=e
  if forced:
   chosen|=forced;cost+=sum(w[i] for i in rankbits(forced));edges=tuple(e for e in edges if not e&forced)
  if cost>=best:return
  if not edges:best=cost;ans=chosen;return
  edges=tuple(sorted(set(edges)));old=seen.get(edges)
  if old is not None and old<=cost:return
  seen[edges]=cost
  pairs=[tuple(rankbits(e)) for e in edges if e.bit_count()==2];pairset=set(e for e in edges if e.bit_count()==2)
  hyper=[tuple(rankbits(e)) for e in edges if e.bit_count()>2 and not any((1<<i)|(1<<j) in pairset for i in rankbits(e) for j in rankbits(e) if i<j)]
  # Every integer completion has a cost multiple of the gcd of its weights.
  # Round the half-integral lower bound upward to that lattice exactly.
  active=0
  for edge in edges:active|=edge
  unit=reduce(gcd,(w[i] for i in rankbits(active)))
  cutoff=((best-cost-1)//unit)*unit+1
  lb,x=relax(pairs,hyper,w,cutoff,check,iterations=20 if calls<12 else 8)
  
  if lb>=2*cutoff-1:return
  # If the relaxation solution is integer and covers the residual edges it
  # is a valid candidate (not necessarily exact dual optimum).
  selected=sum(1<<i for i,v in enumerate(x) if v==2);fractional=[i for i,v in enumerate(x) if v==1]
  if all(e&selected for e in edges):
   v=cost+sum(w[i] for i in rankbits(selected))
   if v<best:best=v;ans=chosen|selected
  freq=defaultdict(int)
  for e in edges:
   for i in rankbits(e):freq[i]+=1
  # Branch on a fractional vertex, preferably one in many residual pairs.
  violated=[e for e in edges if not selected&e and sum(x[i] for i in rankbits(e))<2]
  candidates=[i for i in fractional if i in freq] or ([i for i in rankbits(min(violated,key=int.bit_count))] if violated else list(freq))
  i=max(candidates,key=lambda i:(freq[i],-w[i]));bit=1<<i
  # 0 branch removes vertex; unit constraints force its pair neighbors.
  if x[i]>=1:
   rec(tuple(e for e in edges if not e&bit),chosen|bit,cost+w[i]);rec(tuple(e&~bit for e in edges),chosen,cost)
  else:
   rec(tuple(e&~bit for e in edges),chosen,cost);rec(tuple(e for e in edges if not e&bit),chosen|bit,cost+w[i])
 rec(cs,0,0)
 answer=sum(1<<verts[i] for i in rankbits(ans));assert all(answer&c for c in cores)
 return answer,calls

class WideExactCover:
 """Use certified dual bounds on large mixed hypergraphs only. The original
 exact pair and small-cover fast paths remain unchanged."""
 def __init__(self):self.last=0;self.size=0
 def __call__(self,cores,weights,check):
  if len(set(cores))<100 or not any(c.bit_count()>2 for c in cores):
   ans=weighted_cover(cores,weights,check)
  else:
   allowed=0
   for c in cores:allowed|=c
   m=(self.last&allowed) if len(weights)==self.size else 0
   left=[c for c in cores if not c&m]
   while left:
    check();freq=defaultdict(int)
    for c in left:
     for i in rankbits(c):freq[i]+=1
    i=min(freq,key=lambda i:weights[i]/freq[i]);m|=1<<i;left=[c for c in left if not c>>i&1]
   for i in sorted(rankbits(m),key=lambda i:-weights[i]):
    x=m^(1<<i)
    if all(x&c for c in cores):m=x
   ans,_=integer_dual_cover(cores,weights,check,incumbent=m)
  self.last=ans;self.size=len(weights);return ans

"""Exact weighted hitting set for proven infeasible public requirements.
Each returned bit is an excluded world/threshold. No score approximation.
"""
from functools import lru_cache


def weighted_cover_legacy(cores,weights,check):
 if not cores:return 0
 # A strict superset of an existing core adds no restriction.
 minimal=[]
 for c in sorted(set(cores),key=int.bit_count):
  if not any((c&x)==x for x in minimal):minimal.append(c)
 incid={}
 for j,c in enumerate(minimal):
  for i in rankbits(c):incid[i]=incid.get(i,0)|(1<<j)
 # If i's incidence set is included in j's, and j costs no more, i is never needed.
 # Keep exactly one representative for equal sets and weights.
 vertices=sorted(incid,key=lambda i:(weights[i],-incid[i].bit_count(),i));keep=[]
 for i in vertices:
  if not any((incid[i]&incid[j])==incid[i] for j in keep):keep.append(i)
 choices=[tuple(i for i in keep if c>>i&1) for c in minimal]
 assert all(choices)
 used=0;components=[]
 for j in range(len(minimal)):
  if used>>j&1:continue
  rem=1<<j;last=0
  while rem!=last:
   last=rem
   for i in keep:
    if incid[i]&rem:rem|=incid[i]
  components.append(rem);used|=rem
 calls=[0]
 @lru_cache(maxsize=250000)
 def solve(rem):
  if not rem:return 0,0
  calls[0]+=1
  if calls[0]&255==0:check()
  j=min(rankbits(rem),key=lambda j:(len(choices[j]),-sum((incid[i]&rem).bit_count() for i in choices[j])))
  best=(sum(weights[i] for i in keep)+1,0)
  for i in sorted(choices[j],key=lambda i:(weights[i]/(incid[i]&rem).bit_count(),weights[i],i)):
   sub=rem&~incid[i];cost,mask=solve(sub);cost+=weights[i]
   if cost<best[0]:best=(cost,mask|(1<<i))
  return best
 def large_component(rem):
  # Original branch-and-bound, applied after removing redundant constraints.
  initial=tuple(minimal[j] for j in rankbits(rem));best=[sum(weights[i] for i in keep)+1,0];seen={}
  # The eligible vertices and cheapest hit of each core do not change as
  # other cores are removed. Precompute them once instead of repeatedly
  # decoding masks and scanning the kept-vertex list at each search node.
  keep_set=set(keep);eligible={c:tuple(i for i in rankbits(c) if i in keep_set) for c in initial};minimum={c:min(weights[i] for i in eligible[c]) for c in initial}
  def rec(cs,removed,cost):
   if not cs:
    if cost<best[0]:best[:]=cost,removed
    return
   if cost>=best[0]:return
   old=seen.get(cs)
   if old is not None and old<=cost:return
   seen[cs]=cost
   if len(seen)&255==0:check()
   used=0;lb=0
   for c in sorted(cs,key=int.bit_count):
    if not c&used:
     used|=c;lb+=minimum[c]
   if cost+lb>=best[0]:return
   c=min(cs,key=lambda c:len(eligible[c]))
   for i in sorted(eligible[c],key=lambda i:(weights[i],-sum(bool(k&(1<<i)) for k in cs))):
    bit=1<<i;rec(tuple(x for x in cs if not x&bit),removed|bit,cost+weights[i])
  rec(initial,0,0);return best[1]
 ans=0
 for rem in components:
  ans|=solve(rem)[1] if rem.bit_count()<=12 else large_component(rem)
 assert all(ans&c for c in cores)
 return ans

"""Root symmetry of consecutive adverse ranks. We do not collapse worlds.
Permuting two consecutive *missing* ranks preserves every comparison with a
visible card and the winner's partnership. Unlimited outside entries make the
identity of the winning defender irrelevant to the next trick. It bijects legal
public observation histories, preserving world probabilities. Therefore an
infeasible requirement core remains infeasible under any such rank permutation.
"""

from collections import deque

class CoreSymmetry:
 def __init__(self,missing,N):
  self.N=N;self.missing=tuple(missing);self.swaps=[];self.ops={};self.public_cache={};self.runs=[]
  for i,r in enumerate(missing):
   if i and r==missing[i-1]+1:self.runs[-1].append(i)
   else:self.runs.append([i])
  for i in range(len(missing)-1):
   if missing[i+1]!=missing[i]+1:continue
   # World labels are binary seat allocations; swap ownership bits i/i+1.
   a=1<<i;b=1<<(i+1)
   left=((1<<N)-1)//((1<<a)+1)<<a;right=((1<<N)-1)//((1<<b)+1)<<b
   left,right=left&~right,right&~left
   self.swaps.append((left,right,b-a))
  self.seen=set()
 def canonical_public(self,st,need):
  # At the start of a new trick all previous comparisons are irrelevant.
  # Re-label consecutive missing ranks so the already observed West ranks,
  # then East ranks, occupy canonical slots. Relabel every required world
  # with the same permutation. The actual play witness remains uncanonicalized.
  if st[7]!=0 or not(st[2]|st[3]):return st,need
  key=st[2],st[3];got=self.public_cache.get(key)
  if got is None:
   ws,es=key;neww=ws;newe=es;ops=[]
   for run in self.runs:
    if len(run)<2:continue
    old=[self.missing[i] for i in run];ww=[i for i in run if ws>>self.missing[i]&1];ee=[i for i in run if es>>self.missing[i]&1];rest=[i for i in run if i not in ww and i not in ee];desired=ww+ee+rest
    if desired==list(run):continue
    for r in old:neww&=~(1<<r);newe&=~(1<<r)
    for i in run[:len(ww)]:neww|=1<<self.missing[i]
    for i in run[len(ww):len(ww)+len(ee)]:newe|=1<<self.missing[i]
    current=list(run)
    for j,wanted in enumerate(desired):
     k=current.index(wanted)
     if j!=k:ops.append(self.op(run[j],run[k]));current[j],current[k]=current[k],current[j]
   got=neww,newe,tuple(ops)
   if len(self.public_cache)<100000:self.public_cache[key]=got
  ws,es,ops=got
  if not ops:return st,need
  for op in ops:need=self.swap(need,op)
  return (st[0],st[1],ws,es,*st[4:]),need
 def op(self,i,j):
  if i>j:i,j=j,i
  key=i,j
  if key not in self.ops:
   a,b=1<<i,1<<j
   left=((1<<self.N)-1)//((1<<a)+1)<<a;right=((1<<self.N)-1)//((1<<b)+1)<<b
   left,right=left&~right,right&~left
   self.ops[key]=left,right,b-a
  return self.ops[key]
 def swap(self,mask,op):
  a,b,s=op;ret=0;offset=0;allmask=(1<<self.N)-1
  while mask:
   x=mask&allmask;ret|=((x&~(a|b))|((x&a)<<s)|((x&b)>>s))<<offset
   mask>>=self.N;offset+=self.N
  return ret
 def expand(self,core,check,cap=192):
  # Full BFS orbit up to a bounded number; omitted images merely weaken the
  # lower bound, never cause an incorrect exclusion. Deduplicate globally.
  if core in self.seen:return []
  local={core};q=deque([core]);out=[]
  while q and len(local)<cap:
   k=q.popleft()
   if k not in self.seen:self.seen.add(k);out.append(k)
   for op in self.swaps:
    t=self.swap(k,op)
    if t not in local:
     local.add(t);q.append(t)
     if len(local)>=cap:break
   if len(local)&31==0:check()
  # Ensure the originally demonstrated core is never dropped at a cap.
  return out






from time import perf_counter
from heapq import heappop,heappush

def shrink_core(mask,feasible,check=lambda:None):
 """Find an inclusion-minimal infeasible subset by eliminating whole blocks.
 Starting mask is known infeasible. Every deletion is accepted only after
 an exact feasibility test. Splitting recursively avoids checking hundreds
 of irrelevant world requirements one at a time.
 """
 core=mask
 def remove(bits):
  nonlocal core
  bits&=core
  if not bits:return
  check();sub=core&~bits
  if sub and not feasible(sub):core=sub;return
  if bits.bit_count()==1:return
  split=bits.bit_length()//2;left=bits&((1<<split)-1)
  if not left or left==bits:
   ranks=list(rankbits(bits));left=sum(1<<j for j in ranks[:len(ranks)//2])
  remove(left);remove(bits&~left)
 remove(mask)
 return core

def learn_disjoint_cores(mask,feasible,check,cores,limit=8,conflict=None):
 """Learn several independent infeasible subsets before re-solving cover.
 Every appended core is proven infeasible on its own. If the remainder is
 feasible, stop; no world is excluded from the actual optimization problem.
 """
 remaining=mask
 for k in range(limit):
  if not remaining or (k and feasible(remaining)):break
  seed=conflict(remaining) if conflict else remaining
  core=shrink_core(seed,feasible,check);cores.append(core);remaining&=~core

class FeasibleSolver(TargetSolver):
 def __init__(self,*a,**kw):super().__init__(*a,**kw);self.fc={};self.target_cores={};self.target_symmetry={};self.public_symmetry=CoreSymmetry(self.mr,self.N);self.wide=self.N>=128;self.cover_solver=WideExactCover() if self.N==256 else (weighted_cover if self.wide else weighted_cover_legacy)
 def feasible(self,st,t,need):
  if not need or t<=0:return True
  
  if self.wide:st,need=self.public_symmetry.canonical_public(st,need)
  n,s,*_=st
  if t>max(n.bit_count(),s.bit_count())+bool(st[7]):return False
  key=(st,t,need);got=self.fc.get(key)
  if got is not None:return got
  self.calls+=1
  if self.calls&1023==0:self.check_budget()
  if len(self.fc)>self.limit_states:raise ComplexityLimit('limite états faisabilité')
  if st[7]==0 or (st[6]+st[7])%2==0:
   moves=sorted(self.decl_moves(st),key=lambda x:-x[1]);out=False
   for seat,r,_ in moves:
    ns,g=self.advance(st,seat,r)
    if self.feasible(ns,t-g,need):out=True;break
  else:
   out=True
   for seat,r,legal in self.defender_moves(st,need):
    ns,g=self.advance(st,seat,r)
    if not self.feasible(ns,t-g,legal):out=False;break
  self.fc[key]=out;return out
 def conflict_target(self,st,t,need,memo=None):
  """Extract a valid smaller infeasible core from the failed AND/OR proof.
  The returned mask is expressed in the original (not canonicalized) world
  labels. A declarer OR-node combines a failing subset for every action;
  a defensive AND-node needs only one failing public observation.
  """
  if memo is None:memo={}
  key=st,t,need
  if key in memo:return memo[key]
  self.check_budget();n,s,*_=st
  if not need or t<=0:raise AssertionError('conflict requested for success')
  if t>max(n.bit_count(),s.bit_count())+bool(st[7]):return need&-need
  if st[7]==0 or (st[6]+st[7])%2==0:
   core=0
   for seat,r,_ in self.decl_moves(st):
    ns,g=self.advance(st,seat,r)
    if core and not self.feasible(ns,t-g,core):continue
    if self.feasible(ns,t-g,need):raise AssertionError('feasible declarer branch in failed proof')
    core|=self.conflict_target(ns,t-g,need,memo)
   if not core:core=need&-need
  else:
   for seat,r,legal in self.defender_moves(st,need):
    ns,g=self.advance(st,seat,r)
    if not self.feasible(ns,t-g,legal):core=self.conflict_target(ns,t-g,legal,memo);break
   else:raise AssertionError('no failing defender branch')
  if len(memo)<100000:memo[key]=core
  return core
 def optimize(self,t):
  poss=sum(1<<j for j in range(self.N) if self.feasible(self.root,t,1<<j));print('individual bound',t,self.weight(poss)/self.denom,flush=True)
  if self.feasible(self.root,t,poss):return poss
  # Constraint generation: cheapest set of worlds to exclude that intersects
  # every already proven infeasible core. This provides a rigorous upper bound.
  cores=self.target_cores.setdefault(t,[]);checks=0;resumed=bool(cores);sym=self.target_symmetry.setdefault(t,CoreSymmetry(self.mr,self.N));sym.seen.update(cores)
  def cover():return poss^self.cover_solver(cores,self.weights,self.check_budget)
  while True:
   m=cover();checks+=1;self.check_budget()
   if self.feasible(self.root,t,m):print('checks',checks,'cores',len(cores),flush=True);return m
   # Keep the stable single-core tie-break on smaller successful searches;
   # batch conflicting cores on resumed or genuinely wide searches.
   fresh=[]
   if resumed or len(cores)>=100:learn_disjoint_cores(m,lambda sub:self.feasible(self.root,t,sub),self.check_budget,fresh,conflict=(lambda sub:self.conflict_target(self.root,t,sub)) if self.wide else None)
   else:
    seed=self.conflict_target(self.root,t,m) if self.wide else m
    fresh.append(shrink_core(seed,lambda sub:self.feasible(self.root,t,sub),self.check_budget))
   for core in fresh:
    if self.wide:cores.extend(sym.expand(core,self.check_budget))
    else:cores.append(core)

  return 0





from time import perf_counter
class JointSolver(FeasibleSolver):
 def __init__(self,*a,**kw):super().__init__(*a,**kw);self.jc={}
 def joint(self,st,need):
  if not need:return True
  
  if self.wide:st,need=self.public_symmetry.canonical_public(st,need)
  n,s,*_=st
  if need.bit_length()>self.N*(max(n.bit_count(),s.bit_count())+bool(st[7])):return False
  key=st,need;got=self.jc.get(key)
  if got is not None:return got
  self.calls+=1
  if self.calls&1023==0:self.check_budget()
  if len(self.jc)>self.limit_states:raise ComplexityLimit('limite états joint')
  if st[7]==0 or (st[6]+st[7])%2==0:
   out=False
   for seat,r,_ in sorted(self.decl_moves(st),key=lambda x:-x[1]):
    ns,g=self.advance(st,seat,r)
    if self.joint(ns,need>>self.N if g else need):out=True;break
  else:
   out=True;worlds=0;z=need
   while z:worlds|=z&self.all;z>>=self.N
   for seat,r,legal in self.defender_moves(st,worlds):
    ns,g=self.advance(st,seat,r);sub=need&(legal*self.rep)
    if not self.joint(ns,sub>>self.N if g else sub):out=False;break
  self.jc[key]=out;return out
 def conflict_joint(self,st,need,memo=None):
  if memo is None:memo={}
  key=st,need
  if key in memo:return memo[key]
  self.check_budget();n,s,*_=st
  if not need:raise AssertionError('conflict requested for success')
  bound=self.N*(max(n.bit_count(),s.bit_count())+bool(st[7]))
  if need.bit_length()>bound:return 1<<(need.bit_length()-1)
  if st[7]==0 or (st[6]+st[7])%2==0:
   core=0
   for seat,r,_ in self.decl_moves(st):
    ns,g=self.advance(st,seat,r);sub=need>>self.N if g else need;reduced=core>>self.N if g else core
    if reduced and not self.joint(ns,reduced):continue
    if self.joint(ns,sub):raise AssertionError('feasible declarer branch in failed proof')
    c=self.conflict_joint(ns,sub,memo);core|=c<<self.N if g else c
   if not core:core=need&-need
  else:
   worlds=0;z=need
   while z:worlds|=z&self.all;z>>=self.N
   for seat,r,legal in self.defender_moves(st,worlds):
    ns,g=self.advance(st,seat,r);sub=need&(legal*self.rep);sub=sub>>self.N if g else sub
    if not self.joint(ns,sub):
     c=self.conflict_joint(ns,sub,memo);core=c<<self.N if g else c;break
   else:raise AssertionError('no failing defender branch')
  if len(memo)<100000:memo[key]=core
  return core
 def witness_order(self,st):
  moves=list(self.decl_moves(st))
  # The numerical proof is unchanged. For third hand, preserve an already
  # winning partner card, otherwise prefer the smallest winning cover.
  if st[7]==2:
   high=st[8];winner=st[9]
   if winner%2==0:return sorted(moves,key=lambda x:x[1])
   return sorted(moves,key=lambda x:(0 if x[1]>high else 1,x[1]))
  return sorted(moves,key=lambda x:-x[1])
 def witness_joint(self,need,max_depth=None,prefer_short_master=False):
  policy={};count=0
  def visit(st,need,h):
   nonlocal count
   if max_depth is not None and len(h)>=max_depth:return
   count+=1
   if count&1023==0:self.check_budget()
   if count>150000:raise ComplexityLimit("témoin trop grand")
   if st[7]==0 and not(st[0]|st[1]):return
   if st[7]==0 or (st[6]+st[7])%2==0:
    moves=self.witness_order(st)
    # At a guaranteed non-natural threshold, test the familiar low start
    # toward a doubleton fork before leading an intermediate. The same
    # all-world obligation must be feasible; ordinary probabilistic
    # objectives and the root of existing certificates are untouched.
    if prefer_short_master and not h and need.bit_count()==self.N and need.bit_length()%self.N==0 and (need>>(need.bit_length()-self.N))==self.all:
     for source,short in ((0,1),(1,0)):
      hand=(self.n,self.s)[short];long=(self.n,self.s)[source]
      if hand.bit_count()!=2 or long.bit_count()<=2:continue
      lo,hi=tuple(rankbits(hand))
      if lo<6 or hi<9 or self.m>>(hi+1) or not any(lo<r<hi for r in self.mr):continue
      # Never displace a natural top-honour cash that already
      # guarantees the objective. Only test the short fork before a
      # non-master intermediate/other opening.
      moves=sorted(moves,key=lambda x:0 if x[1]>=9 and not self.m>>(x[1]+1) else 1 if x[0]==source*2 and x[1]<lo and x[1]<=5 else 2)
      break
    # After the first trick, prefer cashing a surviving honour in an
    # originally doubleton receiving hand rather than wasting it under
    # a higher honour. This is only a presentation tie-break: the exact
    # SAME obligation is checked by joint() before the move is chosen.
    if prefer_short_master and len(h)==4 and st[7]==0:
     short=1-h[0][0]//2;initial=(self.n,self.s)[short];left=st[short]
     if initial.bit_count()==2 and left.bit_count()==1:
      rank=left.bit_length()-1
      if rank>=9 and not ((self.m&~(st[2]|st[3]))>>(rank+1)):
       moves=sorted(moves,key=lambda x:x[:2]!=(2*short,rank))
    for seat,r,_ in moves:
     ns,g=self.advance(st,seat,r);sub=need>>self.N if g else need
     if self.joint(ns,sub):policy[h]=(seat,r);visit(ns,sub,h+((seat,r),));return
    raise AssertionError('no witness')
   else:
    for seat,r,legal in self.defender_moves(st,self.belief(*st[2:6])):
     ns,g=self.advance(st,seat,r);sub=need&(legal*self.rep);visit(ns,sub>>self.N if g else sub,h+((seat,r),))
  visit(self.root,need,());return {'policy':policy,'value':need,'tails':self.fractions(need),'mean':sum(self.fractions(need))}
 def max_joint(self):
  poss=getattr(self,'max_poss',None)
  if poss is None:
   poss=0
   for t in range(1,self.M+1):
    for j in range(self.N):
     if self.feasible(self.root,t,1<<j):poss|=1<<(j+(t-1)*self.N)
   self.max_poss=poss
  weights=self.weights*self.M;cores=getattr(self,'max_cores',None)
  if cores is None:cores=[c<<((t-1)*self.N) for t,cs in self.target_cores.items() for c in cs];self.max_cores=cores
  checks=0;sym=CoreSymmetry(self.mr,self.N);sym.seen.update(cores)
  def cover():return poss^self.cover_solver(cores,weights,self.check_budget)
  while True:
   m=cover();checks+=1;self.check_budget()
   if self.joint(self.root,m):print('joint checks',checks,'cores',len(cores),flush=True);return m
   fresh=[];learn_disjoint_cores(m,lambda sub:self.joint(self.root,sub),self.check_budget,fresh,conflict=(lambda sub:self.conflict_joint(self.root,sub)) if self.wide else None)
   for core in fresh:
    if self.wide:cores.extend(sym.expand(core,self.check_budget))
    else:cores.append(core)
   if checks%20==0:print('joint progress',checks,self.score(m)/self.denom,len(self.jc),flush=True)
 def optimize_split(self,target=None):
  # Exact optimization conditional on the initial declarer move. Any legal
  # public policy must start with one of these moves. The weighted sum of
  # individually possible thresholds is a rigorous upper bound per move.
  # Return a proved optimum only when EVERY other opening is ruled out.
  self.wide=True;self.cover_solver=weighted_cover
  weights=self.weights if target else self.weights*self.M;moves=[]
  score=self.weight if target else self.score
  for seat,r,_ in self.decl_moves(self.root):
   st,g=self.advance(self.root,seat,r);assert not g
   poss=0
   if target:
    poss=sum(1<<j for j in range(self.N) if self.feasible(st,target,1<<j))
   else:
    for t in range(1,self.M+1):
     poss|=sum(1<<j for j in range(self.N) if self.feasible(st,t,1<<j))<<((t-1)*self.N)
   moves.append((score(poss),seat,r,st,poss))
  best=0;bestmask=0
  for bound,seat,r,st,poss in sorted(moves,reverse=True):
   if bound<=best:continue
   self.check_budget();cores=[];sym=CoreSymmetry(self.mr,self.N)
   test=(lambda m:self.feasible(st,target,m)) if target else (lambda m:self.joint(st,m))
   conflict=(lambda m:self.conflict_target(st,target,m)) if target else (lambda m:self.conflict_joint(st,m))
   while True:
    m=poss^weighted_cover(cores,weights,self.check_budget);ub=score(m)
    if ub<=best:break
    if test(m):best=ub;bestmask=m;break
    fresh=[];learn_disjoint_cores(m,test,self.check_budget,fresh,conflict=conflict)
    for core in fresh:cores.extend(sym.expand(core,self.check_budget))
  assert self.feasible(self.root,target,bestmask) if target else self.joint(self.root,bestmask)
  return bestmask
 def max_split(self):return self.optimize_split()

"""A short, honest reader for the first two turns of a certified public policy."""
from collections import defaultdict
from fractions import Fraction
NAMES={12:'l’As',11:'le Roi',10:'la Dame',9:'le Valet',8:'le 10',7:'le 9',6:'le 8',5:'le 7',4:'le 6',3:'le 5',2:'le 4',1:'le 3',0:'le 2',-1:'une défausse'}
FR='23456789VDRA' # rank formatting is separate (10 needs a distinct token)


def frcard(r):return {12:'A',11:'R',10:'D',9:'V',8:'10',7:'9',6:'8'}.get(r,str(r+2) if r>=0 else 'chicane')
def holding(cards): return ''.join(frcard(r) for r in sorted(cards,reverse=True))
def cardlist(rs):
 return ' / '.join(frcard(r) for r in sorted(rs,reverse=True))
def cap(s):return s[0].upper()+s[1:] if s else s

def one_turn(P,h,ns,missing):
 lead=P.get(h)
 if lead is None:return None
 seat,rank=lead;other=2-seat
 # The only possible key extends the history by the lead and one legal
 # defensive observation. Direct lookups avoid rescanning the entire policy.
 replies=[]
 for d in sorted(missing|{-1}):
  answer=P.get(h+(lead,((seat+1)%4,d)))
  if answer is not None and answer[0]==other:replies.append((d,answer[1]))
 played={r for _,r in h if r>=0};hand=[r for r in ns[seat] if r not in played];otherhand=[r for r in ns[other] if r not in played]
 active_missing=missing-played
 ordinary=[(d,r) for d,r in replies if d>=0] or replies
 default=ordinary[0][1] if ordinary else -1
 # A leading low card toward a named intermediate, otherwise literal action.
 if rank<=5 and default>=6:
  title=f'jouer petit vers {NAMES[default]}'
 elif rank<=5:
  title=f'jouer petit depuis {holding(hand)}'
 elif rank>=11 and not any(x>rank for x in active_missing):title=f'tirer {NAMES[rank]}'
 else:title=f'présenter {NAMES[rank]}'
 # Human phrasing distinguishes a defensive cover from a card merely
 # supplied under an already winning lead, and names the actual third card.
 literal=title
 if rank>=6 and not title.startswith('tirer ') and default>=0:
  if default<rank:
   default_cases=[d for d,r in replies if r==default]
   if all(d<rank for d in default_cases):literal=title+' et laisser courir'
   else:literal=title+' et fournir '+(NAMES[default] if default>=6 else 'petit')+' de l’autre main'
  elif default>rank:literal=title+' et jouer '+NAMES[default]+' de l’autre main'
 elif title.startswith('tirer ') and default>=9:
  literal=title+' en fournissant '+NAMES[default]+' de l’autre main'
 groups=defaultdict(list)
 for d,r in replies:
  if r!=default:groups[r].append(d)
 exceptions=[]
 for r,ds in sorted(groups.items(),key=lambda z:max(z[1]),reverse=True):
  # A single group may include both covering and non-covering defensive cards.
  # Only say "prendre" if the defender is actually highest at that moment.
  if r==-1:action='défausser de l’autre main'
  elif all(d>rank and r>d for d in ds):action=f'prendre avec {NAMES[r]}'
  elif r<rank:action=f'fournir {NAMES[r]}' if r>=6 else f'fournir le {frcard(r)}'
  elif r>rank:action=f'jouer {NAMES[r]} de l’autre main'
  else:action=f'jouer {NAMES[r]}'
  if ds==[-1]:condition='si le deuxième joueur ne fournit pas'
  elif -1 in ds:condition=f'si le deuxième joueur fournit {cardlist([x for x in ds if x>=0])} ou ne fournit pas'
  elif all(d>rank for d in ds):
   if rank>=8:condition='s’il est couvert par '+(NAMES[ds[0]] if len(ds)==1 else cardlist(ds))
   elif rank<=5:condition='si le premier adversaire intercale '+(NAMES[ds[0]] if len(ds)==1 else cardlist(ds))
   else:condition='si le premier adversaire fournit '+cardlist(ds)
  else:condition=f'si le deuxième joueur fournit {cardlist(ds)}'
  exceptions.append(f'{action} {condition}')

 return {'title':title,'literal_title':literal,'exceptions':exceptions,'lead':lead,'default':default,'replies':replies}

def describe(W,eng,target=None):
 P=W['policy'];ns={0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))};missing=set(eng.mr)
 first=one_turn(P,(),ns,missing)
 if first is None:return {'title':'—','why':'','continuation':'','advanced':[],'complete':False,'first_action':''}
 lead=first['lead'];title=cap(first['literal_title'])+'.'
 # A compact, literal condition derived from the witness, never an invented card.
 exceptions=first['exceptions']
 if len(exceptions)<=2 and exceptions:title=title[:-1]+' ; '+', '.join(exceptions)+'.'
 why='';reply=first['default'];high=[r for r in ns[2-lead[0]] if r>reply] if reply>=0 else []
 if lead[1]<=5 and reply>=6 and any(r>reply for r in missing) and high:
  # The policy actually uses higher cards to beat a defensive interposition.
  covers=[(d,r) for d,r in first['replies'] if d>=0 and d>reply and r>d]
  if covers:why='On joue à l’économie : garder les gros honneurs permet de prendre un honneur intercalé et de poursuivre l’impasse.'
 # Exact next-round actions grouped by whether the first round was won.
 second=[]
 for h in P:
  if len(h)!=4:continue
  q=one_turn(P,h,ns,missing)
  if q is None:continue
  won=max(h,key=lambda a:a[1])[0]%2==0
  cards=tuple(r for p,r in h if p%2==1)
  second.append((won,cards,q['title'],q['exceptions'],q['lead']))
 groups=defaultdict(set)
 for won,cards,act,ex,nextlead in second:groups[won].add(act)
 continuation='';variants=sorted({x[2] for x in second});complete=False
 repeats=bool(second) and any(x[0] for x in second) and all(x[4][0]==lead[0] and x[4][1]<=5 for x in second if x[0])
 lost={x[2] for x in second if not x[0]}
 if lead[1]<=5 and reply>=6 and repeats and lost and len(lost)==1:
  continuation='Si le premier pli est gagné, renouveler l’impasse ; s’il est perdu, '+next(iter(lost))+'.'
  above=sorted(r for r in missing if r>reply and r<max(ns[2-lead[0]]))
  if len(above)==2 and len([r for r in high if r>max(above)])>=2:
   title='Faire la double impasse en commençant petit vers '+NAMES[reply]+'.'
 elif len(variants)==1:continuation='Puis '+variants[0]+'.'
 elif len(groups)<=2 and all(len(g)==1 for g in groups.values()) and True in groups and False in groups:
  continuation='Si le premier pli est gagné, '+next(iter(groups[True]))+' ; sinon, '+next(iter(groups[False]))+'.'
 else:
  # Only emit a branch for which every observed case agrees; the complete
  # first-two-round table remains in a closed details panel.
  stable=[(won,next(iter(g))) for won,g in groups.items() if len(g)==1]
  if len(stable)==1:continuation=('Si le premier pli est gagné, ' if stable[0][0] else 'Si le premier pli est perdu, ')+stable[0][1]+'.'
 # The common cash-then-finesse safety pattern may have a simple exception
 # (the targeted honor has already fallen or one defender showed a void).
 if not continuation and lead[1]<=5 and any(d<0 and r>=11 for d,r in first['replies']):
  void_cases=[act for won,cards,act,ex,nextlead in second if cards[0]<0]
  if len(set(void_cases))==1 and void_cases:
   reply_void=next(r for d,r in first['replies'] if d<0);continuation='Si le premier flanc est chicane, prendre avec '+NAMES[reply_void]+' puis '+void_cases[0]+'.'
 if not continuation and lead[1]>=11 and len(variants)==2:
  cash=[x for x in variants if x.startswith('tirer ')];finesse=[x for x in variants if x.startswith(('jouer petit vers ','présenter '))]
  if len(cash)==len(finesse)==1:
   # Find an exact observed-card predicate, not a heuristic explanation.
   predicates=[]
   for h in sorted(missing,reverse=True):
    if h<9:continue
    predicates.append((lambda cards,h=h:h in cards, f'{NAMES[h]} est tombé'+('e' if h==10 else ''),h))
    for side in (0,1):predicates.append((lambda cards,h=h,side=side:h in cards or cards[side]<0, f'{NAMES[h]} est tombé'+('e' if h==10 else '')+(' ou que l’adversaire qui a fourni en deuxième est chicane' if side==0 else ' ou que le quatrième joueur est chicane'),h))
   for pred,condition,h in predicates:
    if all((act==cash[0])==pred(cards) for won,cards,act,ex,nextlead in second):
     continuation='Puis '+finesse[0]+' ; si '+condition+', '+cash[0]+'.'
     if finesse[0].startswith('jouer petit vers '):
      # Both the interposed-honor and the alternative branch have been verified.
      continuation='Puis faire l’impasse '+('au '+NAMES[h][3:] if NAMES[h].startswith('le ') else 'à '+NAMES[h])+' ; si '+condition+', '+cash[0]+'.'
     why='Le coup de sonde traite la chute immédiate de l’honneur avant de tenter l’impasse.'
     break
 if not why and lead[1]>=11 and any('vers' in x[2] for x in second) and not any(r>lead[1] for r in missing):
  why='Un coup de sonde peut capturer un honneur sec avant le maniement d’impasse.'
 if not why and target is not None:
  why='Parmi les lignes qui donnent la meilleure chance de cet objectif, celle-ci conserve le meilleur rendement moyen.'
 elif not why:why='Ce maniement maximise le nombre moyen de levées.'
 # This is deliberately labelled a start if more than two decisions are required.
 advanced=[]
 qg=defaultdict(set)
 for won,cards,act,ex,nextlead in second:qg[(act,tuple(ex))].add((won,cards))
 for (act,ex),cases in sorted(qg.items()):
  advanced.append({'action':cap(act)+('.' if not act.endswith('.') else ''), 'conditions':[(won,[frcard(r) for r in cards]) for won,cards in sorted(cases)],'exceptions':list(ex)})
 return {'title':title,'why':why,'continuation':continuation,'advanced':advanced,'complete':complete,'first_action':('N' if lead[0]==0 else 'S')+':'+RANKS[lead[1]],'first_replies':[(frcard(d),frcard(r)) for d,r in first['replies']]}

def second_round_rules(W,eng):
 from functools import lru_cache
 P=W['policy'];ns={0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))};missing=set(eng.mr);rows=[]
 for h in P:
  if len(h)!=4:continue
  q=one_turn(P,h,ns,missing)
  if q is not None:rows.append((max(h,key=lambda a:a[1])[0]%2==0,tuple(r for p,r in h if p%2),q['title']))
 if not rows:return []
 honors=tuple(r for r in sorted(missing,reverse=True) if r>=8)
 preds=[('le pli est perdu',lambda w,d:not w),('le pli est gagné',lambda w,d:w),('le deuxième joueur ne fournit pas',lambda w,d:d[0]<0),('le quatrième joueur ne fournit pas',lambda w,d:d[1]<0),('les deux adversaires fournissent',lambda w,d:min(d)>=0)]
 for r in honors:
  nm=NAMES[r];preds.extend([(nm+' tombe',lambda w,d,r=r:r in d),(nm+' est fourni en deuxième',lambda w,d,r=r:r==d[0]),(nm+' est fourni en quatrième',lambda w,d,r=r:r==d[1])])
 if len(honors)>1:
  label=cardlist(honors);preds.extend([('deux cartes parmi '+label+' tombent',lambda w,d:all(x in honors for x in d)),('une carte parmi '+label+' tombe',lambda w,d:sum(x in honors for x in d)==1),('une carte parmi '+label+' est fournie en deuxième',lambda w,d:d[0] in honors)])
 candidates=preds+[(a+' et '+b,lambda w,d,fa=fa,fb=fb:fa(w,d) and fb(w,d)) for i,(a,fa) in enumerate(preds) for b,fb in preds[i+1:]]
 bits=(1<<len(rows))-1;act_masks={};masks={}
 for i,row in enumerate(rows):act_masks[row[2]]=act_masks.get(row[2],0)|(1<<i)
 for label,fn in candidates:
  m=sum(1<<i for i,row in enumerate(rows) if fn(*row[:2]))
  if m and (m not in masks or len(label)<len(masks[m])):masks[m]=label
 # The action masks partition these histories exactly. A candidate rule
 # is homogeneous iff all histories hit have the action of its first bit.
 # At least one rule is needed per distinct remaining action; pruning
 # impossible or strictly longer branches cannot change the optimum.
 by_row=[(r[2],act_masks[r[2]]) for r in rows]
 @lru_cache(maxsize=40000)
 def action_count(left):
  return sum(bool(left&am) for am in act_masks.values())
 @lru_cache(maxsize=40000)
 def search(left,depth):
  seed_budget()
  count=action_count(left)
  if count==1:
   act,_=by_row[(left&-left).bit_length()-1]
   return (('Sinon',act),)
  if depth<=1 or count>depth:return None
  best=None;best_key=None;choices={}
  for mask,label in masks.items():
   hit=left&mask
   if not hit or hit==left:continue
   act,am=by_row[(hit&-hit).bit_length()-1]
   if hit&am==hit and (hit not in choices or len(label)<len(choices[hit][0])):choices[hit]=label,act
  # A larger homogeneous hit with the same action and no longer label
  # dominates a smaller hit: deleting more already-correct observations
  # cannot invalidate any later rule. Prefer the already earlier candidate.
  maximal=defaultdict(list)
  for hit,(label,act) in sorted(choices.items(),key=lambda z:(-z[0].bit_count(),len(z[1][0]))):
   length=len(label)
   if any(hit&large==hit and cost<=length for large,cost in maximal[act]):continue
   maximal[act].append((hit,length))
   remaining=left^hit
   if best_key is not None and 1+action_count(remaining)>best_key[0]:continue
   capacity=min(depth-1,best_key[0]-1) if best_key else depth-1
   rest=search(remaining,capacity)
   if not rest:continue
   option=(('Si '+label,act),)+rest;key=(len(option),sum(len(a)+len(b) for a,b in option))
   if best_key is None or key<best_key:best=option;best_key=key
  return best
 # Search the shortest feasible decision list first. A solution of length
 # k can never be beaten by a longer list; all k-rule candidates retain
 # the original label-length tie-break and stable order.
 out=None
 for depth in range(action_count(bits),6):
  out=search(bits,depth)
  if out:break
 if not out:return []
 merged=[]
 for cond,act in out:
  if merged and merged[-1][1]==act and cond.startswith('Si ') and merged[-1][0].startswith('Si '):merged[-1]=(merged[-1][0]+' ou si '+cond[3:],act)
  else:merged.append((cond,act))
 return [f'{"Puis" if len(merged)==1 else cond}, {act}.' for cond,act in merged]

_original_describe=describe
def describe(W,eng,target=None):
 ans=_original_describe(W,eng,target);turns={a['action'] for a in ans['advanced']}
 ans['rules']=second_round_rules(W,eng) if len(turns)>=3 else []
 if len(turns)>=3 and 'double impasse' not in ans['title']:
  ans['continuation']='Au deuxième tour, appliquer le premier cas qui convient : '+' '.join(ans['rules']) if ans['rules'] else 'La suite dépend du premier pli : utiliser le parcours guidé.'
 # A branch with a specific card selection at the third round must be checked
 # against every history before it is expressed as a bridge convention.
 if 'double impasse' in ans['title']:
  ns={0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))};missing=set(eng.mr);P=W['policy'];third=[]
  for h in P:
   if len(h)!=8 or max(h[:4],key=lambda a:a[1])[0]%2==0:continue
   q=one_turn(P,h,ns,missing)
   if q is None:continue
   d=[(p,r) for p,r in h[4:] if p%2];first_defeat=max(h[:4],key=lambda a:a[1]);active=missing-{r for p,r in h if r>=0};honors=[r for r in active if r>=9];repeat=q['lead'][0]==h[0][0] and q['lead'][1]<=5
   third.append((d[0]==(first_defeat[0],-1) and bool(honors),repeat,q['title']))
  if third and any(x[1] for x in third) and all(x[0]==x[1] for x in third):
   cash={x[2] for x in third if not x[1]}
   if len(cash)==1:ans['continuation']+=' Puis renouveler l’impasse si le flanc qui a pris le premier pli est chicane et que le dernier honneur n’est pas tombé ; sinon, '+next(iter(cash))+'.'
 if target is not None and W['tails'][target-1]==1 and W['mean']<Fraction(max(eng.score(v) for v in eng.frontier(eng.root)),eng.denom):
  ans['why']='Ce maniement de sécurité privilégie cet objectif, même au prix d’un rendement moyen inférieur.'
 ans['complete']=eng.M<=2
 return ans


def describe_joint(W,eng,target=None):
 # The constraint engine certifies the chosen objective, but does not choose
 # its maximum-mean tie-break. Never claim that it does.
 ans=_original_describe(W,eng,target)
 turns={a['action'] for a in ans['advanced']}
 if len(turns)>=2 and 'double impasse' not in ans['title']:
  rules=second_round_rules(W,eng)
  ans['continuation']='Au deuxième tour, premier cas applicable : '+' '.join(rules) if rules else 'La suite dépend des cartes fournies ; suivre le parcours guidé.'
 if target is not None:ans['why']='Cette ligne atteint la probabilité optimale de cet objectif.'
 return ans

# Short teaching projection. The complete witness and original conditional
# rendering remain available; only the main text is shortened. No branch is
# described unless every reachable public history satisfying it agrees.
def concise_advice(W,eng,ans):
 P=W['policy'];ns={0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))};missing=set(eng.mr)
 first=one_turn(P,(),ns,missing)
 ans['detail_title']=ans['title'];ans['detail_continuation']=ans['continuation']
 if not first:return ans
 if W.get('mean')==0:
  ans['title']='Aucune levée contre une défense optimale.';ans['continuation']='';ans['has_suites']=False;return ans
 # Use a conventional first action when the previous verified reader supplies
 # one, otherwise the literal leading gesture and a single important exception.
 title=ans['title'] if 'double impasse' in ans['title'] else cap(first['literal_title'])+'.'
 ex=first['exceptions']
 if 'double impasse' not in title:
  if len(ex)==1 and len(title)+len(ex[0])<155:title=title[:-1]+' ; '+ex[0]+'.'
  elif ex:
   # Do not silently turn a normal response into an unconditional action
   # when several legal exceptions have been moved behind the fold.
   seat,rank=first['lead'];small=[(d,r) for d,r in first['replies'] if 0<=d<=5]
   if rank>=6 and not first['title'].startswith('tirer ') and small and all(r<rank for d,r in small):title=cap(first['title'])+' et laisser courir si le premier adversaire fournit petit.'
   elif rank<=5:
    options={r for d,r in small}
    if len(options)==1 and next(iter(options))>=6:title='Partir d’un petit de '+holding(ns[seat])+' ; mettre '+NAMES[next(iter(options))]+' si le premier adversaire fournit petit.'
    else:title='Partir d’un petit de '+holding(ns[seat])+'.'
   else:title=cap(first['title'])+'.'
 firstlead=first['lead'];rows=[];third=[]
 for h in P:
  if len(h) not in (4,8):continue
  q=one_turn(P,h,ns,missing)
  if q is None:continue
  root=h[:4];won=max(root,key=lambda x:x[1])[0]%2==0;d=tuple(r for p,r in root if p%2)
  (rows if len(h)==4 else third).append((won,d,q['title'],root))
 def unique(rs):
  a={r[2] for r in rs};return next(iter(a)) if len(a)==1 else None
 def action_seq(predicate):
  selected=[r for r in rows if predicate(r)];a=unique(selected)
  if not a:return ''
  # Append a second cash only when ALL matching third-turn histories agree
  # and all selected first-round histories actually have a third-turn branch.
  b_rows=[r for r in third if predicate(r)];b=unique(b_rows)
  if a.startswith('tirer ') and b and b.startswith('tirer ') and {r[3] for r in b_rows}=={r[3] for r in selected}:
   return a+' et '+b[len('tirer '):]
  return a
 cont='';always=action_seq(lambda r:True)
 if always:cont='Puis '+always+'.'
 elif rows:
  # A missed first trick is particularly informative in finesse maneuvers.
  lost=action_seq(lambda r:not r[0]);haswon=any(r[0] for r in rows)
  if lost and haswon and firstlead[1]>=6:
   cont=('Si '+NAMES[firstlead[1]]+' perd, ' if 'laisser courir' in title else 'Si le premier pli est perdu, ')+lost+'.'
  else:
   # Binary complement is rigorous: every other reachable history must have
   # the same action, and every exceptional history has the same alternative.
   # This produces a natural cash-first line with one exception only.
   distinct={r[2] for r in rows};binary=[]
   honor_set=tuple(r for r in sorted(missing,reverse=True) if r>=8)
   from itertools import combinations
   predicates=[('le premier adversaire ne fournit pas',lambda row:row[1][0]<0),('le quatrième joueur ne fournit pas',lambda row:row[1][1]<0)]
   for h in honor_set:predicates.append((NAMES[h]+' tombe',lambda row,h=h:h in row[1]))
   if honor_set:
    names=' ou '.join(NAMES[h] for h in honor_set)
    predicates.append((names+' tombe',lambda row:any(h in row[1] for h in honor_set)))
    absence=(NAMES[honor_set[0]]+' ne tombe pas') if len(honor_set)==1 else ('aucune des cartes '+cardlist(honor_set)+' ne tombe');predicates.append(('le premier adversaire ne fournit pas et '+absence,lambda row:row[1][0]<0 and not any(h in row[1] for h in honor_set)))
   if len(distinct)==2:
    for label,pred in predicates:
     p=[r for r in rows if pred(r)];q=[r for r in rows if not pred(r)]
     aa=unique(p);bb=unique(q)
     if p and q and aa and bb and aa!=bb and len(q)>len(p):
      # Both partitions are checked; no condition is assumed from frequency.
      phrase=cap(bb)+' ; si '+label+', '+aa+'.'
      if len(phrase)<=145:binary.append((len(q),-len(phrase),phrase))
   if binary:
    ans['title']=title;ans['continuation']=max(binary)[2];ans['has_suites']=True;return ans
   # Find a simple observed-honor event with a unique continuation. Combine
   # honors only when all their union histories really agree.
   hs=[r for r in sorted(missing,reverse=True) if r>=8];candidates=[]
   from itertools import combinations
   for size in range(1,min(3,len(hs))+1):
    for subset in combinations(hs,size):
     pred=lambda row,subset=subset:any(x in row[1] for x in subset)
     hit=[r for r in rows if pred(r)];act=action_seq(pred)
     if hit and act and len(hit)<len(rows):candidates.append((len(hit),-size,subset,act))
   ordinary=action_seq(lambda r:all(0<=d<=5 for d in r[1]))
   if candidates:
    _,_,subset,act=max(candidates,key=lambda x:x[:2]);names=' ou '.join(NAMES[r] for r in subset)
    special='si '+names+' tombe, '+act
    if ordinary and ordinary!=act:
     usual=cap(ordinary)+' si les deux adversaires fournissent petit'
     cont=usual+' ; '+special+'.' if len(usual)+len(special)<145 else usual+'.'
    elif ordinary and ordinary==act:cont=cap(act)+' si les deux adversaires fournissent petit ou si '+names+' tombe.'
    else:cont=cap(special)+'.'
   elif ordinary and any(any(d<0 or d>=6 for d in r[1]) for r in rows):cont=cap(ordinary)+' si les deux adversaires fournissent petit.'
   elif len(ans['continuation'])<=100 and not ans['continuation'].startswith(('Au deuxième tour','La suite dépend')):cont=ans['continuation']
 # The long conditional details are never thrown away. In particular a
 # summary of one branch is not presented as exhaustive.
 ans['title']=title;ans['continuation']=cont.replace('si les deux adversaires fournissent petit','si les deux adversaires ont fourni petit au premier tour')
 ans['has_suites']=bool(rows or ex or ans.get('detail_continuation'))
 return ans

_describe_normal_full=describe
_describe_joint_full=describe_joint
def describe(W,eng,target=None):return concise_advice(W,eng,_describe_normal_full(W,eng,target))
def describe_joint(W,eng,target=None):return concise_advice(W,eng,_describe_joint_full(W,eng,target))

# Readable detail projection, partitioned by exact observed-card sets.
# Group only observations with identical actual actions; first and last
# opponent refer to their chronological positions in the FIRST trick.
def detail_card_set(cards, universe):
 cards=set(cards);universe=set(universe);labels=[]
 if -1 in cards:labels.append('ne fournit pas')
 small=cards&set(range(6));available=universe&set(range(6))
 if small:
  if small==available and len(small)>1:labels.append('fournit petit')
  else:labels.append('fournit '+', '.join(frcard(r) for r in sorted(small,reverse=True)))
 honors=cards-set(range(-1,6))
 if honors:labels.append('fournit '+', '.join(frcard(r) for r in sorted(honors,reverse=True)))
 return ' ou '.join(labels)

def readable_details(W,eng):
 P=W['policy'];ns={0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))};missing=set(eng.mr)
 first=one_turn(P,(),ns,missing)
 if not first or W.get('mean')==0:return {'first':[],'second':[],'complex':False}
 lead=first['lead'];groups=defaultdict(set)
 for d,r in first['replies']:groups[r].add(d)
 universe={d for d,r in first['replies']};first_rows=[]
 for r,ds in sorted(groups.items(),key=lambda z:(-len(z[1]),-z[0])):
  if r<0:action='Défausser.'
  elif r>lead[1] and all(d<r and d>lead[1] for d in ds):action='Prendre avec '+NAMES[r]+'.'
  else:action='Fournir '+NAMES[r]+'.'
  first_rows.append({'condition':('Quelle que soit la carte du premier adversaire.' if ds==universe else 'Le premier adversaire '+detail_card_set(ds,universe)+'.'),'action':action,'cards':sorted(ds),'reply':r})
 # The same two defensive cards fix a unique history in a deterministic
 # public policy. Encode each action's rectangle(s) of legal observations.
 observations={}
 for h,action in P.items():
  if len(h)!=4:continue
  pair=tuple(r for p,r in h if p%2);assert len(pair)==2
  if pair in observations:assert observations[pair]==action
  observations[pair]=action
 second_rows=[]
 if observations:
  by_action=defaultdict(set)
  for pair,action in observations.items():by_action[action].add(pair)
  first_universe={a for a,b in observations};last_universe={b for a,b in observations}
  for (seat,r),pairs in sorted(by_action.items(),key=lambda z:(-len(z[1]),-z[0][1])):
   # Exact card plus original holding, independent of N/S rotation.
   action='Jouer '+NAMES[r]+' de '+holding(ns[seat])+'.'
   if len(by_action)==1:conditions=[{'text':'Quel que soit le premier pli.','pairs':sorted(pairs)}]
   else:
    conditions=[];rest=set(pairs)
    # Collapse a whole first-adversary or last-adversary class if uniform.
    for axis,universe,label in [(0,first_universe,'Le premier adversaire'),(1,last_universe,'Le dernier adversaire')]:
     good={v for v in universe if (allpairs:={pair for pair in observations if pair[axis]==v}) and allpairs<=rest}
     if good:
      selected={pair for pair in rest if pair[axis] in good};rest-=selected
      conditions.append({'text':label+' '+detail_card_set(good,universe)+'.','pairs':sorted(selected)})
    # First collapse the low-card category only where EVERY legally reachable
    # pair in that category has this action (and was not already assigned).
    # This avoids spelling out impossible repeated-rank observations.
    def category(r):return -2 if 0<=r<=5 else r
    cells=defaultdict(set)
    for a,b in observations:cells[category(a),category(b)].add((a,b))
    goodcells={cell for cell,pairs0 in cells.items() if pairs0<=rest}
    rect=defaultdict(set)
    for a in sorted({a for a,b in goodcells}):rect[frozenset(b for aa,b in goodcells if aa==a)].add(a)
    for bs,aa in sorted(rect.items(),key=lambda z:(-len(z[0])*len(z[1]),sorted(z[1]))):
     vals_a={a for a in first_universe if category(a) in aa};vals_b={b for b in last_universe if category(b) in bs}
     selected={(a,b) for a,b in observations if a in vals_a and b in vals_b};assert selected and selected<=rest;rest-=selected
     conditions.append({'text':'Le premier adversaire '+detail_card_set(vals_a,first_universe)+' ; le dernier '+detail_card_set(vals_b,last_universe)+'.','pairs':sorted(selected)})
    # When a low card really matters, retain the exact rank matrix.
    rectangles=defaultdict(set)
    for a in sorted({a for a,b in rest}):rectangles[frozenset(b for aa,b in rest if aa==a)].add(a)
    for bs,aa in sorted(rectangles.items(),key=lambda item:(-len(item[0])*len(item[1]),sorted(item[1]))):
     selected={(a,b) for a,b in rest if a in aa and b in bs}
     conditions.append({'text':'Le premier adversaire '+detail_card_set(aa,first_universe)+' ; le dernier '+detail_card_set(bs,last_universe)+'.','pairs':sorted(selected)})
   second_rows.append({'action':action,'conditions':conditions,'lead':(seat,r)})
 # Excessive detail is better left to the chronological exact guide. Never
 # show a shortened list of exceptions as if it were exhaustive.
 complex_case=sum(len(row['conditions']) for row in second_rows)>10
 return {'first':first_rows,'second':second_rows,'complex':complex_case}

_describe_readable_normal=describe
_describe_readable_joint=describe_joint
def describe(W,eng,target=None):
 ans=_describe_readable_normal(W,eng,target);ans['suites']=readable_details(W,eng);return ans

def describe_joint(W,eng,target=None):
 ans=_describe_readable_joint(W,eng,target);ans['suites']=readable_details(W,eng);return ans

# Pedagogic policy projection. Read only the certified public witness; this
# layer does not alter a score, proof mask, search or tie-break. Conditions
# partition the observed histories, not hypothetical hidden distributions.
def teaching_turn(P,h,ns,missing):
 q=one_turn(P,h,ns,missing)
 if not q:return None
 seat,rank=q['lead'];played={r for _,r in h if r>=0};other=sorted(set(ns[2-seat])-played)
 active=missing-played;replies=q['replies'];holding0=holding(ns[seat])
 # A master card is a cash regardless of which small card follows. Explicit
 # unblocking is retained in the original detailed view.
 if rank>=8 and not any(r>rank for r in active):
  if all(r<6 for _,r in replies):return (q['lead'],f'tirer {NAMES[rank]}',False)
  partners={r for _,r in replies}
  if len(partners)==1 and next(iter(partners))>=6:return (q['lead'],f'tirer {NAMES[rank]} en fournissant {NAMES[next(iter(partners))]} de l’autre main',False)
  return (q['lead'],q['literal_title'],bool(q['exceptions']))
 if rank<=5 and other and replies:
  # The most economical winning card, or the smallest when unable to win.
  def economic(d):return next((r for r in other if r>max(rank,d)),other[0])
  # Finesse: a single intermediate against small cards, with exact covering
  # rule above it. A void may legitimately call for a smaller card.
  for v in reversed(other):
   if v<6:continue
   low=[(d,r) for d,r in replies if 0<=d<v]
   if not low or any(r!=v for _,r in low):continue
   high=[(d,r) for d,r in replies if d>=v]
   if not all(r>d or r==economic(d) for d,r in high):continue
   if any(d<0 and r not in (v,other[0]) for d,r in replies):continue
   higher=sorted({r for d,r in high if r>d and r>v},reverse=True)
   phrase=f'jouer petit vers {NAMES[v]}'
   if higher:
    interposed='un honneur' if all(d>=9 for d,r in high if r>d) else 'une carte supérieure'
    # The named fork consists solely of cards actually selected by the policy.
    fork=''.join(frcard(r) for r in reversed(other) if r>v)+'-'+frcard(v)
    phrase=f'jouer petit vers la fourchette {fork}'
    if any(d>=v and r<=d for d,r in high):phrase+=' ; couvrir au plus juste si possible' if all(r==economic(d) for d,r in high) else ' ; prendre si possible selon le parcours guidé'
    elif all(r==economic(d) for d,r in high):phrase+=' ; couvrir '+interposed+' au plus juste'
    elif len(higher)==1:phrase+=' ; prendre avec '+NAMES[higher[0]]+' si '+interposed+' s’intercale'
    else:continue
   if any(d==-1 and r!=v for d,r in replies):
    r=next(r for d,r in replies if d==-1);phrase+=' ; '+('fournir '+NAMES[r] if r>=6 else 'fournir petit' if r>=0 else 'défausser')+' si le premier adversaire ne fournit pas'
   return (q['lead'],phrase,False)
  if all(r==economic(d) for d,r in replies) and any(r>=6 for _,r in replies):
   return (q['lead'],f'jouer petit de {holding0} et prendre à l’économie si possible',False)
 # Keep the exact existing literal description where the strategy is less
 # idiomatic. Never pretend a summary including omitted exceptions is complete.
 if not q['exceptions']:return (q['lead'],q['literal_title'],False)
 if len(q['exceptions'])<=2 and len(q['literal_title'])+sum(map(len,q['exceptions']))<165:
  return (q['lead'],q['literal_title']+' ; '+', '.join(q['exceptions']),False)
 return (q['lead'],q['title'],True)

def teaching_conditions(records,missing):
 # records: (won, two chronological defensive observations, actual profile, winning rank).
 # Exhaustive decision-list cover over observed public histories. An output
 # rule is emitted only if every matching observation has precisely that action.
 from functools import lru_cache
 if not records:return []
 profiles={r[2] for r in records}
 if len(profiles)>4:return []
 if len(profiles)==1:return [('Puis',next(iter(profiles)))]
 honors=tuple(r for r in sorted(missing,reverse=True) if r>=9)
 intermediates=tuple(r for r in sorted(missing,reverse=True) if 6<=r<9)
 preds=[('le premier pli est gagné',lambda w,d:w),('le premier pli est perdu',lambda w,d:not w),('le premier adversaire défausse',lambda w,d:d[0]<0),('le dernier adversaire défausse',lambda w,d:d[1]<0),('les deux adversaires fournissent',lambda w,d:min(d)>=0)]
 groups=[(tuple([r]),frcard(r)) for r in sorted(missing,reverse=True)]
 if len(honors)>1:
  groups.append((honors,' ou '.join(frcard(r) for r in honors)))
  preds.append(('deux honneurs parmi '+cardlist(honors)+' tombent au premier tour',lambda w,d,honors=honors:all(x in honors for x in d)))
 if len(intermediates)>1:groups.append((intermediates,'une carte parmi '+cardlist(intermediates)))
 small=tuple(r for r in sorted(missing) if r<=5)
 if len(small)>1:groups.append((small,'petit'))
 for cards,label in groups:
  if label!='petit':preds.append((label+' tombe',lambda w,d,cards=cards:any(x in cards for x in d)))
  for side,who in [(0,'le premier adversaire'),(1,'le dernier adversaire')]:
   preds.append((who+' fournit '+label,lambda w,d,cards=cards,side=side:d[side] in cards))
 n=len(records);allbits=(1<<n)-1;act_masks={};base={}
 for i,rec in enumerate(records):act_masks[rec[2]]=act_masks.get(rec[2],0)|(1<<i)
 for label,pred in preds:
  mask=sum(1<<i for i,rec in enumerate(records) if pred(*rec[:2]))
  if mask and mask!=allbits and (mask not in base or len(label)<len(base[mask])):base[mask]=label
 for r in sorted({rec[3] for rec in records if rec[0]},reverse=True):
  mask=sum(1<<i for i,rec in enumerate(records) if rec[0] and rec[3]==r)
  label=NAMES[r]+' gagne le premier pli'
  if mask and mask!=allbits and (mask not in base or len(label)<len(base[mask])):base[mask]=label
 masks=dict(base)
 for i,(ma,a) in enumerate(base.items()):
  for mb,b in list(base.items())[i+1:]:
   for m,label in [(ma|mb,a+' ou '+b),(ma&mb,('('+a+')' if ' ou ' in a else a)+' et '+('('+b+')' if ' ou ' in b else b))]:
    if m and m!=allbits and (m not in masks or len(label)<len(masks[m])):masks[m]=label
 # Prefer a complete action class expressed by a short union of pure conditions.
 for am in act_masks.values():
  rest=am;labels=[]
  while rest and len(labels)<3:
   options=[(m&rest,label) for m,label in base.items() if m&rest and m&am==m]
   if not options:break
   hit,label=max(options,key=lambda item:(item[0].bit_count(),-len(item[1])))
   rest^=hit;labels.append(label)
  if not rest:
   label=' ou '.join(labels)
   if am not in masks or len(label)<len(masks[am]):masks[am]=label
 # Each rule can account for only one distinct action. This exact lower
 # bound cuts impossible recursive covers without changing the existing
 # 24-candidate order, objective, tie-break or coverage verification.
 by_row=[(r[2],act_masks[r[2]]) for r in records]
 @lru_cache(maxsize=12000)
 def action_count(left):return sum(bool(left&am) for am in act_masks.values())
 @lru_cache(maxsize=12000)
 def search(left,depth):
  seed_budget()
  count=action_count(left)
  if count==1:return (('Sinon',by_row[(left&-left).bit_length()-1][0]),)
  if depth<=1 or count>depth:return None
  opts={}
  for m,label in masks.items():
   hit=left&m
   if not hit or hit==left:continue
   a,am=by_row[(hit&-hit).bit_length()-1]
   if hit&am==hit and (hit not in opts or len(label)<len(opts[hit][0])):opts[hit]=(label,a)
  best=None;best_key=None
  for hit,(label,a) in sorted(opts.items(),key=lambda z:(-z[0].bit_count(),len(z[1][0])))[:24]:
   remaining=left^hit
   if best is not None and 1+action_count(remaining)>best_key[0]:continue
   capacity=min(depth-1,best_key[0]-1) if best_key else depth-1
   rest=search(remaining,capacity)
   if rest:
    cand=(('Si '+label,a),)+rest;key=(len(cand),sum(len(c)+len(p[1]) for c,p in cand))
    if best_key is None or key<best_key:best=cand;best_key=key
  return best
 rules=None
 for depth in range(action_count(allbits),5):
  rules=search(allbits,depth)
  if rules:break
 # Re-run the exact coverage invariant before returning human-readable text.
 if not rules:return []
 left=allbits
 for label,profile in rules:
  hit=left if label=='Sinon' else left&next(mask for mask,text in masks.items() if text==label[3:])
  assert hit and hit&act_masks[profile]==hit
  left^=hit
 assert not left
 # Adjacent rules with identical complete profiles are the same decision.
 # Union the actual observation masks, not merely action prose. An adjacent
 # default with that profile absorbs the preceding branch. Reverify the
 # resulting decision list against the same exhaustive observations.
 merged=[]
 for label,profile in rules:
  mask=allbits if label=='Sinon' else next(mask for mask,text in masks.items() if text==label[3:])
  if merged and merged[-1][1]==profile:
   oldlabel,_,oldmask=merged.pop()
   if label=='Sinon':label='Sinon'
   else:
    def bracket(t):return '('+t+')' if ' et ' in t else t
    a,b=oldlabel[3:],label[3:]
    combined=bracket(a)+' ou '+bracket(b)
    # Prefer an already verified predicate spelling for the same union.
    if (mask|oldmask) in masks and len(masks[mask|oldmask])<len(combined):combined=masks[mask|oldmask]
    label='Si '+combined
   mask|=oldmask
  merged.append((label,profile,mask))
 left=allbits
 for label,profile,mask in merged:
  hit=left&mask
  assert hit and hit&act_masks[profile]==hit
  left^=hit
 assert not left
 return [(label,profile) for label,profile,_ in merged]

def teaching_cash_then_finesse(eng,W,target,roots,ns,missing):
 # Prove a simpler third-turn alternative on EVERY distribution certified
 # by the original target witness, rather than describing arbitrary tie
 # breaks. This is a read-only pedagogical proof, not another optimization.
 if not isinstance(eng,JointSolver) or not target or target<3:return {}
 certificate=(W['value']>>((target-1)*eng.N))&eng.all
 groups=defaultdict(list)
 for h in W['policy']:
  if len(h)!=8 or h[:4] not in roots:continue
  st=eng.root;wins=0
  for seat,r in h:st,g=eng.advance(st,seat,r);wins+=int(g)
  b=certificate&eng.belief(*st[2:6]);need=target-wins
  if not b or need<=0:continue
  groups[roots[h[:4]]].append((h,st,b,need))
 out={}
 for group,rows in groups.items():
  if len(rows)>1500:continue
  # The first two tricks were cashes in the same hand. Exactly one
  # further trick is needed; a short-hand lead towards its remaining
  # intermediate, ducking an interposed higher card, may be equivalent.
  seat=group[0];other=2-seat;plans=[]
  for h,st,b,need in rows:
   long=list(rankbits(st[seat//2]));short=list(rankbits(st[other//2]))
   if need!=1 or h[0][0]!=seat or h[4]!=group or len(short)!=1 or len(long)!=2 or long[-1]<6:
    plans=[];break
   lead=short[0];rank=long[-1];low=long[0]
   def prove(st,b,k):
    if not b or k<=0:return True
    if st[7]==0:return eng.joint(st,b<<((k-1)*eng.N))
    if (st[6]+st[7])%2==0:
     r=rank if st[8]<rank else low
     child,g=eng.advance(st,seat,r);return prove(child,b,k-int(g))
    for who,r,legal in eng.defender_moves(st,eng.belief(*st[2:6])):
     child,g=eng.advance(st,who,r)
     if not prove(child,b&legal,k-int(g)):return False
    return True
   child,g=eng.advance(st,other,lead)
   if not prove(child,b,need-int(g)):plans=[];break
   plans.append(rank)
  if plans and len(set(plans))==1:
   out[group]=' puis jouer petit vers '+NAMES[plans[0]]+' (laisser passer si une carte supérieure s’intercale)'
 return out

def teaching_success_conditions(W,eng,target,first):
 # Explain simple EXACT placement/split conditions, not conjectures from
 # the opening move. The witness's optimal threshold mask is authoritative.
 # A phrase is emitted only when its conjunction equals that entire mask.
 if not target or eng.N>1024:return None
 cert=(W['value']>>((target-1)*eng.N))&eng.all
 if cert in (0,eng.all):return None
 seat=first[0][0];front_is_west=(seat==2);preds=[]
 q=one_turn(W['policy'],(),{0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))},set(eng.mr))
 default=q['default'] if q else -1
 for r in sorted(eng.mr,reverse=True):
  if r<8:continue
  front=eng.owner[r] if front_is_west else eng.ecards[r]
  if cert&front==cert:preds.append((front,'front',r))
  elif cert&(eng.all^front)==cert:preds.append((eng.all^front,'back',r))
 m=len(eng.mr);counts={world.bit_count() for world in rankbits(cert)}
 if len(counts)==1 or (len(counts)==2 and sum(counts)==m):
  mask=sum(1<<world for world in range(eng.N) if world.bit_count() in counts)
  if len(counts)==2 or 2*next(iter(counts))==m:
   k=min(counts);label=f'partage {m-k}/{k}'
  else:
   k=next(iter(counts));nf=k if front_is_west else m-k
   label=f'{nf} carte'+('s' if nf!=1 else '')+' chez le premier adversaire, '+str(m-nf)+' chez le dernier'
  if mask!=eng.all:preds.append((mask,'split',label))
 from itertools import combinations
 candidates=[]
 for size in range(1,len(preds)+1):
  for parts in combinations(preds,size):
   mask=eng.all
   for bit,_,_ in parts:mask&=bit
   if mask!=cert:continue
   labels=[];front=[];back=[]
   for _,kind,value in parts:
    if kind=='split':labels.append(value)
    elif kind=='front':front.append(frcard(value))
    else:back.append(frcard(value))
   if front:
    names=' et '.join(front)
    if first[1].startswith('jouer petit vers') and default>=6 and all(next(r for r in eng.mr if frcard(r)==x)>default for x in front):labels.append(names+' du côté de l’impasse')
    else:labels.append(names+' chez le premier adversaire')
   if back:labels.append(' et '.join(back)+' chez le dernier adversaire')
   phrase='Conditions de réussite : '+' ; '.join(labels)+'.'
   candidates.append((len(phrase),phrase))
 if not candidates:return None
 return min(candidates)[1]

def teaching_projection(W,eng,ans,target=None):
 P=W['policy']; ns={0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))};missing=set(eng.mr)
 first=teaching_turn(P,(),ns,missing)
 if not first or first[2] or W.get('mean')==0:return ans
 # The chosen witness proves the target on its certified distributions.
 # On a history with no such distribution, the witness may make arbitrary
 # losing choices: keep those in the exact guide, not in the teaching text.
 # No hidden cards are used to choose a rule at play time.
 certificate=(W['value']>>((target-1)*eng.N))&eng.all if target else None
 def relevant(h):
  if certificate is None:return True
  st=eng.root;wins=0
  for seat,r in h:st,g=eng.advance(st,seat,r);wins+=int(g)
  return wins<target and bool(certificate&eng.belief(*st[2:6]))
 records=[];thirds=defaultdict(set);cash_roots={}
 for h in P:
  if len(h)==8 and relevant(h):
   q=teaching_turn(P,h,ns,missing)
   if q:thirds[h[:4]].add(q)
 for h in P:
  if len(h)!=4 or (target==eng.M and not relevant(h)):continue
  q=teaching_turn(P,h,ns,missing)
  if q is None:continue
  if q[2]:return ans
  if first[1].startswith('tirer ') and q[1].startswith('tirer ') and q[0][0]==first[0][0]:cash_roots[h]=q[0]
  # Only append a uniform third action across every protected continuation.
  if q[1].startswith('tirer ') and len(thirds.get(h,()))==1:
   follow=next(iter(thirds[h]))
   if follow[1].startswith('tirer ') and not follow[2]:q=(q[0],q[1]+' puis '+follow[1][len('tirer '):],q[2])
  win=max(h,key=lambda a:a[1]);won=win[0]%2==0
  remaining=max(len(set(ns[0])-{r for p,r in h if p==0}),len(set(ns[2])-{r for p,r in h if p==2}))
  if target and (int(won)>=target or int(won)+remaining<target):continue
  records.append((won,tuple(r for p,r in h if p%2),q,win[1]))
 if not records:return ans
 try:cash_follow=teaching_cash_then_finesse(eng,W,target,cash_roots,ns,missing)
 except ComplexityLimit:cash_follow={}
 records=[(r[0],r[1],(r[2][0],r[2][1]+cash_follow[r[2][0]],r[2][2]) if r[2][0] in cash_follow and ' puis ' not in r[2][1] else r[2],r[3]) for r in records]
 # Group by actual leading gesture first; reserve the card-response nuances
 # for subrules when that same lead has different certified responses.
 bylead=defaultdict(list)
 for r in records:bylead[r[2][0]].append(r)
 grouped=[]
 for lead,rs in bylead.items():
  distinct={r[2] for r in rs}
  if len(distinct)==1:
   profile=next(iter(distinct))
  elif lead[1]<=5 and all(a[1].startswith('jouer petit') for a in distinct):
   nested=teaching_conditions(rs,missing)
   if not nested:return ans
   # Prefer the usual fork as default, if its complementary conditions
   # were actually certified. Both lead and replies stay exact.
   pieces=[]
   for condition,a in nested:
    phrase=a[1]
    if phrase.startswith('jouer petit vers '):phrase='viser '+phrase[len('jouer petit vers '):]
    elif phrase.startswith('jouer petit de ') and ' et prendre ' in phrase:phrase='prendre '+phrase.split(' et prendre ',1)[1]
    pieces.append((condition[0].lower()+condition[1:]+' au premier tour, ' if condition.startswith('Si ') else 'sinon, ' if condition=='Sinon' else '')+phrase)
   holding0=holding(ns[lead[0]])
   profile=(lead,'partir d’un petit de '+holding0+' : '+' ; '.join(pieces),False)
  else:
   # Different continuation gestures cannot be collapsed into one.
   for r in rs:grouped.append(r)
   continue
  for r in rs:grouped.append((r[0],r[1],profile,r[3]))
 rules=teaching_conditions(grouped,missing)
 if not rules:
  if not first[2] and len(first[1])<160:ans['teaching']={'title':cap(first[1])+'.','lines':[ans['continuation']] if ans['continuation'] else [],'detail_needed':True}
  return ans
 title=cap(first[1])+'.'
 if first[1].startswith('tirer ') and any(a[1].startswith(('jouer petit','partir d’un petit')) for _,a in rules):title='Faire un coup de sonde en '+first[1].replace('tirer ','tirant ',1)+'.'
 lines=[(cond+(', ' if cond!='Puis' else ' ')+a[1]+'.') for cond,a in rules]
 if len(title)+sum(map(len,lines))>550:
  if not first[2]:ans['teaching']={'title':title,'lines':[ans['continuation']] if ans['continuation'] else [],'detail_needed':True}
  return ans
 ans['teaching']={'title':title,'lines':lines,'detail_needed':True,'target_policy':certificate is not None,'equivalent_follow':bool(cash_follow)}
 reason=teaching_success_conditions(W,eng,target,first)
 if target:ans['teaching']['reason_checked']=True
 if reason:ans['teaching']['reason']=reason
 return ans

_teaching_prev_describe=describe
_teaching_prev_joint=describe_joint
def safe_teaching_projection(W,eng,ans,target):
 try:return teaching_projection(W,eng,ans,target)
 except (AssertionError,ValueError,KeyError,StopIteration,ComplexityLimit):
  # The numerical result and verified original guide take precedence over prose.
  return ans
def describe(W,eng,target=None):return safe_teaching_projection(W,eng,_teaching_prev_describe(W,eng,target),target)
def describe_joint(W,eng,target=None):return safe_teaching_projection(W,eng,_teaching_prev_joint(W,eng,target),target)

# Exact explanatory layer only: cover a certified success mask with readable
# conjunctions; if bounded search cannot find a short exact cover, enumerate
# the certified allocations in compact groups. No game state is evaluated.
CONDITIONS_VERSION=1

def condition_context(W,eng,target):
 if not target:return None
 cert=(W['value']>>((target-1)*eng.N))&eng.all
 if cert in (0,eng.all):return None
 first=W.get('policy',{}).get(())
 if not first:return cert,3,False,-1
 seat,lead=first
 try:q=one_turn(W['policy'],(),{0:tuple(rankbits(eng.n)),2:tuple(rankbits(eng.s))},set(eng.mr))
 except (AssertionError,ValueError,KeyError,StopIteration,TypeError):q=None
 default=q['default'] if q and lead<=5 and q['default']>=6 else -1
 return cert,(seat+1)%4,True,default

def exact_success_description(eng,cert,front_seat=3,relative=False,finesse=-1):
 if cert in (0,eng.all) or cert<0 or cert&eng.all!=cert:return None
 from itertools import combinations
 m=len(eng.mr);full=eng.all
 # All masks are defined relative to the named first defender. If a
 # cached proof has no first action, use the fixed West reference instead.
 front=eng.owner if front_seat==3 else eng.ecards
 def front_count(k):
  return sum(1<<j for j in range(eng.N) if (j.bit_count() if front_seat==3 else m-j.bit_count())==k)
 counts=[front_count(k) for k in range(m+1)]
 atoms={}
 def add(mask,kind,**data):
  if not mask or mask==full or not mask&cert:return
  a={'kind':kind,**data}
  cost=(1 if kind=='position' else 2 if kind in ('short','split') else 3)
  # A split/counted hand replaces a long list of individual card locations.
  priority=(cost, len(str(a)))
  if mask not in atoms or priority<atoms[mask][0]:atoms[mask]=(priority,a)
 for k in range(m//2+1):add(counts[k]|counts[m-k],'split',counts=[m-k,k])
 for k in range(m+1):add(counts[k],'count',count=k,side='front')
 # Honor and intermediate placements first; include low ranks when their
 # identities genuinely matter (the exact cover decides, not heuristic prose).
 for r in sorted(eng.mr,reverse=True):
  add(front[r],'position',rank=r,side='front')
  add(full^front[r],'position',rank=r,side='back')
  add(front[r]&counts[1],'short',ranks=[r],side='front')
  add((full^front[r])&counts[m-1],'short',ranks=[r],side='back')
 # Named doubletons of significant ranks; larger exact holdings are still
 # covered by the fallback. Low-rank positions remain available as atoms.
 for a,b in combinations([r for r in eng.mr if r>=6],2):
  add(front[a]&front[b]&counts[2],'short',ranks=[a,b],side='front')
  add((full^front[a])&(full^front[b])&counts[m-2],'short',ranks=[a,b],side='back')
 base=[(mask,val[1]) for mask,val in atoms.items()]
 clauses={}
 def clause_key(parts):
  return (len(parts),sum(1 if a['kind']=='position' else 2 if a['kind']=='short' else 3 for a in parts),sum(len(str(a)) for a in parts))
 def offer(mask,parts):
  if mask and mask&cert==mask:
   if mask not in clauses or clause_key(parts)<clause_key(clauses[mask]):clauses[mask]=parts
 for mask,part in base:offer(mask,[part])
 mixed={}
 for i,(ma,a) in enumerate(base):
  for j,(mb,b) in enumerate(base[i+1:],i+1):
   mask=ma&mb
   if not mask or mask==ma or mask==mb or not mask&cert:continue
   if mask&cert==mask:offer(mask,[a,b])
   else:
    # Preserve a deterministic shortest two-atom prefix for bounded triples.
    parts=[a,b]
    if mask not in mixed or clause_key(parts)<clause_key(mixed[mask]):mixed[mask]=parts
 # Highest-coverage mixed prefixes first. Fixed operation limit keeps this
 # explanatory search bounded on CPU and independent of solver time budgets.
 budget=18000
 for mask,parts in sorted(mixed.items(),key=lambda z:(-(z[0]&cert).bit_count(),clause_key(z[1]))):
  for other,part in base:
   budget-=1
   hit=mask&other
   if hit!=mask:offer(hit,parts+[part])
   if budget<=0:break
  if budget<=0:break
 metadata={'version':CONDITIONS_VERSION,'front_seat':front_seat,'relative':relative,'finesse':finesse,
           'missing':list(reversed(eng.mr))}
 def emit(selected):
  if not selected:return None
  union=0;result=[]
  for mask in selected:
   parts=clauses[mask]
   # Reconstruct each conjunction from its original atom masks. This certifies
   # the emitted clause itself, not just the intermediate search key.
   test=full
   for atom in parts:test &= next(k for k,v in base if v==atom)
   if test!=mask or test&cert!=test:return None
   union|=test;result.append(parts)
  if union!=cert:return None
  return {**metadata,'clauses':result}
 if cert in clauses:return emit([cert])
 # A bounded cover search: every candidate is a subset of cert, so a failed
 # search cannot emit an approximation. Try a short, readable greedy cover
 # and a limited alternate first clause to avoid greedy dead ends.
 order=sorted(clauses,key=lambda q:(-q.bit_count(),clause_key(clauses[q])))[:400]
 options=[]
 for initial in [None]+order[:12]:
  left=cert;chosen=[]
  if initial is not None:left &= ~initial;chosen.append(initial)
  while left and len(chosen)<4:
   picks=[q for q in order if q&left]
   if not picks:break
   best=max(picks,key=lambda q:((q&left).bit_count(),tuple(-x for x in clause_key(clauses[q]))))
   chosen.append(best);left &= ~best
  if not left:options.append(chosen)
 if options:
  chosen=min(options,key=lambda xs:(len(xs),sum(len(clauses[x]) for x in xs),sum(clause_key(clauses[x])[2] for x in xs)))
  result=emit(chosen)
  if result:return result
 # Every winning holding is grouped by the first/reference defender's
 # count and exact significant ranks. Compress only when all combinations of
 # the remaining low ranks of the stated size belong to the certificate.
 from math import comb
 lows=[r for r in eng.mr if r<=5];groups={}
 for j in rankbits(cert):
  assigned=j if front_seat==3 else ((1<<m)-1)^j
  rs=[r for i,r in enumerate(eng.mr) if assigned&(1<<i)]
  high=tuple(sorted((r for r in rs if r>=6),reverse=True));low=tuple(sorted((r for r in rs if r<=5),reverse=True))
  groups.setdefault((len(rs),high),[]).append(low)
 result=[];checked=0
 for (count,high),small in sorted(groups.items(),key=lambda z:(z[0][0],z[0][1])):
  k=count-len(high);all_low=len(small)==comb(len(lows),k)
  row={'count':count,'high':list(high),'low_count':k,'all_low':all_low}
  if not all_low:row['low_options']=[list(x) for x in small]
  result.append(row)
  choices=(combinations(lows,k) if all_low else small)
  for subset in choices:
   cards=sum(1<<r for r in (*high,*subset))
   checked |= eng.world[cards if front_seat==3 else eng.m^cards]
 if checked!=cert:raise AssertionError('condition fallback mismatch')
 return {**metadata,'groups':result,'world_count':cert.bit_count()}

def valid_witness_first_action(action):
 # This field is deliberately separate from first_action: partial_safety's
 # pre-existing tie-break reads first_action and must remain unchanged.
 return isinstance(action,str) and len(action)==3 and action[0] in 'NS' and action[1]==':' and action[2] in RANKS

def same_witness_table(a,b):
 # JSON caches turn tuples into lists. Normalize only for equality; never
 # replace the original serialized replies or departure table.
 return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))

def cached_condition_is_same_mask(row,eng,mask,action):
 # Optional editorial enrichment after a historical cache hit must not
 # attach a root from a different equal-probability certificate.
 c=row.get('success_conditions')
 if c is None:return True
 if not isinstance(c,dict) or c.get('version')!=CONDITIONS_VERSION or c.get('front_seat') not in (1,3):return False
 if c.get('relative') is True and c['front_seat']!=(1 if action[0]=='N' else 3):return False
 try:
  missing=list(eng.mr);m=len(missing)
  if sorted(c['missing'])!=sorted(missing) or eng.N>1024:return False
  clauses=c.get('clauses');groups=c.get('groups')
  if bool(clauses)==bool(groups):return False
  if clauses:
   for clause in clauses:
    if not isinstance(clause,list) or not clause:return False
    for atom in clause:
     k=atom.get('kind')
     if k=='split':
      counts=atom.get('counts')
      if not isinstance(counts,list) or len(counts)!=2 or any(type(x) is not int or x<0 for x in counts) or sum(counts)!=m:return False
     elif atom.get('side') not in ('front','back'):return False
     elif k=='position':
      if atom.get('rank') not in missing:return False
     elif k=='count':
      if type(atom.get('count')) is not int or not 0<=atom['count']<=m:return False
     elif k=='short':
      cards=atom.get('ranks')
      if not isinstance(cards,list) or len(set(cards))!=len(cards) or any(r not in missing for r in cards):return False
     else:return False
  else:
   low={r for r in missing if r<=5};high=set(missing)-low
   for group in groups:
    cards=group.get('high');k=group.get('low_count')
    if not isinstance(cards,list) or len(set(cards))!=len(cards) or not set(cards)<=high or type(k) is not int or not 0<=k<=len(low) or group.get('count')!=len(cards)+k or type(group.get('all_low')) is not bool:return False
    if not group['all_low']:
     options=group.get('low_options')
     if not isinstance(options,list) or not options or any(not isinstance(x,list) or len(x)!=k or len(set(x))!=k or not set(x)<=low for x in options):return False
  certified=0
  for j in range(eng.N):
   assigned=j if c['front_seat']==3 else ((1<<m)-1)^j
   front={r for i,r in enumerate(missing) if assigned&(1<<i)};back=set(missing)-front
   if clauses:
    def matches(atom):
     k=atom['kind'];hand=front if atom.get('side')=='front' else back
     if k=='split':return sorted(atom['counts'])==sorted((len(front),len(back)))
     if k=='position':return atom['rank'] in hand
     if k=='count':return len(hand)==atom['count']
     if k=='short':return hand==set(atom['ranks'])
     return False
    hit=any(all(matches(atom) for atom in clause) for clause in clauses)
   else:
    hi={r for r in front if r>=6};lo=front-hi
    hits=[group for group in groups if group['count']==len(front) and set(group['high'])==hi and group['low_count']==len(lo) and (group['all_low'] or any(set(x)==lo for x in group['low_options']))]
    if len(hits)>1:return False
    hit=bool(hits)
   if hit:certified|=1<<j
  return certified==mask and (not groups or c.get('world_count')==certified.bit_count())
 except (TypeError,ValueError,KeyError,AttributeError):return False

def cached_root_from_same_witness(row,d,eng,mask):
 action=d.get('first_action')
 if not valid_witness_first_action(action) or not row.get('first_replies') or not row.get('suites',{}).get('first') or not row.get('suites',{}).get('second'):return None
 if not same_witness_table(row['first_replies'],d.get('first_replies')) or not same_witness_table(row['suites'],d.get('suites')):return None
 # Rich legacy text can contain third-round actions not represented in
 # the first-two-round table. Reuse its root only when the projected
 # title and all lines also agree with the reconstructed witness.
 prior=row.get('teaching')
 if isinstance(prior,dict) and prior.get('target_policy'):
  fresh=d.get('teaching')
  if not isinstance(fresh,dict) or not fresh.get('target_policy') or prior.get('title')!=fresh.get('title') or not same_witness_table(prior.get('lines'),fresh.get('lines')):return None
 if row.get('fraction')!=str(Fraction(eng.weight(mask),eng.denom)) or not cached_condition_is_same_mask(row,eng,mask,action):return None
 return action

def attach_success_description(row,eng,context):
 if not context:return
 try:
  cert,front_seat,relative,finesse=context
  result=exact_success_description(eng,cert,front_seat,relative,finesse)
  if result is not None:row['success_conditions']=result
 except (AssertionError,ValueError,KeyError,StopIteration,TypeError):
  # A pedagogical rendering failure cannot affect the numerical calculation.
  pass


# Safety is a separate certificate: maintain the exact optimum of the
# selected threshold while guaranteeing strictly more tricks than the
# immediately cashable master cards. It never changes the numerical curve.
SAFETY_VERSION=1

@lru_cache(maxsize=256)
def natural_cash_guarantee(n,s):
 """Fixed top-card cash, opposite hand follows low; exact worst-case
 for this routine in the unlimited outside-entries model. Every split loss
 can be reproduced by one defender holding all missing cards; that defender
 has no obligation to discard a second card each trick. Mandatory follows
 are included (an unconstrained matching alone would be a loose bound)."""
 from functools import lru_cache
 a=list(rankbits(n));b=list(rankbits(s));maxima=[]
 while a or b:
  lead,other=(a,b) if (a[-1] if a else -1)>(b[-1] if b else -1) else (b,a)
  maxima.append(lead.pop())
  if other:other.pop(0)
 @lru_cache(None)
 def worst(i,mask):
  if i==len(maxima):return 0
  if not mask:return len(maxima)-i
  return min(int(maxima[i]>r)+worst(i+1,mask^(1<<r)) for r in rankbits(mask))
 return worst(0,FULL^n^s)

@lru_cache(maxsize=256)
def intrinsic_master_tricks(n,s,m):
 top=FULL^((1<<m.bit_length())-1)
 from functools import lru_cache
 @lru_cache(None)
 def cash(a,b):
  actions=[]
  for r in rankbits(a&top):actions.append(1+cash(a^(1<<r),b^(b&-b)))
  for r in rankbits(b&top):actions.append(1+cash(a^(a&-a),b^(1<<r)))
  return max(actions,default=0)
 return cash(n,s)

def safety_action(seat,rank):return ('N' if seat==0 else 'S')+':'+RANKS[rank]
def safety_special(eng,t,g):
 # R9 opposite A10 and four smalls: independently verified safety example.
 if t!=5 or g<4:return None
 for short,long,seat in ((eng.n,eng.s,2),(eng.s,eng.n,0)):
  if short==parse('K9') and long.bit_count()==6 and (long&parse('AT'))==parse('AT') and (long&~parse('AT'))&~63==0:return seat
 return None

def safety_order(eng,row,g):
 preferred=row.get('first_action');special=safety_special(eng,row['target'],g)
 def priority(move):
  seat,r,_=move
  if special is not None:return (0 if seat==special and r<=5 else 1,r,seat)
  return (0 if safety_action(seat,r)==preferred else 1,seat,r)
 return sorted(eng.decl_moves(eng.root),key=priority)

def make_safety(eng,t,g,mask,seat,r,forced=None):
 # Lower threshold and requested objective coexist in a SINGLE public
 # policy. The proof is saved with the canonical holding for the guide.
 need=(eng.all<<((g-1)*eng.N))|(mask<<((t-1)*eng.N))
 return {'version':SAFETY_VERSION,'target':t,'guaranteed':g,
         'intrinsic':intrinsic_master_tricks(eng.n,eng.s,eng.m),
         'first_action':safety_action(seat,r),'lead':[seat,r],'need':str(need),
         'forced_replies':forced or {}}

def special_safety_replies(eng,need,seat,r):
 # Test the exact bridge formulation of the first round: low toward 9,
 # use R if D/V or a void appears. Each continuation must be feasible
 # for the same joint proof, not merely a separate objective.
 st,g=eng.advance(eng.root,seat,r)
 assert not g
 out={}
 for opp,card,legal in eng.defender_moves(st,eng.all):
  st2,g2=eng.advance(st,opp,card);assert not g2
  response=11 if card in (-1,9,10) else 7
  st3,g3=eng.advance(st2,2-seat,response);assert not g3
  sub=need&(legal*eng.rep)
  if not eng.joint(st3,sub):return None
  out[str(card)]=response
 return out

def safety_teaching_projection(n,s,security,fraction,stale=lambda:False):
 # A public, deterministic two-round projection of ONE joint certificate.
 # Every chosen move maintains its exact joint obligation. All defensive
 # observations are traversed, including histories losing the upper target:
 # the lower guarantee still matters there.
 e=JointSolver(n,s,max_seconds=1.5,max_states=180000,cancelled=stale)
 t=security['target'];g=security['guaranteed'];need=int(security['need'])
 if not security.get('version')==SAFETY_VERSION or not intrinsic_master_tricks(e.n,e.s,e.m)<g<t<=e.M or need<=0 or need&e.width!=need or ((need>>((g-1)*e.N))&e.all)!=e.all:return None
 mask=(need>>((t-1)*e.N))&e.all
 if str(Fraction(e.weight(mask),e.denom))!=fraction:return None
 root=tuple(security['lead']);forced=security.get('forced_replies',{})
 if not any(root[0]==seat and root[1] in grp for seat,r,grp in e.decl_moves(e.root)):return None
 P={}
 def visit(st,obligation,h):
  e.check_budget()
  if len(h)>=8 or (not st[7] and not(st[0]|st[1])):return
  if st[7]==0 or (st[6]+st[7])%2==0:
   moves=e.witness_order(st)
   if not h:moves=[(seat,root[1],grp) for seat,r,grp in moves if seat==root[0] and root[1] in grp]
   if len(h)==2 and str(h[1][1]) in forced:
    reply=forced[str(h[1][1])]
    moves=[(seat,reply,grp) for seat,r,grp in moves if reply in grp]
   for seat,r,_ in moves:
    ns,gain=e.advance(st,seat,r);sub=obligation>>e.N if gain else obligation
    if e.joint(ns,sub):
     P[h]=(seat,r);visit(ns,sub,h+((seat,r),));return
   raise AssertionError('no certified continuation')
  for seat,r,legal in e.defender_moves(st,e.belief(*st[2:6])):
   ns,gain=e.advance(st,seat,r);sub=obligation&(legal*e.rep)
   visit(ns,sub>>e.N if gain else sub,h+((seat,r),))
 visit(e.root,need,())
 hands={0:tuple(rankbits(e.n)),2:tuple(rankbits(e.s))};missing=set(e.mr)
 first=one_turn(P,(),hands,missing)
 if not first or not first['replies']:return None
 seconds=[]
 for h,lead in P.items():
  if len(h)!=4:continue
  q=one_turn(P,h,hands,missing)
  if not q or not q['replies']:return None
  seconds.append({'observed':[r for seat,r in h if seat%2],
                  'lead':list(lead),'replies':[list(x) for x in q['replies']]})
 if not seconds:return None
 return {'version':1,'lead':list(root),'replies':[list(x) for x in first['replies']],
         'seconds':seconds,'need':security['need'],'fraction':fraction}

def full_safety(eng,solved,rows):
 # The frontier already proved each vector. Looking for a vector containing
 # both the optimal target mask and every world at the lower threshold is
 # exact and needs no additional optimization. Root branches are in cache.
 intrinsic=intrinsic_master_tricks(eng.n,eng.s,eng.m)
 guaranteed=max((i+1 for i,p in enumerate(solved['curve']) if p==1),default=0)
 relevant=[row for row in rows if 0<row.get('percent',0)<100 and row.get('safety_checked')!=SAFETY_VERSION]
 if not relevant:return
 if guaranteed<=intrinsic:
  for row in relevant:row['safety_checked']=SAFETY_VERSION
  return
 for row in relevant:
  t=row['target'];row['safety_checked']=SAFETY_VERSION
  if Fraction(row['fraction'])!=solved['curve'][t-1]:continue
  target_num=int(Fraction(row['fraction'])*eng.denom)
  done=False;fallback=None;special_attempts=0
  for g in range(min(guaranteed,t-1),intrinsic,-1):
   for seat,r,grp in safety_order(eng,row,g):
    if solved['root_rows'][safety_action(seat,r)][t]!=solved['curve'][t-1]:continue
    for v in eng.branch(eng.root,seat,r):
     if ((v>>((g-1)*eng.N))&eng.all)!=eng.all:continue
     mask=(v>>((t-1)*eng.N))&eng.all
     if eng.weight(mask)!=target_num:continue
     candidate=make_safety(eng,t,g,mask,seat,r)
     if fallback is None:fallback=candidate
     special=safety_special(eng,t,g)
     if special==seat and r<=5 and special_attempts<4:
      special_attempts+=1
      try:
       # Only test the explicit first-round refinement for this example.
       e=JointSolver(''.join(RANKS[x] for x in rankbits(eng.n)),''.join(RANKS[x] for x in rankbits(eng.s)),max_seconds=.16,max_states=25000)
       replies=special_safety_replies(e,int(candidate['need']),seat,r)
       if replies is not None:candidate['forced_replies']=replies
       else:continue
      except ComplexityLimit:continue
     row['safety']=candidate;done=True;break
    if done:break
   if done:break
   if fallback is not None:
    row['safety']=fallback;break

def partial_safety(n,s,rows,masks,stale=lambda:False):
 guaranteed=max((row['target'] for row in rows if row.get('percent')==100),default=0)
 relevant=[row for row in rows if row.get('percent') is not None and 0<row['percent']<100 and (row.get('safety_checked')!=SAFETY_VERSION or row.get('safety_bound',-1)<guaranteed)]
 if not relevant:return False
 N=parse(n);S=parse(s);intrinsic=intrinsic_master_tricks(N,S,FULL^N^S)
 if guaranteed<=intrinsic:
  if any(row.get('percent') is None for row in rows):return False
  for row in relevant:row['safety_checked']=SAFETY_VERSION;row['safety_bound']=guaranteed
  return True
 # Bounded optional proof pass. Keep every numeric result even on timeout;
 # a missing label states nothing about the possible existence of another
 # optimal security strategy. Test one already certified optimal mask.
 e=JointSolver(n,s,max_seconds=.50,max_states=35000,cancelled=stale)
 changed=False
 for row in relevant:
  t=row['target'];m=masks.get(str(t))
  if m is None:continue
  if stale():raise Cancelled()
  if perf_counter()>e.deadline:break
  row['safety_checked']=SAFETY_VERSION;row['safety_bound']=guaranteed;changed=True
  try:
   mask=int(m)
   if not 0<=mask<=e.all or str(Fraction(e.weight(mask),e.denom))!=row.get('fraction'):continue
   found=False
   for g in range(min(guaranteed,t-1),intrinsic,-1):
    need=(e.all<<((g-1)*e.N))|(mask<<((t-1)*e.N))
    for seat,r,grp in safety_order(e,row,g):
     e.check_budget()
     st,gain=e.advance(e.root,seat,r);assert not gain
     if not e.joint(st,need):continue
     candidate=make_safety(e,t,g,mask,seat,r)
     if safety_special(e,t,g)==seat and r<=5:
      replies=special_safety_replies(e,need,seat,r)
      if replies is not None:candidate['forced_replies']=replies
     row['safety']=candidate;found=True;break
    if found:break
  except ComplexityLimit:
   break
 return changed


# Standalone HTTP dictionary application. Concatenated after the exact engine and reader.
import itertools, json, re, threading, time
from pathlib import Path
VERSION='V9-trivial-20261223-16'
FR_IN={'R':'K','D':'Q','V':'J','X':'T'}
FR_OUT={'K':'R','Q':'D','J':'V','T':'10'}
LOW='765432'

def french(s):return ''.join(FR_OUT.get(c,c) for c in s)
def pattern_hand(s):
 s=normalize_void(s).replace('10','T');s=re.sub(r'[\s,._-]','',s);known=[];xs=0
 for c in s:
  if c=='x':xs+=1;continue
  k=FR_IN.get(c.upper(),c.upper())
  if k not in RANKS:raise ValueError('Carte inconnue : '+c)
  if k in known:raise ValueError('Une carte figure deux fois dans la même main.')
  known.append(k)
 return known,xs

def materialize(n,s):
 a,nx=pattern_hand(n);b,sx=pattern_hand(s)
 if set(a)&set(b):raise ValueError('Une carte figure dans les deux mains.')
 if len(a)+len(b)+nx+sx==0:raise ValueError('Entre les cartes de la couleur.')
 # Representative realization: allocate the smallest available spots
 # first, top hand then bottom. The complete comparison still enumerates
 # every feasible allocation of the placeholders.
 free=[c for c in reversed(LOW) if c not in a+b]
 if nx+sx>len(free):raise ValueError('Trop de x : les petites cartes vont du 2 au 7.')
 sort=lambda cs:''.join(c for c in RANKS[::-1] if c in cs)
 examples=[]
 for na in itertools.combinations(free,nx):
  remain=[c for c in free if c not in na]
  for sb in itertools.combinations(remain,sx):examples.append((sort(a+list(na)),sort(b+list(sb))))
 return examples, bool(nx+sx)

def canonical(n,s):
 # Five visible cards: start with the shorter holding in the canonical
 # representation. The 180° rotation exchanges the opponents and preserves
 # every allocation probability and public strategy. The guide rotates back.
 if len(n)+len(s)==5 and len(n)!=len(s):return (n,s,False) if len(n)<len(s) else (s,n,True)
 return (n,s,False) if n>=s else (s,n,True)
def comparison_rank_signature(n,s):
 # Equivalent for numerical suit play with unlimited outside entries:
 # retain every opposing rank in order and the numbers of known cards
 # in each hand in each intervening friendly run. A bijection preserves
 # the seat of every card and every friendly/opponent rank comparison;
 # only the winning FRIENDLY hand can change, never the winning camp.
 # The next trick starts from either friendly hand (advance resets leader).
 def encode(a,b):
  a,b=set(a),set(b);runs=[];counts=[0,0]
  for rank in RANKS[::-1]:
   if rank in a:counts[0]+=1
   elif rank in b:counts[1]+=1
   else:
    if sum(counts):runs.append(tuple(counts));counts=[0,0]
    runs.append((-1,-1))
  if sum(counts):runs.append(tuple(counts))
  return tuple(runs)
 return min(encode(n,s),encode(s,n))

# Optional precomputed exact numerical curves, loaded only for comparisons.
_rank_proofs={}
def rank_proofs_install(raw):
 global _rank_proofs
 try:
  data=json.loads(raw)
  if data.get('version')!='rank-proof-v1' or data.get('denominator')!=comb(26,13):return False
  rows=data.get('curves')
  if not isinstance(rows,dict) or len(rows)>20000:return False
  _rank_proofs=rows
  return True
 except Exception:return False

def rank_proof_curve(sig,m):
 key=''.join('z' if a<0 else format(a,'x')+format(b,'x') for a,b in sig)
 row=_rank_proofs.get(key);den=comb(26,13)
 if not isinstance(row,list) or len(row)!=m or any(type(v)!=int or not 0<=v<=den for v in row) or any(a<b for a,b in zip(row,row[1:])):return None
 return [100*v/den for v in row]

def flip_action(a):return ('S' if a[0]=='N' else 'N')+a[1:]
def rotated(r,flip):
 if not flip:return r
 q=dict(r)
 if 'north' in q:q['north'],q['south']=q['south'],q['north']
 if 'root_actions' in q:q['root_actions']={flip_action(a):v for a,v in q['root_actions'].items()}
 if 'max_advice' in q:q['max_advice']=dict(q['max_advice']);q['max_advice']['first_action']=flip_action(q['max_advice']['first_action'])
 def rotate_condition(row):
  if 'success_conditions' not in row and 'safety' not in row:return row
  d=dict(row)
  if 'success_conditions' in d:
   cond=dict(d['success_conditions']);cond['front_seat']=(cond['front_seat']+2)%4;d['success_conditions']=cond
  if 'safety' in d:
   security=dict(d['safety']);security['first_action']=flip_action(security['first_action']);d['safety']=security
  return d
 if 'rows' in q:q['rows']=[rotate_condition(dict(x,first_action=flip_action(x['first_action']))) for x in q['rows']]
 if 'curve' in q:
  q['curve']=[rotate_condition(dict(x,witness_first_action=flip_action(x['witness_first_action'])) if valid_witness_first_action(x.get('witness_first_action')) else x) for x in q['curve']]
 if 'history' in q:q['history']=[[(seat+2)%4,c] for seat,c in q['history']]
 if 'seat' in q:q['seat']=(q['seat']+2)%4
 return q

# Explicit chicane symbols, accepted as a whole holding or observation only.
VOID_SYMBOLS=frozenset('-–—−‐‑')
def normalize_void(s):
 return '-' if s.strip() in VOID_SYMBOLS else s

def observed_rank(token):
 token=normalize_void(token).strip()
 if token.lower() in ('-','chicane'):return -1
 k=token.upper().replace('10','T');k=FR_IN.get(k,k)
 if len(k)!=1 or k not in RANKS:raise ValueError('Carte inconnue.')
 return RANKS.index(k)

def trivial_value(n,s):
 # If all visible cards outrank every missing card, all suit tricks are won
 # regardless of defense, and their number equals the longest visible hand.
 # With a single non-Ace card, the holder of a higher card can always win.
 known=parse(n)|parse(s);k=known.bit_count()
 if not k:return None
 if known==((1<<k)-1)<<(13-k):return max(len(n),len(s))
 if k==1:return 0
 return None

def trivial_lead(hands):
 return max(((r,p) for p in (0,2) for r in hands[p]))[::-1]

def trivial_result(n,s):
 value=trivial_value(n,s)
 if value is None:return None
 ns={0:set(rankbits(parse(n))),2:set(rankbits(parse(s)))};M=max(len(n),len(s));seat,r=trivial_lead(ns);other=2-seat;reply=min(ns[other]) if ns[other] else -1
 # Every opening is optimal in these analytically decided cases. Preserve
 # the same adjacent-rank grouping as the general engine's root actions.
 actions={};probs=[str(value)]+['1' if t<=value else '0' for t in range(1,M+1)]
 for p in (0,2):
  groups=[];grp=[]
  for rr in range(13):
   if rr in ns[p]:grp.append(rr)
   elif grp:groups.append(grp);grp=[]
  if grp:groups.append(grp)
  for g in groups:
   card=g[-1] if g[-1]>=11 else g[0];actions[('N' if p==0 else 'S')+':'+RANKS[card]]=probs[:]
 if value:
  title='Tirer '+NAMES[r]+'.';h={p:set(cards) for p,cards in ns.items()};h[seat].remove(r)
  if reply>=0:h[other].remove(reply)
  continuation='Puis tirer '+NAMES[trivial_lead(h)[1]]+'.' if h[0] or h[2] else ''
  first=[{'condition':'Quelle que soit la carte du premier adversaire.','action':'Fournir '+NAMES[reply]+'.'}] if reply>=0 else []
 else:title='Aucune levée contre une défense optimale.';continuation='';first=[]
 advice={'title':title,'continuation':continuation,'guide_target':0,'first_action':('N' if seat==0 else 'S')+':'+RANKS[r],'suites':{'first':first,'second':[],'complex':False}}
 return {'north':french(n),'south':french(s),'mean':float(value),'mean_fraction':str(value),'distribution':[{'tricks':value,'percent':100.0,'fraction':'1'}],'curve':[{'target':t,'percent':100.0 if t<=value else 0.0,'fraction':'1' if t<=value else '0'} for t in range(1,M+1)],'rows':[],'max_advice':advice,'root_actions':actions,'runtime':0.0,'exact':True}

def trivial_guide(n,s,target,observed):
 # Deterministic play without materializing 2^missing worlds. On any public
 # history, an unplayed missing card may belong to either defender that has
 # not shown a void. If one is void, all remaining missing cards belong to
 # the other; both cannot show void while a missing card remains. The suit
 # has at most 12 missing cards, so all such allocations fit 13-card hands.
 if not 0<=target<=max(len(n),len(s)):raise ValueError('Objectif inconnu.')
 hands={0:set(rankbits(parse(n))),2:set(rankbits(parse(s)))};missing=set(range(13))-hands[0]-hands[2];void=set();pending=list(observed);hist=[];won=0
 while hands[0] or hands[2]:
  leader,card=trivial_lead(hands);trick=[]
  for j in range(4):
   seat=(leader+j)%4
   if j==0:r=card
   elif seat%2==0:r=min(hands[seat]) if hands[seat] else -1
   else:
    if not pending:
     legal=(sorted(missing,reverse=True) if seat not in void else [])+([-1] if (4-seat) not in void or not missing else [])
     return {'history':[[p,frcard(r)] for p,r in hist],'seat':seat,'finished':False,'won':won,'legal':[frcard(r) for r in legal]}
    r=observed_rank(pending.pop(0))
    if r<0:
     if (4-seat) in void and missing:raise ValueError('Cette carte ne peut pas être jouée après les cartes déjà fournies.')
     void.add(seat)
    else:
     if seat in void or r not in missing:raise ValueError('Cette carte ne peut pas être jouée après les cartes déjà fournies.')
     missing.remove(r)
   if seat%2==0 and r>=0:hands[seat].remove(r)
   trick.append((seat,r));hist.append((seat,r))
  won+=max(trick,key=lambda x:x[1])[0]%2==0
 if pending:raise ValueError('La couleur est terminée.')
 return {'history':[[p,frcard(r)] for p,r in hist],'finished':True,'won':won}

class EarlyFrontierSolver(FrontierSolver):
 def check_budget(self):
  super().check_budget()
  if self.peakfront>512 and self.pairs>250000:raise ComplexityLimit('frontière complexe : passer à la preuve par seuils')

# Separate model for a user-specified amount of known external cards:
# each exact allocation is weighted by the number of ways to allocate the
# remaining unknown external cards into West's and East's vacant places.
# Ordinary solvers and their proof/cache namespace are unchanged.
def vacant_choose(n,k):return comb(n,k) if 0<=k<=n else 0
class VacantWeights:
 def __init__(self,*args,vacancies,**kw):
  super().__init__(*args,**kw)
  w,e=vacancies
  if type(w) is not int or type(e) is not int or not 0<=w<=13 or not 0<=e<=13:raise ValueError('Places vacantes invalides.')
  missing=len(self.mr);total=w+e
  if total<missing:raise ValueError('Pas assez de places vacantes pour les cartes manquantes.')
  self.denom=comb(total,w)
  weights_by_count=[vacant_choose(total-missing,w-k) for k in range(missing+1)]
  self.weights=[weights_by_count[i.bit_count()] for i in range(self.N)]
  assert sum(self.weights)==self.denom
  groups={}
  for i,v in enumerate(self.weights):groups[v]=groups.get(v,0)|(1<<i)
  self.weight_classes=tuple(groups.items());self.admissible=self.all^groups.get(0,0)
 def belief(self,*args):return super().belief(*args)&self.admissible
 def feasible(self,st,t,need):
  # A zero-weight layout is impossible, not a cheap legal world to discard.
  if need&~self.admissible:return False
  return super().feasible(st,t,need)
class VacantTargetSolver(VacantWeights,TargetSolver):pass
class VacantJointSolver(VacantWeights,JointSolver):pass

class Dictionary:
 def __init__(self,path,limit=15):
  self.path=path;self.limit=limit;self.lock=threading.RLock();self.latest_lock=threading.Lock();self.latest={};self.last=None;self.partial={};self.progress={};self.guides={};self.guide_lock=threading.Lock()
  with self.connect() as c:c.execute('create table if not exists results(key text primary key, payload text not null)')
 def connect(self):return self.path
 def generation(self,client,generation):
  if not client:return lambda:False
  with self.latest_lock:
   self.latest[client]=max(generation,self.latest.get(client,0))
   if len(self.latest)>256:self.latest.pop(next(iter(self.latest)))
  def stale():
   with self.latest_lock:return self.latest.get(client)!=generation
  return stale
 def enrich_full_conditions(self,n,s,r,stale):
  pending=[row for row in r.get('rows',[]) if 0<row.get('percent',0)<100 and (row.get('success_conditions',{}).get('version')!=CONDITIONS_VERSION or row.get('safety_checked')!=SAFETY_VERSION)]
  if not pending:return r
  try:
   e=self.last[2] if self.last and self.last[:2]==(n,s) else EarlyFrontierSolver(n,s,max_seconds=3.8,max_states=350000,max_frontier=2500,max_pairs=1500000,cancelled=stale)
   e.deadline=time.perf_counter()+3.8;e.cancelled=stale
   result=e.solve();e.deadline=time.perf_counter()+3.5
   contexts=[];wm=None
   for row in pending:
    if stale():raise Cancelled()
    if row.get('success_conditions',{}).get('version')==CONDITIONS_VERSION:continue
    if wm is None:wm=e.witness(None,max_depth=12)
    t=row['target'];p=result['curve'][t-1]
    if str(p)!=row.get('fraction'):continue
    w=wm if wm['tails'][t-1]==p else e.witness(t,max_depth=12)
    if row.get('guide_target')!=(0 if w is wm else t):continue
    root=w['policy'].get(())
    if not root or row.get('first_action')!=('N' if root[0]==0 else 'S')+':'+RANKS[root[1]]:continue
    contexts.append((row,condition_context(w,e,t)))
   for row,context in contexts:attach_success_description(row,e,context)
   full_safety(e,result,r.get('rows',[]))
   if contexts or pending:
    with self.connect() as c:c.execute('insert or replace into results values (?,?)',(VERSION+'|'+n+'|'+s,json.dumps(r,ensure_ascii=False)))
  except (ComplexityLimit,AssertionError,ValueError,KeyError,StopIteration):
   pass
  return r
 def get(self,n,s,deep=False,stale=lambda:False):
  if stale():raise Cancelled()
  direct=trivial_result(n,s)
  if direct is not None:return direct
  key=VERSION+'|'+n+'|'+s
  with self.connect() as c:row=c.execute('select payload from results where key=?',(key,)).fetchone()
  if row:return self.enrich_full_conditions(n,s,json.loads(row[0]),stale)
  with self.lock:
   if stale():raise Cancelled()
   with self.connect() as c:row=c.execute('select payload from results where key=?',(key,)).fetchone()
   if row:return self.enrich_full_conditions(n,s,json.loads(row[0]),stale)
   t=time.perf_counter();e=EarlyFrontierSolver(n,s,max_seconds=min(self.limit,3.8) if not deep else 90,max_states=350000 if not deep else 700000,max_frontier=2500 if not deep else 70000,max_pairs=1500000 if not deep else 5000000,cancelled=stale);r=e.solve();self.last=(n,s,e);e.deadline=time.perf_counter()+4
   mean=r['mean'];dist=[{'tricks':k,'percent':float(v)*100,'fraction':str(v)} for k,v in sorted(r['dist'].items(),reverse=True) if v]
   rows=[];contexts=[];wm=e.witness(None,max_depth=12);maxadvice=describe(wm,e,None);maxadvice['guide_target']=0
   for target in range(e.M,0,-1):
    p=r['curve'][target-1];vals={a:v[target] for a,v in r['root_rows'].items()}
    if not p or (p==1 and all(v==1 for v in vals.values()) and target<=natural_cash_guarantee(e.n,e.s)):continue
    if stale():raise Cancelled()
    w=wm if wm["tails"][target-1]==p else e.witness(target,max_depth=12);d=describe(w,e,target);d['target']=target;d['guide_target']=0 if w is wm else target;d['percent']=float(p)*100;d['fraction']=str(p);d['witness_mean']=float(w['mean']);d['alternative']=None
    # Prefer an alternative that is an actual different opening action and
    # has a complete certified optimal continuation for its stated probability.
    candidates=sorted(((v,a) for a,v in vals.items() if 0<v<p and p-v>=Fraction(3,100)),reverse=True)
    for value,action in candidates[:3]:
     altw=e.witness(target,first_action=action,max_depth=12);altd=describe(altw,e,target)
     if altd['title']!=d['title']:
      d['alternative']={'title':altd['title'],'continuation':altd['continuation'],'percent':float(value)*100,'complete':bool(altd['continuation'])};break
    rows.append(d)
    if 0<p<1:contexts.append((d,condition_context(w,e,target)))
   for row,context in contexts:attach_success_description(row,e,context)
   try:full_safety(e,r,rows)
   except (ComplexityLimit,AssertionError,ValueError,KeyError,StopIteration):pass
   out={'north':french(n),'south':french(s),'mean':float(mean),'mean_fraction':str(mean),'distribution':dist,'curve':[{'target':i+1,'percent':float(v)*100,'fraction':str(v)} for i,v in enumerate(r['curve'])],'rows':rows,'max_advice':maxadvice,'root_actions':{a:[str(x) for x in v] for a,v in r['root_rows'].items()},'runtime':round(time.perf_counter()-t,3),'exact':True}
   with self.connect() as c:
    c.execute('insert or replace into results values (?,?)',(key,json.dumps(out,ensure_ascii=False)))
    c.execute('delete from results where rowid in (select rowid from results order by rowid desc limit -1 offset 500)')
   return out
 def guide(self,n,s,target,observed,safety=False,warm=False):
  seconds=1.5 if warm else 60
  warm_deadline=time.perf_counter()+seconds
  def deadline():return warm_deadline if warm else time.perf_counter()+seconds
  ex,_=materialize(n,s);a,b,flip=canonical(*ex[0]);key=(a,b,target,True) if safety else (a,b,target)
  if not 0<=target<=max(len(a),len(b)):raise ValueError('Objectif inconnu.')
  if trivial_value(a,b) is not None:
   if safety:raise ValueError('Aucun maniement de sécurité distinct pour cette combinaison.')
   return rotated(trivial_guide(a,b,target,observed),flip)
  with self.guide_lock:
   item=self.guides.get(key)
   if not item:
    with self.lock:
     with self.connect() as c:
      maxproof=c.execute('select payload from results where key=?',(VERSION+'|joint|'+a+'|'+b+'|proof',)).fetchone() if target==0 else None
      targetproof=c.execute('select payload from results where key=?',(VERSION+'|targets|'+a+'|'+b+'|proofs',)).fetchone() if target else None
     masks=json.loads(targetproof[0]) if targetproof else {}
     if safety:
      security=None
      with self.connect() as c:
       for cache_key in (VERSION+'|targets|'+a+'|'+b,VERSION+'|targets|'+a+'|'+b+'|partial',VERSION+'|'+a+'|'+b):
        saved=c.execute('select payload from results where key=?',(cache_key,)).fetchone()
        if not saved:continue
        cached=json.loads(saved[0]);rr=cached if isinstance(cached,list) else cached.get('rows',cached.get('curve',[]))
        candidate=next((x.get('safety') for x in rr if x.get('target')==target and x.get('safety')),None)
        if candidate:security=candidate;break
      if not security or security.get('version')!=SAFETY_VERSION:raise ValueError('Recalculer la combinaison pour ouvrir le maniement de sécurité.')
      e=JointSolver(a,b,max_seconds=seconds,max_states=1000000)
      need=int(security['need']);g=security['guaranteed'];seat,r=security['lead']
      if not intrinsic_master_tricks(e.n,e.s,e.m)<g<target<=e.M or security.get('target')!=target or need<=0 or need&e.width!=need or ((need>>((g-1)*e.N))&e.all)!=e.all or (seat,r) not in [(ss,rr) for ss,rr,_ in e.decl_moves(e.root)]:raise ValueError('Preuve du maniement de sécurité invalide.')
      item=('safety',e,security)
     elif maxproof or str(target) in masks:
      e=JointSolver(a,b,max_seconds=seconds,max_states=1000000);need=int(maxproof[0]) if maxproof else int(masks[str(target)])<<((target-1)*e.N)
      item=('joint',e,need)
     else:
      e=self.last[2] if self.last and self.last[:2]==(a,b) else FrontierSolver(a,b,max_seconds=seconds,max_states=500000,max_frontier=40000,max_pairs=3000000)
      e.deadline=deadline();e.cancelled=None;e.solve()
      item=('frontier',e,None)
    if len(self.guides)>=3:self.guides.pop(next(iter(self.guides)))
    self.guides[key]=item
  mode,e,proof=item;st=e.root;hist=();pending=list(observed);won=0
  e.deadline=deadline();e.cancelled=None
  need=proof if mode=='joint' else int(proof['need']) if mode=='safety' else None
  if mode=='frontier':proof=e.witness(target or None,observed=observed)['policy']
  while True:
   if st[7]==0 and not(st[0]|st[1]):
    if pending:raise ValueError('La couleur est terminée.')
    return rotated({'history':[[seat,frcard(r)] for seat,r in hist],'finished':True,'won':won},flip)
   if st[7]==0 or (st[6]+st[7])%2==0:
    if mode in ('joint','safety'):
     # Security is an independently stored joint proof, including its
     # certified opening and optional first-round response. It therefore
     # never reuses a different guide merely because the target is equal.
     moves=e.witness_order(st)
     if mode=='safety' and not hist:moves=[x for x in moves if [x[0],x[1]]==proof['lead']]
     if mode=='safety' and len(hist)==2 and str(hist[1][1]) in proof.get('forced_replies',{}):
      reply=proof['forced_replies'][str(hist[1][1])]
      # A specific card in a rank-equivalent group is legal and satisfies
      # the same branch proof; use its actual rank, not the representative.
      moves=[(seat,reply,grp) for seat,r,grp in moves if reply in grp]
     for seat,r,_ in moves:
      ns,g=e.advance(st,seat,r);sub=need>>e.N if g else need
      if e.joint(ns,sub):break
     else:raise AssertionError('no witness')
    else:seat,r=proof[hist]
   else:
    seat=(st[6]+st[7])%4
    if not pending:
     legal=sorted({rr for p,rr,m in e.defender_moves(st,e.belief(*st[2:6])) if m},reverse=True)
     return rotated({'history':[[p,frcard(r)] for p,r in hist],'seat':seat,'finished':False,'won':won,'legal':[frcard(r) for r in legal]},flip)
    r=observed_rank(pending.pop(0))
    legal=next((m for p,rr,m in e.defender_moves(st,e.belief(*st[2:6])) if rr==r),0)
    if not legal:raise ValueError('Cette carte ne peut pas être jouée après les cartes déjà fournies.')
    if mode in ('joint','safety'):need&=legal*e.rep
   st,gain=e.advance(st,seat,r);won+=gain;hist+=((seat,r),)
   if mode in ('joint','safety') and gain:need>>=e.N

 def apply_interactive_safety(self,a,b,target,history,base,warm=False):
  # The interactive exercise is free play. A recommended two-threshold
  # certificate must not be confused with the unconstrained upper target.
  # Work in the existing certificate's canonical orientation and restrict
  # its masks to the very same public observations. No re-optimisation.
  a,b,flip=canonical(a,b);security=None
  for key in (VERSION+'|targets|'+a+'|'+b,VERSION+'|targets|'+a+'|'+b+'|partial',VERSION+'|'+a+'|'+b):
   with self.connect() as c:saved=c.execute('select payload from results where key=?',(key,)).fetchone()
   if not saved:continue
   cached=json.loads(saved[0]);rows=cached if isinstance(cached,list) else cached.get('rows',cached.get('curve',[]))
   security=next((x.get('safety') for x in rows if x.get('target')==target and x.get('safety')),None)
   if security:break
  def unknown():
   base['safety_status']='missing'
   if base['phase']=='declarer':
    for c in base['choices']:c['quality']='unknown';c['safety_reason']='unproved'
    base['complete']=True # absent proof is not an unfinished evaluation
   return base
  if not security or security.get('version')!=SAFETY_VERSION:return unknown()
  sessions=getattr(self,'interactive_safety',None)
  if sessions is None:self.interactive_safety=sessions={}
  key=(a,b,target,security.get('need'))
  try:
   e=sessions.get(key)
   if e is None or len(e.jc)>450000:
    e=JointSolver(a,b,max_seconds=5,max_states=500000)
    if len(sessions)>=2 and key not in sessions:sessions.pop(next(iter(sessions)))
    sessions[key]=e
   g=security['guaranteed'];need=int(security['need']);seat,r=security['lead']
   if not intrinsic_master_tricks(e.n,e.s,e.m)<g<target<=e.M or security.get('target')!=target or need<=0 or need&e.width!=need or ((need>>((g-1)*e.N))&e.all)!=e.all or (seat,r) not in [(ss,rr) for ss,rr,_ in e.decl_moves(e.root)]:return unknown()
  except (ValueError,TypeError,KeyError,ComplexityLimit):return unknown()
  e.deadline=perf_counter()+(0.8 if warm else 5);e.pairs=0
  st=e.root;won=0
  for seat,card in history:
   if flip:seat=(seat+2)%4
   r=observed_rank(card)
   if seat%2:
    legal=next((m for pp,rr,m in e.defender_moves(st,e.belief(*st[2:6])) if pp==seat and rr==r),0)
    if not legal:return unknown()
    need&=legal*e.rep
   st,gain=e.advance(st,seat,r);won+=gain
   if gain:need>>=e.N
  belief=e.belief(*st[2:6]);base['safety_guaranteed']=g
  def feasible(state,mask):
   try:e.check_budget();return e.joint(state,mask)
   except ComplexityLimit:return None
  lower=belief<<((g-won-1)*e.N) if g>won else 0
  keep=feasible(st,lower)
  base['safety_status']='achieved' if won>=g else 'lost' if keep is False else 'unknown' if keep is None else 'available'
  if base['phase']!='declarer':return base
  if keep is False or won>=g:
   # The lower guarantee is irretrievably lost or already banked. The
   # ordinary colours now describe ONLY the selected upper objective.
   for c in base['choices']:c['safety_reason']='target-only'
   return base
  joint=feasible(st,need)
  required=None
  if joint is True:
   mask=(need>>((target-won-1)*e.N))&belief if target>won else belief
   required=Fraction(e.weight(mask),e.weight(belief));base['safety_required_fraction']=str(required)
  if joint is False and keep is True and won<g:base['safety_status']='alternate'
  complete=keep is not None and joint is not None
  for c in base['choices']:
   seat=(c['seat']+2)%4 if flip else c['seat'];r=observed_rank(c['card'])
   ns,gain=e.advance(st,seat,r)
   # A successful joint check proves this particular stored winning mask.
   # Failure is NOT evidence that every equally optimal mask fails.
   safe=feasible(ns,need>>e.N if gain else need) if joint is not False else False
   if safe is True:
    c['quality']='optimal';c['safety_reason']='certified'
   else:
    enough=feasible(ns,lower>>e.N if gain else lower)
    if enough is False:
     c['quality']='worse';c['safety_reason']='loses-guarantee'
    elif required is not None and c.get('fraction') is not None and Fraction(c['fraction'])<required:
     # Even the unrestricted optimal continuation after this card falls
     # below the conditional probability of an already feasible witness.
     c['quality']='worse';c['safety_reason']='loses-target'
    else:
     c['quality']='unknown';c['safety_reason']='unproved'
     if enough is None or safe is None:complete=False
  base['complete']=complete
  return base

 def playguide(self,n,s,target,history,warm=False,safety=False,vacancies=None):
  # Interactive decisions use the exact public-state frontier, not a single
  # preselected witness or double-dummy result. No defender allocation is
  # sampled or revealed. New transient cache is independent of saved results.
  examples,_=materialize(n,s);a,b=examples[0]
  key=(a,b) if vacancies is None else (a,b,tuple(vacancies))
  sessions=getattr(self,'interactive',None)
  if sessions is None:self.interactive=sessions={}
  e=sessions.get(key)
  if e is None or len(e.tc)>550000 or len(e.cache)>350000:
   e=TargetSolver(a,b,max_states=600000,max_frontier=40000,max_pairs=3000000,max_seconds=8) if vacancies is None else VacantTargetSolver(a,b,vacancies=vacancies,max_states=600000,max_frontier=40000,max_pairs=3000000,max_seconds=8)
   if len(sessions)>=2 and key not in sessions:sessions.pop(next(iter(sessions)))
   sessions[key]=e
  if not 0<=target<=e.M:raise ValueError('Objectif inconnu.')
  e.deadline=perf_counter()+(1.5 if warm else 8);e.pairs=0
  st=e.root;hist=[];won=0
  def public_moves(state):
   belief=e.belief(*state[2:6]);pos=state[7];lead=state[6]
   if pos==0 and not(state[0]|state[1]):return []
   if pos==0 or (lead+pos)%2==0:
    return [(seat,r,grp,belief) for seat,r,grp in e.decl_moves(state)]
   return [(seat,r,(r,),mask) for seat,r,mask in e.defender_moves(state,belief)]
  for seat,card in history:
   r=observed_rank(card)
   legal=next((x for x in public_moves(st) if x[0]==seat and r in x[2]),None)
   if legal is None:raise ValueError('Cette carte ne peut pas être jouée après les cartes déjà fournies.')
   st,gain=e.advance(st,seat,r);won+=gain;hist.append((seat,r))
  belief=e.belief(*st[2:6]);den=e.weight(belief)
  if not den:raise ValueError('Observations incompatibles.')
  # Unknown unplayed card is shown wherever at least one compatible public
  # world permits it. Explicitly played cards are absent on BOTH sides here;
  # the UI separately grays them in their observed holding.
  outside=e.m&~(st[2]|st[3])
  possible={str(seat):[frcard(r) for r in sorted(rankbits(outside),reverse=True) if belief&owners[r]]
            for seat,owners in ((1,e.ecards),(3,e.owner))}
  moves=public_moves(st)
  base={'interactive':True,'history':[[seat,frcard(r)] for seat,r in hist],
        'won':won,'finished':not moves,'possible':possible,'choices':[],
        'voids':[seat for seat in (1,3) if st[5 if seat==1 else 4]],
        'objective_status':'achieved' if target and won>=target else 'impossible' if target and (not moves or target-won>max(st[0].bit_count(),st[1].bit_count())+bool(st[7])) else 'unknown',
        'phase':'finished' if not moves else 'declarer' if st[7]==0 or (st[6]+st[7])%2==0 else 'defender',
        'seat':None if not moves or st[7]==0 else (st[6]+st[7])%4}
  if not moves:return self.apply_interactive_safety(a,b,target,history,base,warm) if safety else base
  if base['phase']=='defender':
   base['choices']=[{'seat':seat,'card':frcard(r)} for seat,r,_,_ in moves]
   # Current probability before the defender chooses a card; use the same
   # exact public frontier and a small optional budget. Never delay a move
   # waiting for a hard extra solve, and never report a partial value.
   if target:
    if base['objective_status'] in ('achieved','impossible'):
     base['best_fraction']='1' if won>=target else '0'
    else:
     try:
      e.deadline=min(e.deadline,perf_counter()+0.20);e.check_budget()
      best=max(map(e.weight,e.tf(st,target-won)))
      base['best_fraction']=str(Fraction(best,den))
     except ComplexityLimit:pass
   return self.apply_interactive_safety(a,b,target,history,base,warm) if safety else base
  need=target-won
  values=[]
  for seat,r,grp,_ in moves:
   value=None
   try:
    if target and need<=0:value=den
    else:
     e.check_budget()
     ns,gain=e.advance(st,seat,r)
     if target:value=max(map(e.weight,e.tf(ns,need-gain)))
     else:value=max(map(e.score,e.frontier(ns)))+den*gain
   except ComplexityLimit:pass
   values.append((seat,grp,value))
  known=[v for _,_,v in values if v is not None];best=max(known) if known else None
  complete=len(known)==len(values)
  if target and best==den:complete=True # no branch can exceed 100 percent
  base['complete']=all(v is not None for _,_,v in values)
  base['best_fraction']=str(Fraction(best,den)) if best is not None and complete else None
  if target and base['objective_status']!='achieved' and complete:
   base['objective_status']='impossible' if best==0 else 'possible'
  for seat,grp,v in values:
   quality='unknown' if v is None or (v==best and not complete) else 'optimal' if v==best else 'worse'
   for r in grp:
    base['choices'].append({'seat':seat,'card':frcard(r),'quality':quality,
      'fraction':None if v is None else str(Fraction(v,den))})
  return self.apply_interactive_safety(a,b,target,history,base,warm) if safety else base

 def scan_objectives(self,n,s,stale=lambda:False,quick=False,progress=lambda x:None):
  # Only the requested target probabilities, never a potentially expensive
  # joint mean/continuation. Group EXACT rank-isomorphic realizations before
  # solving. All results are probabilities; no guide/card identity is reused.
  budget=1.8 if quick else 75;ex,_=materialize(n,s);start=time.perf_counter();total=len(ex);M=max(len(ex[0][0]),len(ex[0][1]));groups={};order=[]
  def merge(curve,new):
   for i,x in enumerate(new):
    if x is None:continue
    if curve[i] is not None and abs(curve[i]-x)>1e-9:return False
    curve[i]=x
   return True
  for aa,bb in ex:
   if stale():raise Cancelled()
   a,b,_=canonical(aa,bb);sig=comparison_rank_signature(a,b);order.append(sig)
   if sig not in groups:
    key=VERSION+'|scan-ranks-v1|'+repr(sig)
    with self.connect() as c:row=c.execute('select payload from results where key=?',(key,)).fetchone()
    saved=json.loads(row[0]) if row else {'curve':[None]*M,'mean':None}
    if isinstance(saved,list):saved={'curve':saved,'mean':None}
    proof=rank_proof_curve(sig,M)
    if proof is not None:
     if not merge(saved['curve'],proof):return self.scan(n,s,stale,quick)
    groups[sig]={'pair':(a,b),'curve':saved['curve'],'mean':saved.get('mean'),'seen':bool(row) or proof is not None,'key':key,'count':0}
   g=groups[sig];g['count']+=1
   direct=trivial_result(a,b)
   if direct is not None:cur=[r['percent'] for r in direct['curve']];mean=direct['mean']
   else:
    with self.connect() as c:
     full=c.execute('select payload from results where key=?',(VERSION+'|'+a+'|'+b,)).fetchone()
     targets=c.execute('select payload from results where key=?',(VERSION+'|targets|'+a+'|'+b+'|partial',)).fetchone()
     row=c.execute('select payload from results where key=?',(VERSION+'|scan|'+a+'|'+b,)).fetchone()
    cur=[None]*M;mean=None
    if row:stored=json.loads(row[0]);cur=stored['curve'];mean=stored.get('mean')
    if full:
     stored=json.loads(full[0]);mean=stored.get('mean',mean)
     if not merge(cur,[x['percent'] for x in stored['curve']]):return self.scan(n,s,stale,quick)
    if targets:
     tcurve=[None]*M
     for r in json.loads(targets[0]):tcurve[r['target']-1]=r['percent']
     if not merge(cur,tcurve):return self.scan(n,s,stale,quick)
   if not merge(g['curve'],cur):return self.scan(n,s,stale,quick)
   if mean is not None:
    if g['mean'] is not None and abs(g['mean']-mean)>1e-9:return self.scan(n,s,stale,quick)
    g['mean']=mean
   if any(x is not None for x in cur):g['seen']=True
  pending=[g for g in groups.values() if any(x is None for x in g['curve'])]
  pending.sort(key=lambda g:g['seen'])
  duration=0.;last=start
  def emit():
   progress({'kind':'scan','tested':sum(g['count'] for g in groups.values() if g['seen']),'total':total,
             'groups_done':sum(all(v is not None for v in g['curve']) for g in groups.values()),'groups':len(groups)})
  for g in pending:
   if stale():raise Cancelled()
   if time.perf_counter()-start>budget:break
   a,b=g['pair'];curve=g['curve'];g['seen']=True
   # With few missing cards a short frontier pass often solves all targets
   # together. Seven-card and smaller cases skip the expensive mean frontier.
   if len(a)+len(b)>=8:
    try:
     solver=EarlyFrontierSolver(a,b,max_seconds=min(.5,max(.05,budget-(time.perf_counter()-start))),max_frontier=2500,max_states=350000,cancelled=stale)
     q=solver.solve()
     if not merge(curve,[float(v)*100 for v in q['curve']]):return self.scan(n,s,stale,quick)
     mean=float(q['mean'])
     if g['mean'] is not None and abs(g['mean']-mean)>1e-9:return self.scan(n,s,stale,quick)
     g['mean']=mean
    except ComplexityLimit:pass
   solver=None
   for idx in range(M-1,-1,-1):
    if curve[idx] is not None:continue
    if any(v==100 for v in curve[idx+1:]):curve[idx]=100.;continue
    if any(v==0 for v in curve[:idx]):curve[idx]=0.;continue
    if time.perf_counter()-start>budget:break
    try:
     if solver is None:solver=JointSolver(a,b,max_seconds=2,max_states=350000,cancelled=stale)
     solver.deadline=time.perf_counter()+min(2,max(.05,budget-(time.perf_counter()-start)))
     solver.fc.clear();solver.jc.clear()
     m=solver.optimize(idx+1);curve[idx]=100*solver.weight(m)/solver.denom
    except ComplexityLimit:pass
   # Certified monotonicity: lower targets of a certain success are also
   # certain; higher targets of an impossible success are also impossible.
   for i,v in enumerate(curve):
    if v==100:
     for k in range(i):curve[k]=100.
    elif v==0:
     for k in range(i+1,M):curve[k]=0.
   with self.connect() as c:c.execute('insert or replace into results values (?,?)',(g['key'],json.dumps({'curve':curve,'mean':g['mean']})))
   if time.perf_counter()-last>.5:emit();last=time.perf_counter()
  emit()
  records=[groups[sig]['curve'] for sig in order if groups[sig]['seen']]
  curves=[[r[i] for r in records if r[i] is not None] for i in range(M)]
  examples=[]
  for i,values in enumerate(curves):
   if not values:examples.append(None);continue
   ends=[]
   for value in (min(values),max(values)):
    a,b=next(hands for sig,hands in zip(order,ex) if groups[sig]['seen'] and groups[sig]['curve'][i]==value)
    ends.append([french(a) or '-',french(b) or '-'])
   examples.append(ends)
  # Conditional bounds are certified independently for each objective.
  # A different incomplete objective must not hide an exact rank effect;
  # never give such a conditional interval for an incomplete objective.
  exact_variable=[i for i,values in enumerate(curves) if len(values)==total and min(values)!=max(values)]
  effects=[]
  if exact_variable:
   for rank in LOW:
    rank_rows=[]
    for i in exact_variable:
     buckets=[[],[],[]]
     for (a,b),sig in zip(ex,order):
      owner=0 if rank in a else 1 if rank in b else 2
      buckets[owner].append(groups[sig]['curve'][i])
     bounds=[{'range':[min(v),max(v)],'count':len(v)} if v else None for v in buckets]
     present=[tuple(v['range']) for v in bounds if v]
     if len(set(present))>1:rank_rows.append({'target':i+1,'locations':bounds})
    if rank_rows:effects.append({'rank':rank,'targets':rank_rows})
  means=[groups[sig]['mean'] for sig in order if groups[sig]['mean'] is not None]
  return {'tested':len(records),'total':total,'complete':len(means)==total and all(len(v)==total for v in curves),'mean':[min(means),max(means)] if means else None,'mean_count':len(means),
          'curve':[[min(v),max(v)] if v else None for v in curves],'curve_counts':[len(v) for v in curves],
          'curve_examples':examples,'invariant':False,'equivalence_groups':len(groups),'rank_effects':effects}
 def scan(self,n,s,stale=lambda:False,quick=False):
  budget=1.8 if quick else 75;ex,generic=materialize(n,s);start=time.perf_counter();total=len(ex);M=max(len(ex[0][0]),len(ex[0][1]))
  # Gather EVERY cached realization before spending any calculation time.
  # A retry reaches untouched holdings first, then incomplete ones. Rotation
  # equivalents share a calculation without changing the displayed counts.
  entries={};order=[];seen=set();pending=[]
  for aa,bb in ex:
   if stale():raise Cancelled()
   a,b,_=canonical(aa,bb);pair=(a,b);order.append(pair)
   if pair in entries:continue
   key=VERSION+'|scan|'+a+'|'+b
   direct=trivial_result(a,b)
   if direct is not None:
    entries[pair]={'mean':direct['mean'],'curve':[x['percent'] for x in direct['curve']],'dist':direct['distribution']};seen.add(pair);continue
   with self.connect() as c:
    row=c.execute('select payload from results where key=?',(key,)).fetchone()
    full=c.execute('select payload from results where key=?',(VERSION+'|'+a+'|'+b,)).fetchone()
    targets=c.execute('select payload from results where key=?',(VERSION+'|targets|'+a+'|'+b+'|partial',)).fetchone()
    joint=c.execute('select payload from results where key=?',(VERSION+'|joint|'+a+'|'+b,)).fetchone()
   r=json.loads(row[0]) if row else {'mean':None,'curve':[None]*M,'dist':None}
   if full:
    q=json.loads(full[0]);r={'mean':q['mean'],'curve':[x['percent'] for x in q['curve']],'dist':q['distribution']}
   if targets:
    for x in json.loads(targets[0]):
     # An unresolved target must never erase a previously proved result.
     if x['percent'] is not None and r['curve'][x['target']-1] is None:r['curve'][x['target']-1]=x['percent']
   if joint and r['mean'] is None:
    q=json.loads(joint[0]);r['mean']=q['mean'];r['dist']=q['distribution']
   entries[pair]=r
   if row or full or targets or joint:seen.add(pair)
   if r['mean'] is None or any(x is None for x in r['curve']):pending.append(pair)
  # When a previous attempt consumed the whole budget, start with the
  # unseen realizations instead of repeatedly getting stuck on its prefix.
  pending.sort(key=lambda pair:pair in seen)
  for a,b in pending:
   if stale():raise Cancelled()
   if time.perf_counter()-start>budget:break
   pair=(a,b);r=entries[pair];key=VERSION+'|scan|'+a+'|'+b
   try:
    e=EarlyFrontierSolver(a,b,max_seconds=min(2,max(.05,budget-(time.perf_counter()-start))),max_frontier=2500,max_states=350000,cancelled=stale);q=e.solve();r={'mean':float(q['mean']),'curve':[float(v)*100 for v in q['curve']],'dist':[{'tricks':k,'percent':float(v)*100} for k,v in sorted(q['dist'].items(),reverse=True) if v]}
   except ComplexityLimit:
    for t in range(M,0,-1):
     if r['curve'][t-1] is not None or time.perf_counter()-start>budget:continue
     try:
      e=JointSolver(a,b,max_seconds=min(2,max(.05,budget-(time.perf_counter()-start))),max_states=350000,cancelled=stale);m=e.optimize(t);r['curve'][t-1]=100*e.weight(m)/e.denom
     except ComplexityLimit:pass
    if r['mean'] is None and time.perf_counter()-start<budget-5:
     try:
      e=JointSolver(a,b,max_seconds=4,max_states=350000,cancelled=stale);v=e.max_joint();tails=e.fractions(v);r['mean']=e.score(v)/e.denom;r['dist']=[{'tricks':i,'percent':float((tails[i-1] if i else 1)-(tails[i] if i<len(tails) else 0))*100} for i in range(len(tails),-1,-1) if (tails[i-1] if i else 1)!=(tails[i] if i<len(tails) else 0)]
     except ComplexityLimit:pass
   entries[pair]=r;seen.add(pair)
   with self.connect() as c:c.execute('insert or replace into results values (?,?)',(key,json.dumps(r)))
  records=[entries[pair] for pair in order if pair in seen]
  means=[x['mean'] for x in records if x['mean'] is not None];curves=[[x['curve'][i] for x in records if x['curve'][i] is not None] for i in range(M)];all_done=len(records)==total and len(means)==total and all(len(x)==total for x in curves)
  dist=[tuple((h['tricks'],round(h['percent'],9)) for h in x['dist']) for x in records if x.get('dist') is not None]
  def bounds(xs):return [min(xs),max(xs)] if xs else None
  # Return concrete witness holdings for the observed extrema. Use the
  # original input orientation rather than canonical rotation.
  examples=[]
  for i,values in enumerate(curves):
   if not values:examples.append(None);continue
   lo,hi=min(values),max(values);ends=[]
   for value in (lo,hi):
    a,b=next(hands for pair,hands in zip(order,ex) if pair in seen and entries[pair]['curve'][i]==value)
    ends.append([french(a) or '-',french(b) or '-'])
   examples.append(ends)
  return {'tested':len(records),'total':total,'complete':all_done,'mean':bounds(means),'mean_count':len(means),'curve':[bounds(x) for x in curves],'curve_counts':[len(x) for x in curves],'curve_examples':examples,'invariant':all_done and len(dist)==total and len(set(means))==1 and all(len(set(c))==1 for c in curves) and len(set(dist))==1}
 def fast_targets(self,a,b,stale,progress=lambda x:None,seconds=6,states=500000):
  if stale():raise Cancelled()
  direct=trivial_result(a,b)
  if direct is not None:return {'partial':True,'curve':direct['curve'],'north':french(a),'south':french(b),'exact':True}
  key=VERSION+'|targets|'+a+'|'+b
  with self.connect() as c:row=c.execute('select payload from results where key=?',(key,)).fetchone()
  if row:return self.enrich_cached_teaching(a,b,json.loads(row[0]),stale)
  e=JointSolver(a,b,max_seconds=seconds+2,max_states=states,cancelled=stale);out=[];contexts={}
  with self.connect() as c:
   previous=c.execute('select payload from results where key=?',(key+'|partial',)).fetchone()
   masks_row=c.execute('select payload from results where key=?',(key+'|proofs',)).fetchone()
   cores_row=c.execute('select payload from results where key=?',(key+'|cores',)).fetchone()
  if cores_row:e.target_cores={int(t):[int(m) for m in cs] for t,cs in json.loads(cores_row[0]).items()}
  masks=json.loads(masks_row[0]) if masks_row else {}
  proven={x['target']:x for x in json.loads(previous[0]) if x['percent'] is not None} if previous else {}
  progress({'north':french(a),'south':french(b),'curve':[]})
  for t in range(e.M,0,-1):
   if stale():raise Cancelled()
   if t in proven:
    out.append(proven[t]);progress({'north':french(a),'south':french(b),'curve':list(out)});continue
   e.deadline=time.perf_counter()+(min(seconds,2) if e.N==64 else seconds);e.fc.clear();e.jc.clear()
   try:
    try:m=e.optimize(t)
    except ComplexityLimit:
     if stale():raise Cancelled()
     if e.N==64:
      # Existing quick policy first; split only after its bounded attempt.
      alternative=JointSolver(a,b,max_seconds=min(10,max(3,seconds)),max_states=max(states,700000),cancelled=stale)
      m=alternative.optimize_split(t)
      e.deadline=time.perf_counter()+seconds
     elif e.N==256 and len(e.target_cores.get(t,[]))>=100 and any(c.bit_count()>2 for c in e.target_cores[t]):
      # A dense mixed-cover proof is already progressing. Continue only
      # this objective, with the verified constraints and same exact bound.
      e.deadline=time.perf_counter()+60
      if len(e.fc)>e.limit_states*.8:e.fc.clear();e.jc.clear()
      m=e.optimize(t);e.deadline=time.perf_counter()+seconds
     else:raise
    masks[str(t)]=str(m);row={'target':t,'percent':100*e.weight(m)/e.denom,'fraction':str(Fraction(e.weight(m),e.denom))};out.append(row)
    if m and (row['percent']<100 or t>natural_cash_guarantee(e.n,e.s)):
     try:
      w=e.witness_joint(m<<((t-1)*e.N),max_depth=12,prefer_short_master=True);contexts[t]=condition_context(w,e,t);d=describe_joint(w,e,t);row['advice']=d['title'];row['continuation']=d['continuation'];row['detail_title']=d['detail_title'];row['detail_continuation']=d['detail_continuation'];row['first_replies']=d['first_replies'];row['suites']=d['suites'];row['teaching']=d.get('teaching')
      if valid_witness_first_action(d.get('first_action')):row['witness_first_action']=d['first_action']
     except ComplexityLimit:pass
   except ComplexityLimit:out.append({'target':t,'percent':None})
   with self.connect() as c:c.execute('insert or replace into results values (?,?)',(key+'|cores',json.dumps({str(k):[str(m) for m in cs[-2000:]] for k,cs in e.target_cores.items()})))
   progress({'north':french(a),'south':french(b),'curve':list(out)})
   if out[-1]['percent'] is not None:
    proven[t]=out[-1]
    with self.connect() as c:
     c.execute('insert or replace into results values (?,?)',(key+'|partial',json.dumps(list(proven.values()))))
     c.execute('insert or replace into results values (?,?)',(key+'|proofs',json.dumps(masks)))
  for row in out:
   t=row['target'];m=masks.get(str(t))
   if row.get('percent') is None or not 0<row['percent']<100 or row.get('success_conditions') or m is None:continue
   try:
    mask=int(m)
    if 0<=mask<=e.all and str(Fraction(e.weight(mask),e.denom))==row.get('fraction'):
     attach_success_description(row,e,contexts.get(t) or (mask,3,False,-1))
   except (ValueError,TypeError):pass
  try:partial_safety(a,b,out,masks,stale)
  except (ComplexityLimit,AssertionError,ValueError,KeyError,StopIteration):pass
  if proven:
   with self.connect() as c:c.execute('insert or replace into results values (?,?)',(key+'|partial',json.dumps(list(proven.values()))))
  ans={'partial':True,'curve':out,'north':french(a),'south':french(b),'exact':True}
  if all(x['percent'] is not None for x in out):
   with self.connect() as c:
    c.execute('insert or replace into results values (?,?)',(key,json.dumps(ans)))
    c.execute('delete from results where rowid in (select rowid from results order by rowid desc limit -1 offset 500)')
  return ans
 def vacancy_result(self,n,s,target,vacancies,stale=lambda:False):
  # Conditional analysis is opt-in and separate from the ordinary result.
  a,b=materialize(n,s)[0][0];w,e=vacancies
  key=(a,b,target,w,e);memo=getattr(self,'vacancy_results',None)
  if memo is None:self.vacancy_results=memo={}
  if key in memo:return memo[key]
  deadline=perf_counter()+34
  solver=VacantTargetSolver(a,b,vacancies=vacancies,max_seconds=8,max_states=450000,max_frontier=16000,max_pairs=3500000,cancelled=stale)
  if not 1<=target<=solver.M:raise ValueError('Objectif inconnu.')
  rows={};mask=None
  try:
   solver.deadline=min(deadline,perf_counter()+7)
   mask=max(solver.tf(solver.root,target),key=lambda q:(solver.weight(q),q))
  except ComplexityLimit:
   if stale():raise Cancelled()
   solver=VacantJointSolver(a,b,vacancies=vacancies,max_seconds=1,max_states=500000,cancelled=stale)
   solver.deadline=min(deadline,perf_counter()+12)
   mask=solver.optimize(target)
  D=solver.denom;p=Fraction(solver.weight(mask),D);support=solver.admissible
  if mask&~support:raise AssertionError('Preuve hors des places vacantes.')
  # Recover an exact feasible departure even if the remaining table times out.
  witness=VacantJointSolver(a,b,vacancies=vacancies,max_seconds=1,max_states=500000,cancelled=stale)
  witness.deadline=min(deadline,perf_counter()+4)
  need=mask<<((target-1)*witness.N);best_action=None
  for seat,r,grp in witness.decl_moves(witness.root):
   ns,g=witness.advance(witness.root,seat,r);assert not g
   try:
    if witness.joint(ns,need):
     best_action=safety_action(seat,r)
     for rr in grp:rows[safety_action(seat,rr)]=str(p)
     break
   except ComplexityLimit:break
  # Prove the other exact departures independently of the already proved optimum.
  te=solver if isinstance(solver,VacantTargetSolver) else VacantTargetSolver(a,b,vacancies=vacancies,max_seconds=1,max_states=450000,max_frontier=16000,max_pairs=3500000,cancelled=stale)
  moves=list(te.decl_moves(te.root))
  for i,(seat,r,grp) in enumerate(moves):
   label=safety_action(seat,r)
   if label in rows:continue
   if stale():raise Cancelled()
   if perf_counter()>=deadline:break
   te.deadline=min(deadline,perf_counter()+max(.20,(deadline-perf_counter())/(len(moves)-i)))
   try:
    f=Fraction(max(map(te.weight,te.tbranch(te.root,seat,r,target))),D)
    if f>p:raise AssertionError('Départ supérieur au meilleur résultat.')
    for rr in grp:rows[safety_action(seat,rr)]=str(f)
    if f==p and best_action is None:best_action=label
   except ComplexityLimit:continue
  out={'exact':True,'target':target,'vacancies':[w,e],'north':french(a),'south':french(b),'fraction':str(p),'percent':float(p)*100,'possible_layouts':support.bit_count(),
       'rows':[{'action':safety_action(seat,rr),'fraction':rows.get(safety_action(seat,rr))} for seat,r,grp in moves for rr in grp],'best_action':best_action}
  # Cache only fully evaluated comparisons; incomplete results remain retryable.
  if all(r['fraction'] is not None for r in out['rows']):
   if len(memo)>=16:memo.pop(next(iter(memo)))
   memo[key]=out
  return out

 def compare_lines(self,n,s,target,actions,stale=lambda:False):
  # One certified optimal continuation for each specified departure; fixed
  # public-policy masks, not independent double-dummy success per layout.
  a,b,flip=canonical(*materialize(n,s)[0][0]); base=TargetSolver(a,b,max_seconds=1)
  if not 1<=target<=base.M:raise ValueError('Objectif inconnu.')
  if len(actions)!=2 or actions[0]==actions[1]:raise ValueError('Choisir deux départs différents.')
  canonical_actions=[flip_action(x) if flip else x for x in actions]
  memo=getattr(self,'_line_masks',None)
  if memo is None:self._line_masks=memo={}
  masks=[]
  for action in canonical_actions:
   if not re.fullmatch(r'[NS]:[23456789TJQKA]',action):raise ValueError('Départ inconnu.')
   seat=0 if action[0]=='N' else 2;r=RANKS.index(action[2]);hand=base.n if seat==0 else base.s
   if not hand&(1<<r):raise ValueError('Départ absent de la main.')
   key=(a,b,target,action)
   if key not in memo:
    deadline=perf_counter()+18
    solver=TargetSolver(a,b,max_seconds=10,max_states=450000,max_frontier=16000,max_pairs=3500000,cancelled=stale)
    child,gain=solver.advance(solver.root,seat,r);assert gain==0
    try:
     solver.deadline=min(deadline,perf_counter()+9)
     frontier=solver.tf(child,target)
     mask=max(frontier,key=lambda m:(solver.weight(m),m))
    except ComplexityLimit:
     if stale():raise Cancelled()
     solver=FeasibleSolver(a,b,max_seconds=1,max_states=500000,cancelled=stale)
     child,gain=solver.advance(solver.root,seat,r);assert gain==0
     solver.root=child;solver.deadline=deadline
     mask=solver.optimize(target)
    if stale():raise Cancelled()
    verify=FeasibleSolver(a,b,max_seconds=1,max_states=500000,cancelled=stale)
    vc,gain=verify.advance(verify.root,seat,r);assert gain==0
    verify.deadline=deadline
    if not 0<=mask<=base.all or not verify.feasible(vc,target,mask):raise ValueError('Témoin non vérifié.')
    if len(memo)>=32:memo.pop(next(iter(memo)))
    memo[key]=mask
   masks.append(memo[key])
  x,y=masks
  part=[x&y,x&~y,y&~x,base.all&~(x|y)]
  categories=[]
  for i,mask in enumerate(part):
   groups={}
   for world in rankbits(mask):
    w=[r for k,r in enumerate(base.mr) if world&(1<<k)]
    e=[r for k,r in enumerate(base.mr) if not world&(1<<k)]
    if flip:w,e=e,w
    k=(len(w),len(e));g=groups.setdefault(k,{'west':k[0],'east':k[1],'count':0,'weight':0,'layouts':[]});g['count']+=1;g['weight']+=base.weights[world]
    if i in (1,2):g['layouts'].append([' '.join(frcard(r) for r in reversed(w)) or '–',' '.join(frcard(r) for r in reversed(e)) or '–'])
   for g in groups.values():g['fraction']=str(Fraction(g.pop('weight'),base.denom))
   categories.append({'count':mask.bit_count(),'fraction':str(Fraction(base.weight(mask),base.denom)),'groups':[groups[k] for k in sorted(groups)]})
  assert sum(Fraction(c['fraction']) for c in categories)==1
  return {'exact':True,'target':target,'actions':actions,'fractions':[str(Fraction(base.weight(m),base.denom)) for m in masks],'categories':categories}

 def departure_result(self,n,s,targets,stale,progress=lambda x:None):
  # Optional advanced comparison. Each cell comes from an independently
  # completed exact branch; a timed-out branch is not a bound or a zero.
  a,b,flip=canonical(*materialize(n,s)[0][0])
  key=VERSION+'|'+a+'|'+b
  cachekey=VERSION+'|departures-v1|'+a+'|'+b
  direct=trivial_result(a,b)
  with self.connect() as c:
   full=c.execute('select payload from results where key=?',(key,)).fetchone()
   saved=c.execute('select payload from results where key=?',(cachekey,)).fetchone()
   seeded=c.execute('select payload from results where key=?',(VERSION+'|targets|'+a+'|'+b,)).fetchone()
  known=direct or (json.loads(full[0]) if full else {})
  if known.get('root_actions'):
   return rotated({'root_actions':known['root_actions'],'exact':True},flip)
  deadline=perf_counter()+42
  e=FrontierSolver(a,b,max_seconds=8,max_states=500000,max_frontier=12000,max_pairs=5000000,cancelled=stale)
  moves=list(e.decl_moves(e.root));M=e.M;D=e.denom
  targets=sorted(set(t for t in targets if 1<=t<=M))
  prev=json.loads(saved[0]) if saved else {}
  if seeded:
   cached=json.loads(seeded[0]);fast=cached.get('root_actions',{}) if cached.get('hybrid_seed') else {}
   for action,values in fast.items():
    existing=prev.get(action,[None]*(M+1))
    if len(existing)!=M+1:existing=[None]*(M+1)
    prev[action]=[old if old is not None else new for old,new in zip(existing,values)]
  rows={}
  for seat,r,group in moves:
   k=[('N' if seat==0 else 'S')+':'+RANKS[rr] for rr in group]
   old=prev.get(k[0],[])
   row=list(old) if len(old)==M+1 else [None]*(M+1)
   for label in k:rows[label]=row
  # Publish only cells whose exact computations have finished. The progress
  # callback persists the additive cache, so cancellation can be resumed.
  def publish():
   with self.connect() as c:c.execute('insert or replace into results values (?,?)',(cachekey,json.dumps(rows)))
   progress(rotated({'root_actions':rows,'exact':True},flip))
  publish()
  # Continue previously unfinished cells, never recalculate a complete row.
  for move_index,(seat,r,group) in enumerate(moves):
   if stale():raise Cancelled()
   if perf_counter()>=deadline:break
   k=('N' if seat==0 else 'S')+':'+RANKS[group[0]];row=rows[k]
   if all(row[t] is not None for t in [0,*targets]):continue
   # Share the total time across openings; a single difficult first
   # lead must not starve all later leads, including on a retry.
   group_deadline=min(deadline,perf_counter()+max(.25,(deadline-perf_counter())/(len(moves)-move_index)))
   slice_seconds=max(.2,(group_deadline-perf_counter())*.65)
   e.deadline=min(group_deadline,perf_counter()+slice_seconds)
   try:
    f=e.branch(e.root,seat,r)
    values=[str(Fraction(e.metric(f),D))]+[str(Fraction(e.metric(f,t),D)) for t in range(1,M+1)]
    row[:]=values
    publish()
    continue
   except ComplexityLimit:
    # Failed joint frontier does not invalidate already proved cells.
    e=FrontierSolver(a,b,max_seconds=8,max_states=500000,max_frontier=12000,max_pairs=5000000,cancelled=stale)
   # A single-threshold frontier can be much smaller than the joint
   # frontier. It yields the true optimum conditional on this first move.
   te=TargetSolver(a,b,max_seconds=3,max_states=400000,max_frontier=12000,max_pairs=3000000,cancelled=stale)
   for t in targets:
    if row[t] is not None:continue
    if perf_counter()>=group_deadline:break
    # The feasibility optimiser is often quicker for 5-card holdings;
    # optimise from the fixed public child, not from an unrestricted root.
    fe=FeasibleSolver(a,b,max_seconds=1,max_states=500000,cancelled=stale)
    child,gain=fe.advance(fe.root,seat,r);assert not gain
    fe.root=child;fe.deadline=min(group_deadline,perf_counter()+2)
    try:row[t]=str(Fraction(fe.weight(fe.optimize(t)),D))
    except ComplexityLimit:
     if perf_counter()>=group_deadline:break
     te.deadline=min(group_deadline,perf_counter()+2)
     try:row[t]=str(Fraction(max(map(te.weight,te.tbranch(te.root,seat,r,t))),D))
     except ComplexityLimit:continue
   # If time remains, solve the mean at the fixed initial card's
   # public child directly using the exact joint feasibility optimiser.
   # The first move is fixed, no immediate trick has yet been won.
   if row[0] is None and perf_counter()<group_deadline:
    je=JointSolver(a,b,max_seconds=1,max_states=500000,cancelled=stale)
    child,gain=je.advance(je.root,seat,r);assert not gain
    je.root=child;je.deadline=group_deadline
    try:row[0]=str(Fraction(je.score(je.max_joint()),D))
    except ComplexityLimit:pass
   publish()
  # A separate optional cache is additive; main exact probabilities,
  # witnesses and old recent entries are not rewritten.
  with self.connect() as c:c.execute('insert or replace into results values (?,?)',(cachekey,json.dumps(rows)))
  return rotated({'root_actions':rows,'exact':True},flip)
 def joint_max_result(self,a,b,stale):
  a,b,_=canonical(a,b)
  if stale():raise Cancelled()
  direct=trivial_result(a,b)
  if direct is not None:
   d=direct['max_advice'];return {'mean':direct['mean'],'distribution':direct['distribution'],'advice':d['title'],'continuation':d['continuation'],'suites':d['suites'],'exact':True}
  key=VERSION+'|joint|'+a+'|'+b
  with self.connect() as c:row=c.execute('select payload from results where key=?',(key,)).fetchone()
  if row:return json.loads(row[0])
  e=JointSolver(a,b,max_seconds=70,max_states=2200000,cancelled=stale);v=None
  with self.connect() as c:
   proofs=c.execute('select payload from results where key=?',(VERSION+'|targets|'+a+'|'+b+'|proofs',)).fetchone()
   saved_cores=c.execute('select payload from results where key=?',(key+'|cores',)).fetchone()
  if saved_cores:e.max_cores=[int(m) for m in json.loads(saved_cores[0])]
  if proofs:
   masks=json.loads(proofs[0]);all_targets=set(masks)=={str(t) for t in range(1,e.M+1)}
   if all_targets:
    candidate=sum(int(m)<<((int(t)-1)*e.N) for t,m in masks.items())
    if e.joint(e.root,candidate):v=candidate
  if v is None and e.N==64:
   # Keep the existing fast path and its advice for ordinary seven-card
   # cases. On a slow joint optimization, split by the first legal move.
   # No scores or partially feasible suggestions escape this fallback.
   e.deadline=time.perf_counter()+3
   try:v=e.max_joint()
   except ComplexityLimit:
    if stale():raise Cancelled()
    e=JointSolver(a,b,max_seconds=20,max_states=1800000,cancelled=stale)
    try:v=e.max_split()
    except ComplexityLimit:
     if stale():raise Cancelled()
     e=JointSolver(a,b,max_seconds=70,max_states=2200000,cancelled=stale)
     if saved_cores:e.max_cores=[int(m) for m in json.loads(saved_cores[0])]
  if v is None:
   try:v=e.max_joint()
   except ComplexityLimit:
    # Resume with exact conflicts already proven, after freeing memo states
    # if necessary. A second limit preserves progress for another visit.
    with self.connect() as c:c.execute('insert or replace into results values (?,?)',(key+'|cores',json.dumps([str(m) for m in getattr(e,'max_cores',[])[-3000:]])))
    if stale():raise Cancelled()
    e.deadline=time.perf_counter()+45
    if len(e.jc)>e.limit_states*.8 or len(e.fc)>e.limit_states*.8:e.jc.clear();e.fc.clear()
    try:v=e.max_joint()
    except ComplexityLimit:
     with self.connect() as c:c.execute('insert or replace into results values (?,?)',(key+'|cores',json.dumps([str(m) for m in getattr(e,'max_cores',[])[-3000:]])))
     raise
  # The numerical proof is already complete. Persist it before constructing
  # prose; a slow witness renderer must not turn a proved MAX into a timeout.
  tails=e.fractions(v);dist=[{'tricks':i,'percent':float((tails[i-1] if i else 1)-(tails[i] if i<len(tails) else 0))*100} for i in range(len(tails),-1,-1)]
  ans={'mean':float(e.score(v)/e.denom),'distribution':[x for x in dist if x['percent']],'advice':'','continuation':'','detail_title':'','detail_continuation':'','first_replies':[],'exact':True}
  with self.connect() as c:
    c.execute('insert or replace into results values (?,?)',(key,json.dumps(ans)))
    c.execute('insert or replace into results values (?,?)',(key+'|proof',str(v)))
  try:
   e.deadline=time.perf_counter()+12;w=e.witness_joint(v,max_depth=12);d=describe_joint(w,e,None)
   ans.update(advice=d['title'],continuation=d['continuation'],detail_title=d['detail_title'],detail_continuation=d['detail_continuation'],first_replies=d['first_replies'],suites=d['suites'],teaching=d.get('teaching'))
  except ComplexityLimit:pass
  with self.connect() as c:
    c.execute('insert or replace into results values (?,?)',(key,json.dumps(ans)))
    c.execute('delete from results where rowid in (select rowid from results order by rowid desc limit -1 offset 500)')

  return ans
 def enrich_cached_teaching(self,a,b,r,stale):
  if not r.get('partial'):return r
  key=VERSION+'|targets|'+a+'|'+b
  natural=natural_cash_guarantee(parse(a),parse(b))
  pending=[row for row in r.get('curve',[]) if row.get('percent') is not None and (0<row['percent']<100 and ('teaching' not in row or (isinstance(row.get('teaching'),dict) and row['teaching'].get('target_policy') and not row['teaching'].get('reason_checked'))) or row.get('percent')==100 and row['target']>natural and not row.get('advice'))]
  missing=[row for row in r.get('curve',[]) if row.get('percent') is not None and 0<row['percent']<100 and row.get('success_conditions',{}).get('version')!=CONDITIONS_VERSION]
  gmax=max((row['target'] for row in r.get('curve',[]) if row.get('percent')==100),default=0)
  safety_missing=[row for row in r.get('curve',[]) if row.get('percent') is not None and 0<row['percent']<100 and (row.get('safety_checked')!=SAFETY_VERSION or row.get('safety_bound',-1)<gmax)]
  if not pending and not missing and not safety_missing:return r
  with self.connect() as c:item=c.execute('select payload from results where key=?',(key+'|proofs',)).fetchone()
  if not item:return r
  try:masks=json.loads(item[0]);e=JointSolver(a,b,max_seconds=2,max_states=350000,cancelled=stale)
  except (ValueError,ComplexityLimit):return r
  changed=False;contexts={}
  for row in pending:
   t=row['target'];m=masks.get(str(t))
   if m is None or perf_counter()>e.deadline:continue
   try:
    m=int(m)
    if m<0 or m&e.all!=m or str(Fraction(e.weight(m),e.denom))!=row.get('fraction'):continue
    w=e.witness_joint(m<<((t-1)*e.N),max_depth=12);contexts[t]=condition_context(w,e,t)
    d=describe_joint(w,e,t);fresh=d.get('teaching');prior=row.get('teaching')
    if row['percent']==100:
     row.update(advice=d['title'],continuation=d['continuation'],detail_title=d['detail_title'],detail_continuation=d['detail_continuation'],first_replies=d['first_replies'],suites=d['suites'],teaching=fresh)
     if valid_witness_first_action(d.get('first_action')):row['witness_first_action']=d['first_action']
     changed=True;continue
    if not row.get('witness_first_action'):
     root=cached_root_from_same_witness(row,d,e,m)
     if root:row['witness_first_action']=root
    if prior and isinstance(prior,dict):
     # Keep cached prose exactly; a reconstructed proof may add a reason
     # only if it describes the SAME projected plan.
     if fresh and fresh.get('title')==prior.get('title') and fresh.get('lines')==prior.get('lines') and fresh.get('reason'):
      prior['reason']=fresh['reason']
     prior['reason_checked']=True
    else:row['teaching']=fresh
    changed=True
   except (ValueError,AssertionError,ComplexityLimit):continue
  for row in missing:
   t=row['target'];m=masks.get(str(t))
   if m is None:continue
   try:
    mask=int(m)
    if 0<=mask<=e.all and str(Fraction(e.weight(mask),e.denom))==row.get('fraction'):
     attach_success_description(row,e,contexts.get(t) or (mask,3,False,-1));changed=changed or 'success_conditions' in row
   except (ValueError,TypeError):pass
  if safety_missing:
   try:changed=partial_safety(a,b,r.get('curve',[]),masks,stale) or changed
   except (ComplexityLimit,AssertionError,ValueError,KeyError,StopIteration):pass
  if changed:
   with self.connect() as c:c.execute('insert or replace into results values (?,?)',(key,json.dumps(r)))
  return r
 def cached_root_metadata(self,n,s,targets,stale):
  # Read-only background operation. No optimizer, cache update, or
  # probability calculation is performed. A bounded witness is recovered
  # from a previously certified target mask only when its original public
  # tables and condition mask are identical.
  if stale():raise Cancelled()
  a,b,flip=canonical(*materialize(n,s)[0][0]);key=VERSION+'|targets|'+a+'|'+b
  cached=[];masks={}
  with self.connect() as c:
   for suffix in ('','|partial'):
    item=c.execute('select payload from results where key=?',(key+suffix,)).fetchone()
    if not item:continue
    try:
     payload=json.loads(item[0]);rows=payload.get('curve',[]) if isinstance(payload,dict) else payload
     if isinstance(rows,list):cached+=rows
    except (ValueError,TypeError):continue
   item=c.execute('select payload from results where key=?',(key+'|proofs',)).fetchone()
   if item:
    try:masks=json.loads(item[0])
    except (ValueError,TypeError):pass
  if not isinstance(masks,dict):masks={}
  e=None;result=[];seen=set()
  for row in cached:
   try:
    if stale():raise Cancelled()
    if not isinstance(row,dict):continue
    t=row.get('target')
    if t not in targets or t in seen or not row.get('first_replies') or not row.get('suites',{}).get('first') or not row.get('suites',{}).get('second'):continue
    root=row.get('witness_first_action')
    if not valid_witness_first_action(root):
     raw=masks.get(str(t))
     if raw is None:continue
     if e is None:e=JointSolver(a,b,max_seconds=4,max_states=350000,cancelled=stale)
     if perf_counter()>e.deadline:break
     mask=int(raw)
     if not 0<mask<=e.all or str(Fraction(e.weight(mask),e.denom))!=row.get('fraction'):continue
     w=e.witness_joint(mask<<((t-1)*e.N),max_depth=12)
     d=describe_joint(w,e,t)
     root=cached_root_from_same_witness(row,d,e,mask)
    if not valid_witness_first_action(root) or root[2] not in (a if root[0]=='N' else b):continue
    # Return only presentation metadata and its exact matching evidence;
    # caller independently compares the target's existing recent payload.
    item={'target':t,'fraction':row.get('fraction'),'witness_first_action':root,'first_replies':row['first_replies'],'suites':row['suites'],'success_conditions':row.get('success_conditions')}
    prior=row.get('teaching')
    if isinstance(prior,dict) and prior.get('target_policy'):item['teaching']={'target_policy':True,'title':prior.get('title'),'lines':prior.get('lines')}
    result.append(item);seen.add(t)
   except (ValueError,AssertionError,ComplexityLimit,KeyError,TypeError,StopIteration,AttributeError):continue
   except Cancelled:raise
  # rotate_condition accepts absent success_conditions (not a null value).
  for row in result:
   if row['success_conditions'] is None:del row['success_conditions']
  return rotated({'north':french(a),'south':french(b),'curve':result},flip)

 def enrich_full_guaranteed(self,a,b,r,stale):
  # Older full snapshots could omit a 100% row when every departure was
  # optimal. Rebuild only its witness, never solve/alter its numerical curve.
  if r.get('partial') or 'rows' not in r:return r
  natural=natural_cash_guarantee(parse(a),parse(b));existing={x['target'] for x in r['rows']}
  pending=[x for x in r.get('curve',[]) if x.get('percent')==100 and x['target']>natural and x['target'] not in existing]
  if not pending:return r
  key=VERSION+'|targets|'+a+'|'+b+'|proofs';fullkey=VERSION+'|'+a+'|'+b
  try:
   e=JointSolver(a,b,max_seconds=3,max_states=350000,cancelled=stale)
   with self.connect() as c:item=c.execute('select payload from results where key=?',(key,)).fetchone()
   proofs=json.loads(item[0]) if item else {};added=[]
   for row in pending:
    if stale():raise Cancelled()
    t=row['target'];v=e.all<<((t-1)*e.N)
    if not e.joint(e.root,v):continue
    w=e.witness_joint(v,max_depth=12);d=describe_joint(w,e,t)
    d.update(target=t,guide_target=t,percent=row['percent'],fraction=row['fraction'],alternative=None)
    if not d.get('first_action'):continue
    proofs[str(t)]=str(e.all);added.append(d)
   if added:
    r=dict(r);r['rows']=sorted([*r['rows'],*added],key=lambda x:-x['target'])
    with self.connect() as c:
     c.execute('insert or replace into results values (?,?)',(key,json.dumps(proofs)))
     c.execute('insert or replace into results values (?,?)',(fullkey,json.dumps(r,ensure_ascii=False)))
  except (ComplexityLimit,AssertionError,ValueError,KeyError,StopIteration):pass
  return r
 def query(self,n,s,deep=False,stale=lambda:False,progress=lambda x:None):
  examples,generic=materialize(n,s);a,b,flip=canonical(*examples[0])
  with self.connect() as c:
   cached=c.execute('select payload from results where key=?',(VERSION+'|targets|'+a+'|'+b,)).fetchone()
   prior=c.execute('select payload from results where key=?',(VERSION+'|targets|'+a+'|'+b+'|partial',)).fetchone()
  if cached:r=self.enrich_cached_teaching(a,b,json.loads(cached[0]),stale)
  elif prior:r=self.fast_targets(a,b,stale,lambda q:progress(rotated(q,flip)))
  else:
   try:r=dict(self.get(a,b,False,stale))
   except ComplexityLimit:r=self.fast_targets(a,b,stale,lambda q:progress(rotated(q,flip)))
  r=self.enrich_full_guaranteed(a,b,r,stale)
  r=rotated(r,flip)
  r['pattern']={'generic':generic,'tested':1,'total':len(examples),'difference':False,'invariant':len(examples)==1}
  # Test one opposite realization only if the first calculation is cheap; do not
  # represent equal samples as proof of invariance over all possible low ranks.
  if False: # secondary x realization is opt-in only
   try:
    c,d=examples[-1];other=self.get(c,d,False,stale);r['pattern']['tested']=2;r['pattern']['difference']=(r['mean_fraction']!=other['mean_fraction'] or r['curve']!=other['curve'] or r['distribution']!=other['distribution']);r['pattern']['invariant']=len(examples)==2 and not r['pattern']['difference']
   except ComplexityLimit:pass
  return r


# Local, single-worker storage. The calculation engine above is unchanged.
from collections import OrderedDict

class WebCache:
 def __init__(self):self.data=OrderedDict();self.found=None;self.dirty=False
 def __enter__(self):return self
 def __exit__(self,*args):return False
 def execute(self,sql,params=()):
  # This is deliberately not a SQL parser. These are the four exact storage
  # operations used by the original Dictionary, checked and fail closed.
  self.found=None
  if sql=='create table if not exists results(key text primary key, payload text not null)':pass
  elif sql=='select payload from results where key=?':
   x=self.data.get(params[0]);self.found=(x,) if x is not None else None
  elif sql=='insert or replace into results values (?,?)':
   k,v=params;self.data.pop(k,None);self.data[k]=v;self.dirty=True
   while len(self.data)>500:self.data.popitem(last=False)
  elif sql=='delete from results where rowid in (select rowid from results order by rowid desc limit -1 offset 500)':
   while len(self.data)>500:self.data.popitem(last=False)
  else:raise ValueError('Opération de cache inconnue')
  return self
 def fetchone(self):return self.found
 def export(self):return json.dumps(list(self.data.items()),ensure_ascii=False,separators=(',',':'))
 def restore(self,text):
  if not text:return
  if len(text)>12_000_000:return
  try:
   data=json.loads(text)
   if not isinstance(data,list):return
   for row in data[-500:]:
    if not isinstance(row,list) or len(row)!=2:continue
    k,v=row
    if isinstance(k,str) and k.startswith(VERSION+'|') and len(k)<300 and isinstance(v,str) and len(v)<1_000_000:self.data[k]=v
  except (TypeError,ValueError):pass

_cache=WebCache();_dict=Dictionary(_cache)
def cache_restore(text):_cache.restore(text)
def cache_export():return _cache.export()

# Beta V2: independently expand and verify the Rust target certificates.
# Only successful, fully rendered objectives with the strongest possible
# lower guarantee enter the ordinary beta cache. Mean remains opt-in.
def rust_seed_masks(a,b,seed,original):
 if not isinstance(seed,dict) or not isinstance(seed.get('layouts'),list) or not isinstance(seed.get('result'),list):raise ValueError('Preuve Rust absente.')
 e=JointSolver(a,b,max_seconds=1.6,max_states=350000)
 n,s=original;flip=(n,s)!=(a,b)
 if flip and (s,n)!=(a,b):raise ValueError('Teneurs incompatibles.')
 rows=seed['result'];layouts=seed['layouts']
 if len(rows)!=e.M or not 1<=len(layouts)<=256:raise ValueError('Preuve Rust incomplète.')
 parts=[];seen=0;missing=sorted(RANKS[r] for r in e.mr)
 for layout in layouts:
  groups=layout['west']
  if not isinstance(groups,list) or sorted(''.join(g[0] for g in groups))!=missing:raise ValueError('Classes de cartes invalides.')
  chunks=[]
  for cards,count in groups:
   if not isinstance(cards,str) or not cards or type(count) is not int or not 0<=count<=len(cards):raise ValueError('Classe invalide.')
   chunks.append([sum(1<<e.mr.index(RANKS.index(c)) for c in choice) for choice in itertools.combinations(cards,count)])
  group=0
  for values in itertools.product(*chunks):
   world=sum(values)
   if flip:world=(e.N-1)^world
   group|=1<<world
  if seen&group or type(layout['weight']) is not int or e.weight(group)!=layout['weight']:raise ValueError('Pondération invalide.')
  seen|=group;parts.append(group)
 if seen!=e.all:raise ValueError('Allocations manquantes.')
 masks={};last=e.denom
 for t,row in enumerate(rows,1):
  if row.get('interrupted') or row.get('north')!=n or row.get('south')!=s or row.get('target')!=t or row.get('total')!=e.denom or type(row.get('score')) is not int or not 0<=row['score']<=last:raise ValueError('Objectif invalide.')
  g=row.get('guarantee')
  if not isinstance(g,list) or len(g)!=len(parts) or any(type(x) is not int or x not in (0,t) for x in g):raise ValueError('Masque invalide.')
  mask=sum(x for x,v in zip(parts,g) if v==t)
  if e.weight(mask)!=row['score']:raise ValueError('Probabilité incompatible.')
  masks[t]=mask;last=row['score']
 return e,masks

def seed_root_actions(e,seed,original,flip):
 # Rust already solved every opening independently for each objective.
 # Verify the full legal-card partition, exact bounds, and monotonicity;
 # never infer a mean from independent thresholds.
 n,s=original;hands={'North':set(n),'South':set(s)}
 keys={('N' if seat=='North' else 'S')+':'+c for seat,cards in hands.items() for c in cards}
 ans={key:[None]*(e.M+1) for key in sorted(keys,key=lambda k:(k[0],RANKS.index(k[2])))}
 prev={key:e.denom for key in keys}
 for t,row in enumerate(seed['result'],1):
  leads=row.get('leads');covered=set()
  if not isinstance(leads,list) or not leads:raise ValueError('Départs Rust absents.')
  scores=[]
  for lead in leads:
   seat=lead.get('seat');cards=lead.get('cards');score=lead.get('score')
   if seat not in hands or not isinstance(cards,str) or not cards or type(score) is not int or not 0<=score<=row['score']:raise ValueError('Départ Rust invalide.')
   for c in cards:
    key=('N' if seat=='North' else 'S')+':'+c
    if c not in hands[seat] or key in covered or score>prev[key]:raise ValueError('Partition des départs invalide.')
    covered.add(key);prev[key]=score;ans[key][t]=str(Fraction(score,e.denom))
   scores.append(score)
  if covered!=keys or max(scores)!=row['score']:raise ValueError('Départs incomplets.')
 # The saved cache is canonical; normal response rotation restores input.
 return {flip_action(k) if flip else k:v for k,v in ans.items()}

def seed_joint_target(e,t,g,score,mask,state):
 # Rust already certified the unrestricted upper score. Search only for a
 # different optimal upper mask compatible with the immutable lower level.
 lower=e.all<<((g-1)*e.N);shift=(t-1)*e.N
 def feasible(q):return e.joint(state,lower|(q<<shift))
 if feasible(mask):return mask
 possible=0
 for j in range(e.N):
  e.check_budget();seed_budget()
  if feasible(1<<j):possible|=1<<j
 if e.weight(possible)<score:return None
 cores=[];sym=CoreSymmetry(e.mr,e.N)
 while True:
  e.check_budget();seed_budget()
  excluded=e.cover_solver(cores,e.weights,e.check_budget)
  assert not excluded&~possible
  q=possible^excluded
  if e.weight(q)<score:return None # exact upper bound under all learned cores
  if feasible(q):
   assert e.weight(q)==score # a larger value contradicts the Rust bound
   return q
  # Infeasibility under the fixed lower obligation. Any admissible upper
  # mask must omit one of the worlds in this projected conflict.
  conflict=e.conflict_joint(state,lower|(q<<shift));core=(conflict>>shift)&e.all
  assert core and core&q==core and not feasible(core)
  core=shrink_core(core,feasible,e.check_budget);assert core and not feasible(core)
  # The lower obligation covers ALL worlds, hence missing-rank symmetry
  # remains valid for these projected upper conflicts.
  fresh=sym.expand(core,e.check_budget) if e.N>=32 else [core]
  assert fresh and all(not c&~possible for c in fresh)
  cores.extend(fresh)

def complete_seed_safety(n,s,rows,masks,root_actions,intrinsic,gmax,stale=lambda:False):
 global _seed_deadline
 # Preserve the fast single-mask proof whenever it already attains the
 # maximum lower guarantee. On a failure, test EVERY stronger lower level:
 # only a completed infeasibility bound permits stepping down a level.
 if gmax<=intrinsic:return True
 seed_budget()
 # The prose and probabilities already exist. Give only the uncommon
 # unresolved two-threshold proof a short additional budget instead of
 # starting an entire second solve. The ordinary path is unchanged.
 if any(0<row['percent']<100 and row.get('safety',{}).get('guaranteed',intrinsic)<gmax for row in rows):_seed_deadline+=.8
 e=None
 for row in rows:
  if not 0<row['percent']<100:continue
  known=row.get('safety',{}).get('guaranteed',intrinsic)
  if known==gmax:continue
  if e is None:e=JointSolver(n,s,max_seconds=max(.01,_seed_deadline-perf_counter()),max_states=350000,cancelled=stale)
  t=row['target'];mask=int(masks[str(t)]);score=int(Fraction(row['fraction'])*e.denom)
  for g in range(gmax,max(intrinsic,known),-1):
   seed_budget()
   candidate=None
   # An optimal joint line must start with an opening that is itself
   # optimal for the upper goal and independently guarantees the lower
   # level. The exact root-action table eliminates all other moves.
   for seat,r,grp in safety_order(e,row,g):
    leads=root_actions[safety_action(seat,r)]
    if leads[t]!=row['fraction'] or leads[g]!='1':continue
    st,gain=e.advance(e.root,seat,r);assert not gain
    alt=seed_joint_target(e,t,g,score,mask,st)
    if alt is None:continue
    need=(e.all<<((g-1)*e.N))|(alt<<((t-1)*e.N))
    assert e.joint(st,need)
    candidate=make_safety(e,t,g,alt,seat,r)
    if safety_special(e,t,g)==seat and r<=5:
     forced=special_safety_replies(e,need,seat,r)
     if forced is not None:candidate['forced_replies']=forced
    break
   if candidate is not None:row['safety']=candidate;break
  # These bounds have now also ruled out every better safety threshold.
  row['safety_checked']=SAFETY_VERSION;row['safety_bound']=gmax
 return True

def rust_seed_query(dictionary,n,s,seed,stale=lambda:False):
 global _seed_deadline
 _seed_deadline=perf_counter()+1.6
 try:return _rust_seed_query(dictionary,n,s,seed,stale)
 except SeedExpired:return None
 finally:_seed_deadline=None

def _rust_seed_query(dictionary,n,s,seed,stale=lambda:False):
 examples,generic=materialize(n,s);original=examples[0];a,b,flip=canonical(*original)
 key=VERSION+'|targets|'+a+'|'+b
 # Never overwrite previously proved full results, or the safety certificates
 # of a previous native calculation. Existing results keep their own guides.
 for k in (VERSION+'|'+a+'|'+b,key,key+'|partial'):
  with dictionary.connect() as c:item=c.execute('select payload from results where key=?',(k,)).fetchone()
  if item:return None
 if trivial_result(a,b) is not None:return None
 e,masks=rust_seed_masks(a,b,seed,original)
 root_actions=seed_root_actions(e,seed,original,flip)
 natural=natural_cash_guarantee(e.n,e.s);intrinsic=intrinsic_master_tricks(e.n,e.s,e.m)
 gmax=max((t for t,mask in masks.items() if mask==e.all),default=0)
 # Bounds are shared over the whole operation, not renewed per objective.
 # No publication if the certificate is incomplete or a renderer times out.
 start=perf_counter();e.deadline=start+1.6;e.cancelled=stale
 rows=[];proofs={str(t):str(mask) for t,mask in masks.items()}
 for t,mask in sorted(masks.items(),reverse=True):
  if stale():raise Cancelled()
  e.check_budget()
  p=Fraction(e.weight(mask),e.denom);row={'target':t,'percent':100*float(p),'fraction':str(p)};rows.append(row)
  if not p or (p==1 and t<=natural):continue
  need=mask<<((t-1)*e.N)
  if not e.joint(e.root,need):raise ValueError('Témoin non réalisable.')
  w=e.witness_joint(need,max_depth=12,prefer_short_master=True);d=describe_joint(w,e,t)
  if not d.get('title') or not valid_witness_first_action(d.get('first_action')):raise ValueError('Conseil non abouti.')
  row.update(advice=d['title'],continuation=d['continuation'],detail_title=d['detail_title'],detail_continuation=d['detail_continuation'],first_replies=d['first_replies'],suites=d['suites'],teaching=d.get('teaching'),witness_first_action=d['first_action'])
  if 0<p<1:
   attach_success_description(row,e,condition_context(w,e,t))
   if not row.get('success_conditions'):raise ValueError('Condition non aboutie.')
  e.check_budget()
 # The old engine chooses a potentially different optimal mask to secure
 # additional lower tricks. Accept this fast path only if its upper target
 # can also protect the strongest possible LOWER threshold in every case.
 partial_safety(a,b,rows,proofs,stale)
 complete_seed_safety(a,b,rows,proofs,root_actions,intrinsic,gmax,stale)
 seed_budget()
 if perf_counter()-start>2.4:return None
 ans={'partial':True,'curve':rows,'north':french(a),'south':french(b),'exact':True,'hybrid_seed':True,'root_actions':root_actions}
 with dictionary.connect() as c:
  c.execute('insert or replace into results values (?,?)',(key+'|proofs',json.dumps(proofs)))
  c.execute('insert or replace into results values (?,?)',(key,json.dumps(ans,ensure_ascii=False)))
 result=rotated(ans,flip);result['pattern']={'generic':generic,'tested':1,'total':len(examples),'difference':False,'invariant':len(examples)==1}
 return result

def web_call(raw,emit=None):
 """Validated message dispatch; no Python supplied by the UI is evaluated."""
 try:
  q=json.loads(raw);action=q.get('action');n=q.get('n','');s=q.get('s','')
  if not isinstance(n,str) or not isinstance(s,str) or len(n)>40 or len(s)>40:raise ValueError('Teneur trop longue.')
  stale=lambda:False # Cancellation uses actual Worker termination in browser.
  def progress(data):
   if emit:emit(json.dumps(data,ensure_ascii=False),cache_export())
  if action=='combination':out=_dict.query(n,s,bool(q.get('deep')),stale,progress)
  elif action=='hybrid-seed':
   try:out=rust_seed_query(_dict,n,s,q.get('seed'),stale)
   except (ComplexityLimit,AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,AttributeError):out=None
   if out is None:return json.dumps({'status':409,'body':{'fallback':True}},ensure_ascii=False)
  elif action=='hybrid-reject':
   a,b,_=canonical(*materialize(n,s)[0][0]);key=VERSION+'|targets|'+a+'|'+b
   saved=_cache.data.get(key)
   if saved and json.loads(saved).get('hybrid_seed') is True:
    for suffix in ('','|proofs'):_cache.data.pop(key+suffix,None)
   out={'ok':True}
  elif action=='vacancies':
   target=q.get('target');v=q.get('vacancies')
   if type(target) is not int or not isinstance(v,list) or len(v)!=2 or any(type(x) is not int or not 0<=x<=13 for x in v):raise ValueError('Places vacantes invalides.')
   out=_dict.vacancy_result(n,s,target,v,stale)
  elif action=='linecompare':
   target=q.get('target');actions=q.get('actions')
   if type(target) is not int or not isinstance(actions,list) or len(actions)!=2 or any(not isinstance(x,str) or not re.fullmatch(r'[NS]:[23456789TJQKA]',x) for x in actions):raise ValueError('Départs ou objectif inconnus.')
   out=_dict.compare_lines(n,s,target,actions,stale)
  elif action=='departures':
   targets=q.get('targets',[])
   if not isinstance(targets,list) or len(targets)>13 or any(type(t) is not int or not 1<=t<=13 for t in targets):raise ValueError('Objectif inconnu.')
   out=_dict.departure_result(n,s,targets,stale,progress)
  elif action=='joint':
   a,b=materialize(n,s)[0][0];out=_dict.joint_max_result(a,b,stale)
  elif action=='recover':
   a,b,flip=canonical(*materialize(n,s)[0][0]);out=rotated(_dict.fast_targets(a,b,stale,seconds=25,states=1500000),flip)
  elif action=='safety-teaching':
   rows=q.get('certificates',[])
   if not isinstance(rows,list) or len(rows)>13:raise ValueError('Preuve inconnue.')
   a,b,flip=canonical(*materialize(n,s)[0][0]);result=[]
   deadline=perf_counter()+4
   for entry in rows:
    if perf_counter()>deadline:break
    try:
     c=entry['safety'];t=c['target'];f=entry['fraction']
     if type(t) is not int or not isinstance(f,str) or not re.fullmatch(r'\d+(?:/\d+)?',f):continue
     first=c.get('first_action');canonical_action=flip_action(first) if flip else first
     if canonical_action!=safety_action(*c['lead']):continue
     plan=safety_teaching_projection(a,b,c,f,stale)
     if not plan:continue
     # All observations are chronological; only allied seat IDs rotate.
     if flip:
      plan['lead'][0]=(plan['lead'][0]+2)%4
      for row in plan['seconds']:row['lead'][0]=(row['lead'][0]+2)%4
     result.append({'target':t,'safety':c,'plan':plan})
    except (ValueError,TypeError,KeyError,AssertionError,ComplexityLimit,IndexError,AttributeError):continue
   out={'north':french(b if flip else a),'south':french(a if flip else b),'plans':result}
  elif action=='root-metadata':
   targets=q.get('targets',[])
   if not isinstance(targets,list) or len(targets)>13 or any(type(t) is not int or not 1<=t<=13 for t in targets):raise ValueError('Objectif inconnu.')
   out=_dict.cached_root_metadata(n,s,set(targets),stale)
   if q.get('certificates'):
    extra=json.loads(web_call(json.dumps({'action':'safety-teaching','n':n,'s':s,'certificates':q['certificates']})))
    if extra['status']==200:out['plans']=extra['body']['plans']
  elif action=='playguide':
   history=q.get('history',[]);target=q.get('target',0)
   if type(target) is not int or not 0<=target<=13 or not isinstance(history,list) or len(history)>52 or not all(isinstance(x,list) and len(x)==2 and type(x[0]) is int and 0<=x[0]<=3 and isinstance(x[1],str) and len(x[1])<=10 for x in history):raise ValueError('Observation invalide.')
   vacancies=q.get('vacancies')
   if vacancies is not None and (not isinstance(vacancies,list) or len(vacancies)!=2 or any(type(x) is not int or not 0<=x<=13 for x in vacancies) or q.get('safety') is True):raise ValueError('Places vacantes invalides.')
   out=_dict.playguide(n,s,target,history,q.get('warm') is True and not history,q.get('safety') is True,vacancies)
  elif action=='guide':
   observed=q.get('observed',[]);target=q.get('target',0)
   if not isinstance(target,int) or not 0<=target<=13 or not isinstance(observed,list) or len(observed)>26 or not all(isinstance(x,str) and len(x)<=10 for x in observed):raise ValueError('Observation invalide.')
   out=_dict.guide(n,s,target,observed,q.get('safety') is True,q.get('warm') is True and not observed)
  elif action=='scan':
   if q.get('objectives_only') is True:out=_dict.scan_objectives(n,s,stale,quick=q.get('quick') is True,progress=progress)
   else:out=_dict.scan(n,s,stale,quick=q.get('quick') is True)
  else:return json.dumps({'status':404,'body':{'error':'Opération inconnue.'}},ensure_ascii=False)
  return json.dumps({'status':200,'body':out},ensure_ascii=False,separators=(',',':'))
 except ValueError as ex:return json.dumps({'status':400,'body':{'error':str(ex)}},ensure_ascii=False)
 except (ComplexityLimit,Cancelled):return json.dumps({'status':422,'body':{'error':'Calcul exact non abouti dans le délai. Aucun chiffre estimé.','complexity':True}},ensure_ascii=False)
 except Exception as ex:
  print('Erreur de calcul :',repr(ex),flush=True)
  return json.dumps({'status':500,'body':{'error':'Le calcul a rencontré une erreur. Aucun résultat non vérifié n’est affiché.'}},ensure_ascii=False)
