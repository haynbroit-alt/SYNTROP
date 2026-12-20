import {MODULES,verdict,cycle,geohashApprox,seal,parseJournal} from "./logic.js";
const $=s=>document.querySelector(s),sheet=$("#sheet"),msg=$("#msg"),orb=$("#orb"),go=$("#go");
let journal=[];try{journal=parseJournal(localStorage.getItem("syntrop"));}catch{journal=[];}
let openPanel=null,busy=false,lastSensors=null;
function save(){try{localStorage.setItem("syntrop",JSON.stringify(journal.slice(-50)));}catch{}}
function closeSheet(){sheet.style.display="none";sheet.replaceChildren();openPanel=null;
 document.querySelectorAll("[data-p]").forEach(b=>b.setAttribute("aria-expanded","false"));}
function show(title,build){sheet.replaceChildren();
 const close=document.createElement("button");close.id="close";close.textContent="✕ Fermer";close.onclick=closeSheet;
 const h=document.createElement("b");h.textContent=title;const body=document.createElement("div");build(body);
 sheet.append(close,h,document.createElement("br"),body);sheet.style.display="block";}
function line(parent,text,small=false){const el=document.createElement(small?"small":"div");el.textContent=text;parent.append(el);return el;}
async function sensors(askGeo){
 let geo=lastSensors?.geo||"non demandée",batt="inconnu";
 if(askGeo){try{const p=await new Promise((res,rej)=>{if(!navigator.geolocation)throw new Error("absente");
   navigator.geolocation.getCurrentPosition(res,rej,{timeout:4000,maximumAge:60000});});
  geo=geohashApprox(p.coords.latitude,p.coords.longitude);}
  catch{geo="refusée ou absente — le nœud continue en simulation";}}
 try{if(navigator.getBattery){const b=await navigator.getBattery();batt=Math.round(b.level*100)+"%"+(b.charging?", en charge":"");}}catch{batt="inconnu";}
 lastSensors={geo,batt,reseau:navigator.onLine?"en ligne":"hors ligne",
  mouvement:"DeviceMotionEvent" in window?"capteur présent, permission non demandée":"absent"};
 return lastSensors;}
go.onclick=async()=>{
 if(busy)return;busy=true;go.disabled=true;go.textContent="Je sens le monde…";
 orb.classList.add("on");msg.textContent="Je sens le monde…";navigator.vibrate?.(40);
 try{const st=await (await fetch("status.json")).json();
  msg.replaceChildren();
  line(msg,`∎ TEC réel NOAA · test jamais vu MAE ${st.test_unseen.jepa.mae_tecu} TECU`);
  line(msg,`Prédiction ${st.next_prediction.target_time_utc} : ${st.next_prediction.tec_tecu_predicted} TECU, signée, en attente d'observation.`,true);
  go.textContent="↻ Revoir la preuve réelle";navigator.vibrate?.([30,50,30]);return;
 }catch(e){/* repli local ci-dessous */}
 try{const s=await sensors(true),c=cycle();
  const frame={quand:new Date().toISOString(),capteurs:s,cycle:c,prix:"0,0025 USDC simulé"};
  frame.sceau=seal(frame);journal.push(frame);journal=journal.slice(-50);save();
  msg.replaceChildren();
  if(c.ok){line(msg,`∎ Trame scellée localement ${frame.sceau}`);
   line(msg,`${c.etapes.join(" → ")} · Paiement x402 simulé, aucun argent réel. Sceau de contrôle, pas une signature cryptographique.`,true);}
  else line(msg,`⚡ Arrêt propre : ${c.traps.join(", ")}`);
  navigator.vibrate?.([30,50,30]);go.textContent="↻ Nouvelle trame";
 }catch{msg.textContent="⚡ Arrêt propre : capteur indisponible, réessaie.";go.textContent="▶ Activer mon nœud";}
 finally{busy=false;go.disabled=false;}};
