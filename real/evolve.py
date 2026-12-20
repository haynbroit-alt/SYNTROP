#!/usr/bin/env python3
"""SYNTROP évolution — modèle du monde, protocole anti-fuite.

Données réelles: data/tec_v2.csv (NOAA GloTEC, 248 cartes 3h, voisinage 3x3) + Kp GFZ.
Protocole:
 - Test final = derniers 20% des échantillons, JAMAIS utilisés pour choisir le modèle.
 - Sélection par walk-forward expanding CV (4 folds) sur la partie pré-test,
   purge de `horizon` échantillons entre train et validation (anti-fuite temporelle).
 - Climatologie diurne et normalisations calculées sur le train de chaque fold seulement.
 - JEPA: cible = fenêtre future (représentation), jamais entrée à l'inférence.
Candidats: persistance, climatologie, ridge v1, ridge enrichi, ridge résiduel-climatologie,
JEPA v1 (latent16), JEPA résiduel (latent8, décodeur delta vs climatologie, 3 graines),
ensemble fixe 0.5 ridge enrichi + JEPA résiduel (poids pré-déclaré, pas ajusté sur test).
Horizons: +3h,+6h,+12h,+24h. Incertitude: conformal (quantile |résidus| CV).
Énergie libre: F sur test avec sigma CV; CUSUM de surprise (conscience des erreurs).
Autonomie contrôlée: sélecteur d'expérience déterministe journalisé, aucune action externe.
"""
import csv, json, math, pathlib, urllib.request
from datetime import datetime, timezone
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent

def load():
    rows = list(csv.DictReader((ROOT/"data"/"tec_v2.csv").open()))
    u = ("https://kp.gfz.de/app/json/?start=2026-11-19T00:00:00Z"
         "&end=2026-12-21T00:00:00Z&index=Kp")
    d = json.loads(urllib.request.urlopen(
        urllib.request.Request(u, headers={"User-Agent":"SYNTROP/2"}), timeout=30).read())
    kp, times = d["Kp"], d.get("datetime") or []
    from datetime import timedelta
    t0 = datetime(2026,11,19,tzinfo=timezone.utc); kp_by = {}
    for i,v in enumerate(kp):
        t = times[i] if i < len(times) else (t0+timedelta(hours=3*i)).strftime("%Y-%m-%dT%H:%M:%SZ")
        kp_by[t[:13]] = v
    for r in rows:
        r["kp"] = kp_by.get(r["time_utc"][:13], float("nan"))
    return rows

def hour(r): return int(r["time_utc"][11:13])
def tec(rows,i): return float(rows[i]["tec_tecu"])

def feats_v1(rows,i,h):
    t=[tec(rows,i-k) for k in (0,1,2,4,8)]; r=rows[i]; th=(hour(r)+3*h)%24
    return np.array(t+[float(r["anomaly_tecu"]),float(r["global_mean_tecu"]),
        float(r["hmF2_km"])/100.0, r["kp"] if r["kp"]==r["kp"] else 1.0,
        math.sin(2*math.pi*th/24),math.cos(2*math.pi*th/24)],float)

def feats_enr(rows,i,h):
    r=rows[i]; th=(hour(r)+3*h)%24
    lags=[tec(rows,i-k) for k in (0,1,2,3,4,6,8)]
    d=[lags[0]-lags[1],lags[0]-lags[2],lags[0]-lags[6]]  # pentes + écart diurne veille
    neigh=[float(rows[i-k]["neigh_mean_tecu"]) for k in (0,1,2)]
    grad=[float(rows[i-k]["neigh_grad_tecu"]) for k in (0,1)]
    kp=r["kp"] if r["kp"]==r["kp"] else 1.0
    kpl=rows[i-1]["kp"]; kpl=kpl if kpl==kpl else kp
    harm=[]
    for per in (24,12,8):
        harm += [math.sin(2*math.pi*th/per), math.cos(2*math.pi*th/per)]
    return np.array(lags+d+neigh+grad+[float(r["anomaly_tecu"]),float(r["global_mean_tecu"]),
        float(r["hmF2_km"])/100.0, math.log10(float(r["NmF2"])), kp, kp-kpl]+harm,float)

