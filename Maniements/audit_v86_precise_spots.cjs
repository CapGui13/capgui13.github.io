// Exact departure-table note: independent rational comparison and negative controls.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/index.html','utf8');const ctx={RANKS_UI:['A','R','D','V','10','9','8','7','6','5','4','3','2'],frac:x=>{const [n,d=1]=String(x).split('/').map(Number);return n/d;},pct:p=>p.toFixed(2)+' %'};vm.createContext(ctx);
for(const [a,b] of [['function compareFraction(','function markAdvanced('],['function goalPct(','function ',true],['function initialGuideFromRoot(','async function requestGuide('],['function preciseSpotDeparture(','function objectiveAdvice(']]){
 let start=src.indexOf(a),end=b==='function '?src.indexOf('\nfunction ',start+1):src.indexOf(b,start+1);assert(start>=0&&end>start);vm.runInContext(src.slice(start,end),ctx);
}
const cmp=(a,b)=>{const [n,d=1n]=a.split('/').map(BigInt),[m,e=1n]=b.split('/').map(BigInt);return n*e-m*d};
let counts={cases:0,objectives:0,notes:0,worseLeads:0,mutations:0};
for(const filename of process.argv.slice(2))for(const line of fs.readFileSync(filename,'utf8').trim().split('\n')){
 if(!line.startsWith('RESULT '))continue;const {input,body:j}=JSON.parse(line.slice(7));if(!j?.curve)continue;counts.cases++;
 for(const row of j.curve){const title=row.teaching?.title||row.advice||'',w=row.witness_first_action||row.first_action;if(!w||!/^([NS]):[2-7]$/.test(w)||!/^Jouer (?:petit\b|vers la (?:double )?fourchette\b|le [2-7]\b)/.test(title)||!row.fraction||!j.root_actions)continue;
 const named=title.match(/^Jouer le ([2-7])\b/);if(named&&named[1]!==w[2])continue;
 const root=j.root_actions,t=row.target,keys=Object.keys(root);if(keys.some(k=>!root[k]?.[t]))continue;const val=root[w]?.[t];if(!val||keys.some(k=>cmp(root[k][t],row.fraction)>0n))continue;
 counts.objectives++;const expected=keys.filter(k=>k[0]===w[0]&&/:[2-7]$/.test(k)&&cmp(root[k][t],row.fraction)<0n).sort();
 const d={...row,first_action:w};const p=ctx.preciseSpotDeparture(title,d,j,t);
 if(cmp(val,row.fraction)!==0n||!expected.length){assert.equal(p,null,JSON.stringify({input,t,title,w,p}));continue;}
 assert(p,JSON.stringify({input,t,title,w,expected}));assert.equal(p.card,w[2]);assert(p.title.startsWith('Jouer le '+w[2]));
 assert.deepEqual(Array.from(p.groups.flatMap(g=>g.cards.map(c=>w[0]+':'+c))).sort(),expected);for(const g of p.groups)for(const c of g.cards)assert.equal(cmp(g.fraction,root[w[0]+':'+c][t]),0n);
 assert(/réduit la probabilité|rend cet objectif impossible/.test(ctx.preciseSpotNotice(p)));
 for(const g of p.groups)if(cmp(g.fraction,'0')===0n)assert(ctx.preciseSpotNotice(p).includes('rend cet objectif impossible'));counts.notes++;counts.worseLeads+=expected.length;
 // Mutations: wildcard, incomplete table, invalid fraction, missing proof,
 // a mismatching witness and an incorrect optimum must all fail closed.
 for(const v of [{...j,pattern:{generic:true}},{...j,root_actions:null},{...j,root_actions:{...root,[expected[0]]:[]}}, {...j,curve:j.curve.map(o=>o.target===t?{...o,fraction:'1/0'}:o)}]){assert.equal(ctx.preciseSpotDeparture(title,d,v,t),null);counts.mutations++;}
 assert.equal(ctx.preciseSpotDeparture(title,{...d,first_action:expected[0]},j,t),null);counts.mutations++;
 assert.equal(ctx.preciseSpotDeparture(title,{...d,witness_first_action:expected[0]},j,t),null);counts.mutations++;
 console.log(JSON.stringify({input,target:t,titleBefore:title,titleAfter:p.title,notice:ctx.preciseSpotNotice(p)}));
 }
}
assert(counts.notes>=2);console.log('PASS',counts);
