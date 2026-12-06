"""Least squares as projection, with exact paired variable/observation-space calculations."""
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
config.frame_rate=30;config.background_color='#0B101A';config.tex_dir=str(ROOT/'media/geometry_statistics_06/Tex')
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
X=np.array([1.,2,3]);Y=np.array([1.,3,2]);U=X-X.mean();V=Y-Y.mean();H=.5*U;E=V-H
Q1=np.ones(3)/np.sqrt(3);Q2=U/np.sqrt(2);Q3=np.array([1.,-2,1])/np.sqrt(6)
CYAN='#67D9E8'
def pt(x,y):return np.array([x,y,0.])
def sse(b):return float((V-b*U)@(V-b*U))
def geom(beta=.5,origin=(-3.5,-.6),scale=1.7,tilt=0,plane=True,residual=True):
 o=pt(*origin);r=np.cos(tilt)*Q2+np.sin(tilt)*Q1;up=-Q3
 def p(v):return o+scale*pt(v@r,v@up)
 g=VGroup()
 if plane:
  for z in np.arange(-1.5,1.51,.5):
   g.add(ln(p(z*Q2-1.3*Q3),p(z*Q2+1.3*Q3),GREEN,.7,.15),ln(p(z*Q3-1.9*Q2),p(z*Q3+1.9*Q2),GREEN,.7,.15))
 g.add(DashedLine(p(-1.1*U),p(1.65*U),color=BLUE,stroke_width=1.2,dash_length=.08).set_opacity(.55),arr(o,p(U),BLUE,3),arr(o,p(V),GOLD,4),arr(o,p(beta*U),PURPLE,5),Dot(o,radius=.05,color=INK),tx('u',*(p(U)+pt(.22,.25))[:2],size=25,color=BLUE),tx('v',*(p(V)+pt(.22,.18))[:2],size=27,color=GOLD),tx('βu',*(p(beta*U)+pt(0,-.35))[:2],size=25,color=PURPLE))
 if residual:g.add(arr(p(beta*U),p(V),GREEN,3))
 return g,p,o

def plot(alpha=.5,beta=1,origin=(-6,-1.9),scale=1.0,errors=False,squares=False,shift=0,line_alpha=1,labels=True):
 o=pt(*origin)
 def p(x,y):return o+scale*pt(x,y)
 g=VGroup()
 lo=-1.3 if shift else 0;hi=4.2
 for i in range(0,5):
  g.add(ln(p(lo,i),p(hi,i),DIM,.6,.22),ln(p(i,-.1 if not shift else -1.3),p(i,4.2),DIM,.6,.22))
  if labels:g.add(tx(str(i),*(p(i,0)+DOWN*.25)[:2],size=19,color=DIM),tx(str(i),*(p(0,i)+LEFT*.25)[:2],size=19,color=DIM))
 g.add(ln(p(lo,0),p(hi,0),DIM,1.2),ln(p(0,-.1 if not shift else -1.3),p(0,4.2),DIM,1.2),tx('X',*(p(hi,0)+pt(.15,-.2))[:2],size=23,color=BLUE),tx('Y',*(p(0,4.2)+LEFT*.25)[:2],size=23,color=GOLD))
 xx=X-2*shift;yy=Y-2*shift;pred=alpha+beta*xx
 if line_alpha>0:
  endpoints=[p(lo,alpha+beta*lo),p(hi,alpha+beta*hi)]
  if abs(beta)>.001:
   xmin=max(lo,min((-.1-alpha)/beta,(4.1-alpha)/beta));xmax=min(hi,max((-.1-alpha)/beta,(4.1-alpha)/beta));endpoints=[p(xmin,alpha+beta*xmin),p(xmax,alpha+beta*xmax)]
  g.add(ln(*endpoints,PURPLE,2.8,line_alpha))
 for i,(x,y,yh) in enumerate(zip(xx,yy,pred)):
  if squares and abs(y-yh)>.01:
   side=abs(y-yh)*scale;g.add(Square(side_length=side,stroke_color=GREEN,stroke_width=.8,fill_color=GREEN,fill_opacity=.07).move_to(p(x,(y+yh)/2)+RIGHT*side/2))
  if errors:
   g.add(ln(p(x,y),p(x,yh),GREEN,2),Dot(p(x,yh),radius=.052,color=PURPLE))
  g.add(Dot(p(x,y),radius=.065,color=GOLD))
  if labels:g.add(tx('ABC'[i],*(p(x,y)+pt(.18,.2))[:2],size=19,color=GOLD))
 return g,p

