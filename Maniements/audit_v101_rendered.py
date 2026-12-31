"""Cross-check all changed HTML condition paragraphs against certified text."""
import json,re,html
from pathlib import Path
from audit_v101_independent import check
raw=json.loads(Path('candidate-formulas.json').read_text())
capture=json.loads(Path('captured-formulas.json').read_text())
assert len(capture)==514
seen={json.dumps(x['c'],sort_keys=True):x for r in capture for x in r['certs']}
known={json.dumps(x['c'],sort_keys=True) for x in raw}
generated=[x for c,x in seen.items() if c not in known]
assert check(generated)==(2,128,[309,213])
print('All actually rendered certificates independently checked:',check(list(seen.values())))
def paras(h):return re.findall(r'<p class="condition-reason">(.*?)</p>',h,re.S)
def plain(s):return html.unescape(re.sub(r'<[^>]*>','',s.replace('<br>ou ',' ; ou '))).strip()
rows=json.loads(Path('browser-compare.json').read_text());assert len(rows)==514
n=0;changes=[]
for r,cap in zip(rows,capture):
 assert (r['n'],r['s'])==(cap['n'],cap['s'])
 texts={x['compact']['text']:x for x in cap['certs']}
 a,b=paras(r['old']['h']),paras(r['now']['h']);assert len(a)==len(b)
 for old,new in zip(a,b):
  if old==new:continue
  t=plain(new);label,phrase=t.split(' : ',1);phrase=phrase.rstrip('.')
  assert phrase in texts,(r['n'],r['s'],t)
  c=texts[phrase]['compact'];assert ('Échec' in label)==(c['kind']=='failure'),(label,c)
  n+=1;changes.append({'n':r['n'],'s':r['s'],'old':plain(old),'new':t})
Path('rendered-changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2))
print({'payloads_changed':sum(r['old']['h']!=r['now']['h'] for r in rows),'paragraphs_changed':n})
