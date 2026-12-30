const fs=require('fs'),{chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage();await p.goto('http://127.0.0.1:18833/candidate-site/Maniements/');
const rows=fs.readFileSync('native.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.body).map(x=>x.body);
const result=await p.evaluate(rows=>{
 const outcomes=[];let mutableTest=0,invalid=0;
 for(const j of rows){let d=j.curve.find(t=>t.suites?.second?.length>1);if(!d)continue;
 const w=legacyPublicWitness(d,j);if(!w?.observations?.length)continue;const original=certifiedSecondPlan(d,j,w.observations,null,true);if(!original)continue;
 const before=JSON.stringify(original);if(original.rules)original.rules[0].action='mutation';else if(original.groups)original.groups[0].action='mutation';else continue;
 if(JSON.stringify(certifiedSecondPlan(d,j,w.observations,null,true))!==before)throw Error('cache shared mutable result');
 mutableTest++;
 const changed=structuredClone(d);changed.suites.second[0].action+=' (changed)';
 let x=certifiedSecondPlan(changed,j,w.observations,null,true),y=computeCertifiedSecondPlan(cachedSecondRows(changed),w.observations,j,null,true);
 if(JSON.stringify(x)!==JSON.stringify(y))throw Error('changed key stale');
 invalid++;
 if(mutableTest>=20)break;
 }
 // test actual render and target refresh against independently built full HTML
 let refresh=0;for(const j of rows){const t=goalState(j.curve,j).relevant.filter(t=>t.percent!==null).map(t=>t.target);if(t.length<2)continue;n.value=j.north;s.value=j.south;
 out.innerHTML='<section id="objectives">'+objectiveHTML(j)+'</section>';bindGuides(out,j);const selected=t[1];const tar=out.querySelector('#detailgoal'+selected),other=out.querySelector('#detailgoal'+t[0]),keep=other.firstChild;
 const html=tar.innerHTML;refreshRootAdvice(j,[selected]);if(tar.innerHTML!==html||other.firstChild!==keep)throw Error('refresh mismatch '+JSON.stringify({n:j.north,s:j.south,target:selected,html,actual:tar.innerHTML,sameOther:other.firstChild===keep}));refresh++;if(refresh>=20)break;
 }
 return {mutableTest,invalid,refresh,size:secondPlanMemo.size};
},rows);
assert(result.mutableTest>=10);assert(result.invalid>=10);assert(result.refresh>=10);assert(result.size<=32);console.log(result);await b.close()})().catch(e=>{console.error(e);process.exit(1)});
