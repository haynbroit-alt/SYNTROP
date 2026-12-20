
export const MODULES=["Strate 0 · Téléphone recyclé sans batterie","Strate 1 · Routeur OpenWrt + Wi-Fi CSI consenti","Strate 2 · Mini-PC coordinateur LAN","Strate 3 · Edge industriel µPMU + RTK","Strate 4 · 2030-2040 RRAM / TSU / Ising","Capteurs GNSS L1/L5 · baro · IMU · CellInfo","SYNTROP-IR · types physiques + budgets","JEPA + énergie libre","S-WIRE · FlatBuffers + COSE/EAT","x402 + ERC-7579 coupe-circuit + ERC-8183","Attestation RKP/StrongBox + OSNMA","Conformité par pays · 75 % fiat/USDC"];
export function verdict(type){ // chiffres du PDF, Europe
 const t={mono:{nom:"Téléphone acheté, 1 appli DePIN",ebitda:-20.29,payback:null,auto:0.37,capex:99.75},
 recycle:{nom:"SYNTROP-Mobile recyclé + oracles",ebitda:103.65,payback:1.22,auto:2.32,capex:126},
 flagship:{nom:"Flagship neuf dédié",ebitda:-255.28,payback:54.18,auto:0.54,capex:1102.5},
 minipc:{nom:"Mini-PC coordinateur",ebitda:460.93,payback:1.35,auto:3.03,capex:620},
 edge:{nom:"Edge industriel BESS",ebitda:2090.65,payback:1.22,auto:5.36,capex:2560}};
 const v=t[type]||t.recycle; return {...v,rentable:v.ebitda>0&&v.auto>1,
  phrase:v.ebitda<=0?"Perte : n'achète pas un téléphone pour ça.":"Projection du rapport, seulement avec de vrais clients B2B payants."};}
export function cycle({tempC=38,volt=4.1,cn0=32,energyUJ=180000}={}){
 const traps=[]; if(tempC>65)traps.push("SHED_COMPUTE chaleur"); if(volt<3.85||volt>4.28)traps.push("FAIL_CLOSED tension"); if(cn0<24)traps.push("ISOLATE_RELAY GNSS faible");
 const cost=42000; const reste=energyUJ-cost;
 return {ok:traps.length===0,traps,coutUJ:cost,resteUJ:reste,etapes:["Capteurs","TEC ionosphère","JEPA prédit","Énergie libre","S-WIRE signé","x402 simulé"],
  prixMicroUSDC:2500, reel:false};}
export function geohashApprox(lat,lon){return lat==null?"inconnu":`${lat.toFixed(3)}, ${lon.toFixed(3)} (~150 m, vie privée)`;}
export function seal(frame){let h=0;const s=JSON.stringify(frame);for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return h.toString(16).padStart(8,"0");}
