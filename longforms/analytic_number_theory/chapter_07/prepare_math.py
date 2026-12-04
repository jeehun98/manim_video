from pathlib import Path
import numpy as np,mpmath as mp,json
p=Path(__file__).resolve().parent;mp.mp.dps=25
zeros=np.array([complex(mp.zetazero(k)) for k in range(1,101)])
x=np.exp(np.linspace(np.log(2.05),np.log(40),3600));wave=-2*np.real(np.exp(zeros[:,None]*np.log(x)[None,:])/zeros[:,None]);correction=-np.log(2*np.pi)-.5*np.log1p(-x**-2);approx=np.vstack([x+correction,x+correction+np.cumsum(wave,axis=0)])
old=np.load(p.with_name('chapter_06')/'math_values.npz');vals={k:old[k] for k in ['psi','Lambda','prime','divisors','divisor_sum']};vals.update(zeros=zeros,x=x,wave=wave,approx=approx,correction=correction);np.savez_compressed(p/'math_values.npz',**vals)
rho=zeros[0];check=-(x**rho/rho+x**rho.conjugate()/rho.conjugate());assert np.max(np.abs(check.imag))<1e-12;assert np.max(np.abs(check.real-wave[0]))<1e-12
phase=-2*x**rho.real/abs(rho)*np.cos(rho.imag*np.log(x)-np.angle(rho));assert np.max(abs(phase-wave[0]))<1e-12
truth=vals['psi'][np.floor(x).astype(int)];away=np.abs(x-np.round(x))>.15
rms={str(k):float(np.sqrt(np.mean((approx[k,away]-truth[away])**2))) for k in [0,1,5,20,100]};assert rms['100']<rms['0']/5
residuals=[float(abs(mp.zeta(complex(z)))) for z in zeros[[0,49,99]]];assert max(residuals)<1e-10
report=dict(zero_pairs=100,source='mpmath.zetazero; computed, not arbitrary coordinates',first_zero=[rho.real,rho.imag],last_zero=[zeros[-1].real,zeros[-1].imag],sampled_zeta_residuals=residuals,pair_identity_max_error=float(np.max(abs(phase-wave[0]))),approximation_RMS_away_from_integers=rms,grid='3600 logarithmically spaced samples, 2.05 <= x <= 40',correction='-ln(2pi)-0.5 ln(1-x^-2)',sum='symmetric |Im rho|<T limit, counted with multiplicity',jump='psi0 is the average of left and right limits',zero_residue='-m*x^rho/rho; displayed computed zeros have m=1',RH='hypothesis, not established by displaying computed zeros',sources=['https://dlmf.nist.gov/25.16','https://www.claymath.org/millennium/riemann-hypothesis/'])
(p/'math_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
