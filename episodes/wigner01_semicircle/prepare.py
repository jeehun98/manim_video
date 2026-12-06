"""Precompute actual symmetric random matrices and audit trace identities."""
from pathlib import Path
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,json
R=Path(__file__).resolve().parent
out={};report=[]
for name,n,kind,seed in [('n10',10,'normal',42),('n100',100,'normal',42),('n500',500,'normal',42),('n1000',1000,'normal',42),('trial2',1000,'normal',71),('trial3',1000,'normal',109),('uniform',1000,'uniform',42),('binary',1000,'binary',42)]:
 rng=np.random.default_rng(seed)
 a=rng.normal(size=(n,n)) if kind=='normal' else rng.uniform(-np.sqrt(3),np.sqrt(3),(n,n)) if kind=='uniform' else rng.choice([-1.,1.],size=(n,n))
 a=np.triu(a)+np.triu(a,1).T
 e=np.linalg.eigvalsh(a);z=e/np.sqrt(n)
 assert np.array_equal(a,a.T)
 rel=abs(np.sum(a*a)-np.sum(e*e))/np.sum(a*a);assert rel<1e-12
 out[name+'_eig']=e;out[name+'_norm']=z;out[name+'_heat']=a[:10,:10]
 if n==10:out['matrix10']=a
 report.append(dict(name=name,n=n,seed=seed,trace_relative_error=rel,normalized_second_moment=float(np.mean(z*z)),min=float(z.min()),max=float(z.max())))
out['normal_samples']=np.random.default_rng(42).normal(size=10000)
np.savez_compressed(R/'experiments.npz',**out)
(R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Verified actual eigvalsh, symmetry, trace identities:',len(report),'experiments')
