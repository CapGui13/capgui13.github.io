/* UI-only navigation. No change to solver budgets or results. */
const COMBO_HISTORY_KEY='maniements-combination-v1';
function historyCombination(){const e=history.state?.[COMBO_HISTORY_KEY];return Array.isArray(e)&&e.length===2&&e.every(x=>typeof x==='string'&&x.trim()&&x.length<=40)?e:null;}
let historyResultReady=!!historyCombination();
function rememberCombinationHistory(a,b){
 const prev=historyCombination();if(prev?.[0]===a&&prev?.[1]===b)return;
 try{const state={...history.state,[COMBO_HISTORY_KEY]:[a,b]};if(prev&&historyResultReady)history.pushState(state,'');else history.replaceState(state,'');historyResultReady=false;}catch(_){}
}
function confirmCombinationHistory(a,b){const prev=historyCombination();if(prev?.[0]===a&&prev?.[1]===b)historyResultReady=true;}
