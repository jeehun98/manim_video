"""Mean as nearest constant vector, then exact orthogonal decomposition."""
import sys,os,json,math,textwrap
from pathlib import Path
from functools import lru_cache
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from longforms.geometry_statistics.chapter_00.scene import tx,ln,arr,blend,INK,BLUE,GOLD,GREEN,DIM
from longforms.geometry_statistics.chapter_01.scene import fade,box,bracket,camera as previous_camera,mix
config.frame_width=16;config.frame_height=9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0B101A'
config.tex_dir=str(ROOT/'media/geometry_statistics_02/Tex')
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
X=np.array([1.,2.,3.]);ONES=np.ones(3);MEAN=X.mean()*ONES;U=X-MEAN
E1=ONES/np.linalg.norm(ONES);E2=U/np.linalg.norm(U);NORMAL=np.cross(E1,E2)
EXAMPLES=np.array([[1,2,3],[3,1,2],[-2,1,4],[4,0,2]],dtype=float)
@lru_cache(maxsize=90)
def tex_template(s,size,color):return MathTex(s,font_size=size,color=color)
def eq(s,x=0,y=0,size=35,color=INK,width=14):
 m=tex_template(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def point(a):return np.array([a[0],a[1],0.])
def camera(t):
 if t<=19:return previous_camera(83)
 r0,u0=previous_camera(83)
 if t<46:
  a=50*DEGREES*blend(t,19,35)
  rot=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
  return rot@r0,rot@u0
 if t<101:
  q=blend(t,46,49)
  r1,u1=camera(45.999)
  r=mix(r1,E1,q);r/=np.linalg.norm(r)
  u=mix(u1,E2,q);u-=r*(u@r);u/=np.linalg.norm(u)
  return r,u
 q=blend(t,101,103)
 rf=np.cos(.9)*E2+np.sin(.9)*NORMAL
 uf=.8*E1+.6*(-np.sin(.9)*E2+np.cos(.9)*NORMAL)
 r=mix(E1,rf,q);r/=np.linalg.norm(r)
 u=mix(E2,uf,q);u-=r*(u@r);u/=np.linalg.norm(u)
 return r,u

def geometry(t,origin=(-3.8,-1.25),scale=1.05,candidate=None,show_mean=0,residual=0,show_centered=0,remove=0,axis_alpha=.42,line_alpha=0,candidates=0,raw_alpha=1):
 r,u=camera(t);o=point(origin);g=VGroup()
 def p(v):return o+scale*np.array([np.dot(v,r),np.dot(v,u),0])
 axis_alpha*=1-blend(t,46,49)
 for i,name in enumerate('ABC'):
  v=np.eye(3)[i]*3.8
  g.add(ln(o,p(v),DIM,1,axis_alpha),tx(name,*(p(v)+np.array([.15,.12,0]))[:2],size=19,color=DIM).set_opacity(axis_alpha))
 for k in range(1,5):
  g.add(ln(p(np.array([k,0.,0.])),p(np.array([k,3.8,0.])),DIM,.7,.18*axis_alpha),ln(p(np.array([0.,k,0.])),p(np.array([3.8,k,0.])),DIM,.7,.18*axis_alpha))
 if line_alpha:
  g.add(DashedLine(p(-.65*ONES),p(3.7*ONES),color=GOLD,stroke_width=1.2,dash_length=.12).set_opacity(line_alpha*.65))
 if candidates:
  for c in [-.5,.5,1,1.5,2,2.5,3,3.5]:g.add(Dot(p(c*ONES),radius=.045,color=GOLD).set_opacity(candidates*.75))
 if remove>0:
  g.add(DashedLine(o,p(X),color=BLUE,stroke_width=1.4,dash_length=.12).set_opacity(.35))
  cur=X-remove*MEAN
  g.add(arr(o,p(cur),GREEN,3.7))
 else:g.add(arr(o,p(X),BLUE,3.7).set_opacity(raw_alpha))
 if show_mean:g.add(arr(o,p(MEAN),GOLD,3.7).set_opacity(show_mean))
 if residual:g.add(arr(p(MEAN),p(X),GREEN,3.2).set_opacity(residual))
 if show_centered:g.add(arr(o,p(U),GREEN,3.7).set_opacity(show_centered))
 if candidate is not None:
  v=candidate*ONES
  g.add(arr(o,p(v),GOLD,3.7),Dot(p(v),radius=.06,color=GOLD),DashedLine(p(v),p(X),color=GREEN,stroke_width=2.1,dash_length=.11))
 g.add(Dot(o,radius=.052,color=INK))
 return g,p

def right_angle(g,foot,alpha=1,side=LEFT):
 f=np.array(foot);g.add(ln(f+UP*.19,f+UP*.19+side*.19,INK,1.5,alpha),ln(f+UP*.19+side*.19,f+side*.19,INK,1.5,alpha))

def vector_column(values,x,y=.55,color=BLUE,label='',decimals=False):
 g=VGroup(bracket(x,y,1.6,2.35,color))
 if label:g.add(tx(label,x,y+1.65,27,color))
 for i,v in enumerate(values):g.add(tx(f'{v:.2f}' if decimals else f'{v:g}',x,y+.75-i*.75,31,color))
 return g

def arithmetic(t):
 # Start at the previous chapter's exact camera, origin and axis scale.
 g,p=geometry(t,origin=(-2.5,-1.3),scale=1.06)
 g.add(tx('x = (1, 2, 3)',3.65,2.25,32,BLUE))
 if t<4:g.add(fade(vector_column(X,3.65,.35,BLUE),blend(t,1,3)))
 else:
  g.add(eq(r'\bar{x}=\frac{1+2+3}{3}',3.65,.8,44,width=7).set_opacity(blend(t,4,6)))
  g.add(eq(r'=2',3.65,-.7,52,GOLD).set_opacity(blend(t,7,8.3)))
 return g

def bars(values,center,y=-2.2,color=BLUE):
 g=VGroup();x0=center-1.1
 g.add(ln([center-1.7,y,0],[center+1.7,y,0],DIM,1))
 for i,v in enumerate(values):
  x=x0+i*1.1;h=.38*v
  g.add(Rectangle(width=.65,height=h,stroke_width=0,fill_color=color,fill_opacity=.65).move_to([x,y+h/2,0]),tx(f'{v:g}',x,y+h+.22,24,color))
 return g

def mean_vector(t):
 a=blend(t,9,14)
 g,p=geometry(t,show_mean=a)
 g.add(vector_column(X,2.3,1.0,BLUE,label='원래 데이터'),fade(vector_column(MEAN,5.65,1.0,GOLD,label='평균으로 대체'),a))
 g.add(arr([3.5,1,0],[4.4,1,0],DIM,1.7).set_opacity(a))
 if t>=15:
  b=blend(t,15,16)*(1-blend(t,17.2,19))
  g.add(fade(bars(X,2.3,color=BLUE),b),fade(bars(MEAN,5.65,color=GOLD),b))
 return g

def question(t):
 g,p=geometry(t,show_mean=.25,line_alpha=.35)
 for i,c in enumerate([1.,2.,3.]):
  x=2+i*2.1
  g.add(fade(bars(ONES*c,x,y=-1.2,color=GOLD).scale(.55,about_point=[x,-1.2,0]),.65),tx(f'({int(c)}, {int(c)}, {int(c)})',x,-1.9,25,GOLD))
 g.add(tx('어떤 상수값으로 대표할까?',3.9,2.15,30),tx('1도, 2도, 3도 후보가 될 수 있습니다',3.9,1.35,22,DIM))
 return g

def constant_space(t):
 g,p=geometry(t,origin=(-3.5,-1.15),scale=.9,line_alpha=blend(t,29,34),candidates=blend(t,25,28))
 # Brief vector candidates become endpoint markers; coordinates stay c times ones.
 for i,c in enumerate([.5,1.,2.,3.]):
  a=blend(t,23+i*.4,24+i*.4)*(1-blend(t,26,28))
  g.add(arr(p(np.zeros(3)),p(c*ONES),GOLD,2).set_opacity(a))
 if t<29:
  g.add(tx('모든 성분이 같은 벡터',4.1,2.15,30),eq(r'(c,c,c)=c\mathbf{1}',4.1,.95,39,GOLD,width=6.8),tx('각 끝점은 같은 방향에 놓입니다',4.1,-.35,23,DIM))
 else:
  g.add(arr(p(np.zeros(3)),p(ONES),GOLD,4),eq(r'\mathbf{1}=(1,1,1)^T',4.1,2,36,GOLD,width=6.8),eq(r'L=\operatorname{span}(\mathbf{1})',4.1,.8,38,width=6.8),eq(r'\mathbf{m}(c)=c\mathbf{1},\quad c\in\mathbb{R}',4.1,-.4,35,GOLD,width=6.8),tx('원점을 지나는 하나의 직선',4.1,-1.6,24,DIM))
 return g

C_KEYS=[(35,.5),(37,.8),(40,3.),(42,1.3),(43,2.),(44.5,2.7),(46,2.)]
def candidate_value(t):
 for (a,ca),(b,cb) in zip(C_KEYS,C_KEYS[1:]):
  if a<=t<b:return ca+(cb-ca)*blend(t,a,b)
 return 2.
def distance_graph(c):
 g=VGroup();ox=1.85;oy=-2.1;sx=1.2;sy=.19
 def q(x,y):return np.array([ox+sx*x,oy+sy*y,0])
 g.add(ln(q(0,0),q(4.1,0),DIM,1),ln(q(0,0),q(0,15.3),DIM,1))
 for n in [0,1,2,3,4]:g.add(tx(str(n),*(q(n,0)+DOWN*.25)[:2],size=17,color=DIM))
 for n in [2,6,10,14]:g.add(ln(q(0,n),q(4,n),DIM,.5,.25),tx(str(n),*(q(0,n)+LEFT*.23)[:2],size=15,color=DIM))
 curve=VMobject(color=BLUE,stroke_width=2.2);curve.set_points_smoothly([q(v,3*(v-2)**2+2) for v in np.linspace(0,4,65)])
 y=3*(c-2)**2+2
 g.add(curve,Dot(q(2,2),radius=.055,color=GOLD),Dot(q(c,y),radius=.065,color=GREEN),DashedLine(q(c,0),q(c,y),color=GREEN,stroke_width=1,dash_length=.08),tx('c',7.0,-2.3,22,GOLD),tx('거리 제곱',2.1,1.1,20,DIM))
 return g

def search(t):
 c=candidate_value(t);d2=float(np.sum((X-c*ONES)**2))
 g,p=geometry(t,origin=(-3.8,-1.25),scale=.9,candidate=c,line_alpha=1,candidates=.4)
 g.add(eq(r'\mathbf{x}=(1,2,3)^T',-3.9,2.4,32,BLUE,width=6))
 g.add(tx(f'대표값 후보  c = {c:.2f}',4.35,2.35,30,GOLD),tx(f'거리  d = {np.sqrt(d2):.3f}',4.35,1.65,26,GREEN))
 g.add(distance_graph(c),eq(r'd(c)^2=(1-c)^2+(2-c)^2+(3-c)^2',0,-2.55,28,width=14))
 return g

def projection(t):
 g,p=geometry(t,origin=(-5.4,-1.1),scale=1.15,show_mean=1,residual=1,line_alpha=1)
 right_angle(g,p(MEAN),blend(t,49,50))
 g.add(tx('직교정사영',4.2,1.8,35,GREEN).set_opacity(blend(t,49.5,50.5)),tx('최단거리에서 드러나는 직각',4.2,.8,25,DIM),eq(r'\operatorname{proj}_{\mathbf{1}}\mathbf{x}',4.2,-.45,40,GOLD,width=6.8))
 return g

PROJ_FORM=r'\operatorname{proj}_{\mathbf{1}}\mathbf{x}=\frac{\mathbf{x}\cdot\mathbf{1}}{\mathbf{1}\cdot\mathbf{1}}\mathbf{1}'
def formula(t):
 g,p=geometry(t,origin=(-5.7,-.7),scale=.9,show_mean=1,residual=1,line_alpha=.65)
 right_angle(g,p(MEAN))
 g.add(eq(PROJ_FORM,3.65,2.0,36,width=7.7).set_opacity(blend(t,51,52.6)))
 if t>=53:
  g.add(tx('분자 · 두 벡터의 내적',3.65,.9,24,BLUE).set_opacity(blend(t,53,54)),eq(r'\mathbf{x}\cdot\mathbf{1}',3.65,.2,36,BLUE).set_opacity(blend(t,53.5,55)))
 if t>=55:
  g.add(tx('분모 · 기준 벡터의 길이 제곱',3.65,-.75,24,GOLD).set_opacity(blend(t,55,56)),eq(r'\mathbf{1}\cdot\mathbf{1}=\|\mathbf{1}\|^2',3.65,-1.45,34,GOLD).set_opacity(blend(t,55.5,57)))
 g.add(tx('스칼라 계수 × 방향 벡터 = 정사영 벡터',0,-2.5,25,DIM).set_opacity(blend(t,57,58.3)))
 return g

def derive(t):
 g,p=geometry(t,origin=(-5.8,-.7),scale=.86,show_mean=1,residual=1,line_alpha=.45)
 right_angle(g,p(MEAN))
 forms=[(r'\operatorname{proj}_{\mathbf{1}}\mathbf{x}=\frac{\mathbf{x}\cdot\mathbf{1}}{\mathbf{1}\cdot\mathbf{1}}\mathbf{1}',2.2,59),(r'=\frac{(1,2,3)\cdot(1,1,1)}{(1,1,1)\cdot(1,1,1)}\mathbf{1}',.95,59.5),(r'=\frac{1\cdot1+2\cdot1+3\cdot1}{1^2+1^2+1^2}\mathbf{1}',-.3,61.2),(r'=\underbrace{\frac{1+2+3}{3}}_{\bar{x}}\mathbf{1}=2\mathbf{1}',-1.65,63)]
 for s,y,start in forms:g.add(eq(s,3.4,y,32,GOLD if start==63 else INK,width=8.1).set_opacity(blend(t,start,start+.9)))
 return g

def rediscover(t):
 q=blend(t,65,67.1)
 g=VGroup(tx('통계적 평균',-3.8,2.3,29,BLUE),tx('정사영 계수',3.8,2.3,29,GOLD))
 g.add(eq(r'\frac{1+2+3}{3}',-3.8,1.0,44,BLUE),eq(r'\frac{\mathbf{x}\cdot\mathbf{1}}{\mathbf{1}\cdot\mathbf{1}}',3.8,1.0,44,GOLD))
 g.add(eq('2',-3.8*(1-q),-.35,49,BLUE),eq('2',3.8*(1-q),-.35,49,GOLD))
 g.add(eq(r'\boxed{\operatorname{proj}_{\mathbf{1}}\mathbf{x}=\bar{x}\mathbf{1}}',0,-1.75,43,width=13).set_opacity(blend(t,66.6,67.7)))
 return g

def optimal(t):
 g,p=geometry(t,origin=(-5.45,-1.2),scale=1.13,show_mean=1,residual=1,line_alpha=1)
 for c in [.5,1,1.5,2.5,3,3.5]:
  a=1-blend(t,72+(c%1),75+(c%1))
  g.add(Dot(p(c*ONES),radius=.04,color=GOLD).set_opacity(a*.5),DashedLine(p(c*ONES),p(X),color=DIM,stroke_width=1,dash_length=.09).set_opacity(a*.4))
 right_angle(g,p(MEAN))
 g.add(tx('가장 가까운 상수 벡터',4.1,2.1,30,GOLD),eq(r'\bar{x}=\underset{c\in\mathbb{R}}{\arg\min}\;\|\mathbf{x}-c\mathbf{1}\|^2',4.1,.7,37,width=7),tx('기준: 유클리드 거리 · 오차 제곱합',4.1,-.55,23,DIM),eq(r'd(c)^2=3(c-2)^2+2',4.1,-1.65,34,width=7))
 return g

def subtract(t):
 a=blend(t,78.5,82)
 g,p=geometry(t,origin=(-5.4,-1.1),scale=1.12,show_mean=.65,remove=a,line_alpha=.6)
 # The residual arrow translates without changing its direction or length.
 shift=(1-blend(t,80,85))*MEAN
 g.add(arr(p(shift),p(shift+U),GREEN,3))
 g.add(tx('평균 성분만 제거',4.2,2.1,30,GREEN),eq(r'\mathbf{x}(t)=\mathbf{x}-t\bar{x}\mathbf{1}',4.2,1.25,35,width=7))
 cur=X-a*MEAN
 g.add(vector_column(cur,4.2,-.15,GREEN,decimals=True),tx(f'평균 제거  {a*100:.0f}%',4.2,-1.95,25,GREEN))
 if t>=82:
  g.add(eq(r'(1,2,3)-(2,2,2)=(-1,0,1)',0,-2.55,31,width=14).set_opacity(blend(t,82,84)),tx('편차 벡터 u',-3.1,1.45,26,GREEN).set_opacity(blend(t,84.5,86)))
 return g

def orthogonal(t):
 g,p=geometry(t,origin=(-5.5,-1.15),scale=1.15,show_mean=.75,show_centered=1,line_alpha=1,raw_alpha=.18)
 if t>=89:right_angle(g,p(np.zeros(3)),blend(t,89,90),side=RIGHT)
 g.add(tx('평균 방향과 수직인 편차 벡터',3.9,2.1,29,GREEN),eq(r'\mathbf{u}=(-1,0,1)^T',3.9,1,36,GREEN,width=7))
 g.add(eq(r'\mathbf{u}\cdot\mathbf{1}=(-1)+0+1=0',3.9,-.25,35,width=7).set_opacity(blend(t,91,92.1)),eq(r'\boxed{\mathbf{u}\perp\mathbf{1}}',3.9,-1.5,43,GREEN,width=7).set_opacity(blend(t,92.3,93.4)))
 return g

def decompose(t):
 g,p=geometry(t,origin=(-5.4,-1.15),scale=1.15,show_mean=1,show_centered=1,line_alpha=.45,raw_alpha=blend(t,98,99.5))
 q=blend(t,96,98)
 g.add(arr(p(q*MEAN),p(q*MEAN+U),GREEN,3.2))
 right_angle(g,p(np.zeros(3)),side=RIGHT)
 if q>.99:right_angle(g,p(MEAN))
 g.add(tx('원래 데이터 = 평균 성분 + 편차 성분',3.9,2.15,27),eq(r'\mathbf{x}=\bar{x}\mathbf{1}+\mathbf{u}',3.9,1.05,39,width=7),eq(r'\underbrace{\begin{pmatrix}1\\2\\3\end{pmatrix}}_{\rm Data}=\underbrace{\begin{pmatrix}2\\2\\2\end{pmatrix}}_{\rm Mean}+\underbrace{\begin{pmatrix}-1\\0\\1\end{pmatrix}}_{\rm Deviation}',3.9,-.5,36,width=7).set_opacity(blend(t,98,99.7)))
 g.add(tx('직교하는 두 성분으로 분해',0,-2.5,27,GREEN).set_opacity(blend(t,99.5,100.5)))
 return g

def generalize(t):
 r,u=camera(t);o=np.array([-2.7,-1.1,0]);scale=.83
 def p(v):return o+scale*np.array([v@r,v@u,0])
 # Every displayed vector is centered numerically, including intermediate states.
 s=np.clip((t-102.5)/4.5*3,0,3);i=min(int(s),2);a=blend(s,i,i+1);v=mix(EXAMPLES[i],EXAMPLES[i+1],a)
 mean=v.mean()*ONES;dev=v-mean
 g=VGroup()
 for j,name in enumerate('ABC'):
  axis=np.eye(3)[j]*3.5
  g.add(ln(p(-axis),p(axis),DIM,.8,.35))
 g.add(DashedLine(p(-1.4*ONES),p(3.6*ONES),color=GOLD,stroke_width=1.5,dash_length=.1),arr(o,p(v),BLUE,3.5),arr(o,p(mean),GOLD,3.2),arr(o,p(dev),GREEN,3.5),DashedLine(p(mean),p(v),color=GREEN,stroke_width=1.6,dash_length=.10))
 for j,vj in enumerate(EXAMPLES):
  centered=vj-vj.mean()*ONES
  if t>103+j*1.25:g.add(arr(o,p(centered),GREEN,2.5).set_opacity(blend(t,103+j*1.25,104+j*1.25)*.42))
 g.add(Dot(o,radius=.055,color=INK),tx('고정된 평균 방향',-4.9,2.25,24,GOLD,width=3.8))
 g.add(tx('데이터가 바뀌어도',4.3,2.05,29),tx('평균을 뺀 벡터는 항상',4.3,1.25,25,DIM),eq(r'\mathbf{u}=\mathbf{x}-\bar{x}\mathbf{1}',4.3,.25,36,GREEN,width=6.7),eq(r'\mathbf{u}\cdot\mathbf{1}=0',4.3,-.85,42,GREEN,width=6.7),tx('같은 방향과 직교합니다',4.3,-1.8,25))
 for j,vj in enumerate(EXAMPLES):
  col=BLUE if abs(s-j)<.6 else DIM
  g.add(tx('('+', '.join(f'{n:g}' for n in vj)+')',-5.6+j*2,2.95,19,col))
 return g

STAGES=[(0,arithmetic),(9,mean_vector),(19,question),(23,constant_space),(35,search),(46,projection),(51,formula),(59,derive),(65,rediscover),(68,optimal),(77,subtract),(87,orthogonal),(94,decompose),(101,generalize)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  q=blend(t,start,start+.5)
  return VGroup(fade(STAGES[i-1][1](start-1e-5),1-q),fade(fn(t),q))
 return fn(t)

CAP_LINES={
 0:'1, 2, 3이라는 세 개의 관측값으로 이루어진 벡터를 생각해 보겠습니다.',
 6:'이러한 벡터들은 모든 성분이 1인 벡터의 실수배로 표현할 수 있으며,\n따라서 원점을 지나는 하나의 직선을 이루게 됩니다.',
 10:'정사영 공식을 적용하면, 데이터 벡터와 모든 성분이 1인 벡터 사이의 내적을\n해당 벡터의 길이의 제곱으로 나누게 됩니다.',
 13:'즉, 평균값으로 이루어진 벡터는 모든 관측값을 동일한 값으로 표현하는 벡터들 중에서,\n원래의 데이터 벡터와 가장 가까운 벡터에 해당합니다.',
 18:'여기서 주목할 부분은 원래의 데이터가 어떠한 값을 가지고 있더라도,\n평균을 제거한 벡터는 항상 동일한 방향과 직교한다는 사실입니다.'}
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
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 2',0,4.15,15,DIM).set_z_index(30);title=tx(row['title'],0,3.58,29).set_z_index(30)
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
