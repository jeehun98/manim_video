"""Covariance PCA: exact sample statistics, shared absolute-time animation."""
import sys,os,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from longforms.geometry_statistics.chapter_00.scene import tx,ln,arr,blend,INK,BLUE,GOLD,GREEN,PURPLE,DIM
from longforms.geometry_statistics.chapter_01.scene import fade,box,bracket,mix
from longforms.geometry_statistics.chapter_02.scene import eq
config.frame_width=16;config.frame_height=9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0B101A'
config.tex_dir=str(ROOT/'media/geometry_statistics_08/Tex'/next((a for a in sys.argv if a.startswith('Shot') and a[4:].isdigit()),'qa'))
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
CYAN='#67D9E8';RED='#F08080'
Q=np.array([[1,-1],[1,1]])/np.sqrt(2);LAM=np.array([2,1/6])
rng=np.random.default_rng(20261208);raw=rng.normal(size=(16,2));raw-=raw.mean(axis=0)
orth=np.linalg.qr(raw)[0];T=orth*np.sqrt(15*LAM);X=T@Q.T;S=X.T@X/15
raw3=rng.normal(size=(16,3));raw3-=raw3.mean(axis=0);T3=np.linalg.qr(raw3)[0]*np.sqrt(15*np.array([4,1,.1]))
a=.47;b=.36;R3=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])
X3=T3@R3.T

def pt(x,y):return np.array([x,y,0.])
def direction(degrees):return np.array([np.cos(degrees*DEGREES),np.sin(degrees*DEGREES)])
def plot(data=X,origin=(0,.3),scale=1,extent=2.6,axes=True,labels=False):
 o=pt(*origin)
 def p(v):return o+scale*pt(*v)
 g=VGroup()
 if axes:
  for k in [-2,-1,1,2]:
   g.add(ln(p(np.array([k,-extent])),p(np.array([k,extent])),DIM,.6,.15),ln(p(np.array([-extent,k])),p(np.array([extent,k])),DIM,.6,.15))
  g.add(ln(p(np.array([-extent,0])),p(np.array([extent,0])),DIM,1,.6),ln(p(np.array([0,-extent])),p(np.array([0,extent])),DIM,1,.6))
 if labels:g.add(tx('X₁',*(p(np.array([extent,0]))+pt(.2,-.25))[:2],size=21),tx('X₂',*(p(np.array([0,extent]))+pt(.25,-.05))[:2],size=21))
 for z in data:g.add(Dot(p(z),radius=.055,color=BLUE))
 return g,p

def projection(theta,origin=(-3.6,.35),scale=.93,progress=1,strip=True):
 w=direction(theta);scores=X@w;feet=np.outer(scores,w);g,p=plot(origin=origin,scale=scale,extent=2.5)
 g.add(ln(p(-3*w),p(3*w),PURPLE,2.7))
 for z,f in zip(X,feet):
  if np.linalg.norm(z-f)>.001:g.add(DashedLine(p(z),p(f),color=GREEN,stroke_width=.9,dash_length=.06).set_opacity(.65*progress))
  g.add(Dot(p(z*(1-progress)+f*progress),radius=.048,color=PURPLE))
 if strip:
  oy=-1.3;cx=3.5;sx=.95;g.add(ln(pt(cx-3,oy),pt(cx+3,oy),DIM,1))
  for val in scores:g.add(Dot(pt(cx+sx*val,oy),radius=.05,color=PURPLE))
  g.add(tx('새로운 1차원 좌표',cx,oy-.45,24),tx(f'방향 θ = {theta:.0f}°',cx,2.3,27,PURPLE),tx('정사영 후 표본분산',cx,1.05,25,DIM),tx(f'{np.var(scores,ddof=1):.3f}',cx,.25,48,PURPLE))
 return g

def bar(x,y,width,ratio,label=True):
 ratio=float(np.clip(ratio,0,1));g=VGroup()
 for left,w,col in [(x-width/2,width*ratio,PURPLE),(x-width/2+width*ratio,width*(1-ratio),CYAN)]:
  if w>.001:g.add(Rectangle(width=w,height=.2,stroke_width=0,fill_color=col,fill_opacity=1).move_to(pt(left+w/2,y)))
 if label:g.add(tx(f'{ratio*100:.1f}%',x,y+.38,23,PURPLE))
 return g

