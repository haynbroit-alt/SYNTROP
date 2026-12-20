const F=__FICHIERS__,B=__BINAIRES__,PUB=__PUBKEY__;
const T={"index.html":"text/html; charset=utf-8","app.js":"text/javascript; charset=utf-8","logic.js":"text/javascript; charset=utf-8","sw.js":"text/javascript; charset=utf-8","manifest.webmanifest":"application/manifest+json; charset=utf-8","icon.svg":"image/svg+xml","icon-192.png":"image/png","icon-512.png":"image/png","status.json":"application/json; charset=utf-8"};
const H={"x-content-type-options":"nosniff","referrer-policy":"no-referrer","permissions-policy":"geolocation=(self), camera=(), microphone=()","content-security-policy":"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; frame-ancestors 'none'"};
function canonical(o){if(Array.isArray(o))return"["+o.map(canonical).join(",")+"]";
 if(o&&typeof o==="object")return"{"+Object.keys(o).sort().map(k=>JSON.stringify(k)+":"+canonical(o[k])).join(",")+"}";
 return JSON.stringify(o);}
function b64url(s){s=s.replace(/-/g,"+").replace(/_/g,"/");while(s.length%4)s+="=";
 const bin=atob(s),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u;}
export default{async fetch(req){
 const url=new URL(req.url);let p;try{p=decodeURIComponent(url.pathname).slice(1)||"index.html";}catch{return new Response("Introuvable",{status:404,headers:H});}
 if(p==="api/prediction-paid"){ // x402 v2 challenge; règlement désactivé sans payTo ni autorisation
  const obj={x402Version:2,resource:{url:url.href},accepts:[],
   error:"payTo non configuré: règlement désactivé, autorisation du propriétaire requise. Aucun paiement prétendu."};
  return new Response(JSON.stringify(obj),{status:402,headers:{...H,"content-type":"application/json",
   "PAYMENT-REQUIRED":btoa(JSON.stringify(obj))}});}
 if(p==="swire/verify"){
  if(req.method!=="POST")return new Response("POST requis",{status:405,headers:H});
  try{const frame=await req.json();const{sig,hash,...rest}=frame;const body=canonical(rest);
   const key=await crypto.subtle.importKey("jwk",PUB,{name:"ECDSA",namedCurve:"P-256"},false,["verify"]);
   const ok=await crypto.subtle.verify({name:"ECDSA",hash:"SHA-256"},key,b64url(sig),new TextEncoder().encode(body));
   const digest=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(body+"."+sig));
   const hex=[...new Uint8Array(digest)].map(x=>x.toString(16).padStart(2,"0")).join("");
   return new Response(JSON.stringify({proto:"S-WIRE",signature_valid:ok,hash_valid:hex===hash,hash}),
    {headers:{...H,"content-type":"application/json"}});
  }catch(e){return new Response(JSON.stringify({proto:"S-WIRE",signature_valid:false,error:"trame invalide"}),
   {status:400,headers:{...H,"content-type":"application/json"}});}}
 if(req.method!=="GET"&&req.method!=="HEAD")return new Response("Méthode refusée",{status:405,headers:H});
 const isB=Object.prototype.hasOwnProperty.call(B,p);if(!isB&&!Object.prototype.hasOwnProperty.call(F,p))return new Response("Introuvable",{status:404,headers:H});
 const cache=(p==="index.html"||p==="sw.js"||p==="status.json")?"no-cache":"public, max-age=3600";
 const body=req.method==="HEAD"?null:(isB?Uint8Array.from(atob(B[p]),c=>c.charCodeAt(0)):F[p]);
 return new Response(body,{headers:{...H,"content-type":T[p]||"text/plain; charset=utf-8","cache-control":cache}});
}};
