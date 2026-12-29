// Node audit of the visible advice, using an independent phrase decoder.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'index.html'),'utf8'),ctx={};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname,'safety-conditions.js'),'utf8'),ctx);
vm.runInContext(src.slice(src.indexOf('const educationalRanks='),src.indexOf('function commonCashRound(')),ctx);
vm.runInContext(src.slice(src.indexOf('const naturalTrickMemo='),src.indexOf('function goalPct(')),ctx);
vm.runInContext(src.slice(src.indexOf('const safetyTeachingMemo='),src.indexOf('function safetyTeachingHTML(')),ctx);
const prior=fs.readFileSync(path.join(__dirname,'audit_advice_projection.cjs'),'utf8');
const ranks=['2','3','4','5','6','7','8','9','10','V','D','R','A'],names=['le 2','le 3','le 4','le 5','le 6','le 7','le 8','le 9','le 10','le Valet','la Dame','le Roi','l’As'];
const basicPredicate=Function('assert','ranks','names',prior.slice(prior.indexOf('function firstCondition'),prior.indexOf('function decodeAction')).replace("if(s==='Sinon')return ()=>true;","if(s==='Sinon')return ()=>true;const allied=s.match(/^(.*) a été joué(?:e)?$/);if(allied&&names.includes(allied[1]))return o=>o.played.includes(names.indexOf(allied[1]));")+';return predicate;')(assert,ranks,names);
const predicate=s=>basicPredicate(s)||basicPredicate(s.replace(/(?<!\()\b([ARDV2-9]|10) et ([ARDV2-9]|10) sont tombés/g,'($1 et $2 sont tombés)'));
const cards=s=>(s.match(/10|[ARDV2-9]/g)||[]).map(r=>ranks.indexOf(r)).sort((a,b)=>a-b);
function decode(title,rules,lead,holdings,raw){
 const seat=lead[0]/2,rank=lead[1],own=holdings[seat],other=holdings[1-seat],smallest=other[0]??-1;
 const literal=title.match(/^(?:Jouer|Présenter|Tirer) (l’As|le Roi|la Dame|le Valet|le 10|le [2-9])(?=[ .])/);
 if(literal)assert.equal(names.indexOf(literal[1]),rank,title);
 else{assert(title.startsWith('Jouer petit'),title);const low=own.filter(x=>x<=5);assert(low.includes(rank)&&low.at(-1)-low[0]+1===low.length,title);}
 let base=()=>smallest;const fork=title.match(/fourchette ([ARDV0-9]+(?:-[ARDV0-9]+)+)/);
 if(fork){const rr=fork[1].split('-').map(x=>ranks.indexOf(x)).sort((a,b)=>a-b);base=a=>rr.find(r=>r>a)??smallest;}
 else{const target=title.match(/ vers (l’As|le Roi|la Dame|le Valet|le 10|le [2-9])\./);if(target){const q=names.indexOf(target[1]);base=a=>a<q?q:smallest;}}
 for(const [card,reply] of raw){
  const rule=rules.find(r=>{const bits=r.condition.replace(/^Si le premier adversaire /i,'');return card===-1?bits.includes('défausse'):card<=5&&bits.includes('fournit petit')||(bits.match(/10|[ARDV2-9]/g)||[]).includes(ranks[card]);});
  let chosen=base(card);if(rule)chosen=rule.action==='défausser de l’autre main'?-1:rule.action==='fournir la plus petite carte'?smallest:names.indexOf(rule.action.replace(/^mettre /,''));
  assert.equal(chosen,reply,JSON.stringify({title,rules,card,reply,chosen,holdings,lead}));
 }
 return raw.length;
}
let count=0,firsts=0,seconds=0,observations=0,short=0,detailed=0,mutations=0,departures=0;
for(const {input,payload:j,response} of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){
 const hands=[cards(j.north),cards(j.south)],natural=ctx.goalState(j.curve,j).natural;
 for(const x of response.plans){
  const t=j.curve.find(t=>t.target===x.target),s=x.safety;if(s.guaranteed<=natural)continue;
  const p=x.plan,proof=ctx.computeSafetyTeachingPlan(p,s,t,j);assert(proof,JSON.stringify(input));count++;
  firsts+=decode(proof.first.title,proof.first.rules,p.lead,hands,p.replies);
  const source=p.lead[0]/2,first=new Map(p.replies);
  const next=proof.next;assert(next);if(next.single||next.rules)short++;else detailed++;
  for(const row of p.seconds){
   const [a,b]=row.observed,reply=first.get(a),played=source===0?[p.lead[1],reply]:[reply,p.lead[1]],left=hands.map((h,i)=>h.filter(r=>r!==played[i]));
   const winner=Math.max(a,b,p.lead[1],reply),o={cards:[a,b],winner,won:winner===p.lead[1]||winner===reply,played};
   let action;if(next.single)action=next.single;else if(next.rules){const f=next.rules.map(r=>predicate(r.condition));assert(f.every(Boolean),JSON.stringify(next.rules));action=next.rules[f.findIndex(g=>g(o))]?.action;}
   else{const g=next.groups.filter(g=>g.conditions.some(txt=>{const m=txt.match(/^1er adversaire : (.*) ; dernier : (.*)$/);const parse=s=>s.split(' / ').map(x=>x==='chicane'?-1:ranks.indexOf(x));return parse(m[1]).includes(a)&&parse(m[2]).includes(b);}));assert.equal(g.length,1);action=g[0].action;}
   if(proof.departure){const d=proof.departure;const choice=d.single||d.rules.find(r=>{const f=predicate(r.condition);assert(f,r.condition);return f(o);})?.action;assert.equal(choice,'Jouer '+names[row.lead[1]]+'.');departures++;}
   assert(action);const parts=action.split(/\.\s*/).filter(Boolean);const title=parts.shift()+'.';const rules=parts.map(z=>{const m=z.match(/^Au deuxième tour, si le premier adversaire (.*) : (.*)$/);assert(m,z);return {condition:'Si le premier adversaire '+m[1],action:m[2]};});
   seconds+=decode(title,rules,row.lead,left,row.replies);observations++;
  }
  for(const bad of [{...p,need:'1'},{...p,replies:p.replies.slice(1)},{...p,seconds:p.seconds.slice(1)}]){assert.equal(ctx.computeSafetyTeachingPlan(bad,s,t,j),null);mutations++;}
 }
}
console.log('PASS', {count,firsts,seconds,observations,short,detailed,mutations,departures});
