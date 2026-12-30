const fs=require('fs'),vm=require('vm'),assert=require('assert/strict')
const ranks=['2','3','4','5','6','7','8','9','10','V','D','R','A'],names=['le 2','le 3','le 4','le 5','le 6','le 7','le 8','le 9','le 10','le Valet','la Dame','le Roi','l’As'];
function load(path){const s=fs.readFileSync(path,'utf8'),ctx={};vm.createContext(ctx);vm.runInContext(s.slice(s.indexOf('const educationalRanks='),s.indexOf('function commonCashRound(')),ctx);return ctx}
const old=load(process.argv[2]),now=load(__dirname+'/index.html');
let count={total:0,changed:0,changedFirst:0,changedSecond:0,shorter:0,longer:0,same:0,charBefore:0,charAfter:0,observations:0,byType:{},examples:[]};
function verify(out,w){
 const actual=new Map(w.replies),smallest=w.holdings[1-w.owner][0]??-1,root=w.rootCandidates[0];
 const title=out.title;
 // Derive the default reply from the actual written proposal rather than the
 // code that generated it. Exceptional masks are independently checked.
 const fork=title.match(/fourchette ([ARDV0-9]+-[ARDV0-9]+(?:-[ARDV0-9]+)?)/);
 const towards=title.match(/ vers (l’As|le Roi|la Dame|le Valet|le 10|le [2-9])\b/);
 const rr=fork?fork[1].split('-').map(x=>ranks.indexOf(x)).sort((a,b)=>a-b):null;
 if(fork)assert(rr.every(r=>r>=0));
 const v=towards?names.indexOf(towards[1]):-1;
 const condition=(c,s)=>{let bits=s.replace(/^Si le premier adversaire /,'').split(' ou '),pending=false;for(let bit of bits){if(bit==='défausse'){if(c===-1)return true;pending=false;continue;}if(bit==='fournit petit'){if(c>=0&&c<=5)return true;pending=false;continue;}if(bit.startsWith('fournit ')){pending=true;bit=bit.slice(8);}if(pending&&ranks.includes(bit)&&ranks.indexOf(bit)===c)return true;}return false;};
 for(const [card,reply] of actual){
  const cases=out.rules.filter(rule=>condition(card,rule.condition));assert(cases.length<=1);
  let result=rr?rr.find(r=>r>card)??smallest:v>=0&&card<v?v:smallest;
  if(cases.length){const rule=cases[0],txt=rule.action;result=txt==='défausser de l’autre main'?-1:txt==='fournir la plus petite carte'?smallest:names.indexOf(txt.replace(/^mettre /,''));assert.equal(result,rule.reply);assert(rule.cards.includes(card));}
  assert.equal(result,reply,JSON.stringify({title,card,reply,result,w,cases}));count.observations++;
 }
 if(title.startsWith('Tirer ')){assert(!w.missing.some(r=>r>root));assert(!w.holdings[1-w.owner].length||w.holdings[1-w.owner].some(r=>r<root));}
 const m=title.match(/^(?:Jouer|Tirer|Présenter) (l’As|le Roi|la Dame|le Valet|le 10|le [2-9])\b/);if(m)assert.equal(names.indexOf(m[1]),root);
}
const rows=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(JSON.parse);
for(const row of rows)for(const flip of [false,true]){let w={...row.w,owner:flip?1-row.w.owner:row.w.owner,holdings:flip?[...row.w.holdings].reverse():row.w.holdings};w.replies=new Map(w.replies);let hand=w.holdings.map(h=>h.slice().reverse().map(r=>ranks[r]).join('')||'-'),j={north:hand[0],south:hand[1]},a=old.legacyFirstPlan({},j,w),b=now.legacyFirstPlan({},j,w);if(!a||!b)continue;count.total++;
 const generic={...j,pattern:{generic:true}};assert.equal(JSON.stringify(old.legacyFirstPlan({},generic,w)),JSON.stringify(now.legacyFirstPlan({},generic,w)));
 if(JSON.stringify(a)===JSON.stringify(b))continue;
 count.changed++;assert(b.rules.length<=a.rules.length,JSON.stringify({input:row.input,target:row.target,turn:row.turn,a:a.title,b:b.title,oldRules:a.rules,newRules:b.rules}));count[row.turn===1?'changedFirst':'changedSecond']++;
 let x=a.title.length+a.rules.reduce((n,r)=>n+r.condition.length+r.action.length,0),y=b.title.length+b.rules.reduce((n,r)=>n+r.condition.length+r.action.length,0);count.charBefore+=x;count.charAfter+=y;count[y<x?'shorter':y>x?'longer':'same']++;
 verify(b,w);
 let type=b.title.startsWith('Tirer ')&&!a.title.startsWith('Tirer ')?'maitre':w.holdings[w.owner].length===1?'singleton':'other';count.byType[type]=(count.byType[type]||0)+1;
 if(count.examples.length<20)count.examples.push({input:row.input,target:row.target,turn:row.turn,a:a.title,b:b.title,exceptions:[a.rules.length,b.rules.length]});
}
console.log(JSON.stringify(count,null,2))
