const assert=require('assert/strict');
let seed=12345678;function rand(){seed=(Math.imul(seed,1664525)+1013904223)|0;return seed>>>0;}
const words=m=>[Number(m&0xffffffffn)|0,Number(m>>32n&0xffffffffn)|0,Number(m>>64n&0xffffffffn)|0,Number(m>>96n&0xffffffffn)|0];
const pop32=x=>{x=x-((x>>>1)&0x55555555);x=(x&0x33333333)+((x>>>2)&0x33333333);return (((x+(x>>>4))&0x0f0f0f0f)*0x01010101)>>>24;};
const bit=x=>31-Math.clz32(x&-x);
const make=length=>{let m=0n;for(let i=0;i<length;i+=32)m|=BigInt(rand())<<BigInt(i);return m&((1n<<BigInt(length))-1n)};
const pop=m=>m.toString(2).split('1').length-1;
let tested=0,pure=0,mixed=0,edges=0;
for(const len of [1,2,31,32,33,63,64,65,95,96,97,127,128]){
 const all=(1n<<BigInt(len))-1n;
 for(let trial=0;trial<100;trial++){
 const N=2+(rand()%9),cls=Array.from({length:len},()=>rand()%N),classes=Array.from({length:N},(_,c)=>cls.reduce((m,x,i)=>x===c?m|(1n<<BigInt(i)):m,0n)),parts=classes.map(words);
 for(let test=0;test<100;test++){
 let left=test===0?all:make(len),mask=test===0?1n<<BigInt(len-1):test%3===0?classes[rand()%N]:make(len),hit=left&mask;
 const [a,b,c,d]=words(left),[e,f,g,h]=words(mask),x=a&e,y=b&f,z=c&g,v=d&h;
 const got=[x,y,z,v].reduce((m,w,i)=>m|(BigInt(w>>>0)<<BigInt(32*i)),0n);
 assert.equal(got,hit);assert.equal(pop32(x)+pop32(y)+pop32(z)+pop32(v),pop(hit));tested++;
 if(test===0)edges++;
 if(!hit||hit===left)continue;
 const expected=classes.findIndex(c=>(hit&c)===hit),idx=cls[x?bit(x):y?32+bit(y):z?64+bit(z):96+bit(v)],t=parts[idx];
 const actual=(x&~t[0])||(y&~t[1])||(z&~t[2])||(v&~t[3])?-1:idx;
 assert.equal(actual,expected);if(actual<0)mixed++;else pure++;
 }
 }
}
console.log({tested,pure,mixed,edges});
