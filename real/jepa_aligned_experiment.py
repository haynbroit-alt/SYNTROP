import sys; sys.path.insert(0,'/home/hatch/workspace/syntrop/real')
import numpy as np
from evolve import *
rows=load()
def train_aligned(X,Xf,delta,seed,alpha=1.0,epochs=500):
    rng=np.random.default_rng(seed); mu,sd=X.mean(0),X.std(0)+1e-9
    Xn,Xfn=(X-mu)/sd,(Xf-mu)/sd; dn=(delta-delta.mean())/(delta.std()+1e-9)
    enc=MLP(X.shape[1],16,8,rng);pred=MLP(8,16,8,rng);tgt=MLP(X.shape[1],16,8,rng)
    head_w=rng.normal(0,0.3,8); head_b=np.zeros(1)
    for k in tgt.params(): tgt.params()[k][:]=enc.params()[k]
    for ep in range(epochs):
        z=enc.forward(Xn);zp=pred.forward(z)
        with np.errstate(all="ignore"): zt=tgt.forward(Xfn)
        err=zp-zt;dzp=2*err/err.size
        std=zp.std(0)+1e-6; dzp+=(-0.1*np.maximum(0,1-std)/std)*(zp-zp.mean(0))/len(zp)
        # supervised alignment head zp -> delta normalisé
        yhat=zp@head_w+head_b; e=yhat-dn
        gw=zp.T@(2*e/len(e))*alpha; gb=np.array([np.mean(2*e)*alpha])
        dzp=dzp+alpha*np.outer(2*e/len(e),head_w)
        head_w-=0.005*gw; head_b-=0.005*gb
        dz=pred.backward(dzp,wd=1e-3);enc.backward(dz,wd=1e-3)
        for k in tgt.params(): tgt.params()[k][:]=0.99*tgt.params()[k]+0.01*enc.params()[k]
    return enc,pred,mu,sd,head_w,head_b,delta.mean(),delta.std()
for h in (1,2,4,8):
    idx=samples(rows,h); pre=idx[:-int(len(idx)*0.2)]
    maes={a:[] for a in (0.3,1.0,3.0)}
    for f in range(4):
        vend=len(pre)-f*24; vstart=vend-24; tr,ev=pre[:vstart-h],pre[vstart:vend]
        clim,glob=climatology(rows,tr)
        cp=lambda ii: np.array([clim.get((hour(rows[i])+3*h)%24,glob) for i in ii])
        ytr=np.array([tec(rows,i+h) for i in tr]); y=np.array([tec(rows,i+h) for i in ev])
        X=np.array([feats_enr(rows,i,h) for i in tr]); Xf=np.array([feats_enr(rows,i+h,h) for i in tr])
        Xe=np.array([feats_enr(rows,i,h) for i in ev])
        for a in maes:
            ps=[]
            for seed in (42,43,44):
                enc,pred,mu,sd,hw,hb,dm,ds=train_aligned(X,Xf,ytr-cp(tr),seed,alpha=a)
                z=latent(enc,pred,mu,sd,Xe); ps.append(cp(ev)+(z@hw+hb)*ds+dm)
            maes[a].append(float(np.mean(np.abs(np.mean(ps,0)-y))))
    print(f"+{3*h}h aligned CV MAE",{a:round(float(np.mean(v)),4) for a,v in maes.items()})
