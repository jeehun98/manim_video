"""86 seconds: log-density geometry and coordinate score; no estimated timing."""
import os,sys,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('density_intro',HERE.parent/'chapter_00/scene.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0C111B'
txt=shared.txt;density=shared.density;gradient=shared.gradient;project=shared.project
BLUE=shared.BLUE;GREEN=shared.GREEN;GOLD=shared.GOLD;DIM=shared.DIM;INK=shared.INK;PURPLE='#B18CFF'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
RANDOM_PARTICLES=np.random.default_rng(319).uniform([-4.5,-2],[4.5,2],(65,2))
def normal(x):return np.exp(-np.asarray(x)**2/2)/np.sqrt(2*np.pi)
def deriv(x):return -np.asarray(x)*normal(x)
def lognormal(x):return -np.asarray(x)**2/2-.5*np.log(2*np.pi)
def score(x,y,alpha=1.,noise_std=0.):
 """Stable posterior-weighted mixture score, also valid for Gaussian corruption."""
 var=.36*alpha**2+noise_std**2
 assert var>0
 mus=np.array([[-2.2*alpha,0],[2.2*alpha,0]])
 z=np.array([x,y]);logw=np.log([.3,.7])-np.sum((mus-z)**2,axis=1)/(2*var)
 w=np.exp(logw-np.max(logw));w/=w.sum()
 return (w@mus-z)/var
def frac(a,b,x=0,y=0,color=INK,size=30):
 top=txt(a,0,.26,size,color);bottom=txt(b,0,-.26,size,color)
 w=max(top.width,bottom.width)+.16
 return VGroup(top,Line([-w/2,0,0],[w/2,0,0],color=color),bottom).move_to([x,y,0])
def graph(fn,x=0,y=0,width=11,height=2,yrange=(0,.45),color=BLUE,xrange=(-4,4)):
 ax=Axes(x_range=[*xrange,1],y_range=[*yrange,(yrange[1]-yrange[0])/2],x_length=width,y_length=height,tips=False,axis_config={'color':DIM,'stroke_width':1,'include_ticks':False}).move_to([x,y,0])
 c=ax.plot(fn,x_range=[*xrange,.04],color=color,stroke_width=3)
 return ax,c
def tangent(ax,x,fn,df,color=GOLD):
 h=.28
 return VGroup(Dot(ax.c2p(x,fn(x)),color=color,radius=.055),Line(ax.c2p(x-h,fn(x)-h*df(x)),ax.c2p(x+h,fn(x)+h*df(x)),color=color,stroke_width=3))
def horizontal_arrow(start,delta,color=GREEN):
 if abs(delta)<.002:return Dot(start,color=color,radius=.012)
 return Arrow(start,np.asarray(start)+[delta,0,0],buff=0,color=color,stroke_width=3,max_tip_length_to_length_ratio=.3)
def arrowline(fn,y,scale=1.,xs=(-4,-3,-2,-1,1,2,3,4),xscale=1.3):
 return VGroup(*[horizontal_arrow([x*xscale,y,0],scale*fn(x)) for x in xs])
def field(lam=1,scale=.085):
 """All arrows share a single linear scale; no magnitude clipping."""
 g=VGroup()
 for x in np.arange(-4.5,4.6,.6):
  for y in np.arange(-2.1,2.2,.6):
   p=density(x,y);v=score(x,y)*p**(1-lam)*scale
   v[0]*=1.32;start=project(x,y)
   if np.linalg.norm(v)<.002:g.add(Dot(start,radius=.004,color=GREEN))
   else:g.add(Arrow(start,start+np.r_[v,0],buff=0,color=GREEN,stroke_width=2,max_tip_length_to_length_ratio=.3))
 return g
def field_panel(lam,center,scale):
 bg=shared.contours().set_stroke(opacity=.14)
 return VGroup(bg,field(lam,scale)).scale(.48,about_point=[0,.35,0]).shift(np.asarray(center)-[0,.35,0])
class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('로그 확률밀도와 스코어',-5.35,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
  self.caprows=[r for r in DATA['sentences'] if row['start']<=r['start']<row['end']]
  caps=VGroup();audit=[]
  for r in self.caprows:
   c=txt('\n'.join(textwrap.wrap(r['text'],width=38,break_long_words=False)),0,-3.65,25).set_z_index(101)
   assert c.width<14.8 and c.get_bottom()[1]>-4.35
   audit.append(dict(**r,bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]))
   c.set_opacity(1 if r is self.caprows[0] else 0);caps.add(c)
  def update_captions(group):
   absolute=row['start']+self.time
   for c,r in zip(group,self.caprows):c.set_opacity(1 if r['start']<=absolute<r['end'] else 0)
  caps.add_updater(update_captions)
  plate=Rectangle(width=15.2,height=1.65,fill_color='#0C111B',fill_opacity=.98,stroke_width=0).move_to([0,-3.7,0]).set_z_index(100)
  self.add(plate,caps);getattr(self,'s'+str(self.shot))();self.to(row['end']-row['start'])
  out=Path(os.getenv('SD_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(row['id']+'.json')).write_text(json.dumps(audit,ensure_ascii=False),encoding='utf-8')
 def s1(self):
  w=shared.wire().scale(.4).move_to([-3.9,.8,0]);self.add(w,txt('2차원 혼합분포',-3.9,-1.2,28,BLUE))
  ax,c=graph(normal,3.6,.8,5,2.8)
  self.play(FadeIn(ax),Create(c),GrowArrow(Arrow([-1,.8,0],[.7,.8,0],color=DIM)),run_time=1.4)
  self.play(FadeIn(txt('단순한 1차원 예제',3.6,-1.2,28,BLUE)),FadeIn(txt('p(x) = exp(−x²/2) / √(2π)',0,-2.3,30)),run_time=.7)
 def s2(self):
  ax,c=graph(normal,0,1.5,11,2.4);self.add(ax,c,txt('p(x)',-6.5,2.8,27,BLUE))
  tracker=ValueTracker(1)
  mark=always_redraw(lambda:tangent(ax,tracker.get_value(),normal,deriv))
  self.add(mark);self.play(tracker.animate.set_value(3.5),run_time=3)
  dax,dc=graph(deriv,0,-.8,11,1.6,(-.27,.27),GREEN)
  self.play(FadeIn(dax),Create(dc),FadeIn(txt('p′(x) = −x p(x)',0,-2.2,30,GREEN)),run_time=1.4)
  self.to(6)
  self.play(FadeOut(dax),FadeOut(dc),FadeIn(arrowline(deriv,-.8)),run_time=.8)
  self.add(txt('중심을 향하지만, 바깥쪽에서는 매우 작음',0,-1.55,27,DIM))
 def s3(self):
  ax,c=graph(normal,-3.7,.6,5.5,3,(0,.45));self.add(ax,c,txt('p(x)',-3.7,2.9,30,BLUE))
  bx,d=graph(lognormal,3.7,.6,5.5,3,(-9.5,0),PURPLE)
  self.play(FadeIn(bx),Create(d),GrowArrow(Arrow([-.7,.6,0],[.7,.6,0],color=DIM)),run_time=1.5)
  self.add(txt('log p(x)',3.7,2.9,30,PURPLE))
  pairs=VGroup(*[Dot(ax.c2p(x,normal(x)),color=GOLD,radius=.06) for x in [-3,0,3]])
  self.add(pairs);self.play(Transform(pairs,VGroup(*[Dot(bx.c2p(x,lognormal(x)),color=GOLD,radius=.06) for x in [-3,0,3]])),run_time=1)
  self.to(3)
  formula=txt('log p(x) = −x²/2 − ½ log(2π)',0,-1.9,32,PURPLE)
  self.play(FadeIn(formula),run_time=.5);self.to(7)
  self.play(Transform(formula,txt('d/dx log p(x) = −x',0,-1.9,36,GREEN)),run_time=.7)
  self.add(txt('가로 좌표는 유지 · 세로축 범위는 별도',0,-2.6,23,DIM))
 def s4(self):
  self.add(txt('확률밀도의 기울기  p′(x) = −x p(x)',0,3,29,BLUE),txt('로그밀도의 기울기  (log p)′(x) = −x',0,.15,29,PURPLE))
  for yy in [1.65,-1.25]:self.add(Line([-6,yy,0],[6,yy,0],color=DIM,stroke_width=1))
  upper=arrowline(deriv,1.65,scale=.75)
  lower=VGroup(*[horizontal_arrow([x*1.3,-1.15-(abs(x)%2)*.36,0],-.75*x) for x in [-4,-3,-2,-1,1,2,3,4]])
  self.play(FadeIn(upper),run_time=1);self.play(FadeIn(lower),run_time=1.3)
  self.add(txt('두 줄에 같은 길이 배율 적용',0,-2.35,25,DIM))
  self.add(*[txt(str(x),x*1.3,-1.9,20,DIM) for x in [-4,-2,0,2,4]])
  self.to(5.5);self.play(FadeIn(txt('방향은 유지 · 크기는 변화',0,2.35,30,GOLD)),run_time=.6)
 def s5(self):
  path=VGroup(txt('x',-4.7,2.3,36),txt('→',-2.8,2.3,32,DIM),txt('p(x)',-.7,2.3,36,BLUE),txt('→',1.4,2.3,32,DIM),txt('log p(x)',4,2.3,36,PURPLE))
  self.play(FadeIn(path),run_time=.6);self.to(3)
  one=VGroup(txt('d/dx log p(x) =',-2.4,.7,34),frac('p′(x)','p(x)',2.1,.7,GREEN,32))
  self.play(FadeIn(one),run_time=.6);self.to(6)
  two=VGroup(txt('∇ log p(x) =',-2.3,.7,34),frac('∇p(x)','p(x)',2.1,.7,GREEN,32))
  self.play(Transform(one,two),FadeIn(txt('p(x) > 0',4.7,.7,28,GOLD)),run_time=.7)
  original=horizontal_arrow([-4,-1.1,0],.8)
  adjusted=original.copy();self.add(adjusted,txt('∇p',-5,-1.1,26,GREEN))
  self.to(8)
  for p in [2.,.5,.25]:
   target=horizontal_arrow([-4,-1.1,0],.8/p)
   label=txt(f'÷ {p:g}',.2,-1.1,30,BLUE)
   self.play(Transform(adjusted,target),FadeIn(label),run_time=.6);self.remove(label)
  self.add(txt('p > 1이면 축소 · 0 < p < 1이면 확대',0,-2.25,27,DIM))
 def s6(self):
  bars=VGroup()
  for x,h in [(-3.8,.2),(3.8,.02)]:
   b=Rectangle(width=1.2,height=h*10,fill_color=BLUE,fill_opacity=.65,stroke_width=0).move_to([x,-.6+h*5,0])
   bars.add(b);self.add(txt(f'{h:.2f} → {h+.02:.2f}',x,-1.3,30,BLUE))
  self.play(FadeIn(bars),run_time=.6)
  increments=VGroup(*[Rectangle(width=1.2,height=.2,fill_color=GOLD,fill_opacity=1,stroke_width=0).move_to([x,-.6+h*10+.1,0]) for x,h in [(-3.8,.2),(3.8,.02)]])
  self.play(FadeIn(increments),run_time=.6)
  self.add(txt('+0.02',-3.8,2.2,28,GOLD),txt('+0.02',3.8,2.2,28,GOLD),txt('10%',-3.8,-2.05,34,GOLD),txt('100%',3.8,-2.05,34,GOLD))
  self.to(3)
  self.play(FadeIn(txt('같은 변화량, 다른 상대적 비율',0,3,30)),run_time=.5)
  self.add(txt('막대는 유한 변화량의 예시 · 로그미분은 국소 변화율',0,-2.65,21,DIM))
 def s7(self):
  definition=VGroup(txt('s(x) = ∇ log p(x)',0,2.65,39,GREEN),txt('스코어 함수',0,1.55,34),txt('데이터 좌표에 대한 로그밀도의 기울기',0,.65,27,DIM))
  self.play(FadeIn(definition),run_time=.7);self.to(5)
  self.play(FadeOut(definition),run_time=.5)
  left=field_panel(0,[-3.8,.75,0],1.25)
  right=field_panel(0,[3.8,.75,0],1.25)
  labels=VGroup(txt('확률밀도의 기울기',-3.8,2.85,29,BLUE),txt('스코어 벡터장',3.8,2.85,29,GREEN),txt('∇p(x)',-3.8,-1.15,29,BLUE),txt('∇ log p(x)',3.8,-1.15,29,GREEN))
  self.play(FadeIn(left),FadeIn(right),FadeIn(labels),run_time=.5)
  # Each frame is an actual p^(-lambda) gradient with a shared panel scale.
  for lam in [.25,.5,.75,1.]:
   scale=1.25*(.085/1.25)**lam
   self.play(Transform(right,field_panel(lam,[3.8,.75,0],scale)),run_time=.65)
  self.add(txt('좌: ×1.25  /  우: ×0.085 · 각 장 안에서는 동일한 선형 배율',0,-2.15,22,DIM))
  self.to(10.8)
  self.play(Create(Circle(radius=.17,color=GOLD).move_to([-1.329,1.47,0])),Create(Circle(radius=.17,color=GOLD).move_to([6.271,1.47,0])),run_time=.6)
  self.to(14)
  self.play(FadeIn(txt('현재 가우시안 혼합분포에서의 비교',0,3.25,25,GOLD)),run_time=.5)
 def s8(self):
  ax,c=graph(normal,0,.9,10,3,(0,.85));curves=VGroup(*[ax.plot(lambda x,k=k:k*normal(x),x_range=[-4,4,.04],color=col,stroke_width=3) for k,col in [(.5,DIM),(1,BLUE),(2,PURPLE)]])
  self.add(ax,curves,txt('밀도에 비례하는 함수:  0.5p(x), p(x), 2p(x)',0,3.1,28))
  self.to(3)
  bx,_=graph(lognormal,0,.9,10,3,(-10,1),PURPLE)
  logs=VGroup(*[bx.plot(lambda x,k=k:lognormal(x)+np.log(k),x_range=[-4,4,.04],color=col,stroke_width=3) for k,col in [(.5,DIM),(1,BLUE),(2,PURPLE)]])
  self.play(Transform(ax,bx),Transform(curves,logs),run_time=1.4)
  formula=txt('log(cp(x)) = log p(x) + log c',0,-1.35,31,PURPLE);self.play(FadeIn(formula),run_time=.5)
  self.to(7)
  tangents=VGroup(*[tangent(bx,1,lambda x,k=k:lognormal(x)+np.log(k),lambda x:-x,color=col) for k,col in [(.5,DIM),(1,BLUE),(2,PURPLE)]])
  self.play(FadeIn(tangents),run_time=.5);self.to(8.3)
  dx,_=graph(lambda x:-x,0,.9,10,3,(-4,4),GREEN)
  lines=VGroup(*[dx.plot(lambda x:-x,x_range=[-4,4,.04],color=col,stroke_width=3) for col in [DIM,PURPLE,GREEN]])
  self.play(FadeOut(tangents),Transform(ax,dx),Transform(curves,lines),Transform(formula,txt('d/dx log(cp(x)) = −x',0,-1.35,32,GREEN)),run_time=1)
  self.to(10)
  self.play(FadeOut(ax),FadeOut(curves),FadeOut(formula),run_time=.5)
  normalized=VGroup(txt('p(x) = q(x) / Z',0,1.9,37,BLUE),txt('Z = ∫ q(x) dx    ·    x에 무관한 상수',0,.75,29,DIM),txt('∇ log p = ∇ log q − ∇ log Z',0,-.35,34),txt('∇ log Z = 0',0,-1.25,29,GOLD))
  self.play(FadeIn(normalized),run_time=.6);self.to(13)
  self.play(FadeIn(txt('s(x) = ∇ log q(x)',0,-2.35,36,GREEN)),run_time=.5)
 def s9(self):
  self.add(shared.contours().set_stroke(opacity=.15),field())
  pts=RANDOM_PARTICLES
  particles=VGroup(*[Dot(project(x,y),radius=.038,color=GOLD) for x,y in pts])
  self.play(FadeIn(particles),run_time=.8)
  x,y=pts[18];p=project(x,y);v=score(x,y)*.1;v[0]*=1.32
  self.play(GrowArrow(Arrow(p,p+np.r_[v,0],buff=0,color=GOLD,stroke_width=4)),run_time=.7)
  self.add(txt('스코어 벡터장과 새로운 시작점',0,3.05,29,GREEN))
class Shot01(ChapterScene):shot=1
class Shot02(ChapterScene):shot=2
class Shot03(ChapterScene):shot=3
class Shot04(ChapterScene):shot=4
class Shot05(ChapterScene):shot=5
class Shot06(ChapterScene):shot=6
class Shot07(ChapterScene):shot=7
class Shot08(ChapterScene):shot=8
class Shot09(ChapterScene):shot=9
