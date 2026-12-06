"""Degrees of freedom and unbiased variance from exact centering geometry."""
import sys,os,json,textwrap,math
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from longforms.geometry_statistics.chapter_00.scene import tx,ln,arr,blend,INK,BLUE,GOLD,GREEN,PURPLE,DIM
from longforms.geometry_statistics.chapter_01.scene import fade,box,bracket,mix
from longforms.geometry_statistics.chapter_02.scene import eq,camera as previous_camera
config.frame_width=16;config.frame_height=9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0B101A';config.tex_dir=str(ROOT/'media/geometry_statistics_03/Tex')
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ONES=np.ones(3);Q1=ONES/np.sqrt(3);Q2=np.array([-1.,0,1])/np.sqrt(2);Q3=np.array([1.,-2,1])/np.sqrt(6);Q=np.column_stack([Q1,Q2,Q3])
X=np.array([1.,2,3]);Y=np.array([1.,3,2]);U=X-X.mean();V=Y-Y.mean()
RAW=np.array([[1,2,3],[3,1,2],[-2,1,4],[4,0,2],[-3,-1,2],[0,2,-3],[1,-3,0]],dtype=float)
CENTERED=RAW-RAW.mean(axis=1)[:,None]
RNG=np.random.default_rng(42);SAMPLES=RNG.normal(2,1,(1500,3));FLUCT=SAMPLES-2;CLOUD=FLUCT[:220]
COORD=CLOUD@Q
THETA=np.arccos(np.clip((np.trace(Q)-1)/2,-1,1))
ROT_AXIS=np.array([Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]])/(2*np.sin(THETA))
K=np.array([[0,-ROT_AXIS[2],ROT_AXIS[1]],[ROT_AXIS[2],0,-ROT_AXIS[0]],[-ROT_AXIS[1],ROT_AXIS[0],0]])
def rotation(s):
 a=THETA*s;return np.eye(3)*np.cos(a)+(1-np.cos(a))*np.outer(ROT_AXIS,ROT_AXIS)+np.sin(a)*K
DOT_POINTS=Circle(radius=.038).get_points()
def packed_cloud(centers,color=BLUE,opacity=.55):
 m=VMobject(fill_color=color,fill_opacity=opacity,stroke_width=0)
 m.set_points((centers[:,None,:]+DOT_POINTS[None,:,:]).reshape(-1,3))
 return m

def point(a):return np.array([a[0],a[1],0.])
def orthomix(r0,u0,r1,u1,a):
 r=mix(r0,r1,a);r/=np.linalg.norm(r);u=mix(u0,u1,a);u-=r*(u@r);u/=np.linalg.norm(u);return r,u
def camera(t):
 r1=np.cos(.55)*Q2+np.sin(.55)*Q3;u1=.55*Q1-np.sqrt(1-.55**2)*(-np.sin(.55)*Q2+np.cos(.55)*Q3)
 if t<11:
  r0,u0=previous_camera(109)
  return orthomix(r0,u0,r1,u1,blend(t,0,4))
 if t<40:return orthomix(r1,u1,Q2,-Q3,blend(t,35,40))
 if 134<=t<143:
  a=blend(t,138,139)*(1-blend(t,140,143))
  return orthomix(Q2,-Q3,r1,u1,a)
 if 86<=t<106:return r1,u1
 if 106<=t<111:return orthomix(r1,u1,Q2,-Q3,blend(t,106,110))
 return Q2,-Q3

