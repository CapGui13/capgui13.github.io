/* Identify certified V3 curves unavailable to the native scan fallback. */
const fs=require('fs'),vm=require('vm'),z=require('zlib'),assert=require('assert/strict');
const dir=process.env.MANIEMENTS_DIR||__dirname;global.window=global;
vm.runInThisContext(fs.readFileSync(dir+'/rank-scan.js','utf8'));
const old=JSON.parse(fs.readFileSync(dir+'/rank-proofs-v1.json')).curves;
const archive=JSON.parse(z.gunzipSync(fs.readFileSync(dir+'/rank-scan-v3.bin'))).curves;
const ranks=['A','R','D','V','10','9','8'],spots=['7','6','5','4','3','2'];
const choose=(arr,n)=>n===0?[[]]:arr.flatMap((r,i)=>choose(arr.slice(i+1),n-1).map(a=>[r,...a]));
const supplement={},cases=[];
for(let v=0;v<3**7;v++){
 let x=v,a=[],b=[];for(let i=0;i<7;i++){const c=x%3;x=(x-c)/3;if(c===1)a.push(ranks[i]);if(c===2)b.push(ranks[i]);}
 for(let na=0;na<6;na++)for(let nb=0;nb<6&&na+nb<=6;nb++){
  if(!na&&!nb)continue;const A={cards:a,xs:na},B={cards:b,xs:nb};
  if(JSON.stringify(A)>JSON.stringify(B)||rankScanExact(A,B,archive))continue;
  const keys=new Set();for(const x of choose(spots,na))for(const y of choose(spots.filter(r=>!x.includes(r)),nb))keys.add(rankScanSignature(new Set([...a,...x]),new Set([...b,...y])));
  let added=0,existing=0;for(const k of keys){if(old[k]){existing++;if(archive[k])assert.deepEqual(old[k],archive[k]);}else if(archive[k]){supplement[k]=archive[k];added++;}}
  cases.push({n:a.join('')+'x'.repeat(na)||'-',s:b.join('')+'x'.repeat(nb)||'-',groups:keys.size,existing,added});
 }
}
assert.equal(cases.length,29);assert.equal(Object.keys(supplement).length,236);
const result={version:'rank-proof-v1',denominator:10400600,curves:Object.fromEntries(Object.entries(supplement).sort(([a],[b])=>a.localeCompare(b)))};
const content=JSON.stringify(result)+'\n';
if(process.argv[2]==='--write')fs.writeFileSync(dir+'/rank-proofs-v3-fallback.json',content);else assert.equal(fs.readFileSync(dir+'/rank-proofs-v3-fallback.json','utf8'),content);
console.log(JSON.stringify(cases));console.log('Supplement',Object.keys(supplement).length,'rows',Buffer.byteLength(content),'bytes');
