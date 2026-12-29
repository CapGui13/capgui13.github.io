import init,{Trainer} from './suit_combination_web.js';
self.onmessage=async({data})=>{
 try{
  const {north,south}=data;
  if(typeof north!=='string'||typeof south!=='string'||!/^([AKQJT98765432])*$/.test(north+south)||new Set(north+south).size!==north.length+south.length||!(north+south).length)throw Error('Combinaison inconnue');
  await init();const solver=new Trainer(north,south,undefined);solver.set_budget(350);
  const started=performance.now();
  const result=JSON.parse(solver.targets()).map((x,i)=>({target:i+1,score:x.score,total:x.total,interrupted:!!x.interrupted,north:x.north,south:x.south,guarantee:x.guarantee,leads:x.leads}));
  const layouts=JSON.parse(solver.layouts());solver.free();
  self.postMessage({ok:true,elapsed:performance.now()-started,result,layouts});
 }catch(e){self.postMessage({ok:false,error:String(e)})}
};
