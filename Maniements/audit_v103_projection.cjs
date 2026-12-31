const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const src=fs.readFileSync('candidate-site/Maniements/index.html','utf8');
const sandbox=vm.createContext({RANKS_UI:['A','R','D','V','10','9','8','7','6','5','4','3','2']});
vm.runInContext(src.slice(src.indexOf('function exactDefenderAfterChoice(g)'),src.indexOf('function rememberedGuide(g,key)')),sandbox);
let tests=0,mutations=0,distinct=new Set(),per={};
for(const file of process.argv.slice(2)){const rows=JSON.parse(fs.readFileSync(file));let n=0;
 for(const {g,expected} of rows){
  const out=sandbox.exactDefenderAfterChoice(g);
  assert(out,JSON.stringify(g));assert.deepEqual(JSON.parse(JSON.stringify(out)),expected);
  n++;tests++;distinct.add(g.n+'/'+g.s);
  if(n%7===0){
   const clone=()=>JSON.parse(JSON.stringify(g));
   const bad=x=>{assert.equal(sandbox.exactDefenderAfterChoice(x),null);mutations++;};
   for(const mode of [{safety:true},{vacancies:[4,6]},{target:0},{target:NaN}])bad({...g,...mode});
   bad({...g,observed:g.confirmed});bad({...g,confirmed:[] ,observed:[]});
   let t=clone();t.last.choices=[];bad(t);
   t=clone();let c=t.last.choices.find(c=>c.seat===t.observed.at(-1)[0]&&c.card===t.observed.at(-1)[1]);c.fraction=null;bad(t);
   t=clone();c=t.last.choices.find(c=>c.seat===t.observed.at(-1)[0]&&c.card===t.observed.at(-1)[1]);c.quality='unknown';bad(t);
   t=clone();c=t.last.choices.find(c=>c.seat===t.observed.at(-1)[0]&&c.card===t.observed.at(-1)[1]);c.fraction='3/2';bad(t);
   t=clone();t.last.possible[1]=['invalid'];bad(t);
   t=clone();t.last.won=999;bad(t);
   t=clone();t.last.phase='defender';bad(t);
   t=clone();t.observed.at(-1)[0]=1;bad(t);
  }
 }
 per[file]=n;
}
console.log(JSON.stringify({tests,mutations,distinct:distinct.size,per}));
