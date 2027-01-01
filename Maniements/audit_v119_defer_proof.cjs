'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const s=fs.readFileSync(process.argv[2]||'candidate/index.html','utf8');
const code=s.slice(s.indexOf('let activeDepartureWork=null,deferredMeanDepartures=null;'),s.indexOf('async function calculateDepartures('));
let box,table,ctx,arr;
function reset(){
 box={isConnected:true,dataset:{}};table=null;arr=[];
 ctx=vm.createContext({seq:3,guideState:null,out:{inert:false,querySelector:k=>k==='#pendingdepartures'?box:k==='#advancedTable'?table:null},calculateDepartures:(j,my)=>arr.push([j,my])});
 vm.runInContext(code,ctx);
}
const j={north:'ARV',south:'4'};
const prepare=(my=3)=>ctx.prepareMeanDepartures(j,my);
const open=()=>ctx.guideState={};
const close=()=>{ctx.guideState=null;ctx.resumeMeanDepartures()};
reset();prepare();assert.deepEqual(arr,[[j,3]]);
reset();open();prepare();assert.equal(arr.length,0);close();assert.deepEqual(arr,[[j,3]]);close();assert.equal(arr.length,1);
reset();open();prepare();ctx.seq++;close();assert.equal(arr.length,0);
reset();open();prepare();box.isConnected=false;close();assert.equal(arr.length,0);
reset();open();prepare();box={isConnected:true,dataset:{}};close();assert.equal(arr.length,0);
reset();open();prepare();table={};close();assert.equal(arr.length,0);
reset();open();prepare();box.dataset.running='true';close();assert.equal(arr.length,0);
reset();open();prepare();vm.runInContext('activeDepartureWork={abort(){throw Error("explicit work must not be aborted")}}',ctx);close();assert.equal(arr.length,0);
reset();prepare(2);assert.equal(arr.length,0);
reset();ctx.out.inert=true;prepare();assert.equal(arr.length,0);
reset();vm.runInContext('activeDepartureWork={abort(){throw Error("explicit work must not be aborted")}}',ctx);prepare();assert.equal(arr.length,0);
reset();open();prepare();ctx.out.inert=true;close();assert.equal(arr.length,0);
console.log('PASS 12 deferred scheduling guards');
