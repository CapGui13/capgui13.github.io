import sys,json,collections,itertools
sys.path.insert(0,'site/Maniements')
from engine import Dictionary,materialize,observed_rank,frcard
D=Dictionary.__new__(Dictionary)
corpus={(b['north'],b['south']):b for l in open('render-corpus.jsonl') if (b:=json.loads(l).get('body'))}
findings=json.load(open('played_findings2.json'))
seen=set();counts=collections.Counter();details=[]
for x in findings:
 n,s,t=x['n'],x['s'],x['target'];k=(n,s,t)
 if k in seen:continue
 seen.add(k);j=corpus[n,s];d=next(d for d in j['curve'] if d['target']==t)
 root=d.get('first_action') or d.get('witness_first_action');assert root
 lead=0 if root[0]=='N' else 2;rr=frcard(observed_rank(root[2]));replies=dict(d['first_replies']);a,b=materialize(n,s)[0][0];known={observed_rank(c) for c in a+b};m=[frcard(r) for r in range(13) if r not in known];assert set(replies)==set(m)|{'chicane'}
 maxlen=max(len(a),len(b));assert t in (1,maxlen)
 table={tuple(pair):row['lead'] for row in d['suites']['second'] for cond in row['conditions'] for pair in cond['pairs']}
 for f,l in itertools.product(['chicane']+m,repeat=2):
  if f==l:continue
  second=replies[f];ranks=[observed_rank(z) if z!='chicane' else -1 for z in [rr,f,second,l]];won=max(ranks) in [ranks[0],ranks[2]];terminal=(t==1 and won) or (t==maxlen and not won);p=tuple(ranks[i] for i in [1,3]);assert p in table;counts['observations']+=1
  if not terminal and not x['nonterminal']:continue
  hist=[[lead,rr],[(lead+1)%4,f],[(lead+2)%4,second],[(lead+3)%4,l]]
  v=D.playguide(n,s,t,hist);counts['native']+=1
  if terminal:
   assert v['objective_status']==('achieved' if t==1 else 'impossible'),(k,hist,v['objective_status']);assert v['best_fraction']==('1' if t==1 else '0'),(k,hist,v.get('best_fraction'));counts['terminal']+=1
  else:
   card=frcard(table[p][1]);choices=[c for c in v['choices'] if c['card']==card];assert choices and any(c['quality']=='optimal' or c.get('fraction')==v['best_fraction'] for c in choices),(k,hist,card,v);counts['live_fallback']+=1
 counts['goals']+=1
print(dict(counts))