def scatter_start(t):
 b=1.;a=.5;line=blend(t,4.5,8)
 if t>=18:
  if t<20:a=.5*(1-blend(t,18,19));b=1-blend(t,18,19)
  elif t<22:a=0;b=blend(t,20,22)
  else:q=blend(t,22,24.5);a=q;b=1-.5*q
 g,p=plot(a,b,errors=t>=10,squares=t>=18,line_alpha=line)
 g.add(tx('변수 공간: 관측 대상별 산점도',-3.3,2.75,26),tx(f'ŷ = {a:.2f} + ({b:.2f})x',3.8,2.1,31,PURPLE).set_opacity(line))
 if t>=10:
  es=Y-(a+b*X);g.add(tx('관측값 − 예측값',3.8,.85,26,GREEN),tx('e = ('+', '.join(f'{z:.2f}' for z in es)+')',3.8,0,27,GREEN,width=7))
 if t>=18:g.add(tx('오차 제곱합 SSE',3.8,-1,27),tx(f'{float(es@es):.3f}',3.8,-1.8,43,GREEN),eq(r'\min_{\alpha,\beta}\sum_i(y_i-\alpha-\beta x_i)^2',0,-2.4,32,width=14))
 else:g.add(eq(r'e_i=y_i-\widehat y_i' if t>=10 else r'\widehat y=\alpha+\beta x',3.8,-1.4,38,width=7).set_opacity(line))
 return g

def centering(t):
 q=blend(t,30,32.5);g,p,o=geom(origin=(-3.8,-.5),scale=1,tilt=35*DEGREES,residual=False)
 # Replace centered arrows until both raw columns have their mean removed.
 g=VGroup()
 for z in np.arange(-1.5,1.51,.5):
  g.add(ln(p(z*Q2-1.4*Q3),p(z*Q2+1.4*Q3),GREEN,.8,.25),ln(p(z*Q3-1.8*Q2),p(z*Q3+1.8*Q2),GREEN,.8,.25))
 for raw,col in [(X,BLUE),(Y,GOLD)]:
  v=raw-q*raw.mean();g.add(arr(o,p(v),col,3.8))
  if q>0:g.add(DashedLine(p(raw),p(v),color=col,stroke_width=1,dash_length=.08).set_opacity(.4))
 g.add(Dot(o,radius=.05,color=INK),tx('관측 공간: 변수 하나 = 벡터 하나',-3.8,2.7,25),eq(r'D=\begin{pmatrix}1&1\\2&3\\3&2\end{pmatrix}',4,1.6,39,width=6),eq(r'\mathbf u=\mathbf x-\bar x\mathbf1',4,-.25,35,BLUE,width=7).set_opacity(q),eq(r'\mathbf v=\mathbf y-\bar y\mathbf1',4,-1.15,35,GOLD,width=7).set_opacity(q),tx('절편을 포함한 회귀 · 평균 제거',0,-2.65,24,DIM))
 return g

def span(t):
 b=-.8+2.3*blend(t,33,42);g,p,o=geom(b,origin=(-3.8,-.5),scale=1.3,tilt=25*DEGREES,residual=False)
 for z in [-1,-.5,.5,1.5]:g.add(Dot(p(z*U),radius=.04,color=PURPLE),tx(f'{z:g}',*(p(z*U)+UP*.28)[:2],size=19,color=PURPLE))
 g.add(tx('실제 편차 벡터 v',4,2.15,28,GOLD),tx(f'후보 계수 β = {b:.2f}',4,.95,29,PURPLE),eq(r'L=\{\beta\mathbf u:\beta\in\mathbb R\}',4,-.4,36,PURPLE,width=7),eq(r'L=\operatorname{span}(\mathbf u)',4,-1.6,35,width=7),tx('평면 전체가 아닌 하나의 예측 직선',0,-2.65,25,DIM))
 return g

def beta_at(t):
 if t<46:return -.2
 if t<50:return -.2+1.4*blend(t,46,50)
 if t<54:return 1.2-.2*blend(t,50,54)
 return 1.

