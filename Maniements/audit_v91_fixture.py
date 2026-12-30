import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import engine as e
data=[json.loads(l) for l in open(sys.argv[1])]
selected=[r for r in data if (r['n'],r['s']) in [('KJ832','T7'),('Q4','987532'),('Q9','A76532'),('K9','AT7654'),('AQT82','3')]]
selected+=data[:80]
records={};success=0
for r in selected:
 n,s=r['n'],r['s'];q={'action':'hybrid-seed','n':n,'s':s,'seed':{'layouts':r['layouts'],'result':r['targets']}}
 v=json.loads(e.web_call(json.dumps(q)))
 if v['status']!=200:continue
 b=v['body'];success+=1
 cert=[{'safety':x['safety'],'fraction':x['fraction']} for x in b['curve'] if x.get('safety')]
 witnesses=[x['target'] for x in b['curve'] if x.get('witness_first_action') and x.get('first_replies') and x.get('suites',{}).get('second')]
 if cert or witnesses:records[n+'/'+s]={'n':b['north'],'s':b['south'],'certificates':cert,'targets':witnesses}
 if success%10==0:print(success,len(e.cache_export()),flush=True)
open(sys.argv[2],'w').write(json.dumps({'snapshot':e.cache_export(),'records':records}))
print('done',success,len(e.cache_export()),len(records),flush=True)
