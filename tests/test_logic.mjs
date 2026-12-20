import {MODULES,verdict,cycle,seal,geohashApprox,parseJournal} from "../logic.js";
import assert from "node:assert";let n=0;const t=(c,m)=>{assert(c,m);n++;};
// modules rapport
t(MODULES.length===12,"12 modules");
t(MODULES[0].includes("sans batterie"),"strate0");t(MODULES[4].includes("2030"),"futur");
t(MODULES.some(m=>m.includes("x402")),"x402");t(MODULES.some(m=>m.includes("OSNMA")),"osnma");
// argent Europe, chiffres PDF section 5.2
t(verdict("mono").ebitda===-20.29&&verdict("mono").ebit===-53.54,"mono");
t(!verdict("mono").rentable&&verdict("mono").payback===null,"mono perte jamais");
t(verdict("recycle").ebitda===103.65&&verdict("recycle").ebit===75.65,"recycle");
t(verdict("recycle").auto===2.32&&verdict("recycle").payback===1.22,"recycle auto");
t(verdict("flagship").ebitda===20.35,"flagship EBITDA positif");
t(verdict("flagship").ebit===-255.28&&!verdict("flagship").rentable,"flagship EBIT perte");
t(verdict("minipc").ebitda===460.93&&verdict("minipc").ebit===336.93,"minipc");
t(verdict("edge").ebitda===2090.65&&verdict("edge").ebit===1724.94,"edge");
t(verdict("inconnu")===null,"type inconnu refusé");
t(verdict("recycle").phrase.includes("clients B2B"),"pas promesse");
// cycle invariants rapport
t(cycle().ok&&cycle().reel===false,"cycle simulé");
t(cycle().prixMicroUSDC===2500,"0,0025 USDC");
t(cycle().resteUJ===138000,"budget reste");
t(!cycle({tempC:80}).ok,"chaleur");t(cycle({tempC:65}).ok,"65 limite");
t(!cycle({volt:3}).ok&&!cycle({volt:4.5}).ok,"tension");
t(!cycle({cn0:10}).ok,"gnss faible");t(cycle({cn0:24}).ok,"cn0 limite");
t(!cycle({energyUJ:1000}).ok,"budget énergie trap");
t(!cycle({tempC:NaN}).ok,"NaN refusé");t(!cycle({volt:Infinity}).ok,"infini refusé");
t(cycle({tempC:80,volt:3}).traps.length===2,"traps cumulés");
// position vie privée
t(geohashApprox(43.610123,3.876712).startsWith("43.610, 3.877"),"arrondi 3 décimales");
t(geohashApprox(null,null)==="inconnu","null");
t(geohashApprox(999,0)==="inconnu"&&geohashApprox(0,999)==="inconnu","hors bornes");
t(geohashApprox(NaN,0)==="inconnu","NaN position");
// sceau local
t(seal({a:1})===seal({a:1}),"sceau stable");t(seal({a:1})!==seal({a:2}),"sceau diffère");
t(/^[0-9a-f]{8}$/.test(seal({x:"y"})),"format sceau");
// journal robuste
t(parseJournal(null).length===0,"journal vide");
t(parseJournal("{corrompu").length===0,"journal corrompu survit");
t(parseJournal('{"a":1}').length===0,"journal non tableau");
t(parseJournal('[{"a":1},42,null]').length===1,"journal filtre");
t(parseJournal(JSON.stringify(Array.from({length:80},(_,i)=>({i})))).length===50,"journal plafond 50");
console.log(`SYNTROP ${n}/${n}`);
