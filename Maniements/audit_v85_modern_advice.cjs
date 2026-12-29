// Verify modern teaching compaction using an independent parser of the visible conditions.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/index.html','utf8'),ctx={};vm.createContext(ctx);
vm.runInContext(src.slice(src.indexOf('const educationalRanks='),src.indexOf('function commonCashRound(')),ctx);
vm.runInContext(src.slice(src.indexOf('function teachingPredicate'),src.indexOf('function teachingLineHTML')),ctx);
const ranks=['2','3','4','5','6','7','8','9','10','V','D','R','A'],names=['le 2','le 3','le 4','le 5','le 6','le 7','le 8','le 9','le 10','le Valet','la Dame','le Roi','l’As'];
function predicate(text){
 text=text.replace(/^Si /i,'').replace(/ au premier tour$/,'');if(text==='Sinon')return ()=>true;
 function split(s,term){let depth=0;for(let i=0;i<s.length;i++){if(s[i]==='(')depth++;else if(s[i]===')')depth--;if(depth===0&&s.slice(i,i+term.length)===term){const a=predicate(s.slice(0,i)),b=predicate(s.slice(i+term.length));if(a&&b)return o=>term===' ou '?a(o)||b(o):a(o)&&b(o);}}return null;}
 if(text.startsWith('(')&&text.endsWith(')')){let d=0,i=0;for(;i<text.length;i++){if(text[i]==='(')d++;else if(text[i]===')'&&!--d)break;}if(i===text.length-1)return predicate(text.slice(1,-1));}
 let m=text.match(/^(.+) a été joué(?:e)?$/);if(m&&names.includes(m[1]))return o=>o.played.includes(names.indexOf(m[1]));
 m=text.match(/^(.+) gagne le premier pli$/);if(m&&names.includes(m[1]))return o=>o.won&&o.winner===names.indexOf(m[1]);
 if(text==='le premier pli est gagné')return o=>o.won;if(text==='le premier pli est perdu')return o=>!o.won;if(text==='les deux adversaires fournissent')return o=>o.cards.every(r=>r>=0);
 const list=s=>{let a=s.split(/ ou | \/ /);return a.every(x=>ranks.includes(x))?a.map(x=>ranks.indexOf(x)):null;};
 m=text.match(/^(?:une carte parmi )?(.+) tombe$/);if(m){let rr=list(m[1]);if(rr)return o=>o.cards.some(c=>rr.includes(c));}
 m=text.match(/^deux honneurs parmi (.+) tombent$/);if(m){let rr=list(m[1]);if(rr)return o=>o.cards.every(c=>rr.includes(c));}
 m=text.match(/^le (premier|dernier) adversaire (défausse|fournit petit|fournit (?:une carte parmi )?(.+))$/);if(m){let i=m[1]==='premier'?0:1;if(m[2]==='défausse')return o=>o.cards[i]===-1;if(m[2]==='fournit petit')return o=>o.cards[i]>=0&&o.cards[i]<=5;let rr=list(m[3]);if(rr)return o=>rr.includes(o.cards[i]);}
 return split(text,' ou ')||split(text,' et ');
}
function rules(lines){return lines.map(x=>{let m=x.match(/^((?:Si\b.*?|Sinon)), (.+)$/);return m?{condition:m[1],action:m[2]}:{condition:'Sinon',action:x};});}
let total={cases:0,objectives:0,compacted:0,observations:0,firstForks:0,firstReplies:0,charsBefore:0,charsAfter:0};
for(const filename of process.argv.slice(2))for(const l of fs.readFileSync(filename,'utf8').trim().split('\n')){
 if(!l.startsWith('RESULT '))continue;const {input,body:j}=JSON.parse(l.slice(7));if(!j?.curve)continue;total.cases++;
 for(let d of j.curve){if(!d.teaching?.target_policy)continue;
 const w=ctx.legacyPublicWitness(d,j);if(w?.rootCandidates.length!==1)continue;d={...d,first_action:(w.owner===0?'N':'S')+':'+'23456789TJQKA'[w.rootCandidates[0]]};
 const obs=ctx.firstRoundTeachingObservations(d,j);if(!obs)continue;total.objectives++;
 const a=d.teaching.lines,b=ctx.compactTeachingLines(a,obs);if(JSON.stringify(a)!==JSON.stringify(b)){
 const old=rules(a),now=rules(b);const pa=old.map(r=>predicate(r.condition)),pb=now.map(r=>predicate(r.condition));assert(pa.every(Boolean)&&pb.every(Boolean),JSON.stringify({input,target:d.target,old,now}));
 for(const o of obs){assert.strictEqual(old[pa.findIndex(f=>f(o))]?.action,now[pb.findIndex(f=>f(o))]?.action,JSON.stringify({input,target:d.target,o,old,now}));total.observations++;}
 total.compacted++;total.charsBefore+=a.join('').length;total.charsAfter+=b.join('').length;
 }
 const p=ctx.legacyFirstPlan(d,j,w);if(!p||p.ambiguous||p.forks.length!==2||w.holdings[1-w.owner].length!==2||/fourchette/i.test(d.teaching.title)||p.score>=d.teaching.title.length)continue;
 const fork=p.title.match(/fourchette ([ARDV0-9]+)-([ARDV0-9]+)/);assert(fork);const rr=[ranks.indexOf(fork[1]),ranks.indexOf(fork[2])].sort((a,b)=>a-b);for(const [card,reply] of w.replies){const o={cards:[card,-1]};const rule=p.rules.find(r=>predicate(r.condition)(o));const actual=rule?names.indexOf(rule.action.replace(/^mettre /,'')):rr.find(r=>r>card)??w.holdings[1-w.owner][0];assert.equal(actual,reply,JSON.stringify({input,target:d.target,p,card,actual,reply}));total.firstReplies++;}total.firstForks++;
 }
}
const partial=[{condition:'Si le 9 a été joué',action:'a'},{condition:'Sinon',action:'b'}];assert.deepEqual(JSON.parse(JSON.stringify(ctx.compactTeachingRules(partial))),partial);
console.log('PASS',total)
