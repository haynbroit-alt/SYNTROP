#!/usr/bin/env python3
"""JEPA-style latent predictor (numpy, manual backprop) on real GloTEC TEC + GFZ Kp.
Context encoder -> latent; predictor -> future latent; EMA target encoder (stop-grad);
variance regularizer against collapse; ridge decoder latent->TEC. Chronological split.
Free energy / surprise: F = 0.5*((y-mu)/sigma)^2 + log(sigma), sigma from validation."""
import csv, json, math, pathlib, urllib.request
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent.parent
rng=np.random.default_rng(42)
def load():
    rows=list(csv.DictReader((ROOT/"data"/"tec_montpellier.csv").open()))
    # Kp GFZ (real geomagnetic index, 3-hourly)
    u="https://kp.gfz.de/app/json/?start=2026-11-29T00:00:00Z&end=2026-12-21T00:00:00Z&index=Kp"
    d=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"SYNTROP/1"}),timeout=30).read())
    # GFZ returns arrays; datetimes if present else assume 3h grid from start
    kp=d["Kp"]; times=d.get("datetime") or []
    kp_by={}
    from datetime import datetime,timedelta,timezone
    t0=datetime(2026,11,29,tzinfo=timezone.utc)
    for i,v in enumerate(kp):
        t=times[i] if i<len(times) else (t0+timedelta(hours=3*i)).strftime("%Y-%m-%dT%H:%M:%SZ")
        kp_by[t[:13]]=v
    for r in rows: r["kp"]=kp_by.get(r["time_utc"][:13], float("nan"))
    return rows
def feats(rows,i):
    # window ending at i; lags 0,1,2,4,8 steps (3h each)
    tec=[float(rows[i-k]["tec_tecu"]) for k in (0,1,2,4,8)]
    r=rows[i]; h=int(r["time_utc"][11:13])+3  # target hour
    return np.array(tec+[float(r["anomaly_tecu"]),float(r["global_mean_tecu"]),
        float(r["hmF2_km"])/100.0, float(r["kp"]) if r["kp"]==r["kp"] else 1.0,
        math.sin(2*math.pi*h/24),math.cos(2*math.pi*h/24)],dtype=float)
def dataset(rows):
    X=np.array([feats(rows,i) for i in range(8,len(rows)-1)])
    Y=np.array([float(rows[i+1]["tec_tecu"]) for i in range(8,len(rows)-1)])
    T=[rows[i+1]["time_utc"] for i in range(8,len(rows)-1)]
    Xf=np.array([feats(rows,i+1) for i in range(8,len(rows)-1)])  # future window (target repr)
    return X,Y,T,Xf
class MLP:
    def __init__(self,nin,nh,nout,scale=0.3):
        self.W1=rng.normal(0,scale,(nin,nh));self.b1=np.zeros(nh)
        self.W2=rng.normal(0,scale,(nh,nout));self.b2=np.zeros(nout)
        self.m={k:np.zeros_like(v) for k,v in self.params().items()}
        self.v={k:np.zeros_like(v) for k,v in self.params().items()};self.t=0
    def params(self): return {"W1":self.W1,"b1":self.b1,"W2":self.W2,"b2":self.b2}
    def forward(self,x):
        self.x=x;self.h=np.tanh(x@self.W1+self.b1);return self.h@self.W2+self.b2
    def backward(self,dy,lr=0.005):
        g={"W2":self.h.T@dy,"b2":dy.sum(0)}
        dh=(dy@self.W2.T)*(1-self.h**2);g["W1"]=self.x.T@dh;g["b1"]=dh.sum(0)
        self.t+=1
        for k,p in self.params().items():
            self.m[k]=0.9*self.m[k]+0.1*g[k];self.v[k]=0.999*self.v[k]+0.001*g[k]**2
            mh=self.m[k]/(1-0.9**self.t);vh=self.v[k]/(1-0.999**self.t)
            p-=lr*mh/(np.sqrt(vh)+1e-8)
        return dh@self.W1.T
def ridge(X,y,lam=1.0):
    Xb=np.hstack([X,np.ones((len(X),1))])
    return np.linalg.solve(Xb.T@Xb+lam*np.eye(Xb.shape[1]),Xb.T@y)
