import sys,json,concurrent.futures,os
sys.path.insert(0,os.path.abspath('candidate-site/Maniements'));import engine as m

def run(x):
 if 'targets' not in x or any(r.get('interrupted') for r in x['targets']):return None
 try:
  m._cache=m.WebCache();m._dict=m.Dictionary(m._cache)
  r=json.loads(m.web_call(json.dumps(dict(action='hybrid-seed',n=x['n'],s=x['s'],seed={'layouts':x['layouts'],'result':x['targets']}))))
  if r['status']==200:return {'input':[x['n'],x['s']],'body':r['body']}
 except Exception as e:return {'input':[x['n'],x['s']],'error':str(e)}
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
  for r in pool.map(run,[json.loads(l) for l in open('rust.jsonl')]):
   if r:print(json.dumps(r,ensure_ascii=False),flush=True)
