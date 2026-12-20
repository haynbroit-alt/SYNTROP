// S-WIRE: transmission réelle de trames signées ECDSA P-256 / SHA-256 (Node crypto, WebCrypto compatible).
// Registre append-only chaîné par SHA-256. Clé privée locale, jamais commitée.
import crypto from "node:crypto"; import fs from "node:fs"; import path from "node:path";
const ROOT=path.resolve(path.dirname(new URL(import.meta.url).pathname),"..");
const KEYDIR=path.join(ROOT,".keys"), PRIV=path.join(KEYDIR,"private.pem");
export function canonical(o){ if(Array.isArray(o))return "["+o.map(canonical).join(",")+"]";
 if(o&&typeof o==="object")return "{"+Object.keys(o).sort().map(k=>JSON.stringify(k)+":"+canonical(o[k])).join(",")+"}";
 return JSON.stringify(o); }
export function ensureKeys(){
 if(!fs.existsSync(PRIV)){ fs.mkdirSync(KEYDIR,{recursive:true,mode:0o700});
  const {privateKey,publicKey}=crypto.generateKeyPairSync("ec",{namedCurve:"P-256"});
  fs.writeFileSync(PRIV,privateKey.export({type:"pkcs8",format:"pem"}),{mode:0o600});
  const jwk=publicKey.export({format:"jwk"});
  fs.writeFileSync(path.join(ROOT,"data","public_key.json"),JSON.stringify({alg:"ECDSA-P256-SHA256",jwk},null,2));
 }
 return crypto.createPrivateKey(fs.readFileSync(PRIV)); }
export function signFrame(payload,prevHash="GENESIS"){
 const frame={v:1,proto:"S-WIRE",ts:new Date().toISOString(),prev:prevHash,payload};
 const body=canonical(frame);
 const sig=crypto.sign("sha256",Buffer.from(body),{key:ensureKeys(),dsaEncoding:"ieee-p1363"});
 frame.sig=sig.toString("base64url");
 frame.hash=crypto.createHash("sha256").update(body+"."+frame.sig).digest("hex");
 return frame; }
export function verifyFrame(frame,pubJwk){
 const {sig,hash,...rest}=frame; const body=canonical(rest);
 const pub=crypto.createPublicKey({key:pubJwk,format:"jwk"});
 const ok=crypto.verify("sha256",Buffer.from(body),{key:pub,dsaEncoding:"ieee-p1363"},Buffer.from(sig,"base64url"));
 const h=crypto.createHash("sha256").update(body+"."+sig).digest("hex");
 return ok&&h===hash; }
if(import.meta.url===`file://${process.argv[1]}`){
 const results=JSON.parse(fs.readFileSync(path.join(ROOT,"data","results.json")));
 const ledgerPath=path.join(ROOT,"data","ledger.jsonl");
 let prev="GENESIS";
 if(fs.existsSync(ledgerPath)){ const lines=fs.readFileSync(ledgerPath,"utf8").trim().split("\n").filter(Boolean);
   if(lines.length)prev=JSON.parse(lines.at(-1)).hash; }
 const frame=signFrame({type:"prediction",...results.next_prediction,
   test_unseen_mae_tecu:results.test_unseen.jepa.mae_tecu,
   results_sha256:crypto.createHash("sha256").update(fs.readFileSync(path.join(ROOT,"data","results.json"))).digest("hex")},prev);
 fs.appendFileSync(ledgerPath,JSON.stringify(frame)+"\n");
 const pub=JSON.parse(fs.readFileSync(path.join(ROOT,"data","public_key.json"))).jwk;
 console.log(JSON.stringify({hash:frame.hash,prev:frame.prev,verify_local:verifyFrame(frame,pub),target:frame.payload.target_time_utc,predicted:frame.payload.tec_tecu_predicted},null,2));
}
