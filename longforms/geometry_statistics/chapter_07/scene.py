"""Multiple regression and R-squared from exact centered n=4 geometry."""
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
config.frame_rate=30;config.background_color='#0B101A';config.tex_dir=str(ROOT/'media/geometry_statistics_07/Tex'/next((a for a in sys.argv if a.startswith('Shot') and a[4:].isdigit()),'qa'))
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
CYAN='#67D9E8';RED='#F08080'
D=np.array([[1,6.5,1],[2,8,3],[3,7.5,2],[2,6,2]],float);C=D-D.mean(axis=0)
U1=C[:,0];U2=C[:,1];V=C[:,2];H=.25*U1+.5*U2;E=V-H;HS=.5*U1
Q=np.column_stack([U1/np.sqrt(2),(U2-.5*U1)/np.sqrt(2),E])
def pt(x,y):return np.array([x,y,0.])
def camera(phi=-26.565,tilt=30):
 a,b=np.deg2rad([phi,tilt]);return np.array([np.cos(a),np.sin(a),0.]),np.array([-np.sin(a)*np.sin(b),np.cos(a)*np.sin(b),np.cos(b)])
def spatial(pred=H,target=V,origin=(-3.8,-.6),scale=1.55,phi=-26.565,tilt=30,plane=1,u2=True,residual=False):
 r,up=camera(phi,tilt);o=pt(*origin)
 def project(c):return o+scale*pt(c@r,c@up)
 def p(v):return project(Q.T@v)
 g=VGroup()
 if plane>0:
  corners=[project(np.array([x,y,0.])) for x,y in [(-1.45,-1.35),(1.45,-1.35),(1.45,1.35),(-1.45,1.35)]]
  g.add(Polygon(*corners,stroke_color=PURPLE,stroke_width=1,stroke_opacity=.4*plane,fill_color=PURPLE,fill_opacity=.035*plane))
  for z in [-1,-.5,0,.5,1]:
   g.add(ln(project(np.array([z,-1.35,0.])),project(np.array([z,1.35,0.])),PURPLE,.8,.25*plane),ln(project(np.array([-1.45,z,0.])),project(np.array([1.45,z,0.])),PURPLE,.8,.25*plane))
 g.add(DashedLine(p(-U1),p(1.7*U1),color=BLUE,stroke_width=1,dash_length=.08).set_opacity(.4),arr(o,p(U1),BLUE,3),tx('u₁',*(p(U1)+pt(.2,-.2))[:2],size=24,color=BLUE))
 if u2:g.add(arr(o,p(U2),CYAN,3),tx('u₂',*(p(U2)+pt(-.3,.05))[:2],size=24,color=CYAN))
 g.add(arr(o,p(target),GOLD,3.7),tx('v',*(p(target)+pt(.22,.18))[:2],size=28,color=GOLD),arr(o,p(pred),PURPLE,4),Dot(o,radius=.05,color=INK))
 if np.linalg.norm(pred)>.01:g.add(tx('v̂',*(o+.55*(p(pred)-o)+DOWN*.3)[:2],size=25,color=PURPLE))
 if residual and np.linalg.norm(target-pred)>.01:
  start=p(pred);end=p(target);g.add(arr(start,end,GREEN,3),tx('e',*((start+end)/2+LEFT*.3)[:2],size=26,color=GREEN))
 return g,p,project,o

def data(t):
 q=blend(t,6.8,11);values=D-q*D.mean(axis=0);g=VGroup()
 for x,label,col in [(-3.8,'공부 시간 X₁',BLUE),(0,'수면 시간 X₂',CYAN),(3.8,'시험 점수 Y',GOLD)]:g.add(tx(label,x,2.65,28,col))
 for i,row in enumerate(values):
  y=1.65-i*.85;g.add(tx('ABCD'[i],-6,y,25,DIM))
  for x,v,col in zip([-3.8,0,3.8],row,[BLUE,CYAN,GOLD]):g.add(tx(f'{v:.2f}' if 0<q<1 else f'{v:g}',x,y,33,col))
 g.add(ln(pt(-6.5,2.15),pt(6.5,2.15),DIM,1,.5),tx('네 학생의 관측값' if q<.001 else '각 열의 평균 (2, 7, 2) 제거',0,-1.9,27,DIM),eq(r'\mathbf u_1,\mathbf u_2,\mathbf v\in\mathbf1^{\perp}\subset\mathbb R^4',0,-2.45,32,width=14).set_opacity(q))
 return g