def intro(t):
 small=np.array([[-1,-1],[0,1],[1,0],[0,0]],float);g,p=plot(small,(3.6,.5),1.35,1.8)
 w=direction(35);g.add(ln(p(-1.7*w),p(1.7*w),PURPLE,2))
 for z in small:
  f=(z@w)*w
  if np.linalg.norm(z-f)>.01:g.add(DashedLine(p(z),p(f),color=GREEN,stroke_width=1,dash_length=.08))
  g.add(Dot(p(f),radius=.04,color=PURPLE))
 g.add(eq(r'X_c=\begin{pmatrix}-1&-1\\0&1\\1&0\\0&0\end{pmatrix}',-3.9,.5,44,width=6),tx('데이터 행렬',-3.9,2.65,27),tx('변수 공간',3.6,2.65,27),eq(r'\mathbf z_i\in\mathbb R^2',3.6,-2,34,BLUE,width=6),tx('각 열: 관측 공간의 벡터  →  각 행: 변수 공간의 점',0,-2.65,23,DIM))
 if t>=5:
  i=min(3,int((t-5)/1.5));g.add(SurroundingRectangle(eq(r'X_c=\begin{pmatrix}-1&-1\\0&1\\1&0\\0&0\end{pmatrix}',-3.9,.5,44,width=6),color=BLUE,stroke_width=1,fill_opacity=0,buff=.12).set_opacity(.35),Dot(p(small[i]),radius=.1,color=GOLD),tx('ABCD'[i],*(p(small[i])+pt(.25,.22))[:2],size=22,color=GOLD))
 return g

def center(t):
 q=blend(t,15,18);offset=np.array([2,2])*(1-q);g,p=plot(X+offset,(0,-.65),.72,5.1)
 mean=p(offset);g.add(Dot(mean,radius=.09,color=GOLD),DashedLine(p(np.array([0,offset[1]])),mean,color=GOLD,stroke_width=1),DashedLine(p(np.array([offset[0],0])),mean,color=GOLD,stroke_width=1),tx('16개의 관측값 · 각 변수에서 평균 제거',0,2.75,27),eq(r'\mathbf z_i=\mathbf x_i-\boldsymbol\mu',4.8,1.8,34,width=5),tx(f'데이터 중심 ({offset[0]:.1f}, {offset[1]:.1f})',4.8,.75,25,GOLD,width=5))
 return g

def original(t):
 theta=0 if t<30 else 90;g=projection(theta,progress=blend(t,27,29),strip=True)
 g.add(tx('기존 좌표축 중 하나를 유지',0,2.85,27),eq(r'(x_i,y_i)\longmapsto x_i\quad\text{or}\quad y_i',0,-2.5,33,width=14))
 if t>=33:g.add(tx('다른 방향도 선택할 수 있다',3.5,1.9,25,GOLD,width=6))
 return g

def arbitrary(t):
 g=projection(30,progress=blend(t,37.5,42));g.add(eq(r't_i=\mathbf z_i^T\mathbf w,\qquad\operatorname{proj}_{\mathbf w}\mathbf z_i=t_i\mathbf w',0,2.8,32,width=14),eq(r'\mathbb R^2\longrightarrow\mathbb R',0,-2.5,32,PURPLE,width=12));return g

def rotate(t):
 if t<53:theta=30+105*blend(t,48,52)
 elif t<59:theta=135-90*blend(t,54,58)
 else:theta=45+90*blend(t,60,64)
 g=projection(theta);g.add(tx('같은 데이터 · 선택한 방향만 변화',0,2.8,27),tx('좁게 모인 좌표 = 이 방향으로 보존되는 변동이 작음',0,-2.6,24,DIM));return g

