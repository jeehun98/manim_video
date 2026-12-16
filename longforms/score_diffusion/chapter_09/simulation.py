"""Seeded, independent numerical experiments for chapter 9 (no trained network)."""
from pathlib import Path
import numpy as np,json
HERE=Path(__file__).resolve().parent
T=5.;H=.005;N=12000;DISPLAY=240

def score(x,t):
 x=np.asarray(x);a=np.exp(-t);var=1-.64*a*a
 logratio=np.log(.7/.3)+4.4*a*x[...,0]/var
 wl=1/(1+np.exp(np.clip(logratio,-700,700)))
 mean=np.zeros_like(x);mean[...,0]=2.2*a*(1-2*wl)
 return (mean-x)/var

def sample(n,t,rng):
 a=np.exp(-t);var=1-.64*a*a
 centers=np.where(rng.random(n)<.3,-2.2,2.2)*a
 x=rng.normal(size=(n,2))*np.sqrt(var);x[:,0]+=centers
 return x

def stats(x):return dict(left=float(np.mean(x[:,0]<0)),mean=x.mean(axis=0).tolist(),variance=x.var(axis=0).tolist())

def main():
 rng=np.random.default_rng(909);initial=sample(N,T,rng)
 sde=initial.copy();ode=initial.copy();ascent=initial.copy();forward=sample(DISPLAY,0,rng)
 saved={k:[] for k in ['sde','ode','ascent','forward']};metrics=[]
 for i in range(1001):
  t=T-i*H
  if i%10==0:
   for k,x in [('sde',sde),('ode',ode),('ascent',ascent),('forward',forward)]:saved[k].append(x[:DISPLAY].copy())
   metrics.append(dict(t=t,sde=stats(sde),ode=stats(ode)))
  if i==1000:break
  sde+=(sde+2*score(sde,t))*H+np.sqrt(2*H)*rng.normal(size=sde.shape)
  v=ode+score(ode,t);mid=ode+.5*H*v;ode+=H*(mid+score(mid,t-.5*H))
  ascent+=H*score(ascent,0)
  forward+=-forward*H+np.sqrt(2*H)*rng.normal(size=forward.shape)
 np.savez_compressed(HERE/'simulation.npz',**{k:np.array(v) for k,v in saved.items()},times=np.linspace(T,0,101),initial=initial,sde_final=sde,ode_final=ode,ascent_final=ascent)
 result=dict(seed=909,n=N,display=DISPLAY,T=T,h=H,steps=1000,sde='Euler-Maruyama',ode='explicit midpoint',initial='exact p_T Gaussian mixture',score='analytic',initial_stats=stats(initial),final_sde=stats(sde),final_ode=stats(ode),final_ascent=stats(ascent),metrics=metrics)
 (HERE/'simulation_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps({k:result[k] for k in ['final_sde','final_ode','final_ascent']}))
if __name__=='__main__':main()