def one_line(t):
 b=-.7+2*blend(t,12,18);g,p,pr,o=spatial(b*U1,plane=0,u2=False)
 g.add(tx('하나의 설명변수',3.8,2.3,28,BLUE),tx(f'β₁ = {b:.2f}',3.8,1.15,31,PURPLE),eq(r'L_1=\operatorname{span}(\mathbf u_1)',3.8,-.2,35,width=7),tx('실수배로 만드는 모든 예측',3.8,-1.5,26,DIM,width=7),tx('관측값 4개 → 중심화된 관측 공간의 차원 3',0,-2.6,24,DIM))
 return g

def combine(t):
 q=blend(t,19,30);b1=.75;b2=.65*blend(t,20,24);pred=b1*U1+b2*U2
 g,p,pr,o=spatial(pred,plane=q,u2=True)
 start=p(b1*U1);end=p(pred);g.add(arr(o,start,BLUE,3.5),arr(start,end,CYAN,3.5))
 # Parallel copies of the first direction fill the two-dimensional span.
 for a in [-.8,-.4,.4,.8]:
  h=VGroup(ln(p(-.8*U1+a*U2),p(1.15*U1+a*U2),PURPLE,1,.45));g.add(fade(h,q))
 g.add(tx('두 방향의 선형결합',3.8,2.3,29),tx(f'β₁ = {b1:.2f}   β₂ = {b2:.2f}',3.8,1.2,28,PURPLE,width=7),eq(r'\widehat{\mathbf v}=\beta_1\mathbf u_1+\beta_2\mathbf u_2',3.8,-.1,34,width=7),eq(r'L=\operatorname{span}(\mathbf u_1,\mathbf u_2)',3.8,-1.45,33,PURPLE,width=7),tx('선형독립인 두 방향 · 서로 직교할 필요는 없음',0,-2.6,24,DIM))
 return g

def prediction(t):
 pred=.5*U1+U2;g,p,pr,o=spatial(pred)
 g.add(eq(r'\widehat{\mathbf v}=0.5\mathbf u_1+1\mathbf u_2',3.8,2.2,34,PURPLE,width=7),eq(r'\widehat{\mathbf v}=(-1,1,1,-1)^T',3.8,.95,33,PURPLE,width=7),tx('평균 2를 더해 시험 점수 예측',3.8,-.25,25,DIM,width=7),eq(r'\widehat{\mathbf y}=(1,3,3,1)^T',3.8,-1.5,34,GOLD,width=7),tx('평면 위의 벡터 하나 = 네 학생의 예측 결과 하나',0,-2.6,24,DIM))
 return g

def closest(t):
 if t<41:q=blend(t,37,40);b=np.array([.8,-.2])*(1-q)+np.array([-.4,.8])*q
 else:q=blend(t,41,44.5);b=np.array([-.4,.8])*(1-q)+np.array([.25,.5])*q
 if t>=45:b=np.array([.25,.5])
 pred=b[0]*U1+b[1]*U2;err=V-pred;g,p,pr,o=spatial(pred,residual=True)
 g.add(tx('평면 위에서 실제 데이터와 가장 가까운 예측',0,2.7,27),tx(f'β₁ = {b[0]:.2f}    β₂ = {b[1]:.2f}',3.8,1.8,28,PURPLE,width=7),tx('오차 제곱합',3.8,.7,27),tx(f'{float(err@err):.3f}',3.8,-.2,45,GREEN),eq(r'\min_{\beta_1,\beta_2}\|\mathbf v-\beta_1\mathbf u_1-\beta_2\mathbf u_2\|^2',0,-2.4,35,width=14))
 if t>=45:g.add(eq(r'\widehat{\mathbf v}=\operatorname{proj}_L\mathbf v',3.8,-1.5,35,PURPLE,width=7))
 return g