def environment(t,plane=1,origin=(-3.6,-.05),scale=.78,mean_line=True):
 r,u=camera(t);o=point(origin);g=VGroup()
 def p(v):
  v=np.asarray(v);return o+scale*np.array([v@r,v@u,0])
 axis_op=.35*(1-blend(t,35,40)) if t<55 else .2
 for i in range(3):
  v=np.eye(3)[i]*3.4;g.add(ln(p(-v),p(v),DIM,.8,axis_op))
 if plane:
  pa,pb=(2.1,1.4) if t>=134 else (3.4,2.8)
  corners=[p(a*Q2+b*Q3) for a,b in [(-pa,-pb),(pa,-pb),(pa,pb),(-pa,pb)]]
  g.add(Polygon(*corners,stroke_color=GREEN,stroke_width=1.1,stroke_opacity=.7*plane,fill_color=GREEN,fill_opacity=.045*plane))
  for a in range(-int(pa),int(pa)+1):g.add(ln(p(a*Q2-pb*Q3),p(a*Q2+pb*Q3),GREEN,.6,.18*plane))
  for b in range(-int(pb),int(pb)+1):g.add(ln(p(-pa*Q2+b*Q3),p(pa*Q2+b*Q3),GREEN,.6,.18*plane))
 if mean_line and np.linalg.norm(p(ONES)-o)>.1:g.add(DashedLine(p(-1.8*ONES),p(2.4*ONES),color=GOLD,stroke_width=1.25,dash_length=.11).set_opacity(.7))
 g.add(Dot(o,radius=.05,color=INK));return g,p

def many_vectors(t):
 a=blend(t,5,8.5);g,p=environment(t,plane=blend(t,9,10.8),origin=(-2.7,-1.1),scale=.72)
 for i,v in enumerate(RAW):
  q=blend(t,.2+i*.4,1+i*.4);z=v-a*v.mean()*ONES
  col=interpolate_color(ManimColor(BLUE),ManimColor(GREEN),a)
  g.add(arr(p(np.zeros(3)),p(z),col,3).set_opacity(q))
  if a>0:g.add(DashedLine(p(v),p(z),color=GOLD,stroke_width=.8,dash_length=.12).set_opacity(.25*(1-a)))
 g.add(tx('공통 평균 방향',-5.1,2.2,25,GOLD),tx(f'평균 제거  {a*100:.0f}%',4.4,1.65,31,GREEN),eq(r'\mathbf{u}=\mathbf{x}-\bar{x}\mathbf{1}',4.4,.45,34,width=6.5),tx('각 데이터의 평균을 각각 제거',4.4,-.65,23,DIM))
 return g

def zero_sum(t):
 g,p=environment(t)
 for v in CENTERED:g.add(arr(p(np.zeros(3)),p(v),GREEN,2.2).set_opacity(.3))
 g.add(arr(p(np.zeros(3)),p(U),GREEN,3.7))
 if t<13:g.add(tx('왜 하나의 평면일까?',4.1,1.7,31,GREEN),eq(r'(-1)+0+1=0',4.1,.3,38,width=6.8))
 else:
  g.add(eq(r'\sum_{i=1}^{n}(x_i-\bar{x})',4.1,2.05,39,width=7))
  g.add(eq(r'=\sum_{i=1}^{n}x_i-n\bar{x}',4.1,.9,37,width=7).set_opacity(blend(t,14,15.6)),eq(r'=n\bar{x}-n\bar{x}=0',4.1,-.3,37,width=7).set_opacity(blend(t,16,17.7)),eq(r'\boxed{u_1+u_2+u_3=0}',4.1,-1.65,36,GREEN,width=7).set_opacity(blend(t,18,19.4)))
 return g

def free_values(t):
 # Camera stays fixed while a and b, rather than viewpoint, move the endpoint.
 a=1-2.1*blend(t,21,24)+1.8*blend(t,26,28.5)
 b=-.5+1.7*blend(t,24,26)-1.9*blend(t,26,28.5)
 return a,b

