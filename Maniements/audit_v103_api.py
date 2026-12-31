import sys,json,random
sys.path.insert(0,'baseline-site/Maniements')
from engine import Dictionary
# The API's 0.20s defender budget may omit a fraction; compare all
# nonnumeric fields and any available exact fraction with independent oracle.
rng=random.Random(3106)
rows=json.load(open('oracle-diverse.json'));by={}
for row in rows:
 g=row['g'];by.setdefault((g['n'],g['s']),[]).append(row)
d=Dictionary.__new__(Dictionary)
counts=dict(states=0,exact=0,missing=0,holdings=len(by))
for k,vs in by.items():
 for row in rng.sample(vs,min(8,len(vs))):
  g=row['g'];actual=d.playguide(g['n'],g['s'],g['target'],g['observed'])
  expected=row['expected'].copy()
  if 'best_fraction' not in actual:
   expected.pop('best_fraction');counts['missing']+=1
  else:counts['exact']+=1
  assert actual==expected,(g,actual,expected)
  counts['states']+=1
print(json.dumps(counts))
