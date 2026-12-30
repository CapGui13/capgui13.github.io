function aliases(s){return s.replace(/Si petit chez le (1er adversaire|dernier adversaire) ou petit chez le (1er adversaire|dernier adversaire)/g,(m,a,b)=>a!==b?'Si l’un des adversaires fournit petit':m).replace(/Si défausse du (1er adversaire|dernier adversaire) ou défausse du (1er adversaire|dernier adversaire)/g,(m,a,b)=>a!==b?'Si l’un des adversaires défausse':m)}
module.exports=aliases;