def higher(t):
 g=VGroup()
 for x,k,label in [(-5,1,'직선'),(0,2,'평면'),(5,3,'3차원 부분공간')]:
  o=pt(x,.65)
  def p(c):a,b,z=c;return o+pt(1.25*a+.6*b,.5*b+1.25*z)
  if k==1:g.add(ln(p((-1.4,0,0)),p((1.4,0,0)),PURPLE,2),arr(o,p((1.1,0,0)),BLUE,3))
  elif k==2:
   g.add(Polygon(*[p(c) for c in [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)]],stroke_color=PURPLE,stroke_width=1,fill_color=PURPLE,fill_opacity=.035),arr(o,p((1,0,0)),BLUE,3),arr(o,p((0,1,0)),CYAN,3))
  else:
   for z in [-.65,.65]:g.add(Polygon(*[p((a,b,z)) for a,b in [(-.7,-.7),(.7,-.7),(.7,.7),(-.7,.7)]],stroke_color=PURPLE,stroke_width=1,fill_opacity=0))
   for a,b in [(-.7,-.7),(.7,-.7),(.7,.7),(-.7,.7)]:g.add(ln(p((a,b,-.65)),p((a,b,.65)),PURPLE,1))
   for c in [(1,0,0),(0,1,0),(0,0,1)]:g.add(arr(o,p(c),BLUE,3))
  g.add(tx(label,x,-1.1,27),eq(r'\dim L='+str(k),x,-1.9,31,PURPLE,width=4))
 g.add(eq(r'L=\operatorname{span}(\mathbf u_1,\ldots,\mathbf u_p),\quad\widehat{\mathbf v}=\operatorname{proj}_L\mathbf v',0,2.55,32,width=14),tx('예측 공간의 차원 = 선형독립인 방향의 개수',0,-2.65,24,DIM))
 return g

def nested(t):
 q1=blend(t,60,63);q2=blend(t,64,67.5);pred=(1-q2)*(q1*HS)+q2*H;err=V-pred
 g,p,pr,o=spatial(pred,plane=q2,u2=q2>.01,residual=True)
 g.add(tx('같은 학습 데이터에서 예측 공간 확장',0,2.7,27),tx('평균 모델 → 단순회귀 → 다중회귀',3.8,1.95,26,width=7),tx(f'현재 오차 제곱합  {float(err@err):.3f}',3.8,.85,29,GREEN,width=7),eq(r'L_0\subseteq L_1\subseteq L_2',3.8,-.35,35,width=7),eq(r'\mathrm{SSE}_2\le\mathrm{SSE}_1\le\mathrm{SSE}_0',3.8,-1.5,33,GREEN,width=7))
 for i,(v,c) in enumerate([(2,DIM),(1.5,BLUE),(1,PURPLE)]):
  y=-2.55+i*.25;g.add(Rectangle(width=v*3,height=.17,stroke_width=0,fill_color=c,fill_opacity=.85).move_to([-3+v*1.5,y,0]),tx(str(v),3.6,y,18,c),tx(['평균','단순회귀','다중회귀'][i],-4.2,y,18,c))
 return g

def question(t):
 g,p,pr,o=spatial(H,residual=True)
 g.add(tx('설명된 변동은 전체의 얼마인가?',3.8,2.05,30,width=7),eq(r'\mathbf v=\widehat{\mathbf v}+\mathbf e',3.8,.55,40,width=7),tx('오차의 크기에서 설명된 비율로',3.8,-1,26,PURPLE,width=7),tx('예측 성분과 남은 성분의 기하학적 관계',0,-2.6,24,DIM))
 return g