def free_coordinates(t):
 a,b=free_values(t);v=np.array([a,b,-a-b]);g,p=environment(t)
 g.add(arr(p(np.zeros(3)),p(v),GREEN,3.8))
 for s in np.linspace(20,t,25):
  aa,bb=free_values(s);g.add(Dot(p(np.array([aa,bb,-aa-bb])),radius=.017,color=GREEN).set_opacity(.35))
 g.add(tx(f'자유롭게 선택  a = {a:.2f}',4.2,2.0,29,BLUE),tx(f'자유롭게 선택  b = {b:.2f}',4.2,1.05,29,BLUE),tx(f'자동으로 결정  −a−b = {-a-b:.2f}',4.2,.1,29,GOLD))
 g.add(eq(r'\mathbf{u}=(a,b,-a-b)^T',4.2,-1.1,35,GREEN,width=7),eq(r'a+b+(-a-b)=0',4.2,-2.2,33,width=7))
 return g

def dimension_two(t):
 g,p=environment(t,mean_line=False)
 b1=np.array([1.,0,-1]);b2=np.array([0.,1,-1])
 g.add(arr(p(np.zeros(3)),p(1.5*b1),BLUE,3),arr(p(np.zeros(3)),p(1.1*b2),GOLD,3),arr(p(np.zeros(3)),p(1.5*b1+1.1*b2),GREEN,3.5))
 if t<35:
  g.add(eq(r'\begin{pmatrix}a\\b\\-a-b\end{pmatrix}=a\begin{pmatrix}1\\0\\-1\end{pmatrix}+b\begin{pmatrix}0\\1\\-1\end{pmatrix}',3.9,1.2,35,width=7.1),tx('세 성분 · 두 독립적인 좌표',4,.0,29),tx('이 두 기저는 서로 직교할 필요가 없습니다',4,-1.2,20,DIM))
 else:
  a=blend(t,36.5,38.5)
  for direction,name in [(Q2,'q₂'),(Q3,'q₃')]:
   g.add(arr(p(-3*direction),p(3*direction),GREEN,1.6).set_opacity(a),tx(name,*(p(3.1*direction)+RIGHT*.15)[:2],size=22,color=GREEN).set_opacity(a))
  g.add(tx('평면 내부의 두 좌표축',4,1.7,31,GREEN),eq(r'\dim(\mathbf{1}^{\perp})=2',4,.3,44,width=7),tx('주변 공간: 3차원\n편차 부분공간: 2차원',4,-1.2,27))
 return g

def degrees(t):
 g=VGroup()
 if t<44:
  o=np.array([-4.7,.15,0])
  g.add(ln(o+LEFT*2,o+RIGHT*2,DIM,1),ln(o+DOWN*2,o+UP*2,DIM,1),arr(o+np.array([-1.7,1.7,0]),o+np.array([1.7,-1.7,0]),GREEN,3),DashedLine(o+np.array([-1.7,-1.7,0]),o+np.array([1.7,1.7,0]),color=GOLD,stroke_width=1.1))
  h,p=environment(11,origin=(3.7,.05),scale=.65);g.add(h)
  for v in CENTERED[:4]:g.add(arr(p(np.zeros(3)),p(v),GREEN,2.5))
  g.add(tx('2개의 관측값',-4.7,2.6,28),tx('3개의 관측값',3.7,2.6,28),eq(r'\mathbb{R}^2\ \to\ \mathbf{1}^{\perp},\quad\dim=1',-4.4,-2.45,30,width=7),eq(r'\mathbb{R}^3\ \to\ \mathbf{1}^{\perp},\quad\dim=2',4,-2.45,30,width=7))
 else:
  g.add(eq(r'\mathbf{u}=\begin{pmatrix}u_1\\u_2\\\vdots\\u_{n-1}\\u_n\end{pmatrix}',-3.9,.4,42,width=6.7),tx('n−1개의 성분은 자유롭게 선택',3.8,2.1,29,BLUE),eq(r'u_n=-\sum_{i=1}^{n-1}u_i',3.8,.7,43,GOLD,width=7),eq(r'\sum_{i=1}^n u_i=0',3.8,-.7,36,width=7))
  g.add(tx('하나의 독립적인 제약',3.8,-1.7,25,DIM))
  g.add(eq(r'\boxed{\dim(\mathbf{1}^{\perp})=n-1}',0,-2.45,36,GREEN,width=14).set_opacity(blend(t,49,51)))
  if t>=51:g.add(tx('자유도 · Degrees of Freedom',-3.6,2.65,27,GREEN).set_opacity(blend(t,51,52.5)))
 return g

