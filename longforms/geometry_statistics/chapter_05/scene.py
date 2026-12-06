"""Correlation: unit vectors, nonlinear counterexample, and the n=2 centered line."""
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
config.frame_rate=30;config.background_color='#0B101A';config.tex_dir=str(ROOT/'media/geometry_statistics_05/Tex')
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
RED='#F08080';U=np.array([-1.,0,1]);V=np.array([-1.,1,0]);Q2=U/np.sqrt(2);Q3=np.array([1.,-2,1])/np.sqrt(6);Q1=np.ones(3)/np.sqrt(3)
def pt(x,y):return np.array([x,y,0.])
def planar(v):return np.array([v@Q2,-v@Q3,0.])
def unit_picture(theta=60,origin=(-3.6,.3),radius=1.9):
 o=pt(*origin);a=np.deg2rad(theta);end=o+radius*pt(np.cos(a),np.sin(a));foot=pt(end[0],o[1]);g=VGroup(Circle(radius=radius,color=DIM,stroke_width=1.2).move_to(o),ln(o+LEFT*(radius+.3),o+RIGHT*(radius+.4),DIM,1,.65),ln(o+DOWN*(radius+.25),o+UP*(radius+.25),DIM,1,.65))
 # Offset coincident arrows by a few pixels so the two colors remain visible.
 g.add(arr(o,o+RIGHT*radius,BLUE,5),arr(o,end,GOLD,2.8),Dot(o,radius=.05,color=INK),tx('û',*(o+RIGHT*(radius+.27)+DOWN*.18)[:2],size=25,color=BLUE),tx('v̂',*(end+pt(.22,.16))[:2],size=25,color=GOLD))
 if theta>.01:g.add(Arc(radius=.48,angle=a,arc_center=o,color=GREEN,stroke_width=2))
 if abs(end[1]-o[1])>.01:g.add(DashedLine(end,foot,color=DIM,stroke_width=1.2,dash_length=.08))
 if np.linalg.norm(foot-o)>.01:g.add(ln(o,foot,GREEN,5,.8))
 g.add(tx(f'{theta:.0f}°',*(o+pt(.72,.35))[:2],size=23,color=GREEN))
 return g,o,end

def normalize(t):
 q=blend(t,2,9);o=pt(-3.8,-1.15);scale=1.45
 u=U*((1-q)+q/np.linalg.norm(U));v=2*V*((1-q)+q/np.linalg.norm(2*V));g=VGroup()
 for i in np.arange(-1.5,2.51,.5):g.add(ln(o+pt(i*scale,-1.1),o+pt(i*scale,3.9),DIM,.7,.16))
 g.add(ln(o+LEFT*2.3,o+RIGHT*3.3,DIM,1,.5),ln(o+DOWN*1.1,o+UP*3.9,DIM,1,.5),DashedVMobject(Circle(radius=scale,color=GREEN,stroke_width=1.4).move_to(o),num_dashes=40))
 for original,col in [(U,BLUE),(2*V,GOLD)]:g.add(DashedLine(o,o+scale*planar(original),color=col,stroke_width=1,dash_length=.1).set_opacity(.35))
 g.add(arr(o,o+scale*planar(u),BLUE,4),arr(o,o+scale*planar(v),GOLD,4),Dot(o,radius=.05,color=INK),tx('û' if q>.999 else 'u',*(o+scale*planar(u)+pt(.25,-.18))[:2],size=27,color=BLUE),tx('v̂' if q>.999 else '2v',*(o+scale*planar(v)+pt(.25,.15))[:2],size=27,color=GOLD),Arc(radius=.55,angle=PI/3,arc_center=o,color=GREEN,stroke_width=2),tx('60°',*(o+pt(.78,.35))[:2],size=23,color=GREEN))
 g.add(eq(r'\widehat{\mathbf u}=\frac{\mathbf u}{\|\mathbf u\|}',3.7,2.15,43,BLUE,width=6),eq(r'\widehat{\mathbf v}=\frac{2\mathbf v}{\|2\mathbf v\|}',3.7,.75,43,GOLD,width=6),tx(f'첫 번째 길이  {np.linalg.norm(u):.3f}',3.7,-.6,28,BLUE),tx(f'두 번째 길이  {np.linalg.norm(v):.3f}',3.7,-1.45,28,GOLD),tx('조건: 두 편차 벡터 모두 영벡터가 아님',0,-2.6,23,DIM))
 return g

