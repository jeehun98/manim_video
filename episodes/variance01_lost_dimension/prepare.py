"""Generate actual 3D samples and verify the centering projection."""
from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parent;rng=np.random.default_rng(177)
u=np.ones(3)/np.sqrt(3);P=np.eye(3)-np.outer(u,u)
x=rng.normal(size=(480,3));res=x@P;removed=np.repeat(x.mean(axis=1,keepdims=True),3,axis=1)
assert np.allclose(P@P,P) and np.allclose(P,P.T) and np.linalg.matrix_rank(P)==2
assert np.max(abs(res.sum(axis=1)))<1e-12 and np.max(abs(np.sum(res*removed,axis=1)))<1e-12
assert np.allclose(np.sum(x*x,axis=1),np.sum(res*res,axis=1)+np.sum(removed*removed,axis=1))
report=dict(rank=2,projection_idempotence=float(np.max(abs(P@P-P))),zero_sum_error=float(np.max(abs(res.sum(axis=1)))),orthogonality_error=float(np.max(abs(np.sum(res*removed,axis=1)))),distributions=[])
for kind in ['normal','uniform','binary']:
 z=rng.normal(size=(100000,3)) if kind=='normal' else rng.uniform(-np.sqrt(3),np.sqrt(3),(100000,3)) if kind=='uniform' else rng.choice([-1.,1.],size=(100000,3))
 y=z@P;a=float(np.mean(np.sum(z*z,axis=1)));b=float(np.mean(np.sum(y*y,axis=1)));c=float(np.mean(3*z.mean(axis=1)**2))
 assert abs(a-3)<.035 and abs(b-2)<.035 and abs(c-1)<.035
 report['distributions'].append(dict(distribution=kind,total=a,remaining=b,removed=c,expected=[3,2,1]))
for n in [2,3,5,10]:assert np.linalg.matrix_rank(np.eye(n)-np.ones((n,n))/n)==n-1
report['ranks_verified']=[1,2,4,9]
np.savez_compressed(R/'experiments.npz',cloud=x,residual=res,removed=removed,P=P,u=u)
(R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Verified projection, orthogonality, energy decomposition and distribution-independent expectations.')
