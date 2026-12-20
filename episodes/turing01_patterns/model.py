"""Periodic Fourier pseudospectral solver, second-order exponential time stepping."""
import numpy as np
from scipy.fft import rfft2,irfft2,fftfreq,rfftfreq
from scipy.ndimage import maximum_filter
from scipy.optimize import minimize_scalar
from pathlib import Path
import hashlib
work=Path(__file__).resolve().parents[2]/'media/turing01'
work.mkdir(parents=True,exist_ok=True)
N,L=160,84.
def sigma(w):
 q=(2*np.pi/w)**2
 tr=-1-21*q
 return (tr+np.sqrt(np.maximum(0,tr**2-4*(2-18*q+20*q*q))))/2
star=minimize_scalar(lambda w:-sigma(w),bounds=(7,16),method='bounded').x
ksq=(2*np.pi*N/L)**2*(fftfreq(N)[:,None]**2+rfftfreq(N)**2)
def solve(seed,mode='both',dt=.04):
 rng=np.random.default_rng(seed)
 a=1+rng.uniform(-.05,.05,(2,N,N))
 z=-dt*np.array([1,20])[:,None,None]*ksq*(mode!='react')
 E=np.exp(z)
 H=np.where(z==0,1,z)
 A=dt*np.where(z==0,1,np.expm1(z)/H)
 B=dt*np.where(z==0,.5,(np.expm1(z)-z)/H**2)
 def F(a):
  u,v=a
  return rfft2(np.array([u*u/v-u,2*(u*u-v)]))
 steps={'both':80,'react':14,'diff':12}[mode]
 hist=[a[0].astype('f')];vals=[a[:,80,80].copy()]
 x=rfft2(a)
 for i in range(round(steps/dt)):
  if mode=='diff':x=E*x
  else:
   f=F(a);y=E*x+A*f
   x=y+B*(F(irfft2(y))-f)
  a=irfft2(x)
  if i%round(.2/dt)==round(.2/dt)-1:
   assert a.min()>0
   hist.append(a[0].astype('f'));vals.append(a[:,80,80].copy())
 return np.array(hist),np.array(vals)
def field(seed=5,mode='both'):
 f=work/(hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]+f'-{seed}-{mode}.npz')
 if not f.exists():np.savez(f,*solve(seed,mode))
 with np.load(f) as s:return s['arr_0'],s['arr_1']
def peaks(a):
 pts=np.argwhere((a==maximum_filter(a,size=9,mode='wrap'))&(a>1.2))
 xy=pts[:,::-1]
 d=np.abs(xy[:,None]-xy)
 r=np.linalg.norm(np.minimum(d,N-d),axis=2)*L/N
 np.fill_diagonal(r,np.inf)
 return xy,np.median(r.min(0))
if __name__=='__main__':
 print('peak',star,sigma(star))
 for seed in [5,7,12]:
  u,v=field(seed)
  print(seed,v[0],u[0,79:82,79:82])
  for i in (0,100,150,200,250,300,400):
   a=u[i];k=np.round(np.sqrt(ksq)*L/(2*np.pi)).astype(int)
   pk=np.bincount(k.ravel(),abs(rfft2(a-a.mean())).ravel()**2).argmax()
   print(i/5,*(round(float(x),4) for x in [a.min(),a.max(),a.std(),L/pk]),peaks(a)[1] if a.max()>1.2 else '-')
 for m in ['react','diff']:print(m,field(5,m)[0][-1].std())
