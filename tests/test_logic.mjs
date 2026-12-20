
import {MODULES,verdict,cycle,seal,geohashApprox} from "../logic.js";
import assert from "node:assert"; let n=0; const t=(c,m)=>{assert(c,m);n++;};
t(MODULES.length===12,"12 modules");
t(verdict("mono").ebitda<0&&!verdict("mono").rentable,"mono perte");
t(verdict("flagship").ebitda===-255.28,"flagship");
t(verdict("recycle").auto===2.32,"recycle auto");
t(verdict("edge").ebitda>2000,"edge");
t(cycle().ok,"cycle ok"); t(cycle().reel===false,"simulé");
t(!cycle({tempC:80}).ok,"chaleur trap");
t(!cycle({volt:3}).ok,"tension trap");
t(!cycle({cn0:10}).ok,"gnss trap");
t(cycle().resteUJ>0,"budget");
t(seal({a:1})===seal({a:1}),"sceau stable");
t(geohashApprox(43.6101,3.8767).includes("43.610"),"arrondi");
console.log(`SYNTROP ${n}/${n}`);