def ridge_pred(w,X): return np.hstack([X,np.ones((len(X),1))])@w
def train_jepa(Xtr,Xftr,epochs=1000):
    mu,sd=Xtr.mean(0),Xtr.std(0)+1e-9
    Xn=(Xtr-mu)/sd; Xfn=(Xftr-mu)/sd
    enc=MLP(Xtr.shape[1],32,16); pred=MLP(16,32,16)
    tgt=MLP(Xtr.shape[1],32,16)
    for k in tgt.params(): tgt.params()[k][:]=enc.params()[k]
    for ep in range(epochs):
        z=enc.forward(Xn); zp=pred.forward(z)
        with np.errstate(all="ignore"): zt=tgt.forward(Xfn)
        err=zp-zt; loss=float(np.mean(err**2))
        dzp=2*err/err.size
        # VICReg-style variance term on zp (anti-collapse)
        std=zp.std(0)+1e-6; dzp+= (-0.1*np.maximum(0,1-std)/std)*(zp-zp.mean(0))/len(zp)
        dz=pred.backward(dzp); enc.backward(dz)
        for k in tgt.params(): tgt.params()[k][:]=0.99*tgt.params()[k]+0.01*enc.params()[k]
    return enc,pred,mu,sd,loss
def latent(enc,pred,mu,sd,X): return pred.forward(enc.forward((X-mu)/sd))
def metrics(y,p): e=p-y; return {"mae_tecu":round(float(np.mean(np.abs(e))),4),
    "rmse_tecu":round(float(np.sqrt(np.mean(e**2))),4),"bias_tecu":round(float(np.mean(e)),4),"n":int(len(y))}
def main():
    rows=load(); X,Y,T,Xf=dataset(rows); n=len(X)
    i1,i2=int(n*0.6),int(n*0.8)
    enc,pred,mu,sd,loss=train_jepa(X[:i1],Xf[:i1])
    ztr=latent(enc,pred,mu,sd,X[:i1]); w=ridge(ztr,Y[:i1],1.0)
    out={}
    for name,sl in [("train",slice(0,i1)),("validation",slice(i1,i2)),("test_unseen",slice(i2,None))]:
        p=ridge_pred(w,latent(enc,pred,mu,sd,X[sl]))
        out[name]={"jepa":metrics(Y[sl],p),
          "persistence":metrics(Y[sl],X[sl][:,0]),
          "ridge_direct":metrics(Y[sl],ridge_pred(ridge(X[:i1],Y[:i1],10.0),X[sl]))}
    # free energy on test, sigma from validation residuals
    pv=ridge_pred(w,latent(enc,pred,mu,sd,X[i1:i2])); sigma=float(np.std(Y[i1:i2]-pv))
    pt=ridge_pred(w,latent(enc,pred,mu,sd,X[i2:]))
    F=0.5*((Y[i2:]-pt)/sigma)**2+math.log(sigma)
    Fv=0.5*((Y[i1:i2]-pv)/sigma)**2+math.log(sigma)
    thr=float(np.quantile(Fv,0.95))
    out["free_energy"]={"sigma_tecu":round(sigma,4),"test_mean_F":round(float(F.mean()),4),
      "val_q95_F":round(thr,4),"test_anomalies":int((F>thr).sum()),"test_n":int(len(F))}
    out["split"]={"n":n,"train_end":T[i1-1],"val_end":T[i2-1],"test_from":T[i2],"test_to":T[-1],
      "horizon":"TEC +3h, cellule Montpellier GloTEC (2.5,43.75)","latent_loss_train":round(loss,5)}
    # retrain on all data, predict next unseen step
    enc2,pred2,mu2,sd2,_=train_jepa(X,Xf)
    w2=ridge(latent(enc2,pred2,mu2,sd2,X),Y,1.0)
    xlast=feats(rows,len(rows)-1).reshape(1,-1)
    yhat=float(ridge_pred(w2,latent(enc2,pred2,mu2,sd2,xlast))[0])
    from datetime import datetime,timedelta
    tlast=datetime.strptime(rows[-1]["time_utc"],"%Y-%m-%dT%H:%M:%SZ")
    out["next_prediction"]={"issued_from_observation":rows[-1]["time_utc"],
      "target_time_utc":(tlast+timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ"),
      "tec_tecu_predicted":round(yhat,3),"sigma_tecu":round(sigma,3),
      "status":"EN ATTENTE D'OBSERVATION - à vérifier quand la carte GloTEC du target existe"}
    (ROOT/"data"/"results.json").write_text(json.dumps(out,indent=2,ensure_ascii=False))
    with (ROOT/"data"/"predictions_test.csv").open("w",newline="") as fh:
        wr=csv.writer(fh);wr.writerow(["target_time_utc","observed_tecu","jepa_tecu","persistence_tecu","free_energy","anomaly"])
        for t,y,p,pp,f in zip(T[i2:],Y[i2:],pt,X[i2:,0],F): wr.writerow([t,round(y,3),round(p,3),round(pp,3),round(f,4),bool(f>thr)])
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