def maximize(t):
 theta=135-90*blend(t,69,76);g=projection(theta,origin=(-4.1,.1),scale=.83,strip=False)
 o=pt(.5,-1.7);sx=6.4/180;sy=1.65
 g.add(ln(o,o+RIGHT*6.7,DIM,1),ln(o,o+UP*3.6,DIM,1))
 curve=VMobject(color=PURPLE,stroke_width=2.8);curve.set_points_as_corners([o+pt(a*sx,float(direction(a)@S@direction(a))*sy) for a in np.linspace(0,180,91)]);g.add(curve)
 for a,value in [(45,2),(135,1/6)]:g.add(Dot(o+pt(a*sx,value*sy),radius=.065,color=GOLD if a==45 else CYAN),tx('최대 2' if a==45 else '최소 1/6',*(o+pt(a*sx,value*sy+.4))[:2],size=23,color=GOLD if a==45 else CYAN))
 for a in [0,45,90,135,180]:g.add(tx(f'{a}°',*(o+pt(a*sx,-.35))[:2],size=19))
 g.add(Dot(o+pt(theta*sx,float(direction(theta)@S@direction(theta))*sy),radius=.07,color=PURPLE),tx('정사영 후 표본분산',3.7,2.65,27),eq(r'\max_{\|\mathbf w\|=1}\operatorname{Var}(X_c\mathbf w)',0,-2.45,36,PURPLE,width=14));return g

def inner(t):
 o=pt(-4,-1.55);w=direction(45);z=np.array([1.25,2.35]);scale=1.5;foot=(z@w)*w
 def p(v):return o+scale*pt(*v)
 g=VGroup(ln(p(-.5*w),p(3*w),PURPLE,1,.5),arr(o,p(z),BLUE,3),arr(o,p(w),PURPLE,4),arr(o,p(foot),PURPLE,2),DashedLine(p(z),p(foot),color=GREEN,stroke_width=1.5,dash_length=.08),Dot(o,radius=.05,color=INK),tx('zᵢ',*(p(z)+pt(0,.3))[:2],size=27,color=BLUE),tx('w',*(p(w)+pt(.3,-.2))[:2],size=25,color=PURPLE),tx('tᵢ w',*(p(foot)+pt(.4,-.15))[:2],size=25,color=PURPLE))
 g.add(eq(r'\|\mathbf w\|=1',3.6,2.05,41,PURPLE,width=6),eq(r't_i=\mathbf z_i^T\mathbf w',3.6,.65,44,width=6),eq(r'\operatorname{proj}_{\mathbf w}\mathbf z_i=t_i\mathbf w',3.6,-.85,33,width=7),tx('좌표 tᵢ 는 하나의 실수',0,-2.6,24,DIM))
 return g

def assemble(t):
 g=VGroup(eq(r't_i=z_{i1}w_1+z_{i2}w_2',0,2.5,40,width=14),eq(r'\underbrace{\begin{pmatrix}z_{11}&z_{12}\\z_{21}&z_{22}\\\vdots&\vdots\\z_{n1}&z_{n2}\end{pmatrix}}_{X_c:\ n\times2}\underbrace{\begin{pmatrix}w_1\\w_2\end{pmatrix}}_{2\times1}=\underbrace{\begin{pmatrix}t_1\\t_2\\\vdots\\t_n\end{pmatrix}}_{\mathbf t:\ n\times1}',0,.25,45,width=13),eq(r'\boxed{\mathbf t=X_c\mathbf w}',0,-2.05,44,PURPLE,width=14))
 return g

def variance(t):
 scores=X@direction(45);g=VGroup(eq(r'\bar t=w_1\bar z_1+w_2\bar z_2=0',0,2.45,40,GOLD,width=14))
 for v in scores:g.add(Dot(pt(v*1.75,-.15),radius=.065,color=PURPLE))
 g.add(ln(pt(-5,-.15),pt(5,-.15),DIM,1),DashedLine(pt(0,-.65),pt(0,1.5),color=GOLD,stroke_width=1.5),tx('평균 = 0',0,1.65,25,GOLD))
 if t>=107:g.add(eq(r's_{\mathbf t}^2=\frac1{n-1}\sum_{i=1}^n t_i^2=\frac{\|\mathbf t\|^2}{n-1}=\frac{\mathbf t^T\mathbf t}{n-1}',0,-1.75,39,width=14))
 return g

def expand(t):
 g=VGroup(eq(r's_{\mathbf t}^2=\frac{\mathbf t^T\mathbf t}{n-1}',-3.5,2.1,40,width=6),eq(r'\mathbf t=X_c\mathbf w',3.7,2.1,37,PURPLE,width=6))
 if t>=117:g.add(eq(r'=\frac{(X_c\mathbf w)^T(X_c\mathbf w)}{n-1}',0,.6,43,width=13))
 if t>=119:g.add(eq(r'=\mathbf w^T\left(\frac{X_c^TX_c}{n-1}\right)\mathbf w',0,-1.1,45,PURPLE,width=13))
 g.add(tx('중심화된 데이터 행렬',0,-2.6,24,DIM))
 return g

