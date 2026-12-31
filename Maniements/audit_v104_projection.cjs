const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const extract=dir=>{let src=fs.readFileSync(dir+'/Maniements/index.html','utf8');return src.slice(src.indexOf('function guidePreview(g){'),src.indexOf('async function guideMove(){'))};
const run=dir=>{let ctx=vm.createContext({RANKS_UI:['A','R','D','V','10','9','8','7','6','5','4','3','2']});vm.runInContext(extract(dir),ctx);return g=>JSON.parse(JSON.stringify(ctx.guidePreview(g)))};
const old=run('baseline-site'),now=run('candidate-site'),rows=JSON.parse(fs.readFileSync('preview-corpus.json'));let oldWrong=0,oldWrongVac=0,oldWrongOwn=0,confirmed=0;
for(const {g,expected} of rows){
 const prior=old(g),after=now(g);assert.deepEqual(after,expected,g.n+' '+g.s+' '+JSON.stringify(g.observed));
 if(JSON.stringify(prior.possible)!==JSON.stringify(expected.possible)){oldWrong++;if(g.vacancies)oldWrongVac++;else oldWrongOwn++;}
 assert(!('best_fraction' in after)&&!after.choices.length);
 if(confirmed++%100===0){assert.deepEqual(now({...g,observed:g.confirmed}),g.last)}
}
let base=rows.find(x=>x.g.vacancies&&x.g.observed.length===2).g;
for(let g of [{...base,vacancies:[-1,13]},{...base,vacancies:[0,0]},{...base,observed:[[1,'A']]},{...base,observed:[[0,'INVALID']]},{...base,observed:[[0,'chicane']]},{...base,n:'AA'},{...base,observed:[[0,'A'],[3,'2']]}])assert.equal(now(g),null);
console.log({rows:rows.length,oldWrong,oldWrongVac,oldWrongOwn,confirmedChecks:Math.ceil(confirmed/100),invalid:7});