def paired(t):
 b=beta_at(t);a=2-2*b
 g,p=plot(a,b,origin=(-6.5,-1.05),scale=.84,errors=True,labels=False)
 g.add(Dot(p(2,2),radius=.05,color=GREEN),tx('평균 (2, 2)',*(p(2,2)+DOWN*.27)[:2],size=18,color=DIM))
 h,pp,o=geom(b,origin=(1.35,-.9),scale=1.65,plane=False)
 g.add(h,tx('변수 공간',-4.8,2.7,26),tx('관측 공간',3.5,2.7,26),tx(f'ŷ = {a:.2f} + ({b:.2f})x',-4.8,-1.75,26,PURPLE,width=6),tx(f'β = {b:.2f}    SSE = {sse(b):.3f}',3.6,-1.75,26,GREEN,width=7))
 if t>=55:
  g.add(eq(r'\|\mathbf v-\beta\mathbf u\|^2=\sum_i e_i^2=2',0,-2.4,36,GREEN,width=14).set_opacity(blend(t,56,58)))
 else:
  g.add(eq(r'\alpha=\bar y-\beta\bar x=2-2\beta',0,-2.6,32,DIM,width=14))
 return g

def searching(t):
 if t<69:b=1-1.2*blend(t,66,68)
 elif t<72:b=-.2+1.4*blend(t,69,71)
 else:b=1.2-.7*blend(t,72,75)
 g,p,o=geom(b,origin=(-3.8,.4),scale=1.45,plane=False)
 g.add(tx('직선 위에서 실제 벡터와 가장 가까운 점',-3.6,2.7,25,width=7))
 origin=pt(1,-.6);sx=3.05;sy=.72
 def f(b,val):return origin+pt((b+.5)*sx,(val-1)*sy)
 g.add(ln(f(-.5,1),f(1.5,1),DIM,1),ln(f(-.5,1),f(-.5,4.2),DIM,1))
 curve=VMobject(color=GREEN,stroke_width=2.4);curve.set_points_as_corners([f(z,sse(z)) for z in np.linspace(-.5,1.5,81)]);g.add(curve,Dot(f(b,sse(b)),radius=.07,color=PURPLE),Dot(f(.5,1.5),radius=.045,color=GREEN),tx('SSE',1,2.5,23,GREEN),tx('β',7.1,-.8,24,PURPLE),tx(f'β = {b:.2f}',4,1.9,28,PURPLE),tx(f'거리² = 오차 제곱합 = {sse(b):.3f}',3.8,-1.4,25,GREEN,width=7),eq(r'\min_\beta\|\mathbf v-\beta\mathbf u\|^2',0,-2.5,38,width=14))
 return g

def projection(t):
 b=.5;g,p,o=geom(b,origin=(-3.8,-.7),scale=1.85,plane=True)
 foot=p(H);end=p(V)
 for c in [-.4,1,1.4]:g.add(DashedLine(p(c*U),end,color=DIM,stroke_width=1,dash_length=.08).set_opacity(.25*(1-blend(t,84,87))))
 g.add(ln(foot+LEFT*.18,foot+pt(-.18,.18),INK,1.6),ln(foot+pt(-.18,.18),foot+UP*.18,INK,1.6),tx('최소 잔차',*(foot+pt(.6,1.1))[:2],size=25,color=GREEN))
 g.add(eq(r'\widehat{\mathbf v}=\operatorname{proj}_{\mathbf u}\mathbf v',3.9,2,38,PURPLE,width=7),tx('정사영이 주는 가장 가까운 예측',3.9,.8,25,width=7))
 if t>=90:
  g.add(eq(r'\widehat{\mathbf v}=\underbrace{\frac{\mathbf u\cdot\mathbf v}{\|\mathbf u\|^2}}_{\beta}\mathbf u',3.9,-.55,42,width=7).set_opacity(blend(t,90,92)),eq(r'\boxed{\beta=\frac{\mathbf u\cdot\mathbf v}{\mathbf u\cdot\mathbf u}}',3.9,-2.15,39,PURPLE,width=7).set_opacity(blend(t,93,95)))
 else:g.add(eq(r'\min_\beta\|\mathbf v-\beta\mathbf u\|^2=1.5',3.9,-1.3,37,GREEN,width=7))
 return g