def deviation_bars(v,center,y=.1,scale=.7):
 g=VGroup(ln([center-2,y,0],[center+2,y,0],DIM,1))
 for i,value in enumerate(v):
  x=center+(i-1)*1.1;h=abs(value)*scale
  if h>.005:g.add(Rectangle(width=.6,height=h,stroke_width=0,fill_color=GREEN,fill_opacity=.65).move_to([x,y+value*scale/2,0]))
  g.add(tx(f'{value:.1f}',x,y+value*scale+(.23 if value>=0 else -.23),24,GREEN))
 return g

def norm_vector(v,origin=(1.6,-1.3),scale=1):
 a=v@Q2;b=v@Q3;angle=25*DEGREES
 mat=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
 end=point(origin)+scale*point(mat@np.array([a,b]));o=point(origin)
 return VGroup(ln(o+LEFT*.2,o+RIGHT*4.6,DIM,1),ln(o+DOWN*.1,o+UP*3,DIM,1),arr(o,end,GREEN,4),ln(o+DOWN*.17,end+DOWN*.17,GOLD,1.5)),end

def spread(t):
 g=VGroup()
 for j,a in enumerate([.3,1.5]):
  c=-4+8*j;v=a*U;raw=2+v
  # The raw data bars have the same average 2 in both examples.
  y=-.15
  for i,value in enumerate(raw):
   x=c+(i-1)*1.0;h=.5*value
   g.add(Rectangle(width=.65,height=h,stroke_width=0,fill_color=BLUE,fill_opacity=.55).move_to([x,y+h/2,0]),ln([x,y+1,0],[x,y+.5*value,0],GREEN,2))
  g.add(DashedLine([c-1.8,y+1,0],[c+1.8,y+1,0],color=GOLD,stroke_width=1,dash_length=.1),tx('평균 2',c,2.3,25,GOLD))
  h,end=norm_vector(v,origin=(c-1.4,-1.9),scale=.9);g.add(h,tx('작은 변동' if j==0 else '큰 변동',c,-2.6,25,GREEN),tx('벡터의 길이로 흩어진 정도를 비교',c,2.85,21,DIM))
 return g

def sum_squares(t):
 a=1 if t<68 else 1+2*blend(t,68,73)
 v=a*U;ss=float(v@v);g=deviation_bars(v,-3.8,y=.55,scale=.42)
 h,end=norm_vector(v,origin=(1.4,-1.3),scale=.95);g.add(h)
 g.add(tx('각각의 편차',-3.8,2.55,28,GREEN),tx('편차 벡터의 길이',4,2.55,28,GREEN))
 if t<64:g.add(eq(r'(-1)^2+0^2+1^2=2',-3.8,-2.15,36,width=7))
 else:
  g.add(eq(r'\sum_{i=1}^{n}(x_i-\bar{x})^2=\|\mathbf{u}\|^2',0,-2.5,35,width=14))
  g.add(tx(f'편차 제곱합  {ss:.2f}',-3.8,-1.65,27,BLUE),tx(f'‖u‖² = {ss:.2f}',4,-1.95,29,GREEN),tx(f'‖u‖ = {np.sqrt(ss):.2f}',4,1.65,28,GOLD))
 return g

