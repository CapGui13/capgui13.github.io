const fs=require('fs'),vm=require('vm'),assert=require('assert/strict')
const ranks=['2','3','4','5','6','7','8','9','10','V','D','R','A'],names=['le 2','le 3','le 4','le 5','le 6','le 7','le 8','le 9','le 10','le Valet','la Dame','le Roi','l’As'];
function load(path){const s=fs.readFileSync(path,'utf8'),ctx={};vm.createContext(ctx);vm.runInContext(s.slice(s.indexOf('const educationalRanks='),s.indexOf('function commonCashRound(')),ctx);return ctx}
const old=load(process.argv[2]),now=load(__dirname+'/index.html'),groups=new Map();
for(const line of fs.readFileSync(process.argv[3],'utf8').trim().split('\n')){let src=JSON.parse(line);for(const flip of [false,true]){let r=flip?{...src,w:{...src.w,owner:1-src.w.owner,holdings:[...src.w.holdings].reverse()},history:src.history.map(([p,r])=>[(p+2)%4,r])}:src;let key=JSON.stringify([r.input,r.target,flip]);let g=groups.get(key)||{first:null,seconds:[]};if(r.turn===1)g.first=r;else g.seconds.push(r);groups.set(key,g);}}
let tested=0,changed=0,shortened=0,obsCount=0,examples=[];
for(const g of groups.values()){
 if(!g.first||!g.seconds.length)continue;
 const holding=g.first.w.holdings,hand=holding.map(h=>h.slice().reverse().map(r=>ranks[r]).join('')||'-'),j={north:hand[0],south:hand[1]},grouped=new Map(),obs=[];
 for(const r of g.seconds){const rank=r.w.rootCandidates[0],owner=r.w.owner,key=owner+'/'+rank; if(!grouped.has(key))grouped.set(key,{lead:[2*owner,rank],action:'Jouer '+names[rank]+' de '+hand[owner]+'.',conditions:[{pairs:[]}]});
 const cards=r.history.filter(x=>x[0]%2===1).map(x=>x[1]),played=[0,2].map(p=>r.history.find(x=>x[0]===p)?.[1]??null),winner=Math.max(...cards,...played);grouped.get(key).conditions[0].pairs.push(cards);obs.push({cards,played,winner,won:played.includes(winner)});
 }
 if(grouped.size<2)continue;
 const d={suites:{second:[...grouped.values()]}};const a=old.certifiedSecondPlan(d,j,obs),b=now.certifiedSecondPlan(d,j,obs);if(!a||!b)continue;tested++;
 assert.deepEqual(JSON.parse(JSON.stringify(a.assignment)),JSON.parse(JSON.stringify(b.assignment)));
 const generic={...j,pattern:{generic:true}};assert.equal(JSON.stringify(old.certifiedSecondPlan(d,generic,obs)),JSON.stringify(now.certifiedSecondPlan(d,generic,obs)));
 if(JSON.stringify(a)===JSON.stringify(b))continue;
 changed++;
 for(let i=0;i<a.actions.length;i++){if(a.actions[i]===b.actions[i])continue;shortened++;let [owner,rank]=d.suites.second[i].lead;owner/=2;const associated=obs.filter((_,k)=>a.assignment[k]===i);
  assert(associated.length);
  for(const o of associated){assert.deepEqual(holding[owner].filter(r=>r!==o.played[owner]),[rank]);obsCount++}
  assert.equal(a.actions[i],'Jouer petit depuis '+ranks[rank]+'.');assert.equal(b.actions[i],'Jouer '+names[rank]+'.');
  if(examples.length<10)examples.push({input:g.first.input,target:g.first.target,from:a.actions[i],to:b.actions[i]})
 }
}
console.log(JSON.stringify({tested,changed,shortened,obsCount,examples},null,2))
