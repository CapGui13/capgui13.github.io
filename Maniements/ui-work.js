/* UI-only timing and navigation. No change to solver budgets or results. */
function workTimeText(ms){
 const s=Math.max(0,Math.ceil(ms/1000));
 return s<60?s+' s':Math.floor(s/60)+' min '+String(s%60).padStart(2,'0')+' s';
}
function startWorkClock(el,{budget=0,now=()=>performance.now()}={}){
 const start=now();let activeStart=null,first=null,last=null,stopped=false,interval;
 function paint(){
  if(stopped)return;if(!el?.isConnected){stop();return;}
  const t=now();let rest='estimation en attente';
  if(last&&last.done===last.total)rest='finalisation…';
  else if(first&&last&&last.done>first.done&&last.at-first.at>=500){
   // Only completed work observed over time informs the estimate. A slow
   // objective can lengthen it; it never ticks down to zero while blocked.
   const dt=Math.max(1000,t-first.at),rate=dt/(last.done-first.done);
   const estimate=Math.max(1000,rate*(last.total-last.done));
   rest='≈ '+workTimeText(estimate);
  }else if(budget&&activeStart!==null){
   const remaining=budget-(t-activeStart);
   rest=remaining>0?'fenêtre de recherche ≈ '+workTimeText(remaining):'finalisation…';
  }
  const text='Temps écoulé : '+workTimeText(t-start)+' · Temps restant : '+rest;
  if(el.textContent!==text)el.textContent=text;
 }
 function observe(done,total){
  if(!Number.isInteger(done)||!Number.isInteger(total)||total<=0||done<0||done>total)return;
  const t=now();if(!first||!last||last.total!==total||done<last.done){first=last={done,total,at:t};}else if(done>last.done){last={done,total,at:t};}
  paint();
 }
 function ready(){if(activeStart===null)activeStart=now();paint();}
 function stop(){if(stopped)return;stopped=true;clearInterval(interval);}
 interval=setInterval(paint,400);paint();return {observe,ready,stop};
}
const COMBO_HISTORY_KEY='maniements-combination-v1';
function historyCombination(){const e=history.state?.[COMBO_HISTORY_KEY];return Array.isArray(e)&&e.length===2&&e.every(x=>typeof x==='string'&&x.trim()&&x.length<=40)?e:null;}
let historyResultReady=!!historyCombination();
function rememberCombinationHistory(a,b){
 const prev=historyCombination();if(prev?.[0]===a&&prev?.[1]===b)return;
 try{const state={...history.state,[COMBO_HISTORY_KEY]:[a,b]};if(prev&&historyResultReady)history.pushState(state,'');else history.replaceState(state,'');historyResultReady=false;}catch(_){}
}
function confirmCombinationHistory(a,b){const prev=historyCombination();if(prev?.[0]===a&&prev?.[1]===b)historyResultReady=true;}
