import init,{Trainer} from './rust-fast/suit_combination_web.js'; import fs from 'node:fs';
await init({module_or_path:fs.readFileSync(new URL('./rust-fast/suit_combination_web_bg.wasm',import.meta.url))});
const custom=process.argv[2];
const cases=JSON.parse(fs.readFileSync(custom||new URL('./engine-benchmark.json',import.meta.url))).cases;
for (const c of custom?cases:[...cases,{north:'K9',south:'AT5432'},{north:'AK92',south:'T43'},{north:'K9',south:'AT7654'}]) {
 try{let t=new Trainer(c.north,c.south,undefined);t.set_budget(1500);let start=performance.now();let targets=JSON.parse(t.targets()).map(({north,south,target,score,total,guarantee,leads,interrupted})=>({north,south,target,score,total,guarantee,leads,interrupted}));let layouts=JSON.parse(t.layouts());let ms=performance.now()-start;t.free();console.log(JSON.stringify({n:c.north,s:c.south,reference:c.reference,targets,layouts,ms}));}catch(e){console.log(JSON.stringify({n:c.north,s:c.south,error:String(e)}))}
}