def orthogonal(t):
 q=blend(t,77.5,82);phi=-26.565+18*blend(t,80,89);g,p,pr,o=spatial(H,phi=phi,residual=False)
 start=(1-q)*H;end=start+E;g.add(arr(p(start),p(end),GREEN,3.7),tx('e',*((p(start)+p(end))/2+LEFT*.3)[:2],size=27,color=GREEN))
 if t>=80:
  rays=VGroup()
  for a in np.linspace(0,2*PI,9,endpoint=False):rays.add(ln(o,pr(np.array([np.cos(a),np.sin(a),0.])),PURPLE,1,.4))
  g.add(fade(rays,blend(t,80,83)))
 g.add(eq(r'\mathbf e=\mathbf v-\widehat{\mathbf v}',3.8,2.2,37,GREEN,width=7),eq(r'\mathbf e\cdot\mathbf u_1=0,\quad\mathbf e\cdot\mathbf u_2=0',3.8,.95,31,width=7).set_opacity(blend(t,80,82)),eq(r'\boxed{\mathbf e\perp L}',3.8,-.35,39,GREEN,width=7).set_opacity(blend(t,81,83)),eq(r'\mathbf v=\widehat{\mathbf v}+\mathbf e',3.8,-1.8,38,width=7).set_opacity(blend(t,84,86)),tx('평면의 모든 방향과 직교하는 잔차',0,-2.6,25,DIM))
 return g

def triangle(t):
 q=blend(t,92,95);r,up=camera();o=pt(-4.7,-1.5);s=2.2
 # Rotate the camera toward span(vhat,e), an orthonormal metric view.
 hdir=np.array([1/np.sqrt(2),1/np.sqrt(2),0.]);ez=np.array([0.,0,1])
 r=(1-q)*r+q*hdir;r/=np.linalg.norm(r);u=(1-q)*up+q*ez;u-=r*(u@r);u/=np.linalg.norm(u)
 def p(c):return o+s*pt(c@r,c@u)
 h=Q.T@H;e=Q.T@E;v=Q.T@V;g=VGroup(arr(o,p(v),GOLD,4),arr(o,p(h),PURPLE,4),arr(p(h),p(v),GREEN,3.5),Dot(o,radius=.05,color=INK))
 g.add(tx('v',*(p(v)+pt(.2,.18))[:2],size=28,color=GOLD),tx('v̂',*((o+p(h))/2+DOWN*.3)[:2],size=27,color=PURPLE),tx('e',*((p(h)+p(v))/2+RIGHT*.3)[:2],size=28,color=GREEN))
 if q>.99:g.add(ln(p(h)+LEFT*.17,p(h)+pt(-.17,.17),INK,1.5),ln(p(h)+pt(-.17,.17),p(h)+UP*.17,INK,1.5))
 g.add(tx('직각삼각형의 정면으로',3.8,2.3,29),eq(r'\widehat{\mathbf v}\perp\mathbf e',3.8,1.1,39,GREEN,width=7),eq(r'\|\mathbf v\|^2=\|\widehat{\mathbf v}\|^2+\|\mathbf e\|^2',3.8,-.35,36,width=7).set_opacity(blend(t,94,96)),eq(r'2=1+1',3.8,-1.7,43,width=7).set_opacity(blend(t,96,97)))
 return g

def squares(t):
 o=pt(-4.5,-.65);a=1.35;foot=o+RIGHT*a;end=foot+UP*a;g=VGroup()
 g.add(Square(side_length=np.sqrt(2)*a,stroke_color=GOLD,stroke_width=1.4,fill_color=GOLD,fill_opacity=.07).rotate(PI/4).move_to(o+UP*a),Square(side_length=a,stroke_color=PURPLE,stroke_width=1.4,fill_color=PURPLE,fill_opacity=.08).move_to(o+pt(a/2,-a/2)),Square(side_length=a,stroke_color=GREEN,stroke_width=1.4,fill_color=GREEN,fill_opacity=.08).move_to(foot+pt(a/2,a/2)))
 g.add(ln(o,end,GOLD,3),ln(o,foot,PURPLE,3),ln(foot,end,GREEN,3),tx('2',-4.5,.7,39,GOLD),tx('1',*(o+pt(a/2,-a/2))[:2],size=35,color=PURPLE),tx('1',*(foot+pt(a/2,a/2))[:2],size=35,color=GREEN),tx('피타고라스 정리',3.8,2.15,30),eq(r'\|\mathbf v\|^2=\|\widehat{\mathbf v}\|^2+\|\mathbf e\|^2',3.8,.65,36,width=7),eq(r'2=1+1',3.8,-.8,45,GREEN,width=7),tx('길이를 제곱한 값 = 정사각형의 넓이',0,-2.6,25,DIM))
 return g

