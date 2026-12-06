"""Lock the actual example and verify correlation/cosine identities."""
from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parent
x=np.array([2.,4.,6.]);y=np.array([3.,5.,4.]);xc=x-x.mean();yc=y-y.mean()
e=xc/np.linalg.norm(xc);f=(yc/np.linalg.norm(yc)-.5*e)/np.sqrt(.75)
assert abs(e@f)<1e-14 and abs(f.sum())<1e-14 and abs(np.linalg.norm(f)-1)<1e-14
angles=np.linspace(0,np.pi,181);ys=np.array([4+np.sqrt(2)*(np.cos(t)*e+np.sin(t)*f) for t in angles]);corr=np.array([np.corrcoef(x,v)[0,1] for v in ys])
assert np.max(abs(corr-np.cos(angles)))<1e-14
assert np.allclose(ys.mean(axis=1),4) and np.allclose(np.linalg.norm(ys-4,axis=1),np.sqrt(2))
q=np.arange(-2.,3.);z=q*q;qc=q-q.mean();zc=z-z.mean();assert qc@zc==0
rng=np.random.default_rng(163);a=np.linspace(-2,2,45);noise=rng.normal(size=45);noise-=noise.mean();noise-=a*(a@noise)/(a@a);noise/=noise.std()
np.savez_compressed(R/'experiments.npz',x=x,y=y,xc=xc,yc=yc,e=e,f=f,angles=angles,rotated_y=ys,q=q,z=z,qc=qc,zc=zc,intro_x=a,intro_pos=a+.3*noise,intro_zero=noise,intro_neg=-a+.3*noise)
report=dict(correlation=float(np.corrcoef(x,y)[0,1]),dot=float(xc@yc),norms=[float(np.linalg.norm(xc)),float(np.linalg.norm(yc))],angle_degrees=60,rotation_max_error=float(np.max(abs(corr-np.cos(angles)))),centered_sums=[float(xc.sum()),float(yc.sum())],nonlinear_dot=float(qc@zc),nonlinear_correlation=float(np.corrcoef(q,z)[0,1]),rotation_mean_constant=True,rotation_norm_constant=True)
(R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(report)
