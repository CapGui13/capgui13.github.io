// Usage: node audit_advice_projection.cjs corpus1.jsonl
// Independent decoding of visible legacy strategy instructions for a replay corpus.
const fs=require('fs'),vm=require('vm'),assert=require('assert');const s=fs.readFileSync(require('path').join(__dirname,'index.html'),'utf8');
const ctx={safetyChoose:(n,k)=>{if(k<0||k>n)return 0;let v=1;for(let i=1;i<=k;i++)v=v*(n-i+1)/i;return Math.round(v);}};vm.createContext(ctx);vm.runInContext(s.slice(s.indexOf('const educationalRanks='),s.indexOf('function commonCashRound(')),ctx);
vm.runInContext(s.slice(s.indexOf('const naturalTrickMemo='),s.indexOf('function goalPct(')),ctx);
const ranks=['2','3','4','5','6','7','8','9','10','V','D','R','A'],names=['le 2','le 3','le 4','le 5','le 6','le 7','le 8','le 9','le 10','le Valet','la Dame','le Roi','l’As'];
const corpus=fs.readFileSync(process.argv[2]||'corpus1.jsonl','utf8').split('\n').filter(l=>l.startsWith('RESULT ')).map(l=>JSON.parse(l.slice(7)));
let totals={cases:0,legacy:0,legacyMS:0,firstText:0,secondText:0,winningAll:0,previews:0,mutationRejected:0,partialModernRecovered:0};
function firstCondition(text,card){assert(text.startsWith('Si le premier adversaire '));const bits=text.slice(24);if(card===-1)return bits.includes('défausse');if(card<=5&&bits.includes('fournit petit'))return true;return (bits.match(/10|[ARDV2-9]/g)||[]).includes(ranks[card]);}
function split(s,sep){let level=0,start=0,out=[];for(let i=0;i<s.length;i++){if(s[i]==='(')level++;else if(s[i]===')')level--;if(level===0&&s.slice(i,i+sep.length)===sep){out.push(s.slice(start,i));start=i+sep.length;i=start-1;}}return out.length?[...out,s.slice(start)]:null;}
function predicate(s){
 if(s==='Sinon')return ()=>true;
 const played=s.match(/^(.*) a été joué(?:e)?$/);if(played&&names.includes(played[1]))return o=>o.played.includes(names.indexOf(played[1]));
 if(s.startsWith('(')&&s.endsWith(')')){let n=0,i=0;for(;i<s.length;i++){if(s[i]==='(')n++;if(s[i]===')'&&!--n)break;}if(i===s.length-1)return predicate(s.slice(1,-1));}
 let m;
 if(s==='le premier pli a été gagné')return o=>o.won===true;
 if(s==='le premier pli a été perdu')return o=>o.won===false;
 if(s==='les deux adversaires ont fourni')return o=>o.cards.every(r=>r>=0);
 if(s==='les deux adversaires ont fourni petit')return o=>o.cards.every(r=>r>=0&&r<=5);
 if((m=s.match(/^(le premier|le dernier)(?: adversaire)? a (défaussé|fourni|fourni petit)$/))){const side=m[1]==='le premier'?0:1;return o=>m[2]==='défaussé'?o.cards[side]<0:m[2]==='fourni'?o.cards[side]>=0:o.cards[side]>=0&&o.cards[side]<=5;}
 if((m=s.match(/^(le premier|le dernier)(?: adversaire)? a fourni (.+)$/))){const side=m[1]==='le premier'?0:1,names0=m[2].split(/ ou | \/ /),rs=names0.map(x=>names.includes(x)?names.indexOf(x):ranks.indexOf(x));if(names0.every((x,i)=>x==='petit'||rs[i]>=0))return o=>o.cards[side]>=0&&rs.includes(o.cards[side])||names0.includes('petit')&&o.cards[side]>=0&&o.cards[side]<=5;}
 if((m=s.match(/^(le premier|le dernier)(?: adversaire)? a défaussé ou a fourni (.+)$/))){const side=m[1]==='le premier'?0:1,names0=m[2].split(/ ou | \/ /),rs=names0.map(x=>ranks.indexOf(x));if(names0.every((x,i)=>x==='petit'||rs[i]>=0))return o=>o.cards[side]===-1||o.cards[side]>=0&&rs.includes(o.cards[side])||names0.includes('petit')&&o.cards[side]>=0&&o.cards[side]<=5;}
 if((m=s.match(/^(.*) est tombé(?:e)? avec une petite ou une défausse$/))&&names.includes(m[1])){const rank=names.indexOf(m[1]);return o=>rank>=6&&o.cards.includes(rank)&&o.cards.some(r=>r<=5);}
 if((m=s.match(/^(.*) est tombé(?:e)?$/))&&names.includes(m[1]))return o=>o.cards.includes(names.indexOf(m[1]));
 if((m=s.match(/^l’une des cartes ((?:[ARDV2-9]|10)(?: \/ (?:[ARDV2-9]|10))+) est tombée$/))){const rs=m[1].split(' / ').map(x=>ranks.indexOf(x));return o=>rs.some(x=>o.cards.includes(x));}
 if((m=s.match(/^([ARDV2-9]|10) et ([ARDV2-9]|10) sont tombés$/))){const rs=[ranks.indexOf(m[1]),ranks.indexOf(m[2])];return o=>rs.every(x=>o.cards.includes(x));}
 if((m=s.match(/^(.*) a gagné le pli$/))&&names.includes(m[1]))return o=>o.won&&o.winner===names.indexOf(m[1]);
 for(const sep of [' ou ',' et ']){const parts=split(s,sep);if(parts){const sub=parts.map(predicate);if(sub.every(Boolean))return o=>sep===' ou '?sub.some(p=>p(o)):sub.every(p=>p(o));}}return null;
}
function decodeAction(action,w,obs,row){
 if(action==='Repartir de la petite carte restante.'){
  const side=w.owner,remaining=w.holdings[side].filter(r=>r!==obs.played[side]);assert.equal(remaining.length,1);assert.equal(remaining[0],row.lead[1]);assert(remaining[0]<=5);return;
 }
 const match=action.match(/^(?:Jouer|Tirer) (l’As|le Roi|la Dame|le Valet|le 10|le [2-9])(?: de [ARDV0-9]+)?\.$/);
 if(match){assert.equal(names.indexOf(match[1]),row.lead[1]);return;}
 const from=action.match(/^Jouer petit depuis ([ARDV0-9]+)\.$/);
 if(from){const rs=(from[1].match(/10|[ARDV2-9]/g)||[]).map(r=>ranks.indexOf(r));assert(rs.includes(row.lead[1]));const side=w.holdings.findIndex(h=>h.includes(row.lead[1])),remaining=w.holdings[side].filter(r=>r!==obs.played[side]);assert.deepEqual(rs.slice().sort((a,b)=>a-b),Array.from(remaining).sort((a,b)=>a-b));return;}
 throw Error('Unsupported '+action);
}
for(const {input,body:j} of corpus){
 if(!j?.curve)continue;totals.cases++;const shown=new Set(ctx.goalState(j.curve,j).relevant.map(t=>t.target));
 for(const t of j.curve){const row=j.rows?.find(x=>x.target===t.target),d=row||{...t,title:t.advice,guide_target:t.target};
 if(t.percent>0&&(t.percent<100||t.percent===100&&shown.has(t.target))&&!d.first_action&&d.teaching?.target_policy&&d.suites?.first?.length){const w=ctx.legacyPublicWitness(d,j);if(w?.rootCandidates.length===1)totals.partialModernRecovered++;}
 if(!(t.percent>0&&(t.percent<100||t.percent===100&&shown.has(t.target))&&!d.teaching?.target_policy&&d.suites?.first?.length))continue;
 totals.legacy++;if(t.percent===100)totals.legacyMS++;const w=ctx.legacyPublicWitness(d,j);assert(w);const p=ctx.legacyFirstPlan(d,j,w);assert(p);
 const smallest=w.holdings[1-w.owner][0]??-1;let base=()=>smallest;const fork=p.title.match(/fourchette ([ARDV0-9]+(?:-[ARDV0-9]+)+)/);
 if(fork){const rr=fork[1].split('-').map(x=>ranks.indexOf(x)).sort((a,b)=>a-b);base=a=>rr.find(r=>r>a)??smallest;}
 else {const target=p.title.match(/ vers (l’As|le Roi|la Dame|le Valet|le 10|le [2-9])\./);if(target){const q=names.indexOf(target[1]);base=a=>a<q?q:smallest;}}
 for(const [card,reply] of w.replies){const rule=p.rules.find(r=>firstCondition(r.condition,card));let actual=base(card);if(rule){if(rule.action==='défausser de l’autre main')actual=-1;else if(rule.action==='fournir la plus petite carte')actual=smallest;else actual=names.indexOf(rule.action.replace(/^mettre /,''));}assert.equal(actual,reply,JSON.stringify({input,target:t.target,p,card,actual,reply}));totals.firstText++;}
 const plan=ctx.legacySecondPlan(d,j,w),rows=ctx.cachedSecondRows(d);assert(plan);
 for(const o of w.observations){const source=rows.find(x=>x.pairs.some(q=>q[0]===o.cards[0]&&q[1]===o.cards[1]));assert(source);let action;
  if(plan.single)action=plan.single;else if(plan.rules){const scans=plan.rules.map(r=>predicate(r.condition));assert(scans.every(Boolean),JSON.stringify(plan.rules));action=plan.rules[scans.findIndex(f=>f(o))]?.action;}
  else{const matching=plan.groups.filter(g=>g.conditions.some(txt=>{const m=txt.match(/^1er adversaire : (.*) ; dernier : (.*)$/);const parse=s=>s.split(' / ').map(x=>x==='chicane'?-1:ranks.indexOf(x));return parse(m[1]).includes(o.cards[0])&&parse(m[2]).includes(o.cards[1]);}));assert.equal(matching.length,1);action=matching[0].action;}
  assert(action);decodeAction(action,w,o,source);totals.secondText++;
 }
 if(plan.groups&&plan.preview){const winning=ctx.legacyWinningPairs(d,w);
  if(plan.preview.winningAll){totals.winningAll++;assert(winning?.size);for(const q of winning){const o=w.observations.find(z=>z.cards.join('/')===q);assert(o);const row=rows.find(x=>x.pairs.some(p=>p.join('/')===q));decodeAction(plan.preview.action,w,o,row);}}
  else if(winning){totals.previews++;const fn=predicate(plan.preview.condition);assert(fn,JSON.stringify(plan.preview));let win=0;for(const o of w.observations.filter(fn)){if(winning.has(o.cards.join('/')))win++;const rr=rows.find(x=>x.pairs.some(p=>p.join('/')===o.cards.join('/')));try{decodeAction(plan.preview.action,w,o,rr);}catch(e){console.error(JSON.stringify({input,target:t.target,preview:plan.preview,obs:o,row:rr,groups:plan.groups}));throw e;}}assert(win>0);}
 }
 const broken=JSON.parse(JSON.stringify(d));broken.suites.first[0].cards.pop();assert.equal(ctx.legacyPublicWitness(broken,j),null);totals.mutationRejected++;
 const wrong=JSON.parse(JSON.stringify(d));if(wrong.first_replies?.length){wrong.first_replies[0][1]='chicane';if(w.replies.get(-1)!==-1){assert.equal(ctx.legacyPublicWitness(wrong,j),null);totals.mutationRejected++;}}
 const truncated=JSON.parse(JSON.stringify(d));truncated.suites.second[0].conditions[0].pairs.pop();const wt=ctx.legacyPublicWitness(truncated,j);if(wt){assert.equal(ctx.legacySecondPlan(truncated,j,wt),null);totals.mutationRejected++;}
 }
}
console.log('PASS',totals)