def variation(t):
 g=VGroup(eq(r'\|\mathbf v\|^2=\sum_i(y_i-\bar y)^2',0,2.65,35,width=14))
 for x,side,c,label,n in [(-4.6,2.8,GOLD,'전체 변동',2),(1.5,1.4*np.sqrt(2),PURPLE,'설명된 변동',1),(5,1.4*np.sqrt(2),GREEN,'잔차 변동',1)]:
  g.add(Square(side_length=side,stroke_color=c,stroke_width=1.2,fill_color=c,fill_opacity=.07).move_to([x,.25,0]),tx(label,x,.65,25,c),tx(str(n),x,-.1,40,c))
 g.add(tx('→',-1.4,.2,37,DIM),eq(r'\underbrace{\|\mathbf v\|^2}_{\mathrm{SST}}=\underbrace{\|\widehat{\mathbf v}\|^2}_{\mathrm{SSR}}+\underbrace{\|\mathbf e\|^2}_{\mathrm{SSE}}',0,-2.15,35,width=14))
 return g

def r2(t):
 g=VGroup(tx('전체 변동 2',-4.2,2.7,26,GOLD),tx('설명된 변동 1',4.2,2.7,26,PURPLE))
 for x,c,lab in [(-2.8,PURPLE,'50%'),(2.8,GREEN,'50%')]:g.add(Rectangle(width=5.6,height=.4,stroke_width=0,fill_color=c,fill_opacity=.85).move_to([x,1.9,0]),tx(lab,x,1.9,23))
 g.add(eq(r'R^2=\frac{\mathrm{SSR}}{\mathrm{SST}}=\frac{\|\widehat{\mathbf v}\|^2}{\|\mathbf v\|^2}=\frac12=0.5',0,.45,42,PURPLE,width=14),eq(r'R^2=1-\frac{\mathrm{SSE}}{\mathrm{SST}}',0,-1.25,39,GREEN,width=14).set_opacity(blend(t,122,124)),tx('결정계수 · Coefficient of Determination',0,-2.3,27,PURPLE).set_opacity(blend(t,122,124)))
 return g

def endpoints(t):
 if t<132:angle=45*(1-blend(t,128,131))
 elif t<137:angle=90*blend(t,133,136)
 else:angle=90-45*blend(t,137,139)
 a=np.deg2rad(angle);target=np.sqrt(2)*(np.cos(a)*H+np.sin(a)*E);pred=np.sqrt(2)*np.cos(a)*H;value=np.cos(a)**2
 g,p,pr,o=spatial(pred,target,residual=True)
 g.add(tx('예측 공간과 실제 벡터 길이 고정',0,2.7,27),tx('결정계수 R²',3.8,1.8,29),tx(f'{value:.3f}',3.8,.75,49,PURPLE),tx('완전한 설명' if value>.999 else '평균 모델과 같은 설명' if value<.001 else f'설명된 비율 {100*value:.1f}%',3.8,-.45,28,width=7),tx('절편 포함 · 같은 학습 데이터 · SST > 0',0,-2.6,24,DIM))
 return g

