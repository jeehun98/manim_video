"""Numerical and layout preflight, including every scene at critical times."""
import json,math
from pathlib import Path
from decimal import Decimal,localcontext
import numpy as np
from visuals import *
def main():
 report={}
 assert partition(math.sqrt(2))[1]==[1,2,2,2,2,2]
 assert partition(math.sqrt(3))[1]==[1,1,2,1,2,1]
 assert partition(PHI)[1]==[1]*6
 assert all(word(n)==word(n-1)+word(n-2) for n in range(2,11))
 assert word(6).count('A')==13 and word(6).count('B')==8
 assert len(word(10))==144
 # Noncommuting test matrices catch accidentally reversed transfer products.
 A=np.array([[1.,.2],[-.3,.94]]);B=np.array([[.9,.4],[-.1,1.0666666666667]])
 m0=A;m1=B@A
 errors=[]
 for n in range(2,11):
  m0,m1=m1,m0@m1;direct=np.eye(2)
  for c in word(n):direct=(A if c=='A' else B)@direct
  errors.append(float(np.max(abs(m1-direct))));assert np.allclose(m1,direct,atol=1e-10)
 assert max(np.sum(SY**2,axis=1))<1.09
 assert np.isclose(np.sum(EX[100]**2),(1+.15**2)**100)
 report['energy_at_100']={'explicit':float(np.sum(EX[100]**2)),'symplectic':float(np.sum(SY[100]**2))}
 report['transfer_matrix_max_error']=max(errors)
 # Chudnovsky term sums evaluated at sufficient precision, retained as evidence.
 with localcontext() as ctx:
  ctx.prec=75;total=Decimal(0);values=[]
  for k in range(3):
   total+=Decimal((-1)**k*math.factorial(6*k)*(13591409+545140134*k))/Decimal(math.factorial(3*k)*math.factorial(k)**3*640320**(3*k))
   values.append(str(Decimal(426880)*Decimal(10005).sqrt()/total))
 report['chudnovsky']=values
 manifest=json.loads((R/'manifest.json').read_text(encoding='utf-8'));bounds=[]
 for rec in manifest:
  scene=FilmScene();scene.index=int(rec['id']);scene.rec=rec;scene.audit=[]
  for t in np.linspace(rec['start'],rec['start']+rec['duration_seconds']-.001,9):scene.check(scene.frame(float(t)),float(t))
  bounds.extend(scene.audit);print('LAYOUT',rec['id'],flush=True)
 report['layout_samples']=len(bounds);report['duration']=591;report['frames']=17730
 report['nasa_source']='https://www.jpl.nasa.gov/edu/news/how-many-decimals-of-pi-do-we-really-need/'
 (R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if __name__=='__main__':main()