def dot_unit(t):
 g,o,end=unit_picture()
 g.add(eq(r'\widehat{\mathbf u}\cdot\widehat{\mathbf v}',3.7,2.2,43,width=7),eq(r'=\|\widehat{\mathbf u}\|\,\|\widehat{\mathbf v}\|\cos\theta',3.7,.85,40,width=7).set_opacity(blend(t,14,16)))
 g.add(eq(r'=1\times1\times\cos\theta',3.7,-.45,39,GREEN,width=7).set_opacity(blend(t,20,22)),eq(r'\boxed{\widehat{\mathbf u}\cdot\widehat{\mathbf v}=\cos\theta}',3.7,-1.9,39,GREEN,width=7).set_opacity(blend(t,22,24)),tx('단위벡터의 내적 = 방향 관계',0,-2.65,24,DIM))
 return g

def derive(t):
 g=VGroup(eq(r'\widehat{\mathbf u}\cdot\widehat{\mathbf v}=\frac{\mathbf u\cdot\mathbf v}{\|\mathbf u\|\,\|\mathbf v\|}',0,2.45,41,width=14))
 g.add(eq(r's_x=\frac{\|\mathbf u\|}{\sqrt{n-1}},\quad s_y=\frac{\|\mathbf v\|}{\sqrt{n-1}}',-3.6,1.05,34,BLUE,width=7).set_opacity(blend(t,27.5,29)),eq(r's_{xy}=\frac{\mathbf u\cdot\mathbf v}{n-1}',4,1.05,37,GOLD,width=6).set_opacity(blend(t,29,30)))
 g.add(eq(r'\frac{s_{xy}}{s_xs_y}=\frac{(\mathbf u\cdot\mathbf v)/(n-1)}{\|\mathbf u\|\,\|\mathbf v\|/(n-1)}',0,-.2,41,width=13).set_opacity(blend(t,30,32)),eq(r'\boxed{r=\frac{s_{xy}}{s_xs_y}=\frac{\mathbf u\cdot\mathbf v}{\|\mathbf u\|\,\|\mathbf v\|}=\cos\theta}',0,-1.6,42,GREEN,width=14).set_opacity(blend(t,34,37)))
 if t>=38:g.add(tx('피어슨 상관계수 · Pearson Correlation Coefficient',0,-2.65,25,GREEN).set_opacity(blend(t,38,39)))
 else:g.add(tx('공통 분모 n−1이 약분됩니다',0,-2.65,23,DIM).set_opacity(blend(t,32,33)))
 return g

def extremes(t):
 if t<44:theta=60*(1-blend(t,41,42.5))
 elif t<48:theta=180*blend(t,44,46)
 else:theta=180-90*blend(t,48,49.3)
 g,o,e=unit_picture(theta)
 r=np.cos(np.deg2rad(theta));col=GREEN if r>1e-6 else RED if r< -1e-6 else INK
 g.add(tx('피어슨 상관계수',3.8,2.1,28),tx(f'{r:.3f}',3.8,1,53,col),eq(r'r=\cos\theta',3.8,-.25,42,width=7),tx('같은 방향' if abs(theta)<.01 else '반대 방향' if abs(theta-180)<.01 else '직교' if abs(theta-90)<.01 else '길이 1 · 방향만 변화',3.8,-1.5,29,col),tx('두 편차 벡터의 길이는 모두 1',0,-2.65,24,DIM))
 return g

def cosine(t):
 theta=180*blend(t,51,57);r=np.cos(np.deg2rad(theta));g,o,e=unit_picture(theta,(-4.5,.4),1.35)
 origin=pt(-.6,.4);sx=6.6/180;sy=1.65
 g.add(ln(origin+LEFT*.2,origin+RIGHT*7.1,DIM,1),ln(origin+DOWN*2,origin+UP*2,DIM,1))
 curve=VMobject(color=GREEN,stroke_width=3);curve.set_points_as_corners([origin+pt(x*sx,np.cos(np.deg2rad(x))*sy) for x in np.linspace(0,180,101)]);g.add(curve)
 dot=origin+pt(theta*sx,r*sy);g.add(Dot(dot,radius=.075,color=GOLD),DashedLine(dot,origin+RIGHT*(theta*sx),color=GOLD,stroke_width=1.1,dash_length=.08))
 for a in [0,90,180]:g.add(tx(f'{a}°',*(origin+pt(a*sx,-2.1))[:2],size=22))
 for y in [-1,0,1]:g.add(tx(str(y),*(origin+pt(-.4,y*sy))[:2],size=21))
 g.add(tx('단위원',-4.5,-1.5,25),eq(r'r=\cos\theta',3,2.65,37,GREEN,width=7),eq(r'0\le\theta\le\pi\quad\Longrightarrow\quad\boxed{-1\le r\le1}',0,-2.65,36,width=14))
 return g