def single_picture(theta=60,origin=(-3.9,-.8),scale=1.5,length=np.sqrt(2)):
 o=pt(*origin);a=np.deg2rad(theta);axis_length=scale*length;end=o+scale*length*pt(np.cos(a),np.sin(a));foot=pt(end[0],o[1]);g=VGroup(DashedLine(o+LEFT*2.6,o+RIGHT*2.6,color=DIM,stroke_width=1,dash_length=.08),arr(o,o+RIGHT*axis_length,BLUE,3),arr(o,end,GOLD,4),arr(o,foot,PURPLE,4),arr(foot,end,GREEN,3),Dot(o,radius=.05,color=INK))
 g.add(Arc(radius=.5,angle=a,arc_center=o,color=INK,stroke_width=1.8),tx(f'{theta:.0f}°',*(o+pt(.75,.35))[:2],size=24),tx('u',*(o+pt(axis_length+.2,.2))[:2],size=25,color=BLUE),tx('v',*(end+pt(.2,.2))[:2],size=28,color=GOLD),tx('v̂',*((o+foot)/2+DOWN*.35)[:2],size=26,color=PURPLE),tx('e',*((foot+end)/2+RIGHT*.25)[:2],size=26,color=GREEN))
 return g,o,end,foot

def return_single(t):
 g,p,pr,o=spatial(H,origin=(-4.5,.05),scale=1.05,residual=True)
 h,oo,end,foot=single_picture(60,origin=(2,-1.1),scale=1.45)
 g.add(h,tx('두 설명변수: 평면 정사영',-4.2,2.7,25),tx('한 설명변수: 직선 정사영',3.8,2.7,25),eq(r'R^2=0.5',-4.2,-2.1,36,PURPLE,width=6),eq(r'R^2=0.25',3.8,-2.1,36,PURPLE,width=6),tx('같은 실제 데이터 · 서로 다른 예측 공간',0,-2.65,23,DIM))
 return g

def length(t):
 if t<152:theta=60+60*blend(t,147,151)
 else:theta=120-60*blend(t,153,158)
 g,o,end,foot=single_picture(theta)
 length_value=np.sqrt(2)*abs(np.cos(np.deg2rad(theta)))
 g.add(eq(r'\|\widehat{\mathbf v}\|=\|\mathbf v\|\,|\cos\theta|',3.8,2.1,39,PURPLE,width=7),tx('예측 길이는 항상 0 이상',3.8,.8,28),tx(f'예측 벡터의 길이  {length_value:.3f}',3.8,-.45,29,PURPLE,width=7),tx('음의 상관에서도 길이는 코사인의 절댓값',0,-2.6,24,DIM))
 return g

def cosine_identity(t):
 g=VGroup(eq(r'R^2=\frac{\|\widehat{\mathbf v}\|^2}{\|\mathbf v\|^2}',0,2.35,43,PURPLE,width=14),eq(r'=\frac{(\|\mathbf v\|\,|\cos\theta|)^2}{\|\mathbf v\|^2}',0,.9,43,width=14),eq(r'=\cos^2\theta',0,-.5,44,PURPLE,width=14))
 g.add(eq(r'r=\cos\theta\quad\Longrightarrow\quad\boxed{R^2=r^2}',0,-1.9,43,GREEN,width=14).set_opacity(blend(t,166,170)),tx('한 설명변수 · 절편 포함 · 두 변수 모두 변동이 있는 경우',0,-2.65,23,DIM))
 return g