def gram(t):
 g=VGroup(eq(r'X_c=(\,\mathbf u_1\ \mathbf u_2\,),\qquad\mathbf u_1,\mathbf u_2\in\mathbb R^n',0,2.5,37,width=14),eq(r'X_c^TX_c=\begin{pmatrix}\mathbf u_1^T\mathbf u_1&\mathbf u_1^T\mathbf u_2\\\mathbf u_2^T\mathbf u_1&\mathbf u_2^T\mathbf u_2\end{pmatrix}',0,.5,47,width=13),tx('각 성분 = 두 열벡터 사이의 내적',0,-1.65,30),tx('행은 관측 대상 · 열은 변수',0,-2.6,24,DIM))
 return g

def covariance(t):
 g=VGroup(eq(r'S=\frac{X_c^TX_c}{n-1}',-4.4,1.8,43,width=5),eq(r'=\begin{pmatrix}s_1^2&s_{12}\\s_{21}&s_2^2\end{pmatrix}',1.4,1.8,48,width=8))
 for x,y,label,col in [(-2,-.15,'X₁의 분산',BLUE),(2,-.15,'공분산',GOLD),(-2,-1.35,'공분산',GOLD),(2,-1.35,'X₂의 분산',CYAN)]:
  g.add(RoundedRectangle(width=3.5,height=.9,corner_radius=.1,stroke_color=col,stroke_width=1,fill_color=col,fill_opacity=.07).move_to(pt(x,y)),tx(label,x,y,27,col))
 g.add(tx('공분산행렬  ·  Covariance Matrix',0,-2.5,28,PURPLE))
 return g

def quadratic(t):
 theta=15+110*blend(t,151,164);g=projection(theta,origin=(-4,.05),scale=.8,strip=False)
 g.add(eq(r's_{\mathbf t}^2=\mathbf w^TS\mathbf w',3.65,2.25,40,PURPLE,width=7),eq(r'S=\begin{pmatrix}13/12&11/12\\11/12&13/12\end{pmatrix}',3.65,.65,34,width=7),tx(f'표본분산 = {direction(theta)@S@direction(theta):.3f}',3.65,-.75,30,PURPLE,width=7),eq(r'\max_{\|\mathbf w\|=1}\mathbf w^TS\mathbf w',0,-2.4,38,width=14))
 return g

def eigen(t):
 g,p=plot(origin=(-3.9,.2),scale=.83,extent=2.7);q=blend(t,170,176)
 for i,col in [(0,PURPLE),(1,CYAN)]:
  w=direction(i*90+45*q);g.add(ln(p(-2.9*w),p(2.9*w),col,2.7),tx(f'q{i+1}' if q>.99 else f'e{i+1}',*(p(2.9*w)+pt(.1,.2))[:2],size=24,color=col))
 g.add(eq(r'S\mathbf q_1=2\mathbf q_1',3.7,2.1,37,PURPLE,width=7),eq(r'S\mathbf q_2=\tfrac16\mathbf q_2',3.7,.85,37,CYAN,width=7),eq(r'\mathbf q_i^T\mathbf q_j=\delta_{ij}',3.7,-.5,37,width=7))
 if t>=177:g.add(eq(r'\mathbf w=a_1\mathbf q_1+a_2\mathbf q_2',0,-2.35,40,width=14))
 else:g.add(tx('대칭행렬 → 정규직교 고유벡터 기저',0,-2.6,24,DIM))
 return g

