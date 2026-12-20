// x402 v2: construction du challenge HTTP 402 (PAYMENT-REQUIRED, base64 JSON).
// Règlement DÉSACTIVÉ: aucun payTo configuré, aucune autorisation financière du propriétaire.
// Aucun paiement n'est prétendu. Activer = fournir payTo + facilitateur + autorisation explicite.
export function paymentRequired({resource,amountAtomic,asset,network,payTo}){
 if(!payTo) return {x402Version:2,resource:{url:resource},accepts:[],
   error:"payTo non configuré: règlement désactivé, autorisation du propriétaire requise"};
 return {x402Version:2,resource:{url:resource},accepts:[{scheme:"exact",network,
   amount:String(amountAtomic),asset,payTo,maxTimeoutSeconds:60}]}; }
export function encodeHeader(obj){return Buffer.from(JSON.stringify(obj)).toString("base64");}
export function decodeHeader(s){return JSON.parse(Buffer.from(s,"base64").toString());}
