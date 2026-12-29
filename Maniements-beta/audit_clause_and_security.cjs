// Usage: node audit_clause_and_security.cjs corpus1.jsonl [corpus2.jsonl ...]
// Independent natural-language parser for existing condition clauses and direct
// comparison of supplementary safety conditions to their own certificate.
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const src=fs.readFileSync(require('path').join(__dirname,'index.html'),'utf8'),ctx={esc:s=>String(s)};vm.createContext(ctx);
vm.runInContext(src.slice(src.indexOf('const condRank='),src.indexOf('function clarifyFirstTrick(')),ctx);
vm.runInContext(fs.readFileSync(require('path').join(__dirname,'safety-conditions.js'),'utf8'),ctx);
const files=process.argv.slice(2);
const rank=['2','3','4','5','6','7','8','9','10','V','D','R','A'];
const ids=(x)=>x.match(/10|[ARDV2-9]/g)?.map(r=>rank.indexOf(r))||[];
const split=(s,sep)=>{let level=0,start=0,out=[];for(let i=0;i<s.length;i++){if(s[i]==='(')level++;else if(s[i]===')')level--;if(level===0&&s.slice(i,i+sep.length)===sep){out.push(s.slice(start,i));start=i+sep.length;i=start-1;}}return out.length?[...out,s.slice(start)]:null;};
const strip=t=>{if(!t.startsWith('(')||!t.endsWith(')'))return t;let n=0;for(let i=0;i<t.length;i++){n+=t[i]==='('?1:t[i]===')'?-1:0;if(!n&&i<t.length-1)return t;}return strip(t.slice(1,-1));};
const countWord=x=>({second:2,seconde:2,troisième:3,quatrième:4,cinquième:5,sixième:6,septième:7})[x]??(+x.match(/dans (\d+) cartes/)?.[1]);
const rankList='(?:10|[ARDV2-9])(?: et (?:10|[ARDV2-9]))*';
const lengthRe='(?:second|seconde|troisième|quatrième|cinquième|sixième|septième|dans \\d+ cartes)';
function handFor(side,c,front,back){
 if(side==='chez le premier adversaire'||/^(?:placé|placée|placés)$/.test(side))return front;
 if(side==='chez le dernier adversaire'||/^mal placé(?:e|s)?$/.test(side))return back;
 if(side==='en Ouest')return c.front_seat===3?front:back;
 if(side==='en Est')return c.front_seat===1?front:back;
 throw Error('side '+side);
}
function textPred(raw,c,front,back){
 const t=strip(raw);let a;
 const sem=split(t,' ; ou ');if(sem)return sem.some(x=>textPred(x,c,front,back));
 if((a=t.match(/^répartition (\d+\/\d+(?: ou \d+\/\d+)*)$/))){
  return a[1].split(' ou ').includes(Math.max(front.length,back.length)+'/'+Math.min(front.length,back.length));
 }
 if((a=t.match(new RegExp('^('+rankList+') (sec|secs|sèche) (?:indifféremment d’un côté ou de l’autre|du même côté)$')))){
  const rs=ids(a[1]);return [front,back].some(h=>h.length===rs.length&&rs.every(r=>h.includes(r)));
 }
 if((a=t.match(new RegExp('^('+rankList+') ('+lengthRe+'), d’un côté ou de l’autre$')))){
  const r=ids(a[1])[0],n=countWord(a[2]);return [front,back].some(h=>h.length===n&&h.includes(r));
 }
 if((a=t.match(new RegExp('^('+rankList+') (du même côté|séparés)$')))){
  const rs=ids(a[1]);return a[2]==='du même côté'?[front,back].some(h=>rs.every(r=>h.includes(r))):front.includes(rs[0])!==front.includes(rs[1]);
 }
 const side='(?:chez le premier adversaire|chez le dernier adversaire|en Ouest|en Est|(?:mal )?placé(?:e|s)?)';
 if((a=t.match(new RegExp('^chicane ('+side+')$'))))return handFor(a[1],c,front,back).length===0;
 if((a=t.match(new RegExp('^('+rankList+') (sec|secs|sèche) ('+side+')$')))){
  const rs=ids(a[1]),h=handFor(a[3],c,front,back);return h.length===rs.length&&rs.every(r=>h.includes(r));
 }
 if((a=t.match(new RegExp('^('+rankList+') ('+lengthRe+') ('+side+')$')))){
  const rs=ids(a[1]),h=handFor(a[3],c,front,back);return h.length===countWord(a[2])&&rs.every(r=>h.includes(r));
 }
 if((a=t.match(new RegExp('^('+rankList+') ('+side+')$')))){
  const rs=ids(a[1]),h=handFor(a[2],c,front,back);return rs.every(r=>h.includes(r));
 }
 if((a=t.match(new RegExp('^(\\d+) cartes? ('+side+')$'))))return handFor(a[2],c,front,back).length===+a[1];
 const or=split(t,' ou ');if(or)return or.some(x=>textPred(x,c,front,back));
 const and=split(t,' + ');if(and)return and.every(x=>textPred(x,c,front,back));
 throw Error('unparsed: '+t);
}
function exactAtom(a,c,front,back){
 const h=a.side==='front'?front:back;
 switch(a.kind){
  case 'position':return h.includes(a.rank);
  case 'count':return h.length===a.count;
  case 'short':return h.length===a.ranks.length&&a.ranks.every(r=>h.includes(r));
  case 'split':return Math.max(front.length,back.length)===Math.max(...a.counts)&&Math.min(front.length,back.length)===Math.min(...a.counts);
  default:throw Error('atom '+JSON.stringify(a));
 }
}

