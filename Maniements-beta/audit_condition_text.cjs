// Usage: node audit_condition_text.cjs corpus1.jsonl
// Independent parser of grouped condition prose; compare every candidate allocation.
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const src=fs.readFileSync(require('path').join(__dirname,'index.html'),'utf8'),ctx={esc:s=>String(s)};vm.createContext(ctx);
vm.runInContext(src.slice(src.indexOf('const condRank='),src.indexOf('function clarifyFirstTrick(')),ctx);
const files=fs.readFileSync(process.argv[2]||'corpus1.jsonl','utf8').split('\n').filter(l=>l.startsWith('RESULT ')).map(l=>JSON.parse(l.slice(7)));
const ranks=['2','3','4','5','6','7','8','9','10','V','D','R','A'];
const strip=t=>{if(!t.startsWith('(')||!t.endsWith(')'))return t;let n=0;for(let i=0;i<t.length;i++){n+=t[i]==='('?1:t[i]===')'?-1:0;if(!n&&i<t.length-1)return t;}return strip(t.slice(1,-1));};
function split(t,sep){let d=0,out=[],start=0;for(let i=0;i<t.length;i++){if(t[i]==='(')d++;else if(t[i]===')')d--;if(!d&&t.startsWith(sep,i)){out.push(t.slice(start,i));start=i+sep.length;i=start-1;}}return out.length?[...out,t.slice(start)]:null;}
const cards=t=>(t.match(/10|[ARDV2-9]/g)||[]).map(r=>ranks.indexOf(r));
function rankPred(raw,hand){
 const t=strip(raw);let a;
 if((a=t.match(/^au moins (\d+) des cartes (.+)$/)))return cards(a[2]).filter(r=>hand.includes(r)).length>=+a[1];
 if((a=t.match(/^(.+) (?:secs?|sèche)$/)))return cards(a[1]).length===hand.length&&cards(a[1]).every(r=>hand.includes(r));
 // Compound list with no parentheses: commas share the explicit final
 // conjunct/disjunct, so A, D ou 10 is one OR group.
 if(/^(?:10|[ARDV2-9])(?:(?:, | et | ou )(?:10|[ARDV2-9]))*$/.test(t)){
  return t.includes(' ou ')?cards(t).some(r=>hand.includes(r)):cards(t).every(r=>hand.includes(r));
 }
 const and=split(t,' et ');if(and)return rankPred(and[0],hand)&&rankPred(and.slice(1).join(' et '),hand);
 const or=split(t,' ou ');if(or)return or.some(x=>rankPred(x,hand));

 throw Error('rank predicate '+t);
}
function lengthPred(t,len){const a=t.match(/^(?:(au moins|au plus) )?(\d+) cartes?$/);if(!a)return null;return a[1]==='au moins'?len>=+a[2]:a[1]==='au plus'?len<=+a[2]:len===+a[2];}
function atom(raw,west,east){
 const t=strip(raw);let a;
 const and=split(t,' + ');if(and)return and.every(x=>atom(x,west,east));
 if((a=t.match(/^répartition (\d+)\/(\d+)$/)))return Math.max(west.length,east.length)===+a[1]&&Math.min(west.length,east.length)===+a[2];
 if((a=t.match(/^(.*?) en (Ouest|Est) dont (.*)$/))){
  const hand=a[2]==='Ouest'?west:east;return lengthPred(a[1],hand.length)&&rankPred(a[3],hand);
 }
 if((a=t.match(/^(.*?) en (Ouest|Est)$/))){
  const hand=a[2]==='Ouest'?west:east,txt=a[1];if(txt==='chicane')return hand.length===0;
  let m;if((m=txt.match(/^(.*?) exactement$/)))return cards(m[1]).length===hand.length&&cards(m[1]).every(r=>hand.includes(r));
  if((m=txt.match(/^(?:(.*?) avec )?(une|\d+) petite(?:s)? carte(?:s)? seulement$/))){
   const high=cards(m[1]||''),n=m[2]==='une'?1:+m[2]; return hand.length===high.length+n&&hand.filter(r=>r<6).length===n&&high.every(r=>hand.includes(r));
  }
  const len=lengthPred(txt,hand.length);if(len!==null)return len;
  return rankPred(txt,hand);
 }
 throw Error('unparsed '+t);
}
let groups=0,n=0,unprojected=0,mutations=0;const checked=new Set();
for(const r of files)for(const d of [...(r.body?.rows||[]),...(r.body?.curve||[])]){
 const c=d.success_conditions;if(!c?.groups?.length)continue;const s=ctx.groupedConditionSummary(c);
 if(!s){unprojected++;continue;}
 const worlds=new Set(s.worlds);let exactWinners=0;
 const key=JSON.stringify(c);
 if(!checked.has(key)){
  checked.add(key);
  assert.equal(ctx.groupedConditionSummary({...c,world_count:c.world_count+1}),null);
  assert.equal(ctx.groupedConditionSummary({...c,groups:[...c.groups,c.groups[0]]}),null);
  assert.equal(ctx.groupedConditionSummary({...c,missing:[...c.missing.slice(1),15]}),null);
  mutations+=3;
 }
 for(let w=0;w<2**c.missing.length;w++){
  const front=c.missing.filter((_,i)=>Math.floor(w/2**i)%2),back=c.missing.filter((_,i)=>!(Math.floor(w/2**i)%2)),
   [west,east]=c.front_seat===3?[front,back]:[back,front];
  let got;try{got=s.text.split(' ; ou ').some(x=>atom(x,west,east));}catch(e){throw Error(JSON.stringify({input:r.input,target:d.target,text:s.text,err:e.message}));}
  assert.equal(got,worlds.has(w),JSON.stringify({input:r.input,target:d.target,text:s.text,west,east}));
  // Independently decode the original exact groups by inspecting holdings.
  const hi=front.filter(r=>r>=6),lo=front.filter(r=>r<=5);
  const hits=c.groups.filter(g=>g.count===front.length&&g.high.length===hi.length&&g.high.every(x=>hi.includes(x))&&g.low_count===lo.length&&(g.all_low||g.low_options.some(xs=>xs.length===lo.length&&xs.every(x=>lo.includes(x)))));
  assert(hits.length<=1);const win=hits.length===1;if(win)exactWinners++;
  if(s.kind==='exact')assert.equal(got,win);
  else if(s.kind==='failure')assert.equal(got,!win);
  else if(s.kind==='necessary')assert(!win||got);
  else if(s.kind==='sufficient')assert(!got||win);
  else throw Error('Unknown projection kind '+s.kind);
  n++;
 }
 assert.equal(exactWinners,c.world_count);
 groups++;
}
console.log('PASS independent natural-language and certificate parser',{groups,allocations:n,unprojected,mutations});
