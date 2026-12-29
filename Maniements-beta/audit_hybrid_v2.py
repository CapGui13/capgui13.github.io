import sys,json,time,copy,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import engine as m
cases=[json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines()]
def run(x,seed=None):
 c=m.Dictionary(m.WebCache());a,b=x['n'],x['s'];ts=time.perf_counter();seed=seed or {'layouts':x['layouts'],'result':x['targets']}
 try:r=m.rust_seed_query(c,a or '-',b or '-',seed)
 except (m.ComplexityLimit,AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,AttributeError):r=None
 if not r:assert not c.path.data;return {'n':a,'s':b,'fallback':True,'ms':1000*(time.perf_counter()-ts)}
 assert r['exact'] and r['hybrid_seed'] and len(c.path.data)==2
 assert all(abs(z['percent']-(x.get('reference') or {str(y['target']):100*y['score']/y['total'] for y in x['targets']})[str(z['target'])])<1e-8 for z in r['curve'])
 return {'n':a,'s':b,'ms':1000*(time.perf_counter()-ts),'rust':x['ms'],'body':r}
if __name__=='__main__':
 for x in cases:print(json.dumps(run(x),ensure_ascii=False),flush=True)
 # Numeric attacks and orientation mismatch may never be persisted.
 x=next(x for x in cases if x['n']=='AK92' and x['s']=='T43');seed={'layouts':x['layouts'],'result':x['targets']}
 for mode in ('score','world','duplicate','target','hand','guarantee','denom','incomplete','lead-score','lead-missing','lead-seat','lead-duplicate'):
  z=copy.deepcopy(seed)
  if mode=='score':z['result'][0]['score']-=1
  if mode=='world':z['layouts'][0]['weight']+=1
  if mode=='duplicate':z['layouts'][1]=z['layouts'][0]
  if mode=='target':z['result'][0]['target']=2
  if mode=='hand':z['result'][0]['north']='A'
  if mode=='guarantee':z['result'][0]['guarantee'][0]=99
  if mode=='denom':z['result'][0]['total']-=1
  if mode=='incomplete':z['result'].pop()
  if mode=='lead-score':z['result'][0]['leads'][0]['score']=z['result'][0]['total']+1
  if mode=='lead-missing':z['result'][0]['leads'].pop()
  if mode=='lead-seat':z['result'][0]['leads'][0]['seat']='West'
  if mode=='lead-duplicate':z['result'][0]['leads'].append(z['result'][0]['leads'][0])
  assert run(x,z)['fallback'],mode
 print('PASS 12 corrupt payloads not cached',flush=True)