{
let formulas=0,worlds=0,bad=[];
for(const fn of files){
 const rows=fs.readFileSync(fn,'utf8').split('\n').filter(l=>l.startsWith('RESULT ')).map(l=>JSON.parse(l.slice(7)));
 for(const {input,body:j} of rows)for(const d of [...(j?.rows||[]),...(j?.curve||[])]){
  const c=d.success_conditions;if(!c?.clauses?.length)continue;
  const failure=ctx.singleClauseFailure(c);const text=failure?.text??ctx.condFormula(c);formulas++;
  for(let w=0;w<2**c.missing.length;w++){
   const front=c.missing.filter((_,i)=>Math.floor(w/2**i)%2),back=c.missing.filter((_,i)=>!(Math.floor(w/2**i)%2));
   const expect=c.clauses.some(cl=>cl.every(a=>exactAtom(a,c,front,back)));let got;
   try{got=textPred(text,c,front,back);if(failure)got=!got;}catch(e){bad.push({input,t:d.target,text,error:e.message});break;}
   if(got!==expect){bad.push({input,t:d.target,text,front,back,expect,got});break;}worlds++;
  }
 }
}
console.log('Clause expressions',JSON.stringify({formulas,worlds,bad:bad.length,first:bad.slice(0,30)},null,2));
if(bad.length)process.exitCode=1;

}
{
let checked=0,worlds=0,clauses=0,groups=0,missing=0,bad=[];
for(const fn of files){
 const rows=fs.readFileSync(fn,'utf8').split('\n').filter(l=>l.startsWith('RESULT ')).map(l=>JSON.parse(l.slice(7)));
 for(const {input,body:j} of rows)for(const d of (j?.rows||j?.curve||[])){
  const s=d.safety;if(!s)continue;
  const t=j.curve.find(x=>x.target===d.target);if(!t)continue;
  const c=ctx.safetyMaskConditions(s,t,j);if(!c){missing++;continue;}
  checked++;
  const known=[...ids(j.north),...ids(j.south)],ranks=rank.map((_,i)=>i).filter(r=>!known.includes(r)),N=1<<ranks.length,F=N-1;
  const raw=(BigInt(s.need)>>BigInt((t.target-1)*N))&((1n<<BigInt(N))-1n);
  const guaranteed=(BigInt(s.need)>>BigInt((s.guaranteed-1)*N))&((1n<<BigInt(N))-1n);
  assert.equal(guaranteed,(1n<<BigInt(N))-1n);
  let groupWorlds=null,formula=null;
  if(c.clauses?.length){clauses++;formula=ctx.condFormula(c)}
  else if(c.groups?.length){groups++;groupWorlds=ctx.groupedConditionWorlds(c);assert(groupWorlds);}
  else throw Error('missing exact conditions');
  for(let w=0;w<N;w++){
   const fw=s.lead[0]===2?w:F^w,front=ranks.filter((_,k)=>fw&(1<<k)),back=ranks.filter((_,k)=>!(fw&(1<<k)));
   const win=!!(raw&(1n<<BigInt(w)));
   let got;
   if(formula!==null){got=textPred(formula,c,front,back);assert.equal(got,c.clauses.some(cl=>cl.every(a=>exactAtom(a,c,front,back))));}
   else{const assignment=c.missing.reduce((m,r,i)=>m|(front.includes(r)?1<<i:0),0);got=groupWorlds.sets.has(assignment);}
   assert.equal(got,win,JSON.stringify({input,target:t.target,front,back,got,win,c}));worlds++;
  }
 }
}
console.log('PASS safety own certificates',JSON.stringify({checked,clauses,groups,worlds,missing}));

}