document.querySelectorAll("[data-p]").forEach(b=>b.onclick=async()=>{
 const p=b.dataset.p;if(openPanel===p){closeSheet();return;}
 openPanel=p;document.querySelectorAll("[data-p]").forEach(x=>x.setAttribute("aria-expanded",String(x===b)));
 if(p==="capteurs"){try{const st=await (await fetch("status.json")).json();
  show("États réels (4 états)",body=>{Object.entries(st.states).forEach(([k,v])=>line(body,`${k} : ${v}`));
   line(body,st.honesty,true);});return;}catch{}
  const s=await sensors(false);
  show("Capteurs réels de ce téléphone",body=>{
   line(body,`Position arrondie : ${s.geo}`);line(body,`Batterie : ${s.batt}`);
   line(body,`Réseau : ${s.reseau}`);line(body,`Mouvement : ${s.mouvement}`);
   const ask=document.createElement("button");ask.textContent="Autoriser la position arrondie";
   ask.style.cssText="width:100%;margin-top:10px;background:#f5c86b;color:#191204";
   ask.onclick=async()=>{ask.disabled=true;const s2=await sensors(true);
    body.firstChild.textContent=`Position arrondie : ${s2.geo}`;ask.disabled=false;};
   body.append(ask);
   line(body,"GNSS brut L1/L5, baromètre et CellInfo demandent une appli Android native. Ici, simulation dite comme telle.",true);});}
 if(p==="argent"){try{const st=await (await fetch("status.json")).json();
  show("Prédiction TEC +3 h",body=>{
   line(body,`Cible ${st.next_prediction.target_time_utc} : ${st.next_prediction.tec_tecu_predicted} TECU ± ${st.next_prediction.sigma_tecu}`);
   line(body,`Test jamais vu : JEPA MAE ${st.test_unseen.jepa.mae_tecu} · persistance ${st.test_unseen.persistence.mae_tecu} · ridge ${st.test_unseen.ridge_direct.mae_tecu} TECU`);
   line(body,`Énergie libre test moyenne ${st.free_energy.test_mean_F}, anomalies ${st.free_energy.test_anomalies}/${st.free_energy.test_n}`);
   line(body,`Registre signé : ${st.ledger_last_hash}`,true);
   if(st.evolution?.horizons){const e=st.evolution.horizons["+3h"];
    line(body,`Évolution +3h : sélection CV ${e.selected_by_cv}, test MAE ${e.test_mae_selected} · ridge enrichi ${e.test_mae_ridge_enrichi} · JEPA résiduel ${e.test_mae_jepa_residuel} TECU`,true);
    line(body,st.evolution.honesty,true);}
   line(body,"x402 : règlement NON CONSTRUIT, aucun paiement sans autorisation.",true);});return;}catch{}
  show("Est-ce rentable ?",body=>{
   const sel=document.createElement("select");sel.setAttribute("aria-label","Type de nœud");
   [["mono","Téléphone acheté, 1 appli"],["recycle","Recyclé + oracles"],["flagship","Flagship neuf"],
    ["minipc","Mini-PC"],["edge","Edge industriel"]].forEach(([v,t])=>{
     const o=document.createElement("option");o.value=v;o.textContent=t;sel.append(o);});
   sel.value="recycle";const v=document.createElement("div");body.append(sel,v);
   const upd=()=>{const r=verdict(sel.value);v.replaceChildren();if(!r)return;
    line(v,r.phrase);
    line(v,`EBITDA rapport : ${r.ebitda} $/an · EBIT : ${r.ebit} $/an · autofinancement ${r.auto}×`+(r.payback?` · retour ${r.payback} an`:" · retour jamais"));
    line(v,"Projection du PDF, Europe. Pas une promesse, aucun client signé.",true);};
   sel.onchange=upd;upd();});}
 if(p==="preuve"){show("Modules exacts du rapport",body=>{
   MODULES.forEach(m=>line(body,"• "+m));
   line(body,"Vrai : capteurs téléphone, Android Earthquake Alerts, OSNMA, x402 et ERC existent ; DePIN présence s’effondre.");
   line(body,"Projection : revenus SYNTROP, clients B2B à signer.");
   line(body,"Inventé / futur : SYNTROP-IR, S-WIRE, JEPA mondial, RRAM/TSU 2030-2040.");
   line(body,`Journal local : ${journal.length} trame(s). Rien envoyé, aucun compte.`,true);});}
});
if("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js").then(r=>r.update()).catch(()=>{});
