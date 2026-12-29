import importlib.util,itertools,random,time,sys
from pathlib import Path
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
old=module(Path(sys.argv[1]),'old');new=module(Path(__file__).with_name('engine.py'),'new')
count=0;changed=0;total=0
def check(a,b):
 global count,changed,total
 o,og=old.materialize(a,b);n,ng=new.materialize(a,b);assert og==ng and len(o)==len(n) and set(o)==set(n),(a,b)
 x,nx=new.pattern_hand(a);y,ny=new.pattern_hand(b)
 free=sorted(set('234567')-set(x+y));expect=(new.sort_cards(x+free[:nx]) if hasattr(new,'sort_cards') else ''.join(c for c in new.RANKS[::-1] if c in x+free[:nx]),''.join(c for c in new.RANKS[::-1] if c in y+free[nx:nx+ny]))
 assert n[0]==expect,(a,b,n[0],expect)
 assert len(set(n))==len(n)
 count+=1;changed+=o[0]!=n[0];total+=len(n)
for choices in itertools.product(range(3),repeat=7):
 a=''.join(c for c,v in zip('AKQJT98',choices) if v==1);b=''.join(c for c,v in zip('AKQJT98',choices) if v==2)
 for nx in range(7):
  for sx in range(7-nx):
   if not a+b and not nx+sx:continue
   check(a+'x'*nx,b+'x'*sx)
rng=random.Random(8229)
for i in range(3000):
 own=[rng.randrange(3) for _ in range(13)]
 a=''.join(c for c,v in zip('AKQJT98765432',own) if v==1);b=''.join(c for c,v in zip('AKQJT98765432',own) if v==2)
 left=len(set('765432')-set(a+b));nx=rng.randrange(left+1);sx=rng.randrange(left-nx+1)
 if a+b or nx+sx:check(a+'x'*nx,b+'x'*sx)
print('PASS',count,'patterns',total,'realizations',changed,'reference changes')