def population(t):
 g=VGroup()
 if t<81:
  h,end=norm_vector(U,origin=(-5.6,-1.1),scale=1.5);g.add(h,eq(r'\sum_i(x_i-\bar{x})^2=\|\mathbf{u}\|^2',-3.8,2.2,34,width=7),tx('어떤 값으로 나누어야 할까?',4,1.7,32,GOLD),tx('목표: 모집단의 분산 추정',4,.55,27),eq(r'\sigma^2',4,-.65,50,GREEN))
 else:
  # A normal density is explicitly one illustration of a common population.
  curve=VMobject(color=BLUE,stroke_width=2.4);curve.set_points_smoothly([np.array([-4.5+1.15*z,.2+1.75*np.exp(-z*z/2),0]) for z in np.linspace(-1.8,1.8,80)])
  g.add(curve,ln([-6.8,.2,0],[-2.2,.2,0],DIM,1),tx('동일한 모집단에서 독립적으로 추출',-4.5,2.75,25),tx('분포 그림: 정규모집단의 예시',-4.5,-1.0,21,DIM))
  for j in range(3):g.add(tx(f'X{j+1}',-6.2+j*1.5,-.3,31,[BLUE,GOLD,PURPLE][j]))
  g.add(eq(r'\mathbf{X}=\begin{pmatrix}X_1\\X_2\\X_3\end{pmatrix}\in\mathbb{R}^3',3.8,1.25,44,width=7),eq(r'X_i\overset{\rm iid}{\sim}\mathcal{P},\quad \mathbb E[X_i]=\mu',3.8,-.3,32,width=7),eq(r'\operatorname{Var}(X_i)=\sigma^2<\infty',3.8,-1.35,34,width=7),tx('표본 하나 → 데이터 벡터 하나',0,-2.5,27,DIM))
 return g

def cloud_geometry(t,remove=0,axes=None,plane=0):
 g,p=environment(t,origin=(-3.65,.1),scale=.65,plane=plane,mean_line=False)
 r,u=camera(t);shift=point((-3.65,.1))
 transformed=CLOUD-remove*CLOUD.mean(axis=1)[:,None]
 centers=shift+.65*np.column_stack([transformed@r,transformed@u,np.zeros(len(transformed))])
 g.add(packed_cloud(centers,interpolate_color(ManimColor(BLUE),ManimColor(GREEN),remove)))
 if axes is not None:
  for j in range(3):
   direction=axes[:,j];col=GOLD if j==0 else GREEN
   g.add(arr(p(-2.8*direction),p(2.8*direction),col,1.8))
   if np.linalg.norm(p(direction)-p(np.zeros(3)))>.12:g.add(tx(f'q{j+1}',*(p(direction*3.1)+RIGHT*.13)[:2],size=21,color=col))
 return g,p

def isotropic(t):
 g,p=cloud_geometry(t)
 phi=(t-86)*.23;v=np.cos(phi)*Q2+np.sin(phi)*Q1
 g.add(arr(p(np.zeros(3)),p(v*3),GOLD,3),tx('q',*(p(v*3.2)+UP*.15)[:2],size=23,color=GOLD))
 g.add(eq(r'\operatorname{Cov}(\mathbf X)=\sigma^2 I',4,2.05,38,width=7),eq(r'\operatorname{Var}(\mathbf q^T\mathbf X)=\sigma^2',4,.8,36,width=7),eq(r'\|\mathbf q\|=1',4,-.25,35,GOLD,width=7),tx('모집단 평균에서의 무작위 변동',4,-1.25,23,DIM))
 g.add(tx('점 구름: 정규모집단 반복추출 예시 · 1점 = 3개 관측값의 표본',0,-2.5,21,DIM))
 return g

def basis_change(t):
 s=blend(t,91,98);r=rotation(s)
 g,p=cloud_geometry(t,axes=r)
 g.add(tx('데이터는 고정, 좌표축만 회전',4,2.7,28,GREEN),eq(r'\mathbf q_1=\frac1{\sqrt3}(1,1,1)^T',4,1.65,33,GOLD,width=7),eq(r'\mathbf q_2=\frac1{\sqrt2}(-1,0,1)^T',4,.5,33,GREEN,width=7),eq(r'\mathbf q_3=\frac1{\sqrt6}(1,-2,1)^T',4,-.65,33,GREEN,width=7),eq(r'Q^TQ=I,\qquad Z_k=\mathbf q_k^T\mathbf X',4,-1.85,32,width=7))
 return g

