import json,re,itertools,math
rows=[json.loads(l)['body'] for l in open('render-corpus.jsonl') if json.loads(l).get('body')]
def mask(h):return [int(c)-2 for c in re.findall('[2-7]',h)]
def subs(a):
 for z in range(1<<len(a)):yield [r for i,r in enumerate(a) if z>>i&1]
variants=[]
for j in rows:
 a,b=mask(j['north']),mask(j['south'])
 for x in subs(a):
  for y in subs(b):
   if not x+y:continue
   explicit=set(a+b)-set(x+y);free=[r for r in range(6) if r not in explicit]
   if sorted(x)!=free[:len(x)] or sorted(y)!=free[len(x):len(x)+len(y)]:continue
   raw=[re.sub('[2-7]',lambda m:'' if int(m[0])-2 in omitted else m[0],h)+'x'*len(omitted) for h,omitted in ((j['north'],x),(j['south'],y))]
   total=math.comb(len(free),len(x))*math.comb(len(free)-len(x),len(y))
   if total<=1:continue
   variants.append({'input':raw,'concrete':[j['north'],j['south']],'total':total,'j':{**j,'pattern':{'generic':True,'invariant':False,'total':total,'tested':1,'difference':False}}})
print(len(variants));json.dump(variants,open('generic-corpus.json','w'),separators=(',',':'))
