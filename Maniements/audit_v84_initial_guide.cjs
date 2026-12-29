const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const src=fs.readFileSync(require('path').join(__dirname,'index.html'),'utf8'),ctx={};
vm.createContext(ctx);
vm.runInContext(src.slice(src.indexOf('const pct='),src.indexOf('const pct=')+src.slice(src.indexOf('const pct=')).indexOf('\n')),ctx);
vm.runInContext(src.slice(src.indexOf('function compareFraction('),src.indexOf('\n}',src.indexOf('function compareFraction('))+2),ctx);
vm.runInContext(src.slice(src.indexOf('const RANKS_UI='),src.indexOf('\n',src.indexOf('const RANKS_UI='))),ctx);
vm.runInContext(src.slice(src.indexOf('function initialGuideFromRoot('),src.indexOf('async function requestGuide(')),ctx);
const build=(body,g)=>ctx.initialGuideFromRoot(body,g);
const clone=x=>JSON.parse(JSON.stringify(x));
let count=0,cards=0,proven=0,mutations=0,elapsed=0;
for(const line of fs.readFileSync(process.argv[2],'utf8').trim().split('\n')){
 if(!line.startsWith('{'))continue;
 const {body,native,target}=JSON.parse(line),g={n:body.north,s:body.south,target,observed:[],safety:false,vacancies:null};
 const start=performance.now(),a=build(body,g);elapsed+=performance.now()-start;assert(a,JSON.stringify(g));count++;cards+=a.choices.length;
 assert.deepEqual(JSON.parse(JSON.stringify(a.possible)),native.possible);
 for(const key of ['history','won','finished','voids','phase','seat'])assert.deepEqual(JSON.parse(JSON.stringify(a[key])),native[key],JSON.stringify({g,key}));
 const ref=new Map(native.choices.map(c=>[c.seat+'|'+c.card,c]));assert.equal(ref.size,a.choices.length);
 for(const c of a.choices){
  const r=ref.get(c.seat+'|'+c.card);assert(r);
  if(r.fraction!==null){assert.equal(ctx.compareFraction(r.fraction,c.fraction),0,JSON.stringify({g,r,c}));proven++}
  if(native.complete)assert.equal(c.quality,r.quality,JSON.stringify({g,r,c}));
 }
 if(native.best_fraction!==null&&native.best_fraction!==undefined)assert.equal(ctx.compareFraction(a.best_fraction,native.best_fraction),0);
 for(const change of [x=>{x.exact=false},x=>{delete x.root_actions[Object.keys(x.root_actions)[0]]},x=>{x.root_actions[Object.keys(x.root_actions)[0]][target]='1/0'},x=>{x.root_actions[Object.keys(x.root_actions)[0]][target]='1/29'},x=>{x.curve.find(r=>r.target===target).fraction='0/0'},x=>{x.curve.find(r=>r.target===target).percent=999}]){
  const m=clone(body);change(m);assert.equal(build(m,g),null);mutations++;
 }
 for(const change of [x=>{x.safety=true},x=>{x.vacancies=[8,9]},x=>{x.target=0},x=>{x.observed=[[0,'A']]},x=>{x.n='A'}]){
  const m=clone(g);change(m);if(JSON.stringify(m)===JSON.stringify(g))continue;assert.equal(build(body,m),null);mutations++;
 }
}
console.log(JSON.stringify({objectives:count,cards,independentValues:proven,rejected:mutations,ms:elapsed}));
(async()=>{
 const root={phase:'declarer',history:[],choices:[{seat:0,card:'A',fraction:'1',quality:'optimal'}]},live={phase:'defender',history:[[0,'A']],choices:[{seat:1,card:'K'}]};
 let renders=[],requests=0,focused=0,box={isConnected:true,querySelector:()=>({focus:()=>focused++})};
 const g={observed:[],confirmed:[],rootResult:root,request:0,last:null};
 const U={out:{querySelector:()=>box},guideState:g,renderGuideModal:(_b,_g,j,_m,busy)=>renders.push({j,busy:!!busy}),guidePreview:()=>({preview:true}),getGuideResponse:async()=>{requests++;return {ok:true,j:live}}};
 vm.createContext(U);vm.runInContext(src.slice(src.indexOf('async function guideMove(){'),src.indexOf('function scanHTML(')),U);
 await U.guideMove();assert.equal(requests,0);assert.equal(renders.length,1);assert.equal(renders[0].j,root);assert.equal(renders[0].busy,false);
 g.observed.push([0,'A']);await U.guideMove();assert.equal(requests,1);assert.equal(g.last,live);assert.equal(g.confirmed.length,1);
 g.observed=[];await U.guideMove();assert.equal(requests,1);assert.equal(g.last,root);assert.equal(g.confirmed.length,0);
 assert(focused>=3);console.log('PASS initial root, observed-card worker, instant reset, focus');
})().catch(e=>{console.error(e);process.exitCode=1});
