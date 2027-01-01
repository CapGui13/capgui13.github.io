"""Independent native advanced requests and playguide oracle, both orientations."""
import json,sys,engine

def call(action,a,b,**kw):
 r=json.loads(engine.web_call(json.dumps(dict(action=action,n=a,s=b,**kw))))
 assert r['status']==200,r
 return r['body']
refs=[]
for a,b in [('ARV','4'),('4','ARV'),('A98xx','R54'),('R54','A98xx'),('ARD10987','-'),('-','ARD10987'),('A','R'),('R','A')]:
 engine._cache.data.clear()  # clean local native cache, not production storage
 root=call('recover',a,b);g=dict(n=root['north'],s=root['south'],target=0,observed=[])
 a,b=g['n'],g['s']
 joint=call('joint',a or '-',b or '-')
 dep=call('departures',a or '-',b or '-',targets=[r['target'] for r in root['curve'] if r['percent'] is not None])
 ref=call('playguide',a or '-',b or '-',target=0,history=[])
 full=call('combination',a or '-',b or '-',deep=True)
 refs.append(dict(root=root,full=full,g=g,joint=joint,dep=dep,ref=ref))
 print(a,b,joint['mean'],ref.get('best_fraction'),all(v[0] is not None for v in dep['root_actions'].values()),flush=True)
json.dump(refs,open(sys.argv[1],'w'),ensure_ascii=False)
