import json,sys
from pathlib import Path
from fractions import Fraction
src=Path(sys.argv[1]); dest=Path(sys.argv[2]); data={};seen=set()
for p in sys.argv[3:]:
 for l in open(p):
  x=json.loads(l)
  if not x['ok']:continue
  k=(x['f'],x['t'],tuple(x['w']))
  if k in seen:continue
  seen.add(k)
  row=[x['w'], [x['n1'],x['s1'],x['native'][0]['best'],str(Fraction(x['native'][0]['score']))],[x['n2'],x['s2'],x['native'][1]['best'],str(Fraction(x['native'][1]['score']))]]
  data.setdefault(x['f'],{}).setdefault(str(x['t']),[]).append(row)
text=(src/'spot-alerts.js').read_text()+'\n// Witnesses with all legal departures independently certified by TargetSolver.\nconst SPOT_DEPARTURE_EXAMPLES='+json.dumps(data,separators=(',',':'))+''';
function spotDepartureExample(aa,bb,target,gap){
 if(!gap||aa.error||bb.error||!(aa.xs||bb.xs))return null;
 let a=spotFamily(aa),b=spotFamily(bb),key=a.key+'|'+b.key,reverse=false;
 if(!SPOT_ALERT_TABLE[key]){[a,b]=[b,a];key=a.key+'|'+b.key;reverse=true;}
 const compatible=(x,y,z,w)=>(x&a.mask)===a.mask&&(z&a.mask)===a.mask&&(y&b.mask)===b.mask&&(w&b.mask)===b.mask;
 for(const [w,low,high] of SPOT_DEPARTURE_EXAMPLES[key]?.[target]||[]){
  if(w[0]!==gap)continue;
  const [,x,y,z,q]=w;
  const normal=compatible(x,y,z,q),mirror=a.key===b.key&&compatible(y,x,q,z);
  if(!normal&&!mirror)continue;
  const sw=reverse!==(!normal&&mirror);
  const fr=s=>s.replaceAll('K','R').replaceAll('Q','D').replaceAll('J','V').replaceAll('T','10');
  const one=([n,s,best,f])=>{
   const side=best[0][0],rank=best.map(k=>fr(k.slice(2))).sort((a,b)=>['A','R','D','V','10','9','8','7','6','5','4','3','2'].indexOf(a)-['A','R','D','V','10','9','8','7','6','5','4','3','2'].indexOf(b));
   const upper=(side==='N')!==sw, [p,d='1']=f.split('/');
   return {hands:fr(sw?s:n)+' / '+fr(sw?n:s),side:upper?'main haute':'main basse',cards:rank.join(' ou '),percent:(100*Number(p)/Number(d)).toFixed(2).replace('.',',')};
  };
  return [one(low),one(high)];
 }
 return null;
}
'''
(dest/'spot-alerts.js').write_text(text)
p=src/'index.html';s=p.read_text();old=':goalDetail(t,j,guaranteeDetail(t)))';new=':goalDetail(t,j,guaranteeDetail(t))+spotExampleHTML(a,b,t.target,alerts[t.target]))';assert s.count(old)==1;s=s.replace(old,new)
start='function objectiveHTML(j,progress=false,preferred=null,preview=false,detailTargets=null){'
assert s.count(start)==1;s=s.replace(start,'''function spotExampleHTML(a,b,target,gap){
 const examples=spotDepartureExample(a,b,target,gap);
 if(!examples)return '';
 return '<p class="muted strategic-spot-example"><b>Exemples de départs optimaux :</b> '+examples.map(e=>esc(e.hands+' : '+e.cards+' ('+e.side+', '+e.percent+' %)')).join(' ; ') +'.</p>';
}
'''+start)
(dest/'index.html').write_text(s)
print('certified witnesses',len(seen))
