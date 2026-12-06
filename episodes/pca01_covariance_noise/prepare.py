"""Actual Gaussian data, uncentered known-zero covariance, exact spectral audits."""
from pathlib import Path
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json,numpy as np
R=Path(__file__).resolve().parent
rng=np.random.default_rng(20261205);d={};reports=[]
cloud=np.random.default_rng(42).normal(size=(1000,2));d['cloud']=cloud;d['cloud2']=np.random.default_rng(71).normal(size=(20,2))
for name,x in [('cloud20',cloud[:20]),('cloud1000',cloud),('cloud2',d['cloud2'])]:
 s=x.T@x/len(x);e,v=np.linalg.eigh(s);d[name+'_cov']=s;d[name+'_eig']=e;d[name+'_vec']=v
x=rng.normal(size=(1000,1000));d['x_preview']=x[:8,:5]
for p in [10,100,1000]:
 s=x[:,:p].T@x[:,:p]/1000;e=np.linalg.eigvalsh(s)
 identity=float(np.sum((s-np.eye(p))**2));spectral=float(np.sum((e-1)**2))
 assert abs(identity-spectral)<1e-9 and e.min()>-1e-12
 d[f'p{p}_eig']=e;d[f'p{p}_heat']=s[:10,:10];d[f'p{p}_err']=s[:10,:10]-np.eye(min(10,p))
 reports.append(dict(name=f'n1000_p{p}',n=1000,p=p,ms_error=float(np.mean((e-1)**2)),expected=(p+1)/1000,max=float(e.max()),min=float(e.min()),trace_identity_error=abs(identity-spectral)))
d['s_preview']=d['x_preview'].T@d['x_preview']/8
for n in [100,400,1600]:
 for kind,p in [('fixed',50),('grow',n//2)]:
  z=rng.normal(size=(n,p));s=z.T@z/n;e=np.linalg.eigvalsh(s);d[f'{kind}{n}']=e
for n in [10,100,1000]:
 z=rng.normal(size=(250,n,2));d[f'errors{n}']=np.mean(z[:,:,0]*z[:,:,1],axis=1)
# Monte Carlo validates the finite Gaussian identity, not merely its asymptotic limit.
n,p,trials=100,12,600
z=rng.normal(size=(trials,n,p));s=np.einsum('tni,tnj->tij',z,z)/n
mc=float(np.mean(np.sum((s-np.eye(p))**2,axis=(1,2))/p));expected=(p+1)/n
assert abs(mc/expected-1)<.05
reports.append(dict(name='finite_expectation_monte_carlo',n=n,p=p,trials=trials,observed=mc,expected=expected))
z=rng.normal(size=(1000,300));z[:,0]*=np.sqrt(6);s=z.T@z/1000;d['signal_eig']=np.linalg.eigvalsh(s)
assert d['signal_eig'][-1]>(1+np.sqrt(.3))**2
np.savez_compressed(R/'experiments.npz',**d)
(R/'numerical_verification.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
print('Actual Gaussian covariance eigenvalues and exact trace identities verified.')
print('p=n=1000: largest eigenvalue',d['p1000_eig'][-1])