def coefficient(t):
 g=VGroup(eq(r'\beta=\frac{\mathbf u\cdot\mathbf v}{\mathbf u\cdot\mathbf u}',0,2.45,43,width=14),eq(r's_{xy}=\frac{\mathbf u\cdot\mathbf v}{n-1}',-3.8,1,37,GOLD,width=7),eq(r's_x^2=\frac{\mathbf u\cdot\mathbf u}{n-1}',3.8,1,37,BLUE,width=7))
 g.add(eq(r'\beta=\frac{(n-1)s_{xy}}{(n-1)s_x^2}',0,-.1,43,width=14).set_opacity(blend(t,99,102)),eq(r'\boxed{\beta=\frac{s_{xy}}{s_x^2}=\frac{0.5}{1}=0.5}',0,-1.6,43,PURPLE,width=14).set_opacity(blend(t,104,108)),tx('회귀직선의 기울기를 결정하는 회귀계수',0,-2.65,25,PURPLE).set_opacity(blend(t,110,112)))
 return g

def restore_means(t):
 q=blend(t,116,121);a=q
 g,p=plot(a,.5,origin=(-5.4,-1.4),scale=1.0,errors=True,shift=1-q)
 center=p(2*q,2*q);g.add(Dot(center,radius=.065,color=GREEN),tx('데이터 중심',*(center+pt(.65,-.3))[:2],size=22,color=GREEN),tx(f'ŷ = {a:.2f} + 0.50x',3.7,2.2,31,PURPLE,width=7),eq(r'\alpha=\bar y-\beta\bar x',3.7,.85,40,width=7),eq(r'=2-0.5\times2=1',3.7,-.35,38,GREEN,width=7).set_opacity(blend(t,118,120)),eq(r'\boxed{\widehat y=1+0.5x}',3.7,-1.75,42,PURPLE,width=7).set_opacity(blend(t,120,121.5)),tx('평균을 복원해도 기울기와 잔차는 그대로',0,-2.65,25,DIM))
 return g

def residual(t):
 g,p,o=geom(.5,origin=(-3.8,-.7),scale=1.85,residual=False)
 q=blend(t,126,130);start=mix(p(H),o,q);end=start+(p(E)-o)
 g.add(arr(start,end,GREEN,4),tx('e',*(end+pt(.2,.15))[:2],size=29,color=GREEN))
 if t>=132:
  foot=o;g.add(ln(foot+RIGHT*.18,foot+pt(.18,.18),INK,1.5),ln(foot+pt(.18,.18),foot+UP*.18,INK,1.5),eq(r'\mathbf u\cdot\mathbf e=0',3.8,-.3,41,GREEN,width=7),eq(r'\boxed{\mathbf e\perp\operatorname{span}(\mathbf u)}',3.8,-1.8,36,width=7))
 else:g.add(eq(r'\mathbf e=\mathbf v-\widehat{\mathbf v}',3.8,-.3,42,GREEN,width=7),eq(r'=(-0.5,1,-0.5)^T',3.8,-1.7,37,GREEN,width=7))
 g.add(tx('모델이 설명하지 못한 변동',3.8,2.1,28),eq(r'\widehat{\mathbf v}=(-0.5,0,0.5)^T',3.8,.95,33,PURPLE,width=7),tx('평행이동 중에도 잔차의 방향과 길이는 유지',0,-2.65,24,DIM))
 return g

def decompose(t):
 g,p,o=geom(.5,origin=(-3.8,-.8),scale=1.85,residual=False)
 q=blend(t,138,141);start=mix(o,p(H),q);end=start+(p(E)-o);g.add(arr(start,end,GREEN,4),tx('e',*(end+pt(.2,.15))[:2],size=28,color=GREEN),eq(r'\boxed{\mathbf v=\widehat{\mathbf v}+\mathbf e}',3.8,2,41,width=7),eq(r'\|\mathbf v\|^2=\|\widehat{\mathbf v}\|^2+\|\mathbf e\|^2',3.8,.5,37,width=7).set_opacity(blend(t,140,141.5)),eq(r'2=0.5+1.5',3.8,-.9,43,GREEN,width=7).set_opacity(blend(t,141,142)))
 if t>141:
  a=blend(t,141,142);g.add(Rectangle(width=2.8,height=.3,stroke_width=0,fill_color=PURPLE,fill_opacity=a).move_to([-4.2,-2.3,0]),Rectangle(width=8.4,height=.3,stroke_width=0,fill_color=GREEN,fill_opacity=a).move_to([1.4,-2.3,0]),tx('설명된 제곱합 0.5',-4.2,-2.7,21,PURPLE).set_opacity(a),tx('잔차 제곱합 1.5',1.4,-2.7,21,GREEN).set_opacity(a))
 return g