def cross_terms(t):
 g=VGroup(eq(r'\mathbf w=a_1\mathbf q_1+a_2\mathbf q_2,\quad S\mathbf w=\lambda_1a_1\mathbf q_1+\lambda_2a_2\mathbf q_2',0,2.6,33,width=14),eq(r'\mathbf w^TS\mathbf w=(a_1\mathbf q_1+a_2\mathbf q_2)^T(\lambda_1a_1\mathbf q_1+\lambda_2a_2\mathbf q_2)',0,1.5,33,width=14))
 for x,y,s,col in [(-3.6,.1,r'\lambda_1a_1^2\,\mathbf q_1^T\mathbf q_1=\lambda_1a_1^2',PURPLE),(3.6,.1,r'\lambda_2a_1a_2\,\mathbf q_1^T\mathbf q_2=0',DIM),(-3.6,-1.05,r'\lambda_1a_1a_2\,\mathbf q_2^T\mathbf q_1=0',DIM),(3.6,-1.05,r'\lambda_2a_2^2\,\mathbf q_2^T\mathbf q_2=\lambda_2a_2^2',CYAN)]:
  g.add(RoundedRectangle(width=6.8,height=.95,corner_radius=.08,stroke_color=col,stroke_width=1,fill_opacity=0).move_to(pt(x,y)),eq(s,x,y,30,col,width=6.4))
 if t>=192:g.add(eq(r'\boxed{s_{\mathbf t}^2=\lambda_1a_1^2+\lambda_2a_2^2}',0,-2.3,38,PURPLE,width=14))
 return g

def weights(t):
 alpha=30 if t<213 else 30*(1-blend(t,213,219));a1=np.cos(alpha*DEGREES);a2=np.sin(alpha*DEGREES);o=pt(-4.5,-.15);r=1.9
 g=VGroup(Circle(radius=r,stroke_color=DIM,stroke_width=1,fill_opacity=0).move_to(o),ln(o+LEFT*2.6,o+RIGHT*2.7,PURPLE,1),ln(o+DOWN*.4,o+UP*2.65,CYAN,1),arr(o,o+pt(r*a1,r*a2),GOLD,4),ln(o,o+pt(r*a1,0),PURPLE,4),ln(o+pt(r*a1,0),o+pt(r*a1,r*a2),CYAN,3),tx('q₁',-1.55,-.7,24,PURPLE),tx('q₂',-4.5,2.2,24,CYAN))
 g.add(eq(r'\|\mathbf w\|^2=a_1^2+a_2^2=1',3.5,2.3,36,width=7),bar(3.5,1.05,6,a1*a1),tx(f'a₁² = {a1*a1:.3f}       a₂² = {a2*a2:.3f}',3.5,.45,25,width=7),eq(r's_{\mathbf t}^2=2a_1^2+\tfrac16a_2^2',3.5,-.55,36,width=7),tx(f'표본분산 = {2*a1*a1+a2*a2/6:.3f}',3.5,-1.45,31,PURPLE,width=7))
 g.add(eq(r'\lambda_1a_1^2+\lambda_2a_2^2\leq\lambda_1(a_1^2+a_2^2)=\lambda_1',0,-2.4,34,width=14) if t>=213 else tx('0 이상인 가중치 · 가중치의 합은 1',0,-2.6,24,DIM))
 return g

def principal(t):
 g,p=plot(origin=(-3.9,.15),scale=.84,extent=2.7)
 for i,col in [(0,PURPLE),(1,CYAN)]:
  if i==1 and t<224:continue
  w=Q[:,i];g.add(ln(p(-2.9*w),p(2.9*w),col,3),tx(f'PC{i+1}',*(p(2.9*w)+pt(.12,.18))[:2],size=24,color=col))
 g.add(tx('제1주성분 방향',3.7,2.2,30,PURPLE),eq(r'\mathbf q_1=\frac1{\sqrt2}(1,1)^T,\quad\lambda_1=2',3.7,1.2,31,width=7))
 if t>=223:g.add(tx('제2주성분 방향',3.7,-.05,30,CYAN),eq(r'\mathbf q_2=\frac1{\sqrt2}(-1,1)^T,\quad\lambda_2=\tfrac16',3.7,-1.05,30,width=7))
 g.add(eq(r'\lambda_1\geq\lambda_2\geq\cdots\geq\lambda_p\geq0,\quad Q^TQ=I',0,-2.4,35,width=14))
 return g

