"""Native V79 exact regression. Run python audit_v79.py; no network."""
import json
import engine as m
from fractions import Fraction as F
cases=[
 ('R9','A107654',4,['N:K','S:4'],['451/460','0','9/460','0']),
 ('R9','A107654',5,['N:K','S:4'],['169/230','39/460','39/460','11/115']),
 ('RV97','643',2,['N:K','S:6'],['649/1610','13/805','949/4025','2777/8050']),
 ('D9','V87532',4,['S:2','S:7'],['611/1150','0','0','539/1150']),
 ('AV3','RX5',3,['S:5','N:3'],['39/4025','1993/4025','1993/4025','0'])]
for a,b,t,actions,expected in cases:
 def invoke(a,b,actions):
  x=json.loads(m.web_call(json.dumps({'action':'linecompare','n':a,'s':b,'target':t,'actions':actions})))
  assert x['status']==200,x;return x['body']
 x=invoke(a,b,actions);y=invoke(b,a,[m.flip_action(v) for v in actions]);z=invoke(a,b,actions[::-1])
 actual=[F(c['fraction']) for c in x['categories']]
 assert actual==list(map(F,expected)),(a,b,t,actual,expected)
 assert [c['fraction'] for c in x['categories']]==[c['fraction'] for c in y['categories']]
 assert [x['categories'][i]['fraction'] for i in [0,2,1,3]]==[c['fraction'] for c in z['categories']]
 for i,c in enumerate(x['categories']):
  assert sum(F(g['fraction']) for g in c['groups'])==F(c['fraction'])
  assert c['count']==sum(g['count'] for g in c['groups'])
  if i in (1,2):
   assert sorted(tuple(l) for g in c['groups'] for l in g['layouts'])==sorted(tuple(l[::-1]) for g in y['categories'][i]['groups'] for l in g['layouts'])
 print('PASS',a,b,t,actual,flush=True)
 for wrong in [['N:2','S:3'],[actions[0],actions[0]],['bad','N:A']]:
  if wrong==actions:continue
  j=json.loads(m.web_call(json.dumps({'action':'linecompare','n':a,'s':b,'target':t,'actions':wrong})))
  assert j['status']==400,(wrong,j)
print('PASS 5 cases × orientations × swap, exact allocations and validation',flush=True)

# Defender observation exact conditional and return to initial state.
def call(action,**kw):
 x=json.loads(m.web_call(json.dumps(dict(action=action,n='R9',s='A107654',**kw))))
 assert x['status']==200,x
 return x['body']
assert call('playguide',target=4,history=[])['best_fraction']=='1'
assert call('playguide',target=4,history=[[2,'A']])['best_fraction']=='221/230'
assert call('playguide',target=4,history=[[2,'A'],[3,'D']])['best_fraction']=='1'
print('PASS conditional probabilities')