def nonlinear(t):
 g=VGroup(tx('비선형 관계 예시',0,2.85,25,GOLD));o=pt(-4.3,1.1);rad=1.05
 g.add(Circle(radius=rad,color=DIM,stroke_width=1).move_to(o),arr(o,o+RIGHT*rad,BLUE,3.5),arr(o,o+DOWN*rad,GOLD,3.5),ln(o+RIGHT*.18,o+pt(.18,-.18),INK,1.5),ln(o+pt(.18,-.18),o+DOWN*.18,INK,1.5),tx('직교하는 편차 벡터',-4.2,-.35,24),eq(r'\mathbf u=(-1,0,1)^T',-4.2,-1.1,30,BLUE,width=6),eq(r'\mathbf v=(\frac13,-\frac23,\frac13)^T',-4.2,-1.9,30,GOLD,width=6),eq(r'\mathbf u\cdot\mathbf v=0,\quad r=0',-4.2,-2.55,29,GREEN,width=6))
 if t<62:
  a=blend(t,59,60.5);g.add(eq(r'\mathbf x=(1,2,3)^T',3.7,1.7,35,BLUE,width=7).set_opacity(a),eq(r'\mathbf y=(1,0,1)^T',3.7,.5,35,GOLD,width=7).set_opacity(a),tx('관측값을 순서쌍으로 복원',3.7,-1,25,DIM).set_opacity(a))
 else:
  a=blend(t,62,64);h=VGroup();origin=pt(.8,-1.25)
  def p(x,y):return origin+pt(1.55*x,1.9*y)
  h.add(ln(origin,p(3.65,0),DIM,1.3),ln(origin,p(0,1.8),DIM,1.3),tx('X',6.7,-1.5,24,BLUE),tx('Y',.55,2.35,24,GOLD))
  for i,(x,y) in enumerate([(1,1),(2,0),(3,1)]):
   h.add(Dot(p(x,y),radius=.085,color=BLUE),tx('ABC'[i],*(p(x,y)+pt(.22,.15))[:2],size=21),tx(str(x),*(p(x,0)+DOWN*.3)[:2],size=21))
  curve=VMobject(color=GREEN,stroke_width=2.2);curve.set_points_as_corners([p(x,(x-2)**2) for x in np.linspace(.8,3.2,70)]);h.add(curve,eq(r'y=(x-2)^2',3.8,2.25,34,GREEN,width=6),tx('변수 공간: 관측 대상별 산점도',3.8,-2.55,22,DIM,width=7));g.add(fade(h,a))
 return g