def samples(rows,h):
    idx=list(range(8,len(rows)-h))
    return idx

def ridge(X,y,lam):
    Xb=np.hstack([X,np.ones((len(X),1))])
    return np.linalg.solve(Xb.T@Xb+lam*np.eye(Xb.shape[1]),Xb.T@y)
def rpred(w,X): return np.hstack([X,np.ones((len(X),1))])@w

class MLP:
    def __init__(self,nin,nh,nout,rng,scale=0.3):
        self.W1=rng.normal(0,scale,(nin,nh));self.b1=np.zeros(nh)
        self.W2=rng.normal(0,scale,(nh,nout));self.b2=np.zeros(nout)
        self.m={k:np.zeros_like(v) for k,v in self.params().items()}
        self.v={k:np.zeros_like(v) for k,v in self.params().items()};self.t=0
    def params(self): return {"W1":self.W1,"b1":self.b1,"W2":self.W2,"b2":self.b2}
    def forward(self,x):
        self.x=x;self.h=np.tanh(x@self.W1+self.b1);return self.h@self.W2+self.b2
    def backward(self,dy,lr=0.005,wd=0.0):
        g={"W2":self.h.T@dy,"b2":dy.sum(0)}
        dh=(dy@self.W2.T)*(1-self.h**2);g["W1"]=self.x.T@dh;g["b1"]=dh.sum(0)
        self.t+=1
        for k,p in self.params().items():
            gg=g[k]+(wd*p if k.startswith("W") else 0)
            self.m[k]=0.9*self.m[k]+0.1*gg;self.v[k]=0.999*self.v[k]+0.001*gg**2
            p-=lr*(self.m[k]/(1-0.9**self.t))/(np.sqrt(self.v[k]/(1-0.999**self.t))+1e-8)
        return dh@self.W1.T

def train_jepa(Xtr,Xftr,hidden,latent,epochs,wd,seed):
    rng=np.random.default_rng(seed)
    mu,sd=Xtr.mean(0),Xtr.std(0)+1e-9
    Xn,Xfn=(Xtr-mu)/sd,(Xftr-mu)/sd
    enc=MLP(Xtr.shape[1],hidden,latent,rng);pred=MLP(latent,hidden,latent,rng)
    tgt=MLP(Xtr.shape[1],hidden,latent,rng)
    for k in tgt.params(): tgt.params()[k][:]=enc.params()[k]
    for ep in range(epochs):
        z=enc.forward(Xn);zp=pred.forward(z)
        with np.errstate(all="ignore"): zt=tgt.forward(Xfn)
        err=zp-zt;dzp=2*err/err.size
        std=zp.std(0)+1e-6
        dzp+=(-0.1*np.maximum(0,1-std)/std)*(zp-zp.mean(0))/len(zp)
        dz=pred.backward(dzp,wd=wd);enc.backward(dz,wd=wd)
        for k in tgt.params(): tgt.params()[k][:]=0.99*tgt.params()[k]+0.01*enc.params()[k]
    return enc,pred,mu,sd
def latent(enc,pred,mu,sd,X): return pred.forward(enc.forward((X-mu)/sd))

def climatology(rows,train_idx):
    by={}
    for i in train_idx: by.setdefault(hour(rows[i]),[]).append(tec(rows,i))
    glob=float(np.mean([tec(rows,i) for i in train_idx]))
    return {h:float(np.mean(v)) for h,v in by.items()},glob

CANDS=["persistance","climatologie","ridge_v1","ridge_enrichi","ridge_residuel_clim",
       "jepa_v1","jepa_residuel","ensemble_ridge_jepa"]