def remove_cloud(t):
 a=blend(t,101,106);g,p=cloud_geometry(t,remove=a,axes=Q,plane=blend(t,99,101))
 g.add(tx('방향별 이론적 분산',4.25,2.65,28),eq(r'\sigma^2\operatorname{diag}((1-t)^2,1,1)',4.25,1.8,34,width=7))
 values=[(1-a)**2,1,1]
 for j,value in enumerate(values):
  x=2.3+j*1.95;col=GOLD if j==0 else GREEN;h=2*value
  if h>.005:g.add(Rectangle(width=.8,height=h,stroke_width=0,fill_color=col,fill_opacity=.8).move_to([x,-1.25+h/2,0]))
  g.add(tx(f'q{j+1}',x,-1.65,25,col),tx(f'{value:.2f}σ²',x,-2.25,25,col))
 g.add(tx('평균 방향의 좌표만 제거',-3.65,2.65,28,GOLD),tx(f'평균 제거 비율  t = {a:.2f}',-3.65,2.0,23,GOLD),tx('점: 실제 반복추출 예시 / 막대: 이론값',-3.65,-2.5,19,DIM))
 return g

SELECT=np.flatnonzero((COORD[:,1]>.9)&(COORD[:,1]<1.8)&(COORD[:,2]>.9)&(COORD[:,2]<1.8))[0]
ZA,ZB=COORD[SELECT,1:]
def expected_norm(t):
 g=VGroup();o=np.array([-5.9,-1.15,0]);a=ZA*1.3;b=ZB*1.3;foot=o+RIGHT*a;end=foot+UP*b
 g.add(Rectangle(width=a,height=a,stroke_color=BLUE,stroke_width=1,fill_color=BLUE,fill_opacity=.05).move_to(o+np.array([a/2,a/2,0])),Rectangle(width=b,height=b,stroke_color=PURPLE,stroke_width=1,fill_color=PURPLE,fill_opacity=.07).move_to(foot+np.array([b/2,b/2,0])))
 g.add(arr(o,foot,BLUE,3),arr(foot,end,PURPLE,3),arr(o,end,GREEN,4),eq('Z_2^2',*(o+np.array([a/2,a*.65,0]))[:2],size=28,color=BLUE),eq('Z_3^2',*(foot+np.array([b*.6,b*.45,0]))[:2],size=28,color=PURPLE))
 g.add(ln(foot+UP*.2,foot+UP*.2+LEFT*.2,INK,1.4),ln(foot+UP*.2+LEFT*.2,foot+LEFT*.2,INK,1.4))
 g.add(eq(r'\|\mathbf U\|^2=Z_2^2+Z_3^2',3.8,2.3,36,width=7).set_opacity(blend(t,111,113)))
 g.add(eq(r'\mathbb E[Z_k]=0,\quad k\ge2',3.8,1.25,32,GOLD,width=7).set_opacity(blend(t,113,114)),eq(r'\mathbb E[Z_k^2]=\operatorname{Var}(Z_k)=\sigma^2',3.8,.2,32,width=7).set_opacity(blend(t,114,115.5)),eq(r'\mathbb E\|\mathbf U\|^2=\sigma^2+\sigma^2',3.8,-.9,34,width=7).set_opacity(blend(t,115,116.5)),eq(r'\boxed{\mathbb E\|\mathbf U\|^2=(n-1)\sigma^2}',0,-2.4,37,GREEN,width=14).set_opacity(blend(t,117,118.6)))
 return g

