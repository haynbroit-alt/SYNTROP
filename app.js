
import {MODULES,verdict,cycle,geohashApprox,seal} from "./logic.js";
const $=s=>document.querySelector(s), sheet=$("#sheet"), msg=$("#msg"), orb=$("#orb");
let frame=null, journal=JSON.parse(localStorage.getItem("syntrop")||"[]");
function show(html){sheet.innerHTML=html;sheet.style.display="block";}
async function sensors(){
 let geo="non demandé", batt="inconnu";
 try{const p=await new Promise((res,rej)=>navigator.geolocation.getCurrentPosition(res,rej,{timeout:4000}));
  geo=geohashApprox(p.coords.latitude,p.coords.longitude);}catch{geo="refusé ou absent — le nœud continue en simulation";}
 try{const b=await navigator.getBattery();batt=Math.round(b.level*100)+"%"+(b.charging?", en charge":"");}catch{}
 return {geo,batt,reseau:navigator.onLine?"en ligne":"hors ligne",mouvement:"DeviceMotion" in window?"présent":"absent"};}
$("#go").onclick=async()=>{
 orb.classList.add("on"); msg.innerHTML="Je sens le monde…"; navigator.vibrate?.(40);
 const s=await sensors(); const c=cycle();
 frame={quand:new Date().toISOString(),capteurs:s,cycle:c,prix:"0,0025 USDC simulé"};
 frame.sceau=seal(frame); journal.push(frame); localStorage.setItem("syntrop",JSON.stringify(journal.slice(-50)));
 msg.innerHTML=c.ok?`∎ Trame signée <b>${frame.sceau}</b><br><small>${c.etapes.join(" → ")}<br>Paiement x402 simulé, aucun argent réel.</small>`
  :`⚡ Arrêt propre : ${c.traps.join(", ")}`;
 navigator.vibrate?.([30,50,30]);};
document.querySelectorAll("[data-p]").forEach(b=>b.onclick=async()=>{
 if(b.dataset.p==="capteurs"){const s=await sensors();
  show(`<b>Capteurs réels de ce téléphone</b><br>Position arrondie : ${s.geo}<br>Batterie : ${s.batt}<br>Réseau : ${s.reseau}<br>Mouvement : ${s.mouvement}<br><br><small>GNSS brut L1/L5, baromètre et CellInfo demandent une appli Android native. Ici, simulation dite comme telle.</small>`);}
 if(b.dataset.p==="argent"){show(`<b>Est-ce rentable ?</b><select id="t">
  <option value="mono">Téléphone acheté, 1 appli</option><option value="recycle" selected>Recyclé + oracles</option>
  <option value="flagship">Flagship neuf</option><option value="minipc">Mini-PC</option><option value="edge">Edge industriel</option></select><div id="v"></div>`);
  const upd=()=>{const v=verdict($("#t").value);$("#v").innerHTML=`${v.phrase}<br>EBITDA rapport : <b>${v.ebitda} $/an</b> · autofinancement ${v.auto}×${v.payback?` · retour ${v.payback} an`:""}<br><small>Projection du PDF, Europe. Pas une promesse.</small>`;};
  $("#t").onchange=upd;upd();}
 if(b.dataset.p==="preuve"){show(`<b>Modules exacts du rapport</b><br>${MODULES.map(m=>"• "+m).join("<br>")}<br><br>
  <b>Vrai :</b> capteurs téléphone, Android Earthquake Alerts, OSNMA, x402 et ERC existent ; DePIN présence s'effondre.<br>
  <b>Projection :</b> revenus SYNTROP, clients B2B à signer.<br>
  <b>Inventé / futur :</b> SYNTROP-IR, S-WIRE, JEPA mondial, RRAM/TSU 2030-2040.<br>
  <small>Journal local : ${journal.length} trame(s). Rien envoyé, aucun compte.</small>`);}
});
if("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js");