def diagonal(t):
 g,p=plot(origin=(-4,.9),scale=.58,extent=2.7);h,pp=plot(T,origin=(4,.9),scale=.58,extent=2.7);g.add(h)
 g.add(tx('기존 좌표계',-4,2.85,25),tx('주성분 좌표계',4,2.85,25),eq(r'S=\begin{pmatrix}13/12&11/12\\11/12&13/12\end{pmatrix}',-4,-1.25,30,width=7),eq(r'\frac{T^TT}{n-1}=Q^TSQ=\begin{pmatrix}2&0\\0&1/6\end{pmatrix}',4,-1.25,30,PURPLE,width=7),eq(r'T=X_cQ',0,-2.35,37,width=14))
 return g

def coordinates(t):
 a=45*blend(t,246,251);rotation=np.array([[np.cos(a*DEGREES),np.sin(a*DEGREES)],[-np.sin(a*DEGREES),np.cos(a*DEGREES)]])
 g,p=plot(X@rotation.T,origin=(0,.2),scale=.95,extent=2.7)
 for i,col in [(0,PURPLE),(1,CYAN)]:
  v=rotation@Q[:,i];g.add(ln(p(-3*v),p(3*v),col,2.8))
 g.add(eq(r'\mathbf t_i=Q^T\mathbf z_i',5,1.8,37,PURPLE,width=4.5),tx('같은 점, 새로운 좌표',0,-2.6,25,DIM))
 return g

def reduce(t):
 q=blend(t,252,258);coords=T.copy();coords[:,1]*=1-q;g,p=plot(coords,origin=(-3.7,.15),scale=.82,extent=2.7)
 for z in T:
  if abs(z[1])>.001:g.add(DashedLine(p(z),p(np.array([z[0],0])),color=GREEN,stroke_width=.8,dash_length=.06).set_opacity(q*.7))
 g.add(ln(p(np.array([-3,0])),p(np.array([3,0])),PURPLE,3),tx('PC1 좌표만 유지',3.7,2.35,28,PURPLE),eq(r'(t_{i1},t_{i2})\longmapsto t_{i1}',3.7,1.1,35,width=7),eq(r'\frac{\lambda_1}{\lambda_1+\lambda_2}=\frac{2}{2+1/6}=\frac{12}{13}',3.7,-.25,35,width=7),bar(3.7,-1.45,6,12/13),tx('보존된 분산 92.3% · 제거된 분산 7.7%',0,-2.6,24,DIM))
 return g

def three_d(t):
 # Rotate the camera in the PCA frame; orthonormal rows preserve screen metric.
 progress=blend(t,270,278);phi=.55*(1-progress);tilt=.75*(1-progress)
 right=np.array([np.cos(phi),np.sin(phi),0]);up=np.array([-np.sin(phi)*np.cos(tilt),np.cos(phi)*np.cos(tilt),np.sin(tilt)])
 def p(v):return pt(-3.9,.45)+.67*pt(v@right,v@up)
 g=VGroup();corners=[p(np.array([x,y,0])) for x,y in [(-3,-2),(3,-2),(3,2),(-3,2)]]
 g.add(Polygon(*corners,stroke_color=PURPLE,stroke_width=1,fill_color=PURPLE,fill_opacity=.04))
 q=blend(t,270,277)
 for z in T3:
  f=z.copy();f[2]=0
  if np.linalg.norm(p(z)-p(f))>.002:g.add(DashedLine(p(z),p(f),color=GREEN,stroke_width=.8,dash_length=.04))
  g.add(Dot(p((1-q)*z+q*f),radius=.052,color=BLUE))
 for i,col in [(0,PURPLE),(1,CYAN)]:
  v=np.eye(3)[i]*2;g.add(arr(p(np.zeros(3)),p(v),col,3))
 # Separate front-facing score plot makes the dimension reduction explicit.
 h,pp=plot(T3[:,:2],origin=(3.8,.6),scale=.57,extent=3);g.add(h,tx('별도의 3차원 예시',-3.9,2.85,25),tx('2개의 주성분 좌표',3.8,2.85,25),eq(r'X_c\in\mathbb R^{n\times3}\longrightarrow X_cQ_2\in\mathbb R^{n\times2}',0,-1.5,34,width=14),eq(r'\lambda=(4,1,0.1),\quad\frac{4+1}{4+1+0.1}\approx98.04\%',0,-2.4,32,width=14))
 return g

