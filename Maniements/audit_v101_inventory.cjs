const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
let src=fs.readFileSync('candidate.html','utf8');src=src.slice(src.indexOf('const condRank='),src.indexOf('function conditionHTML('));const ctx=vm.createContext({});vm.runInContext(src,ctx);
const api=vm.runInContext('({condFormula,compactClauseSummaryRaw,singleClauseFailure})',ctx);
const rows=fs.readFileSync('render-corpus.jsonl','utf8').trim().split('\n').map(JSON.parse);assert.equal(rows.length,514);
const found=new Map(),collect=x=>{if(!x||typeof x!=='object')return;if(x.clauses&&x.missing)found.set(JSON.stringify(x),x);for(const v of Object.values(x))collect(v);};for(const r of rows)collect(r.body);
const clauses=[...found.values()];assert.equal(clauses.length,448);
let result=[];for(let i=0;i<3;i++){let timings=[];result=[];for(const c of clauses){const formula=api.condFormula(c),single=api.singleClauseFailure(c),t=performance.now(),compact=api.compactClauseSummaryRaw(c,formula);timings.push(performance.now()-t);result.push({c,formula,single,compact});}timings.sort((a,b)=>a-b);console.log({total_ms:timings.reduce((a,b)=>a+b,0),p95_ms:timings[Math.floor(timings.length*.95)],max_ms:timings.at(-1),changed:result.filter(r=>r.compact&&!r.single).length});}
fs.writeFileSync('candidate-formulas.json',JSON.stringify(result));assert.equal(result.filter(r=>r.compact&&!r.single).length,65);