def relationship(t):
 if t<178:theta=60+90*blend(t,171,177)
 else:theta=150-90*blend(t,180,185)
 a=np.deg2rad(theta);r=np.cos(a);g,o,end,foot=single_picture(theta,origin=(-4.6,.3),scale=.95,length=1)
 g.add(Circle(radius=.95,color=DIM,stroke_width=1).move_to(o),tx(f'r = {r:.3f}',2.1,2.65,29,BLUE),tx(f'R² = {r*r:.3f}',5.3,2.65,29,PURPLE))
 origin=pt(.4,.25);sx=6.5/180;sy=1.65
 g.add(ln(origin+LEFT*.2,origin+RIGHT*6.8,DIM,1),ln(origin+DOWN*1.9,origin+UP*1.9,DIM,1))
 for fn,col in [(lambda z:np.cos(z),BLUE),(lambda z:np.cos(z)**2,PURPLE)]:
  curve=VMobject(color=col,stroke_width=2.5);curve.set_points_as_corners([origin+pt(x*sx,sy*fn(np.deg2rad(x))) for x in np.linspace(0,180,91)]);g.add(curve,Dot(origin+pt(theta*sx,sy*fn(a)),radius=.055,color=col))
 for x in [0,90,180]:g.add(tx(f'{x}°',*(origin+pt(x*sx,-2.1))[:2],size=20))
 g.add(eq(r'r=\cos\theta,\quad R^2=\cos^2\theta',0,-2.4,34,width=14),tx('방향의 부호',-4.6,-1.4,24,BLUE),tx('설명된 변동의 비율',-4.6,-2.05,24,PURPLE))
 return g

CLOUD=np.array([[-1.,-1],[0,1],[1,0]])
def choose(t):
 g,o,end,foot=single_picture(60,origin=(-4.9,-.55),scale=.95)
 g.add(tx('주어진 설명변수의 공간',-4.2,2.65,27),tx('고정',-4.2,-1.9,26,BLUE))
 origin=pt(3.7,.35);s=1.5;angle=10+25*blend(t,195,196);w=np.array([np.cos(angle*DEGREES),np.sin(angle*DEGREES)])
 def p(v):return origin+s*pt(*v)
 g.add(ln(p(np.array([-1.7,0.])),p(np.array([1.7,0.])),DIM,1,.5),ln(p(np.array([0.,-1.4])),p(np.array([0.,1.4])),DIM,1,.5),ln(p(-1.7*w),p(1.7*w),PURPLE,2.5))
 for c in CLOUD:
  pr=(c@w)*w;g.add(Dot(p(c),radius=.07,color=BLUE),Dot(p(pr),radius=.045,color=PURPLE),DashedLine(p(c),p(pr),color=GREEN,stroke_width=1.2,dash_length=.08))
 g.add(tx('데이터에 맞춰 선택하는 공간',3.8,2.65,27),tx('어떤 방향을 선택할까?',3.8,-1.9,28,PURPLE),tx('주어진 공간에서 선택하는 공간으로',0,-2.65,24,DIM))
 return g

STAGES=[(0,data),(12,one_line),(19,combine),(31,prediction),(37,closest),(49,higher),(59,nested),(69,question),(76,orthogonal),(92,triangle),(97,squares),(104,variation),(118,r2),(128,endpoints),(139,return_single),(147,length),(158,cosine_identity),(171,relationship),(186,choose)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  a=blend(t,start,start+.5);return VGroup(fade(STAGES[i-1][1](start-1e-5),1-a),fade(fn(t),a))
 return fn(t)

CAP_LINES={10:'여기서 새로운 방향의 설명변수가 추가될수록 모델이 표현할 수 있는 공간은 넓어지고,\n학습에 사용한 데이터에 대한 오차 제곱합은 감소하거나 그대로 유지됩니다.',21:'절편을 포함한 최소제곱 회귀에서는 모델이 학습 데이터의 변동을 완전히 설명할 때 결정계수가 1이 되고,\n평균만을 사용하는 것보다 더 많은 변동을 설명하지 못할 때는 0이 됩니다.',24:'실제 데이터 벡터와 설명변수 벡터 사이의 각도를 세타라고 하면, 정사영된 예측 벡터의 길이는\n실제 데이터 벡터의 길이에 코사인 세타의 절댓값을 곱한 것과 동일합니다.'}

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
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 7',0,4.15,15,DIM).set_z_index(30);title=tx(row['title'],0,3.58,29).set_z_index(30)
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
class Shot27(ChapterScene):shot=26
class Shot28(ChapterScene):shot=27
class Shot29(ChapterScene):shot=28
class Shot30(ChapterScene):shot=29
class Shot31(ChapterScene):shot=30
