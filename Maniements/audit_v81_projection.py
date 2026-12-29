import argparse,importlib.util,json,sys,time
from pathlib import Path
parser=argparse.ArgumentParser(description='Project exact stored safety certificates; no numerical rerun.');parser.add_argument('corpora',nargs='+');parser.add_argument('--out',default='safety_plans.json');args=parser.parse_args()
src=Path(__file__).with_name('engine.py');spec=importlib.util.spec_from_file_location('new',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
cases=[json.loads(l[7:]) for fn in args.corpora for l in open(fn) if l.startswith('RESULT ')]
results=[];start=time.monotonic();total=0
for x in cases:
 j=x['body'];rows=[r for r in j.get('rows',j['curve']) if r.get('safety')]
 if not rows:continue
 a,b=m.materialize(*x['input'])[0][0];ca,cb,flip=m.canonical(a,b)
 certs=[{'safety':r['safety'],'fraction':r['fraction']} for r in rows]
 total+=len(certs)
 out=json.loads(m.web_call(json.dumps({'action':'safety-teaching','n':a,'s':b,'certificates':certs})))
 assert out['status']==200,out
 if out['body']['plans']:results.append({'input':x['input'],'payload':j,'response':out['body']})
 print(x['input'],len(certs),len(out['body']['plans']),round(time.monotonic()-start,2),flush=True)
Path(args.out).write_text(json.dumps(results,ensure_ascii=False))
print('PASS',sum(len(r['response']['plans']) for r in results),'of',total,'plans in',len(results),'holdings',round(time.monotonic()-start,2),flush=True)