def fit_predict(rows,h,tr_idx,ev_idx):
    """Entraîne tous les candidats sur tr_idx (origines), prédit ev_idx. Aucune info ev dans le fit."""
    ytr=np.array([tec(rows,i+h) for i in tr_idx])
    clim,glob=climatology(rows,tr_idx)
    def clim_pred(idx): return np.array([clim.get((hour(rows[i])+3*h)%24,glob) for i in idx])
    X1tr=np.array([feats_v1(rows,i,h) for i in tr_idx]); X1ev=np.array([feats_v1(rows,i,h) for i in ev_idx])
    Xetr=np.array([feats_enr(rows,i,h) for i in tr_idx]); Xeev=np.array([feats_enr(rows,i,h) for i in ev_idx])
    out={}
    out["persistance"]=np.array([tec(rows,i) for i in ev_idx])
    out["climatologie"]=clim_pred(ev_idx)
    out["ridge_v1"]=rpred(ridge(X1tr,ytr,10.0),X1ev)
    # lambda ridge enrichi choisi par CV interne chronologique sur train seulement
    best=None
    cut=int(len(tr_idx)*0.8)
    for lam in (0.3,1,3,10,30,100):
        p=rpred(ridge(Xetr[:cut],ytr[:cut],lam),Xetr[cut:])
        mae=float(np.mean(np.abs(p-ytr[cut:])))
        if best is None or mae<best[0]: best=(mae,lam)
    lam=best[1]
    out["ridge_enrichi"]=rpred(ridge(Xetr,ytr,lam),Xeev)
    out["ridge_residuel_clim"]=clim_pred(ev_idx)+rpred(ridge(Xetr,ytr-clim_pred(tr_idx),lam),Xeev)
    # JEPA v1: latent16, décodeur direct (comme v1)
    Xftr=np.array([feats_v1(rows,i+h,h) for i in tr_idx])
    enc,pred,mu,sd=train_jepa(X1tr,Xftr,32,16,600,0.0,42)
    w=ridge(latent(enc,pred,mu,sd,X1tr),ytr,1.0)
    out["jepa_v1"]=rpred(w,latent(enc,pred,mu,sd,X1ev))
    # JEPA résiduel: latent8 régularisé, features enrichies, cible delta vs climatologie, 3 graines
    Xftr_e=np.array([feats_enr(rows,i+h,h) for i in tr_idx])
    preds=[]
    for seed in (42,43,44):
        enc,pred,mu,sd=train_jepa(Xetr,Xftr_e,16,8,500,1e-3,seed)
        w=ridge(latent(enc,pred,mu,sd,Xetr),ytr-clim_pred(tr_idx),3.0)
        preds.append(clim_pred(ev_idx)+rpred(w,latent(enc,pred,mu,sd,Xeev)))
    out["jepa_residuel"]=np.mean(preds,axis=0)
    out["ensemble_ridge_jepa"]=0.5*out["ridge_enrichi"]+0.5*out["jepa_residuel"]
    return out

def metrics(y,p):
    e=np.asarray(p)-np.asarray(y)
    return {"mae_tecu":round(float(np.mean(np.abs(e))),4),
            "rmse_tecu":round(float(np.sqrt(np.mean(e**2))),4),
            "bias_tecu":round(float(np.mean(e)),4),"n":int(len(y))}