def unbiased(t):
 g=VGroup(eq(r'\mathbb E\|\mathbf U\|^2=(n-1)\sigma^2',0,2.3,40,width=14),tx('남아 있는 방향의 개수 n−1로 나누기',0,1.35,27,GOLD))
 g.add(eq(r'\mathbb E\!\left[\frac{\|\mathbf U\|^2}{n-1}\right]=\sigma^2',0,.25,43,GREEN,width=14).set_opacity(blend(t,119,121)))
 if t>=123:
  g.add(eq(r'\boxed{s^2=\frac1{n-1}\sum_{i=1}^{n}(x_i-\bar{x})^2}',0,-1.25,44,width=14).set_opacity(blend(t,123,124.5)),tx('표본분산 · Sample Variance  (n ≥ 2)',0,-2.5,27,GREEN).set_opacity(blend(t,124,125.5)))
 return g

def divisor(t):
 n=3+int(14*blend(t,127,132));g=VGroup(tx(f'표본의 크기  n = {n}',0,2.85,29))
 w=13/n
 for i in range(n):
  x=-6.5+(i+.5)*w;col=DIM if i==0 else GREEN
  g.add(box(x,1.8,w*.9,.55,col,.55),tx('×' if i==0 else '',x,1.8,20,GOLD))
 g.add(tx(f'제거된 방향: 1      남은 방향: {n-1}',0,1.05,26,GREEN))
 ratio=(n-1)/n
 for j,(value,col,label) in enumerate([(ratio,GOLD,'n으로 나누기'),(1,GREEN,'n−1로 나누기')]):
  y=.1-j*1.15;g.add(tx(label,-4.9,y,23,col),Rectangle(width=6*value,height=.32,stroke_width=0,fill_color=col,fill_opacity=.8).move_to([-1.5+3*value,y,0]),tx(f'{value:.3f}σ²',5.8,y,27,col))
 g.add(eq(r'\mathbb E\left[\frac{\|\mathbf U\|^2}{n}\right]=\frac{n-1}{n}\sigma^2',0,-2.2,35,width=14),tx('모집단 분산의 불편추정을 위한 분모',0,-2.75,20,DIM))
 return g

def two_vectors(t):
 scale=1.55-.55*blend(t,138,139)*(1-blend(t,140,142))
 g,p=environment(t,origin=(-3.5,-.6),scale=scale,mean_line=False)
 g.add(arr(p(np.zeros(3)),p(U),BLUE,3.8),tx('u',*(p(U)+DOWN*.25)[:2],size=27,color=BLUE))
 if t<138:
  g.add(ln(p(np.zeros(3))+DOWN*.28,p(U)+DOWN*.28,BLUE,1.7),eq(r'\mathbf u^T\mathbf u=\|\mathbf u\|^2',4,1.2,36,BLUE,width=7),tx('하나의 벡터가 가진 변동의 크기',4,-.1,24,DIM))
 else:
  a=blend(t,140,142);v=Y-a*Y.mean()*ONES;alpha=blend(t,138,139)
  g.add(arr(p(np.zeros(3)),p(v),GOLD,3.8).set_opacity(alpha))
  g.add(tx('시험 X',4,2.2,26,BLUE),eq(r'\mathbf u=(-1,0,1)^T',4,1.35,36,BLUE,width=7),tx('시험 Y',4,.2,26,GOLD),eq(r'\mathbf y=(1,3,2)^T',4,-.65,36,GOLD,width=7).set_opacity(1-a),eq(r'\mathbf v=(-1,1,0)^T',4,-.65,36,GOLD,width=7).set_opacity(a),tx('동일한 편차 부분공간',4,-1.8,26,GREEN))
 return g