def limitation(t):
 xs=np.linspace(-2.1,2.1,12);g=VGroup();q=blend(t,289,294)
 for cx,amount,label in [(-3.8,0,'작은 분산 방향에 있는 집단 정보'),(3.8,q,'큰 분산 방향만 남기면')]:
  g.add(ln(pt(cx-2.6,.35),pt(cx+2.6,.35),DIM,1),ln(pt(cx,-1.3),pt(cx,2),DIM,1))
  for j,(col,yy) in enumerate([(BLUE,.68),(GOLD,-.68)]):
   for i,x in enumerate(xs):g.add(Dot(pt(cx+x,.35+(1-amount)*(yy+.05*np.sin(i*2))),radius=.065,color=col,fill_opacity=1 if j==0 else .8))
  g.add(tx(label,cx,2.65,25,width=7))
 g.add(tx('분산을 보존하는 기준 ≠ 모든 유용한 정보를 보존하는 기준',0,-1.75,28),tx('주성분 분석 · 데이터의 변동을 나타내는 좌표를 선택한다',0,-2.6,24,PURPLE))
 return g

STAGES=[(0,intro),(12,center),(20,original),(37,arbitrary),(48,rotate),(69,maximize),(80,inner),(91,assemble),(101,variance),(116,expand),(123,gram),(129,covariance),(150,quadratic),(166,eigen),(183,cross_terms),(201,weights),(220,principal),(237,diagonal),(246,coordinates),(252,reduce),(269,three_d),(282,limitation)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  a=blend(t,start,start+.5);return VGroup(fade(STAGES[i-1][1](start-1e-5),1-a),fade(fn(t),a))
 return fn(t)
CAP_LINES={}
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
  self.add(content,top,bottom,cap,tx('GEOMETRY OF STATISTICS  /  CHAPTER 8',0,4.15,15,DIM).set_z_index(30),tx(row['title'],0,3.58,29).set_z_index(30))
  assert cap.get_bottom()[1]>-4.4 and cap.get_top()[1]<-2.85
  audit=dict(scene=row['id'],start=row['start'],end=row['end'],caption_bottom=float(cap.get_bottom()[1]),caption_top=float(cap.get_top()[1]),caption_width=float(cap.width),text=row['text'])
  ad=Path(os.getenv('QCS_AUDIT_DIR',HERE/'audit'));ad.mkdir(parents=True,exist_ok=True);(ad/f'{row["id"]}.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
  self.play(clock.animate.set_value(float(row['end'])),run_time=row['end']-row['start'],rate_func=linear)

class Shot01(ChapterScene):shot=0
class Shot02(ChapterScene):
 shot=1
 def construct(self):
  # Keep the emphasis as an outline: set_opacity on a group also fills rectangles.
  original=globals()['draw']
  def outlined(t):
   group=original(t)
   for obj in group.get_family():
    if isinstance(obj,SurroundingRectangle):obj.set_fill(opacity=0)
   return group
  globals()['draw']=outlined
  try:super().construct()
  finally:globals()['draw']=original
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
class Shot27(ChapterScene):shot=26
class Shot28(ChapterScene):shot=27
class Shot29(ChapterScene):shot=28
class Shot30(ChapterScene):shot=29
class Shot31(ChapterScene):shot=30
class Shot32(ChapterScene):shot=31
class Shot33(ChapterScene):shot=32
class Shot34(ChapterScene):shot=33
class Shot35(ChapterScene):shot=34
class Shot36(ChapterScene):shot=35
class Shot37(ChapterScene):shot=36
class Shot38(ChapterScene):shot=37
class Shot39(ChapterScene):shot=38
class Shot40(ChapterScene):shot=39
class Shot41(ChapterScene):shot=40
class Shot42(ChapterScene):shot=41
class Shot43(ChapterScene):shot=42
class Shot44(ChapterScene):shot=43
class Shot45(ChapterScene):shot=44
class Shot46(ChapterScene):shot=45
class Shot47(ChapterScene):
 shot=46
 def construct(self):
  # Show coincident groups as blue centers inside gold rings.
  original=globals()['draw']
  def overlap(t):
   group=original(t)
   for obj in group.get_family():
    if isinstance(obj,Dot) and obj.get_x()>0 and obj.get_color()==ManimColor(GOLD):
     obj.set_fill(opacity=0).set_stroke(color=GOLD,width=2)
   return group
  globals()['draw']=overlap
  try:super().construct()
  finally:globals()['draw']=original
