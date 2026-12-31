import json,re,itertools
R='23456789TV DRA'.replace(' ',''); R='23456789TVDRA'
ORD={'second':2,'seconde':2,'troisième':3,'quatrième':4,'cinquième':5,'sixième':6,'septième':7,'huitième':8}
def ranks(t): return [R.index(x.replace('10','T')) for x in re.findall(r'10|[ARDV2-9]',t)]
def parse(s, hands):
 if ' ; ou ' in s:return any(parse(t,hands) for t in s.split(' ; ou '))
 if ' + ' in s:return all(parse(t,hands) for t in s.split(' + '))
 m=re.fullmatch(r'(.+?) dans une même main (d’au moins|de) (\d+) cartes',s)
 if m:return any(set(ranks(m[1]))<=h and (len(h)>=int(m[3]) if m[2]=='d’au moins' else len(h)==int(m[3])) for h in hands.values())
 m=re.fullmatch(r'(.+?) (au moins )?(second(?:e)?|troisième|quatrième|cinquième|sixième|septième|huitième) d’un côté ou de l’autre',s)
 if m:return any(set(ranks(m[1]))<=h and (len(h)>=ORD[m[3]] if m[2] else len(h)==ORD[m[3]]) for h in hands.values())
 m=re.fullmatch(r'(au moins|au plus) (\d+) cartes en (Est|Ouest) dont (une seule|exactement \d+) des cartes (.+)',s)
 if m:
  h=hands[m[3]];return (len(h)>=int(m[2]) if m[1]=='au moins' else len(h)<=int(m[2])) and len(set(ranks(m[5]))&h)==(1 if m[4]=='une seule' else int(m[4].split()[1]))
 m=re.fullmatch(r'répartition (\d+)/(\d+)',s)
 if m:return sorted(map(len,hands.values()))==sorted([int(m[1]),int(m[2])])
 m=re.fullmatch(r'(.*?) en (Est|Ouest)',s)
 if m:return set(ranks(m[1]))<=hands[m[2]]
 m=re.fullmatch(r'(.*?) (ensemble|séparés)',s)
 if m:return any(set(ranks(m[1]))<=h for h in hands.values())==(m[2]=='ensemble')
 raise ValueError(s)
worlds=0;chars=[0,0]
for x in json.load(open('audit_v100_cases.json'))+json.load(open('synthetic.json')):
 c=x['c'];rs=c['missing'];lo=[r for r in rs if r<6]; front='Ouest' if c['front_seat']==3 else 'Est';back='Est' if front=='Ouest' else 'Ouest'
 win=set()
 for g in c['groups']:
  opts=itertools.combinations(lo,g['low_count']) if g['all_low'] else g['low_options']
  for p in opts:win.add(frozenset(g['high']+list(p)))
 assert len(win)==c['world_count']
 expect=set()
 for w in range(1<<len(rs)):
  f=frozenset(r for i,r in enumerate(rs) if w>>i&1);b=set(rs)-f
  true=(f in win)==(x['now']['kind']=='exact')
  actual=parse(x['now']['text'],{front:f,back:b})
  assert actual==true,(x['input'],x['now']['text'],f,actual,true)
  if actual:expect.add(w)
  worlds+=1
 assert expect==set(x['now']['worlds'])
 chars[0]+=len(x['old']['text']);chars[1]+=len(x['now']['text'])
print('Real + synthetic certificates,',worlds,'allocations, characters',chars)
