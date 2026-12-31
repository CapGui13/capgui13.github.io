"""Independent truth-table check of rendered French clause expressions."""
import itertools,json,re
from pathlib import Path
R='23456789TVDRA'
ORD={'sec':1,'sèche':1,'second':2,'seconde':2,'troisième':3,'quatrième':4,'cinquième':5,'sixième':6,'septième':7,'huitième':8}
def cards(s):
    if not re.fullmatch(r'(?:[ARDV2-9]|10)(?:(?:, | et | ou )(?:[ARDV2-9]|10))*',s):raise ValueError(s)
    return [R.index(x.replace('10','T')) for x in re.findall(r'10|[ARDV2-9]',s)]
def parse(s,h):
    if ' ; ou ' in s:return any(parse(x,h) for x in s.split(' ; ou '))
    # '+' is a conjunctive separator; an old clause may include explicitly
    # parenthesized same-hand alternatives.
    if ' + ' in s:return all(parse(x,h) for x in s.split(' + '))
    if s.startswith('(') and s.endswith(')'):return parse(s[1:-1],h)
    m=re.fullmatch(r'répartition (.+)',s)
    if m:return any(sorted(map(len,[h['front'],h['back']]))==sorted(map(int,x.split('/'))) for x in m[1].split(' ou '))
    m=re.fullmatch(r'(.*?) (ensemble|séparés)',s)
    if m:return any(set(cards(m[1]))<=h[x] for x in ('front','back'))==(m[2]=='ensemble')
    def length(n,comparison,k):return n>=k if comparison=='au moins ' else n<=k if comparison=='au plus ' else n==k
    side=r'(chez le premier adversaire|chez le dernier adversaire|en Est|en Ouest)'
    m=re.fullmatch(r'(au moins |au plus )?(\d+) cartes? '+side+r'(?: dont (.+))?',s)
    if m:
        hand=h[m[3]]
        if not length(len(hand),m[1],int(m[2])):return False
        if not m[4]:return True
        t=m[4]
        if ' et au moins l’une des cartes ' in t:
            a,b=t.split(' et au moins l’une des cartes ');return set(cards(a))<=hand and bool(set(cards(b))&hand)
        return bool(set(cards(t))&hand) if ' ou ' in t else set(cards(t))<=hand
    m=re.fullmatch(r'chicane '+side,s)
    if m:return not h[m[1]]
    m=re.fullmatch(r'(.+?) dans une même main (d’au moins|d’au plus|de) (\d+) cartes',s)
    if m:return any(set(cards(m[1]))<=h[x] and length(len(h[x]),{'d’au moins':'au moins ','d’au plus':'au plus ','de':None}[m[2]],int(m[3])) for x in ('front','back'))
    m=re.fullmatch(r'(.+?) secs du même côté',s)
    if m:return any(set(cards(m[1]))==h[x] for x in ('front','back'))
    m=re.fullmatch(r'(.+?) (au moins |au plus )?('+ '|'.join(ORD)+r') d’un côté ou de l’autre',s)
    if m:return any(set(cards(m[1]))<=h[x] and length(len(h[x]),m[2],ORD[m[3]]) for x in ('front','back'))
    m=re.fullmatch(r'(.+?) dans (?:une main d’(au moins |au plus ))?(\d+) cartes '+side,s)
    if m:return set(cards(m[1]))<=h[m[4]] and length(len(h[m[4]]),m[2],int(m[3]))
    m=re.fullmatch(r'(.+?) (au moins |au plus )?('+ '|'.join(ORD)+r'|secs) '+side,s)
    if m:return set(cards(m[1]))<=h[m[4]] and length(len(h[m[4]]),m[2],len(cards(m[1])) if m[3]=='secs' else ORD[m[3]])
    m=re.fullmatch(r'(.+?) (secs?|sèche) (mal )?placé(?:s|e)?',s)
    if m:return set(cards(m[1]))==h['back' if m[3] else 'front']
    m=re.fullmatch(r'(.+?) (mal )?placé(?:s|e)?',s)
    if m:
        hand=h['back' if m[2] else 'front'];return bool(set(cards(m[1]))&hand) if ' ou ' in m[1] else set(cards(m[1]))<=hand
    m=re.fullmatch(r'(.+?) '+side,s)
    if m:
        hand=h[m[2]];return bool(set(cards(m[1]))&hand) if ' ou ' in m[1] else set(cards(m[1]))<=hand
    raise ValueError(s)
def cert(c,h):
    def atom(a):
        if a['kind']=='split':return sorted(map(len,[h['front'],h['back']]))==sorted(a['counts'])
        hand=h[a['side']]
        if a['kind']=='position':return a['rank'] in hand
        if a['kind']=='count':return len(hand)==a['count']
        if a['kind']=='short':return hand==set(a['ranks'])
        raise ValueError(a)
    return any(all(atom(a) for a in cl) for cl in c['clauses'])
def check(rows):
    n=0;chars=[0,0];checks=0
    for x in rows:
        new=x.get('compact')
        if not new or x.get('single'):continue
        c=x['c'];rs=c['missing'];front='en Ouest' if c['front_seat']==3 else 'en Est';back='en Est' if front=='en Ouest' else 'en Ouest';worlds=set()
        for w in range(1<<len(rs)):
            f={r for i,r in enumerate(rs) if w>>i&1};b=set(rs)-f
            h={'front':f,'back':b,front:f,back:b,'chez le premier adversaire':f,'chez le dernier adversaire':b}
            a=parse(new['text'],h);want=cert(c,h)==(new['kind']=='exact')
            assert a==want,(new['text'],c,f,a,want)
            if a:worlds.add(w)
            checks+=1
        assert worlds==set(new['worlds'])
        assert len(new['text'])+(20 if new['kind']=='failure' else 0)+14<len(x['formula'])
        chars[0]+=len(x['formula']);chars[1]+=len(new['text']);n+=1
    return n,checks,chars
if __name__=='__main__':
    for p in ['candidate-formulas.json','synthetic-formulas.json']:
        print(p,check(json.loads(Path(p).read_text())))
