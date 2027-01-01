from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'base'/'Maniements'))
from engine import TargetSolver,VacantTargetSolver,Dictionary,WebCache,frcard,observed_rank,ComplexityLimit
from fractions import Fraction
cases=[('AKJ','4',3),('K9','AT7654',6),('AKT2','345',4),('AJ23','K456',4),('A82','Q345',3),('KJ93','2456',3),('A','KJ532',4),('AKJ','2',3),('AKJ','7',3),('AKT7','234',4),('AJ26','K457',4),('A83','Q246',3),('KJ94','2356',3),('A','KJ742',4)]
d=Dictionary(WebCache());total=zero=positive=unknown=oriented=0
for aa,bb,t in cases:
 for a,b in [(aa,bb),(bb,aa)]:
  e=TargetSolver(a,b,max_seconds=8);best=max(map(e.weight,e.tf(e.root,t)));assert best>0,(a,b,t);oriented+=1
  for seat,r,grp in e.decl_moves(e.root):
   f=Fraction(max(map(e.weight,e.tbranch(e.root,seat,r,t))),e.denom)
   for rr in grp:
    j=d.playguide(a,b,t,[[seat,frcard(rr)]]);total+=1
    if j.get('best_fraction') is None:unknown+=1;continue
    assert Fraction(j['best_fraction'])==f,(a,b,t,seat,rr,j['best_fraction'],f)
    if f==0:
     assert j['objective_status']=='unknown' and j['phase']=='defender';zero+=1
    else:positive+=1
print('PASS',oriented,'oriented cases',total,'legal root choices',zero,'exact zero',positive,'positive',unknown,'unproved')
for flip in [False,True]:
 a,b=('K9','AT7654') if not flip else ('AT7654','K9')
 h=[(2,'4'),(3,'chicane'),(0,'R')];h=[((s+2)%4,c) for s,c in h] if flip else h
 e=TargetSolver(a,b,max_seconds=8);st=e.root;won=0
 for seat,card in h:st,gain=e.advance(st,seat,observed_rank(card));won+=gain
 den=e.weight(e.belief(*st[2:6]));hi=max(map(e.weight,e.tf(st,5-won)));lo=max(map(e.weight,e.tf(st,4-won)));assert hi==0 and lo==den
 print('PASS safety independent upper zero, lower guaranteed',h,den)