def common_projection(t):
 if t<153:
  b=.5*blend(t,148,151);a=2-2*b;g,p=plot(a,b,errors=True)
  if b>0:g.add(DashedLine(p(0,2),p(4.2,2),color=DIM,stroke_width=1.4,dash_length=.08))
  g.add(tx('평균 모델 → 설명변수 정보를 더한 모델',-3.3,2.75,25),eq(r'\widehat{\mathbf y}_{\rm mean}=(2,2,2)^T',3.7,1.9,32,DIM,width=7),eq(r'\widehat{\mathbf y}_{\rm reg}=(1.5,2,2.5)^T',3.7,.7,32,PURPLE,width=7).set_opacity(blend(t,148,150)),tx(f'오차 제곱합  {sse(b):.3f}',3.7,-.7,30,GREEN),eq(r'\widehat y=\bar y+\beta(x-\bar x)',3.7,-1.9,34,width=7))
  return g
 g=VGroup(tx('평균을 이용한 설명',-3.8,2.75,26),tx('설명변수를 이용한 추가 설명',3.8,2.75,26))
 for x,label,short in [(-3.8,'span(1)',True),(3.8,'span(u)',False)]:
  o=pt(x-1.3,.3);foot=o+RIGHT*(np.sqrt(12)*.65 if short else np.sqrt(.5)*1.5);end=foot+UP*(np.sqrt(2)*.65 if short else np.sqrt(1.5)*1.5)
  g.add(ln(o+LEFT*.2,o+RIGHT*3.5,DIM,1,.5),arr(o,end,GOLD,3.8),arr(o,foot,PURPLE,4),arr(foot,end,GREEN,2.8),ln(foot+LEFT*.15,foot+pt(-.15,.15),INK,1.3),ln(foot+pt(-.15,.15),foot+UP*.15,INK,1.3),tx(label,x,-.25,24,DIM))
 g.add(eq(r'\operatorname{proj}_{\mathbf1}\mathbf y=\bar y\mathbf1',-3.8,-1.2,33,width=7),eq(r'\operatorname{proj}_{\mathbf u}\mathbf v=\beta\mathbf u',3.8,-1.2,33,width=7),eq(r'\operatorname{proj}_{\mathbf a}\mathbf b=\frac{\mathbf a\cdot\mathbf b}{\mathbf a\cdot\mathbf a}\mathbf a',0,-2,36,GREEN,width=14).set_opacity(blend(t,155,156)),tx('같은 정사영 연산으로 예측 벡터를 찾습니다',0,-2.65,23,DIM).set_opacity(blend(t,157,158)))
 return g

def extension(t):
 q=blend(t,160,165);o=pt(-2.8,-.9)
 # Coordinates in an orthonormal basis of the n=4 centered subspace (dimension 3).
 def p(v):x,y,z=v;return o+pt(2.1*x+1.1*y,-.45*x+.7*y+1.8*z)
 target=np.array([.8,.65,1]);hat=np.array([.8,.65*q,0.]);g=VGroup()
 for v in [np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,1.])]:g.add(ln(p(-1.3*v),p(1.7*v),DIM,1,.45))
 for s in [-1.2,-.6,0,.6,1.2]:
  h=VGroup(ln(p((s,-1.2,0)),p((s,1.2,0)),PURPLE,1,.5),ln(p((-1.2,s,0)),p((1.2,s,0)),PURPLE,1,.5));g.add(fade(h,q))
 g.add(arr(o,p((1.35,0,0)),BLUE,3.8),tx('u₁',*(p((1.35,0,0))+DOWN*.2)[:2],size=26,color=BLUE),arr(o,p(target),GOLD,4),tx('v',*(p(target)+UP*.2)[:2],size=28,color=GOLD),arr(o,p(hat),PURPLE,4),DashedLine(p(hat),p(target),color=GREEN,stroke_width=2,dash_length=.08),Dot(o,radius=.05,color=INK))
 g.add(fade(VGroup(arr(o,p((0,1.35,0)),CYAN,3.8),tx('u₂',*(p((0,1.35,0))+RIGHT*.2)[:2],size=26,color=CYAN)),q))
 g.add(tx('새로운 독립적인 예측 방향',3.9,2.35,29),tx('직선에서 평면으로',3.9,1.2,30,PURPLE).set_opacity(q),eq(r'\widehat{\mathbf v}=\beta_1\mathbf u_1+\beta_2\mathbf u_2',3.9,-.1,34,width=7).set_opacity(q),tx('별도 개념 예시: 관측값 4개',3.9,-1.35,25,DIM,width=7),tx('중심화 공간의 차원 3 · 예측 평면의 차원 2',0,-2.65,24,DIM))
 return g

