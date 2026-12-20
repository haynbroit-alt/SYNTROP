const F=__FICHIERS__,B=__BINAIRES__;
const T={"index.html":"text/html; charset=utf-8","app.js":"text/javascript; charset=utf-8","logic.js":"text/javascript; charset=utf-8","sw.js":"text/javascript; charset=utf-8","manifest.webmanifest":"application/manifest+json; charset=utf-8","icon.svg":"image/svg+xml","icon-192.png":"image/png","icon-512.png":"image/png"};
const H={"x-content-type-options":"nosniff","referrer-policy":"no-referrer","permissions-policy":"geolocation=(self), camera=(), microphone=()","content-security-policy":"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; frame-ancestors 'none'"};
export default{async fetch(req){
 if(req.method!=="GET"&&req.method!=="HEAD")return new Response("Méthode refusée",{status:405,headers:H});
 let p; try{p=decodeURIComponent(new URL(req.url).pathname).slice(1)||"index.html";}catch{return new Response("Introuvable",{status:404,headers:H});}
 const isB=Object.prototype.hasOwnProperty.call(B,p);if(!isB&&!Object.prototype.hasOwnProperty.call(F,p))return new Response("Introuvable",{status:404,headers:H});
 const cache=(p==="index.html"||p==="sw.js")?"no-cache":"public, max-age=3600";
 const body=req.method==="HEAD"?null:(isB?Uint8Array.from(atob(B[p]),c=>c.charCodeAt(0)):F[p]);return new Response(body,{headers:{...H,"content-type":T[p]||"text/plain; charset=utf-8","cache-control":cache}});
}};
