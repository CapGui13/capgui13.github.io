"""Audit structured safety advice using independent fixed-world expansion.
The certificate is checked at the public leaves using the previous exact
solver, not the new projection, with independently reconstructed beliefs."""
import importlib.util,json,sys,time,itertools
from pathlib import Path
src=Path(sys.argv[1] if len(sys.argv)>1 else str(Path(__file__).with_name('engine.py')));spec=importlib.util.spec_from_file_location('reference',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def audit(a,b,cert,plan):
 ca,cb,flip=m.canonical(a,b); e=m.JointSolver(ca,cb,max_seconds=8,max_states=500000)
 t,g=cert['target'],cert['guaranteed'];need=int(cert['need']);root=tuple(plan['lead'])
 if flip:root=((root[0]+2)%4,root[1])
 assert root==tuple(cert['lead'])
 first=dict(plan['replies']);seconds={tuple(r['observed']):r for r in plan['seconds']};assert len(seconds)==len(plan['seconds'])
 seen=set();leaves={};world_paths=0
 def turn(hands,seat,rank,replies):
  assert rank in hands[seat]; hands=[set(x) for x in hands];hands[seat].remove(rank)
  for card in hands[(seat+1)%4] or {-1}:
   assert card in replies
   reply=replies[card];mine=hands[(seat+2)%4]
   assert reply in mine or reply==-1 and not mine
   for last in hands[(seat+3)%4] or {-1}:
    hh=[set(x) for x in hands]
    for player,r in [((seat+1)%4,card),((seat+2)%4,reply),((seat+3)%4,last)]:
     if r>=0:hh[player].remove(r)
    hist=tuple(((seat+i)%4,r) for i,r in enumerate([rank,card,reply,last]))
    yield (card,last),hist,hh,int(max(hist,key=lambda p:p[1])[0]%2==0)
 for w in range(e.N):
  west={r for i,r in enumerate(e.mr) if w>>i&1};east=set(e.mr)-west;hands=[set(m.rankbits(e.n)),east,set(m.rankbits(e.s)),west]
  for pair,h,remaining,gain in turn(hands,*root,first):
   row=seconds[pair];seen.add(pair)
   seat,r=row['lead'];seat=(seat+2)%4 if flip else seat
   for _,hist,_,win in turn(remaining,seat,r,dict(row['replies'])):
    key=h+hist;old=leaves.get(key,(0,gain+win));assert old[1]==gain+win
    leaves[key]=(old[0]|1<<w,old[1]);world_paths+=1
 assert seen==set(seconds)
 for h,(belief,won) in leaves.items():
  st=e.root;actual=0
  for seat,r in h: st,inc=e.advance(st,seat,r);actual+=inc
  assert actual==won and e.belief(*st[2:6])==belief
  sub=(need&(belief*e.rep))>>(won*e.N)
  assert e.joint(st,sub),(a,b,t,h,won)
 return len(leaves),world_paths

if __name__=='__main__':
 rows=json.loads(Path(sys.argv[2] if len(sys.argv)>2 else 'safety_plans.json').read_text());count=leaves=paths=0;begin=time.monotonic()
 for x in rows:
  j=x['payload'];a,b=m.materialize(*x['input'])[0][0]
  natural=m.natural_cash_guarantee(m.parse(a),m.parse(b))
  for r in x['response']['plans']:
   if r['safety']['guaranteed']<=natural:continue
   l,w=audit(a,b,r['safety'],r['plan']);count+=1;leaves+=l;paths+=w
   print(x['input'],r['target'],l,w,round(time.monotonic()-begin,3),flush=True)
 print('PASS',count,'displayed guarantees,',leaves,'public leaves,',paths,'world paths',round(time.monotonic()-begin,2),flush=True)