def main():
    rows=load(); results={"generated":datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
      "data":{"rows":len(rows),"from":rows[0]["time_utc"],"to":rows[-1]["time_utc"],
              "source":"NOAA GloTEC v2 voisinage 3x3 + Kp GFZ"},
      "protocol":"test final 20% jamais utilisé pour sélection; walk-forward 4 folds pré-test, purge=horizon; climatologie/normalisation train-fold seulement",
      "horizons":{}}
    for h in (1,2,4,8):
        idx=samples(rows,h); n=len(idx); ntest=int(n*0.2)
        pre, test = idx[:-ntest], idx[-ntest:]
        # walk-forward: 4 folds validation de 24, expanding, purge h
        folds=[]; val=24
        for f in range(4):
            vend=len(pre)-f*val; vstart=vend-val
            tr=pre[:vstart-h]  # purge
            ev=pre[vstart:vend]
            folds.append((tr,ev))
        folds.reverse()
        cv={c:[] for c in CANDS}; cv_resid={c:[] for c in CANDS}
        for tr,ev in folds:
            y=np.array([tec(rows,i+h) for i in ev])
            preds=fit_predict(rows,h,tr,ev)
            for c in CANDS:
                cv[c].append(float(np.mean(np.abs(preds[c]-y))))
                cv_resid[c].extend((y-preds[c]).tolist())
        cv_mean={c:round(float(np.mean(cv[c])),4) for c in CANDS}
        selected=min(CANDS,key=lambda c:cv_mean[c])
        # évaluation finale unique: fit sur tout pré-test, prédit test
        ytest=np.array([tec(rows,i+h) for i in test])
        preds=fit_predict(rows,h,pre,test)
        test_m={c:metrics(ytest,preds[c]) for c in CANDS}
        # incertitude conformal depuis résidus CV du sélectionné
        q90=float(np.quantile(np.abs(cv_resid[selected]),0.90))
        cover=float(np.mean(np.abs(ytest-preds[selected])<=q90))
        sigma=float(np.std(cv_resid[selected]))
        F=0.5*((ytest-preds[selected])/sigma)**2+math.log(sigma)
        # CUSUM surprise: référence = F moyen CV approché par résidus CV
        Fcv=0.5*(np.array(cv_resid[selected])/sigma)**2+math.log(sigma)
        thr=float(np.quantile(Fcv,0.95)); cusum=np.cumsum(np.maximum(0,F-thr))
        results["horizons"][f"+{3*h}h"]={
          "cv_mae_mean":cv_mean,"cv_folds_mae":{c:[round(x,4) for x in cv[c]] for c in CANDS},
          "selected_by_cv":selected,
          "test_final":{"from":rows[test[0]+h]["time_utc"],"to":rows[test[-1]+h]["time_utc"],
                        "metrics":test_m},
          "uncertainty_conformal":{"q90_abs_tecu":round(q90,4),"coverage_test":round(cover,4),
                                   "sigma_cv_tecu":round(sigma,4)},
          "free_energy":{"test_mean_F":round(float(F.mean()),4),"cv_q95_F":round(thr,4),
                         "test_anomalies":int((F>thr).sum()),"test_n":int(len(F)),
                         "cusum_surprise_final":round(float(cusum[-1]),4)}}
        print(f"+{3*h}h CV {cv_mean} -> {selected}; test MAE sel={test_m[selected]['mae_tecu']} "
              f"ridge_enr={test_m['ridge_enrichi']['mae_tecu']} jepa_res={test_m['jepa_residuel']['mae_tecu']} "
              f"pers={test_m['persistance']['mae_tecu']} cover90={cover:.2f}")
    # Autonomie contrôlée: choisir la prochaine expérience (plus forte incertitude relative
    # là où JEPA résiduel est proche du meilleur CV) — décision journalisée, aucune action externe.
    scores={}
    for hz,d in results["horizons"].items():
        best=min(d["cv_mae_mean"].values())
        scores[hz]=round(d["uncertainty_conformal"]["q90_abs_tecu"]/(1+abs(d["cv_mae_mean"]["jepa_residuel"]-best)),4)
    nxt=max(scores,key=scores.get)
    results["autonomy"]={"policy":"score=q90/(1+|MAE_cv_jepa_residuel-meilleur_CV|); aucune dépense/publication/paiement",
      "scores":scores,"next_experiment_horizon":nxt,
      "next_experiment":"densifier perception (cadence 1h) et réentraîner JEPA résiduel sur cet horizon, sélection CV inchangée"}
    results["states"]={"perception_tec_v2":"OPÉRATIONNEL","modele_monde":"EN TEST",
      "anticipation_multi_horizon":"EN TEST","energie_libre":"EN TEST",
      "autonomie_controlee":"EN TEST","x402_reglement":"NON CONSTRUIT",
      "validation_independante":"NON CONSTRUIT"}
    (ROOT/"data"/"evolution_results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False))
    print(json.dumps(results["autonomy"],indent=2,ensure_ascii=False))
if __name__=="__main__": main()