STAGES=[(0,many_vectors),(11,zero_sum),(20,free_coordinates),(29,dimension_two),(40,degrees),(55,spread),(61,sum_squares),(74,population),(86,isotropic),(91,basis_change),(99,remove_cloud),(111,expected_norm),(119,unbiased),(126,divisor),(134,two_vectors)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  a=blend(t,start,start+.5);return VGroup(fade(STAGES[i-1][1](start-1e-5),1-a),fade(fn(t),a))
 return fn(t)

CAP_LINES={
4:"따라서 세 개의 성분 중 두 개의 값을 자유롭게 결정하면, 나머지 하나의 값은\n모든 성분의 합이 0이 되어야 한다는 조건에 의해 자동으로 결정됩니다.",
8:"관측값이 n개라면, 평균을 제거한 벡터는 n차원 공간 속의\nn 마이너스 1차원 부분공간에 존재합니다.",
17:"평균을 제거하기 전의 공간을 서로 직교하는 n개의 단위 방향으로 표현하고,\n그중 하나를 평균에 해당하는 방향으로 설정해 보겠습니다.",
20:"따라서 피타고라스 정리에 의해 편차 벡터의 길이를 제곱한 값은\n평균적으로 모집단 분산의 n 마이너스 1배가 됩니다.",
23:"표본분산의 계산식에 등장하는 n 마이너스 1이라는 값은\n평균을 제거하는 과정에서 발생하는 공간의 차원 감소와 연결되어 있는 것입니다."}
class ChapterScene(Scene):
 shot=0
 def get_moving_and_static_mobjects(self,animations):return self.mobjects,[]
 def construct(self):
  row=META['scenes'][self.shot];clock=ValueTracker(float(row['start']))
  content=VGroup(draw(clock.get_value()));content.add_updater(lambda mob:setattr(mob,'submobjects',[draw(clock.get_value())]))
  captext=CAP_LINES.get(self.shot,'\n'.join(textwrap.wrap(row['text'],width=48,break_long_words=False,break_on_hyphens=False)))
  cap=tx(captext,0,-3.65,25,width=14.5).set_z_index(30)
  if cap.height>1.18:cap.scale_to_fit_height(1.18)
  bottom=Rectangle(width=16,height=1.65,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.675,0]).set_z_index(20)
  top=Rectangle(width=16,height=1.25,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,3.9,0]).set_z_index(20)
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 3',0,4.15,15,DIM).set_z_index(30);title=tx(row['title'],0,3.58,29).set_z_index(30)
  self.add(content,top,bottom,cap,header,title)
  assert cap.get_bottom()[1]>-4.4 and cap.get_top()[1]<-2.85
  audit=dict(scene=row['id'],start=row['start'],end=row['end'],caption_bottom=float(cap.get_bottom()[1]),caption_top=float(cap.get_top()[1]),caption_width=float(cap.width),text=row['text'])
  ad=Path(os.getenv('QCS_AUDIT_DIR',HERE/'audit'));ad.mkdir(parents=True,exist_ok=True);(ad/f'{row["id"]}.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
  self.play(clock.animate.set_value(float(row['end'])),run_time=row['end']-row['start'],rate_func=linear)

class Shot01(ChapterScene):shot=0
class Shot02(ChapterScene):shot=1
class Shot03(ChapterScene):shot=2
class Shot04(ChapterScene):shot=3
class Shot05(ChapterScene):shot=4
class Shot06(ChapterScene):shot=5
class Shot07(ChapterScene):shot=6
class Shot08(ChapterScene):shot=7
class Shot09(ChapterScene):shot=8
class Shot10(ChapterScene):shot=9
class Shot11(ChapterScene):shot=10
class Shot12(ChapterScene):shot=11
class Shot13(ChapterScene):shot=12
class Shot14(ChapterScene):shot=13
class Shot15(ChapterScene):shot=14
class Shot16(ChapterScene):shot=15
class Shot17(ChapterScene):shot=16
class Shot18(ChapterScene):shot=17
class Shot19(ChapterScene):shot=18
class Shot20(ChapterScene):shot=19
class Shot21(ChapterScene):shot=20
class Shot22(ChapterScene):shot=21
class Shot23(ChapterScene):shot=22
class Shot24(ChapterScene):shot=23
class Shot25(ChapterScene):shot=24
class Shot26(ChapterScene):shot=25
