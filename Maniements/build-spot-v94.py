import json,sys,re
from pathlib import Path
base=Path(sys.argv[1]);out=Path(sys.argv[2]);rows=[r for r in map(json.loads,open(sys.argv[3])) if r['verified']];data={};D=10400600
for r in rows:
 a,b=r['best']['a'],r['best']['b']; mask=lambda s:sum(1<<(int(c)-2) for c in s if c in '234567');entry=[round((b['score']-a['score'])*100/D,4),mask(a['n']),mask(a['s']),mask(b['n']),mask(b['s'])];data.setdefault(r['family'],{}).setdefault(str(r['t']),[]).append(entry)
s=(base/'spot-alerts.js').read_text();s=s.replace('function spotFamily(info){','// Témoins supplémentaires certifiés indépendamment : uniquement si le premier témoin est incompatible.\nconst SPOT_PARTIAL_WITNESSES='+json.dumps(data,separators=(',',':'))+';\nfunction spotFamily(info){');s=s.replace('let a=spotFamily(aa),b=spotFamily(bb),rs=SPOT_ALERT_TABLE[a.key+\'|\'+b.key];','let a=spotFamily(aa),b=spotFamily(bb),rs=SPOT_ALERT_TABLE[a.key+\'|\'+b.key];');s=s.replace('if(compatible(al,bl,ah,bh)||(a.key===b.key&&compatible(bl,al,bh,ah)))result[target]=gap;', '''if(compatible(al,bl,ah,bh)||(a.key===b.key&&compatible(bl,al,bh,ah)))result[target]=gap;
  else for(const [extra,x,y,z,w] of SPOT_PARTIAL_WITNESSES[a.key+'|'+b.key]?.[target]||[]){
   if(compatible(x,y,z,w)||(a.key===b.key&&compatible(y,x,w,z)))result[target]=Math.max(result[target]||0,extra);
  }''');out.write_text(s);print('certified additional pairs',len(rows))
