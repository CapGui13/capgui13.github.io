const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
let src=fs.readFileSync('candidate.html','utf8');src=src.slice(src.indexOf('const condRank='),src.indexOf('function conditionHTML('));const ctx=vm.createContext({});vm.runInContext(src,ctx);
const api=vm.runInContext('({condFormula,compactClauseSummaryRaw,singleClauseFailure})',ctx);
let cases=[],seed=176371;const random=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n},pos=(rank,side)=>({kind:'position',rank,side}),count=(count,side)=>({kind:'count',count,side}),short=(ranks,side)=>({kind:'short',ranks,side});
for(let m=3;m<=8;m++)for(let spin=0;spin<20;spin++){
 const rs=[...Array(13).keys()];for(let i=12;i>0;i--){let j=random(i+1);[rs[i],rs[j]]=[rs[j],rs[i]];}
 const missing=rs.slice(0,m),[r,a,b]=missing,side=spin%2?'back':'front',other=side==='front'?'back':'front',front_seat=spin%4<2?1:3,relative=!!(spin%3),finesse=-1;
 const base={missing,front_seat,relative,finesse,version:1};
 const k=Math.min(m-1,3+spin%3),clauses=[];
 // single rank short in either hand: exact union over lengths
 for(const s of ['front','back'])for(let n=1;n<=k;n++)clauses.push(n===1?[short([r],s)]:[pos(r,s),count(n,s)]);
 cases.push({...base,clauses});
 // two ranks in either short hand
 const pair=[];for(const s of ['front','back'])for(let n=2;n<=k;n++)pair.push(n===2?[short([r,a],s)]:[pos(r,s),pos(a,s),count(n,s)]);
 cases.push({...base,clauses:pair});
 // rank and one of two others, exact bounded holder
 const mandatory=[];for(const h of [a,b])for(let n=2;n<=k;n++)mandatory.push(n===2?[short([r,h],side)]:[pos(r,side),pos(h,side),count(n,side)]);
 cases.push({...base,clauses:mandatory});
 // ordinary randomized exact union, including asymmetric arrangements.
 let mix=[];for(let i=0;i<5;i++){const s=random(2)?side:other;mix.push([pos(missing[random(m)],s),count(1+random(m-1),s)]);}
 cases.push({...base,clauses:mix});
}
const out=[],invalid=[];
for(const c of cases){const formula=api.condFormula(c),single=api.singleClauseFailure(c),compact=api.compactClauseSummaryRaw(c,formula);out.push({c,formula,single,compact});
 if(compact){
  for(const bad of [{...c,front_seat:0},{...c,missing:[c.missing[0],...c.missing]},{...c,clauses:[...c.clauses,[{kind:'unknown'}]]},{...c,clauses:[...c.clauses,[]]},{...c,clauses:[...c.clauses,[pos(99,'front')]]},{...c,clauses:[...c.clauses,[count(-1,'back')]]}]){
   assert.equal(api.compactClauseSummaryRaw(bad,formula),null);invalid.push(bad);
  }
  const reverse={...c,clauses:c.clauses.slice().reverse().map(cl=>cl.slice().reverse())},rf=api.condFormula(reverse),rv=api.compactClauseSummaryRaw(reverse,rf);if(rv)out.push({c:reverse,formula:rf,single:api.singleClauseFailure(reverse),compact:rv});
 }
}
fs.writeFileSync('synthetic-formulas.json',JSON.stringify(out));console.log({original:cases.length,reversed:out.length-cases.length,accepted:out.filter(x=>x.compact&&!x.single).length,rejected:invalid.length});