def choose_two(t):
 q=blend(t,74,76);g=VGroup(tx('기존 시험 데이터',-3.8,2.7,26),tx('A와 C의 두 관측값',3.8,2.7,26,GREEN))
 g.add(tx('X       Y',-3.4,2,27,DIM),tx('X′      Y′',3.8,2,27,DIM))
 for i,(x,y) in enumerate([(1,1),(2,3),(3,2)]):
  row=VGroup(tx('ABC'[i],-5.5,1.1-i*1.1,24,DIM),tx(str(x),-4,1.1-i*1.1,33,BLUE),tx(str(y),-2.8,1.1-i*1.1,33,GOLD));g.add(fade(row,1-q if i==1 else 1))
  if i!=1:
   yy=1.1-(i//2)*1.1;g.add(tx('ABC'[i],2,yy,24,DIM).set_opacity(q),tx(str(x),3.4,yy,33,BLUE).set_opacity(q),tx(str(y),4.6,yy,33,GOLD).set_opacity(q))
 g.add(arr(pt(-.7,.2),pt(1.1,.2),DIM,2),eq(r'\mathbf x,\mathbf y\in\mathbb R^3',-3.8,-1.7,36,width=7),eq(r'\mathbf x^{\prime},\mathbf y^{\prime}\in\mathbb R^2',3.8,-1.7,36,GREEN,width=7).set_opacity(q),tx('성분 하나 = 관측값 하나',0,-2.6,24,DIM))
 return g

def center_two(t):
 q=blend(t,81,84);rotation=-3*PI/4*blend(t,85,88);o=pt(-3.8,-.45);scale=.83
 def p(v):
  x,y=v;return o+scale*pt(x*np.cos(rotation)-y*np.sin(rotation),x*np.sin(rotation)+y*np.cos(rotation))
 g=VGroup()
 for i in [-2,-1,1,2]:
  g.add(ln(p((i,-2.6)),p((i,3.7)),DIM,.6,.18),ln(p((-2.6,i)),p((2.6,i)),DIM,.6,.18))
 # Axis grid fades when the camera aligns to the centered line.
 g=fade(g,1-blend(t,85,87))
 axes=VGroup(ln(p((-2.6,0)),p((3.2,0)),DIM,1,.6),ln(p((0,-2.6)),p((0,3.7)),DIM,1,.6),tx('학생 A',*(p((3.2,0))+DOWN*.22)[:2],size=21,color=DIM),tx('학생 C',*(p((0,3.7))+UP*.15)[:2],size=21,color=DIM));g.add(fade(axes,1-blend(t,85,87)))
 if t>=80:
  mean=VGroup(DashedLine(p((-2.5,-2.5)),p((2.8,2.8)),color=DIM,stroke_width=1.5,dash_length=.1));g.add(fade(mean,blend(t,80,81)*(1-blend(t,85,87))))
 u=np.array([1.,3])-q*2;v=np.array([1.,2])-q*1.5
 g.add(arr(o,p(u),BLUE,5),arr(o,p(v),GOLD,2.8),Dot(o,radius=.045,color=INK))
 if q>.001:
  for raw,c in [(np.array([1.,3]),BLUE),(np.array([1.,2]),GOLD)]:g.add(DashedLine(p(raw),p(raw-q*raw.mean()),color=c,stroke_width=1,dash_length=.08).set_opacity(.3*(1-blend(t,85,87))))
 line=VGroup(ln(p((-2.5,2.5)),p((2.5,-2.5)),GREEN,1.8,.75));g.add(fade(line,blend(t,83,84.5)))
 # Draw arrows again over the centered line.
 g.add(arr(o,p(u),BLUE,5),arr(o,p(v),GOLD,2.8),tx('u′' if q>.999 else 'x′',*(p(u)+pt(.2,.2))[:2],size=25,color=BLUE),tx('v′' if q>.999 else 'y′',*(p(v)+pt(.2,-.25))[:2],size=25,color=GOLD))
 g.add(tx('관측 공간 R²',3.8,2.5,28),tx(f'첫 번째 벡터  ({u[0]:.2f}, {u[1]:.2f})',3.8,1.25,27,BLUE,width=7),tx(f'두 번째 벡터  ({v[0]:.2f}, {v[1]:.2f})',3.8,.25,27,GOLD,width=7),eq(r'u_1+u_2=0',3.8,-1,37,GREEN,width=7).set_opacity(blend(t,83,84)),eq(r'\dim(\mathbf1^{\perp})=2-1=1',3.8,-2.15,37,GREEN,width=7).set_opacity(blend(t,84,85)),tx('평균 방향과 직교하는 하나의 직선',-3.8,-2.6,23,DIM,width=7).set_opacity(blend(t,84,85)))
 return g

def two_directions(t):
 g=VGroup()
 for sign,x in [(1,-3.8),(-1,3.8)]:
  o=pt(x,.8);g.add(ln(o+LEFT*2.5,o+RIGHT*2.5,GREEN,1.4,.65),arr(o,o+RIGHT*1.8,BLUE,5),arr(o,o+RIGHT*(sign*.95),GOLD,2.8),Dot(o,radius=.05,color=INK),tx('같은 방향' if sign==1 else '반대 방향',x,2.7,27),tx('0°' if sign==1 else '180°',x,1.85,31,GREEN if sign==1 else RED),eq(r'r=+1' if sign==1 else r'r=-1',x,-.25,40,GREEN if sign==1 else RED,width=6))
  g.add(eq(r'\mathbf u^{\prime}=(-1,1)^T',x,-1.25,30,BLUE,width=7),eq(r'\mathbf v^{\prime}=(-\frac12,\frac12)^T' if sign==1 else r'\mathbf v^{\prime\prime}=(\frac12,-\frac12)^T',x,-2.05,30,GOLD,width=7))
 g.add(tx('관측값 2개 · 두 변수 모두 변동이 있을 때',0,-2.7,23,DIM))
 return g

def dimensions(t):
 a=blend(t,102,105)*48*DEGREES;r=np.cos(a)*Q2+np.sin(a)*Q1;up=-Q3;o=pt(-3.8,.4);scale=1.35
 def p(v):return o+scale*pt(v@r,v@up)
 g=VGroup()
 for z in np.arange(-1.5,1.51,.5):
  g.add(ln(p(z*Q2-1.3*Q3),p(z*Q2+1.3*Q3),GREEN,.8,.25),ln(p(z*Q3-1.8*Q2),p(z*Q3+1.8*Q2),GREEN,.8,.25))
 for i in range(3):
  e=np.eye(3)[i];g.add(ln(p(-1.6*e),p(1.9*e),DIM,1,.55),tx(f'x{i+1}',*(p(1.9*e)+DOWN*.25)[:2],size=19,color=DIM))
 g.add(arr(o,p(U),BLUE,4),arr(o,p(V),GOLD,3),tx('관측값 3개 → 편차 평면',-3.8,2.8,27),eq(r'\dim(\mathbf1^{\perp})=3-1=2',-3.8,-2.2,34,GREEN,width=7))
 center=pt(3.8,.3);rad=1.5;g.add(Circle(radius=rad,color=DIM,stroke_width=1).move_to(center),ln(center+LEFT*2.4,center+RIGHT*2.4,GREEN,2),Dot(center+LEFT*rad,radius=.075,color=GOLD),Dot(center+RIGHT*rad,radius=.075,color=BLUE),tx('관측값 2개 → 편차 직선',3.8,2.8,27),eq(r'\theta\in\{0,\pi\}\ \Longrightarrow\ r\in\{-1,1\}',3.8,-2.2,33,GREEN,width=7))
 for deg in [45,90,135]:
  c=center+rad*pt(np.cos(deg*DEGREES),np.sin(deg*DEGREES));g.add(ln(c+pt(-.1,-.1),c+pt(.1,.1),RED,2),ln(c+pt(-.1,.1),c+pt(.1,-.1),RED,2))
 g.add(tx('공간의 차원이 가능한 방향을 제한합니다',0,-2.7,24,DIM))
 return g

def predict(t):
 g=VGroup();h,o,e=unit_picture(60,(-4.4,.8),1.25);g.add(h,tx('관계 측정',-4.4,2.7,26),eq(r'r=0.5',-4.4,-1.1,36,GREEN,width=6))
 if t<113:
  g.add(eq(r'D=\begin{pmatrix}1&1\\2&3\\3&2\end{pmatrix}',3.4,.6,42,width=6),tx('관측 대상별 순서쌍으로',3.4,-1.35,25,DIM))
 else:
  origin=pt(.3,-1.6)
  def p(x,y):return origin+pt(x*1.65,y*1.05)
  g.add(ln(origin,p(3.8,0),DIM,1.2),ln(origin,p(0,3.7),DIM,1.2),tx('X',6.8,-1.7,23,BLUE),tx('Y',.1,2.5,23,GOLD))
  for x,y in [(1,1),(2,3),(3,2)]:g.add(Dot(p(x,y),radius=.085,color=BLUE))
  a=blend(t,114,115.5);g.add(ln(p(.45,.65+.6*.45),p(3.5,.65+.6*3.5),GOLD,3,a),tx('예측 후보 직선',3.8,2.65,27,GOLD).set_opacity(a),eq(r'\widehat y=a+bx',3.8,-2.45,34,width=7).set_opacity(a))
 g.add(tx('관계의 측정에서 값의 예측으로',-4.4,-2.6,23,DIM,width=6))
 return g

STAGES=[(0,normalize),(11,dot_unit),(27,derive),(41,extremes),(51,cosine),(58,nonlinear),(70,choose_two),(78,center_two),(89,two_directions),(102,dimensions),(109,predict)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  a=blend(t,start,start+.5);return VGroup(fade(STAGES[i-1][1](start-1e-5),1-a),fade(fn(t),a))
 return fn(t)

CAP_LINES={3:'일반적으로 두 벡터 사이의 내적은 각각의 벡터의 길이와\n두 벡터가 이루는 각도의 코사인값을 곱한 것으로 표현할 수 있습니다.',5:'앞서 분산과 공분산을 벡터의 내적으로 표현했던 관계를 이용하면, 이 계산은 공분산을\n각각의 변수의 표준편차의 곱으로 나누는 것과 동일하다는 사실을 확인할 수 있습니다.',14:'두 개의 성분을 가지는 벡터에서 평균을 제거하면,\n해당 벡터가 존재할 수 있는 공간의 차원은 하나로 감소합니다.',19:'이제 두 변수 사이의 관계를 측정하는 것에서 나아가, 이러한 관계를 이용하여\n하나의 변수로 다른 변수의 값을 예측해 보겠습니다.'}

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
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 5',0,4.15,15,DIM).set_z_index(30);title=tx(row['title'],0,3.58,29).set_z_index(30)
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