STAGES=[(0,scatter_start),(25,centering),(33,span),(44,paired),(66,searching),(78,projection),(97,coefficient),(115,restore_means),(122,residual),(137,decompose),(144,common_projection),(159,extension)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  a=blend(t,start,start+.5);return VGroup(fade(STAGES[i-1][1](start-1e-5),1-a),fade(fn(t),a))
 return fn(t)

CAP_LINES={2:'이 직선을 이용하면 각각의 관측 대상에 대한 예측값을 얻을 수 있지만,\n예측값과 실제 관측값 사이에는 일반적으로 차이가 존재합니다.',12:'따라서 오차 제곱합이 가장 작아지는 회귀직선을 찾는 문제는, 관측 공간에서\n실제 데이터 벡터와 가장 가까운 예측 벡터를 찾는 문제로 변환됩니다.',16:'정사영 공식을 적용하면, 두 벡터 사이의 내적을 첫 번째 벡터의 길이의 제곱으로\n나눈 값이 정사영의 계수로 등장합니다.',25:'평균을 구하는 과정에서는 모든 성분이 동일한 벡터를 이용하여 데이터를 설명했다면,\n선형회귀에서는 다른 변수의 관측값을 이용하여 데이터를 설명합니다.'}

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
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 6',0,4.15,15,DIM).set_z_index(30);title=tx(row['title'],0,3.58,29).set_z_index(30)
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
class Shot22(ChapterScene):
 shot=21
 def construct(self):
  def corrected_residual(t):
   group=residual(t)
   for obj in group.submobjects:
    if isinstance(obj,Text) and obj.text=='e':
     q=blend(t,126,130)
     obj.move_to(pt(-3.8+1.85*np.sqrt(.5)*(1-q)+.3,-.7+1.85*np.sqrt(1.5)/2))
   return group
  STAGES[8]=(122,corrected_residual)
  super().construct()

class Shot23(ChapterScene):
 shot=22
 def construct(self):
  def corrected_residual(t):
   group=residual(t)
   for obj in group.submobjects:
    if isinstance(obj,Text) and obj.text=='e':
     q=blend(t,126,130)
     obj.move_to(pt(-3.8+1.85*np.sqrt(.5)*(1-q)+.3,-.7+1.85*np.sqrt(1.5)/2))
   return group
  STAGES[8]=(122,corrected_residual)
  super().construct()

class Shot24(ChapterScene):
 shot=23
 def construct(self):
  def corrected_residual(t):
   group=residual(t)
   for obj in group.submobjects:
    if isinstance(obj,Text) and obj.text=='e':
     q=blend(t,126,130)
     obj.move_to(pt(-3.8+1.85*np.sqrt(.5)*(1-q)+.3,-.7+1.85*np.sqrt(1.5)/2))
   return group
  STAGES[8]=(122,corrected_residual)
  super().construct()

class Shot25(ChapterScene):
 shot=24
 def construct(self):
  def corrected_residual(t):
   group=residual(t)
   for obj in group.submobjects:
    if isinstance(obj,Text) and obj.text=='e':
     q=blend(t,126,130)
     obj.move_to(pt(-3.8+1.85*np.sqrt(.5)*(1-q)+.3,-.7+1.85*np.sqrt(1.5)/2))
   return group
  STAGES[8]=(122,corrected_residual)
  # Keep the residual label at its midpoint, away from the shared vector tip.
  def corrected(t):
   group=decompose(t)
   for obj in group.submobjects:
    if isinstance(obj,Text) and obj.text=='e':
     q=blend(t,138,141)
     obj.move_to(pt(-3.8+1.85*np.sqrt(.5)*q+.3,-.8+1.85*np.sqrt(1.5)/2))
   return group
  STAGES[9]=(137,corrected)
  super().construct()

class Shot26(ChapterScene):
 shot=25
 def construct(self):
  # Keep the residual label at its midpoint, away from the shared vector tip.
  def corrected(t):
   group=decompose(t)
   for obj in group.submobjects:
    if isinstance(obj,Text) and obj.text=='e':
     q=blend(t,138,141)
     obj.move_to(pt(-3.8+1.85*np.sqrt(.5)*q+.3,-.8+1.85*np.sqrt(1.5)/2))
   return group
  STAGES[9]=(137,corrected)
  super().construct()

class Shot27(ChapterScene):shot=26
class Shot28(ChapterScene):shot=27
