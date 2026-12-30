const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
function load(path){let src=fs.readFileSync(path,'utf8'),ctx={};vm.createContext(ctx);vm.runInContext(src.slice(src.indexOf('const condRank='),src.indexOf('const groupedConditionMemo=')),ctx);return ctx}
let old=load(process.argv[2]),now=load(__dirname+'/index.html'),n=0,changed=0,total=0;
for(const line of fs.readFileSync(process.argv[3],'utf8').trim().split('\n')){
 const r=JSON.parse(line),c=r.conditions;if(!c?.clauses?.length)continue;n++;
 const a=old.condFormula(c),b=now.condFormula(c);
 if(a!==b){changed++;console.log(JSON.stringify({input:r.input,target:r.target,a,b,clauses:c.clauses,missing:c.missing,front:c.front_seat,relative:c.relative,finesse:c.finesse}));}
}
console.log({n,changed});
const rankNames=['2','3','4','5','6','7','8','9','10','V','D','R','A'];
const ranks=text=>(text.match(/10|[ARDV2-9]/g)||[]).map(r=>rankNames.indexOf(r));
function splitAt(s,sep){let d=0,out=[],start=0;for(let i=0;i<s.length;i++){if(s[i]==='(')d++;else if(s[i]===')')d--;if(!d&&s.startsWith(sep,i)){out.push(s.slice(start,i));start=i+sep.length;i=start-1;}}return out.length?[...out,s.slice(start)]:null}
function outer(s){if(!s.startsWith('(')||!s.endsWith(')'))return s;let d=0;for(let i=0;i<s.length;i++){if(s[i]==='(')d++;else if(s[i]===')')d--;if(d===0&&i!==s.length-1)return s;}return s.slice(1,-1)}
function parse(s,c,front,back){
 s=s.trim();const un=outer(s);if(un!==s)return parse(un,c,front,back);
 let p=splitAt(s,' ; ou ');if(p)return p.some(t=>parse(t,c,front,back));
 p=splitAt(s,' + ');if(p)return p.every(t=>parse(t,c,front,back));
 if(/^répartition /.test(s))return s.slice(12).trim().split(' ou ').some(x=>{const [a,b]=x.split('/').map(Number);return Math.max(front.length,back.length)===a&&Math.min(front.length,back.length)===b});
 let m=s.match(/^(.*?) (chez le premier adversaire|chez le dernier adversaire|en Ouest|en Est|(mal )?placé(?:e|s)?)$/);
 if(m){
   const side=m[2].startsWith('chez')?(m[2].includes('premier')?'front':'back'):m[2].startsWith('en')?((m[2]==='en Ouest')===(c.front_seat===3)?'front':'back'):m[3]?'back':'front';
   const hand=side==='front'?front:back,txt=m[1];
   if(/^\d+ cartes?$/.test(txt))return +txt.split(' ')[0]===hand.length;
   let len=txt.match(/^(.*?) (second(?:e)?|troisième|quatrième|cinquième|sixième|septième|secs?|sèche)$/);
   if(len){const rr=ranks(len[1]),size=({second:2,seconde:2,troisième:3,quatrième:4,cinquième:5,sixième:6,septième:7})[len[2]]||rr.length;return rr.every(r=>hand.includes(r))&&hand.length===size}
   const rr=ranks(txt);if(!rr.length||!/^(?:10|[ARDV2-9])(?:(?:, | et | ou )(?:10|[ARDV2-9]))*$/.test(txt)){const alternatives=splitAt(s,' ou ');if(alternatives)return alternatives.some(t=>parse(t,c,front,back));throw Error('rank '+s)}
   return txt.includes(' ou ')?rr.some(r=>hand.includes(r)):rr.every(r=>hand.includes(r));
 }
 p=splitAt(s,' ou ');if(p)return p.some(t=>parse(t,c,front,back));
 throw Error('unparsed '+s);
}
function exact(c,f,b){return c.clauses.some(row=>row.every(a=>{let h=a.side==='front'?f:b;
 if(a.kind==='position')return h.includes(a.rank);
 if(a.kind==='split')return Math.max(f.length,b.length)===a.counts[0]&&Math.min(f.length,b.length)===a.counts[1];
 if(a.kind==='count')return h.length===a.count;
 if(a.kind==='short')return h.length===a.ranks.length&&a.ranks.every(r=>h.includes(r));
 throw Error(JSON.stringify(a));}))}
let worlds=0,real=0,fixtures=0,shortened=0,mutations=0,charsBefore=0,charsAfter=0;
function verify(c,synthetic=false){
 const a=old.condFormula(c),b=now.condFormula(c);if(a===b)return;
 assert(b.length<=a.length,'worse '+a+' => '+b);
 for(let i=0;i<2**c.missing.length;i++){const f=c.missing.filter((r,k)=>i&(1<<k)),z=c.missing.filter(r=>!f.includes(r)),win=exact(c,f,z);assert.equal(parse(b,c,f,z),win,JSON.stringify({b,c,f,z}));worlds++;}
 if(synthetic)fixtures++;else{real++;charsBefore+=a.length;charsAfter+=b.length;}
}
for(const line of fs.readFileSync(process.argv[3],'utf8').trim().split('\n')){const r=JSON.parse(line);if(r.conditions.clauses)verify(r.conditions)}
// Exhaust all nonempty subsets of six ranks, both seats, placement sides,
// absolute vs relative names, and mixtures with a shared split.
for(const relative of [false,true])for(const front_seat of [1,3])for(const side of ['front','back'])for(const finesse of [-1,6,9])for(let set=1;set<64;set++){
 const missing=[12,11,10,9,7,2],positions=missing.filter((r,k)=>set&(1<<k)).map(rank=>({kind:'position',rank,side}));
 for(const shared of [[],[{kind:'split',counts:[4,2]}]]){const c={relative,front_seat,finesse,missing,clauses:positions.map(p=>[...shared,p])};verify(c,true)}
}
console.log({worlds,real,fixtures,charsBefore,charsAfter});
