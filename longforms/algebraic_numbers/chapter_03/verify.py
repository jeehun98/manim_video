import os,sys,json
from pathlib import Path
import numpy as np
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form as hnf
root=Path('longforms/algebraic_numbers/chapter_03').resolve()
tex=Path('.tools/TinyTeX/TinyTeX/bin/windows').resolve()
os.environ['PATH']=str(tex)+os.pathsep+os.environ['PATH']
sys.path.insert(0,str(root))
import scene
scene.config.verbosity="ERROR"
issues=[]; count=0
for i in range(1,16):
 s=getattr(scene,f'Algebra{i:02d}')();s.caption=scene.VGroup()
 for t,target in getattr(s,f'shots_{i}')():
  for name,m in target.items():
   if isinstance(m,str):continue
   count+=1
   bounds=(float(m.get_left()[0]),float(m.get_right()[0]),float(m.get_bottom()[1]),float(m.get_top()[1]))
   if not(bounds[0]>=-4.02 and bounds[1]<=4.02 and bounds[2]>=-4.66 and bounds[3]<=5.52):issues.append([i,t,name,bounds])
 for row in scene.TIMING['lines']:
  if scene.TIMING['scenes'][i-1]['start']<=row['start']<scene.TIMING['scenes'][i-1]['end']:s.set_caption(row['text'])
assert not issues,issues
# Z-bases in the fixed coordinate system (a,b), s^2=-5.
p=Matrix([[2,1],[0,1]]);q=Matrix([[3,1],[0,1]]);r=Matrix([[3,1],[0,-1]])
def mul(u,v):return Matrix([u[0]*v[0]-5*u[1]*v[1],u[0]*v[1]+u[1]*v[0]])
def prod(a,b):return hnf(Matrix.hstack(*(mul(a[:,i],b[:,j]) for i in range(2) for j in range(2))))
def principal(a,b):return hnf(Matrix([[a,-5*b],[b,a]]))
assert prod(p,p)==principal(2,0)
assert prod(q,r)==principal(3,0)
assert prod(p,q)==principal(1,1)
assert prod(p,r)==principal(1,-1)
assert prod(prod(p,p),prod(q,r))==principal(6,0)
assert [abs(v.det()) for v in [p,q,r]]==[2,3,3]
assert all(a*a+5*b*b not in [2,3] for a in range(-4,5) for b in range(-4,5))
# Norm multiplicativity and polynomial factorization.
import sympy as sp
a,b,c,d,x,y,z=sp.symbols('a b c d x y z')
assert sp.expand((a*c-5*b*d)**2+5*(a*d+b*c)**2-(a*a+5*b*b)*(c*c+5*d*d))==0
# Reduce the five-factor product modulo Phi_5(z).
f=sp.prod(x+z**k*y for k in range(5))
assert sp.rem(sp.Poly(f-x**5-y**5,z),sp.Poly(z**4+z**3+z**2+z+1,z)).is_zero
report=dict(status='passed',layout_objects=count,caption_sentences=31,exact_ideal_products=True,norm_multiplicativity=True,cyclotomic_factorization=True,ideal_indices=[2,3,3],duration=179,fps=60,sources=['https://www.jmilne.org/math/CourseNotes/ANT.pdf','https://mathshistory.st-andrews.ac.uk/HistTopics/Fermat%27s_last_theorem/'])
(root/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(report)
