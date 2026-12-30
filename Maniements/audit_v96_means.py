import sys,json,concurrent.futures,os
sys.path.insert(0,os.path.abspath('candidate-site/Maniements'));import engine as m
cases=[('Q962','3'),('3','Q962'),('Q95','4'),('Q93','2'),('J8543','7'),('JT642','5'),('Q9863','2'),('KQJ87','5'),('JT765','3'),('K95','43')]
def run(x):
 m._cache=m.WebCache();m._dict=m.Dictionary(m._cache);r=json.loads(m.web_call(json.dumps(dict(action='joint',n=x[0],s=x[1]))));return {'input':x,'status':r['status'],'body':r.get('body')}
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
  for r in pool.map(run,cases): print(json.dumps(r,ensure_ascii=False),flush=True)
