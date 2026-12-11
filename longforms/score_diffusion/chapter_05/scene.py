"""60-second chapter: a fixed probe reveals time-dependent scores."""
import os,sys,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('noise_chapter',HERE.parent/'chapter_04/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
shared=previous.shared
score=previous.score;gradient=previous.gradient;density=previous.density;txt=previous.txt
BLUE=previous.BLUE;GREEN=previous.GREEN;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;PURPLE=previous.PURPLE
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0C111B'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
PROBE=np.array([1.15,.3])
def s_at(point,r):
 a,b=previous.coefficients(r);return score(*point,a,b)
def timed_density(x,y,r):
 a,b=previous.coefficients(r);v=.36*a*a+b*b
 return sum(w*np.exp(-((np.asarray(x)-a*mu)**2+np.asarray(y)**2)/(2*v))/(2*np.pi*v) for w,mu in [(.3,-2.2),(.7,2.2)])
def pos(point,center=(0,.5),scale=1):return np.array([center[0]+point[0]*1.32*scale,center[1]+point[1]*scale,0])
def heatmap(r,center=(0,.5),scale=1):
 xx,yy=np.meshgrid(np.linspace(-4.5,4.5,110),np.linspace(2.4,-2.4,65))
 strength=np.clip(timed_density(xx,yy,r)/.31,0,1)**.65
 bg=np.array([12,17,27]);hi=np.array([40,105,120])
 arr=np.uint8(bg+(hi-bg)*strength[:,:,None])
 return ImageMobject(arr).set_width(9*1.32*scale).stretch_to_fit_height(4.8*scale).move_to([*center,0])
def field(r,center=(0,.5),scale=1,opacity=1):
 g=VGroup()
 for x in np.arange(-4,4.1,.8):
  for y in np.arange(-2,2.1,.8):
   v=s_at([x,y],r)*.11
   start=pos([x,y],center,scale);end=pos(np.array([x,y])+v,center,scale)
   if np.linalg.norm(end-start)<.002:continue
   g.add(Arrow(start,end,buff=0,color=GREEN,stroke_width=2,max_tip_length_to_length_ratio=.3,max_stroke_width_to_length_ratio=80))
 return g.set_opacity(opacity)
def probe_arrow(r,center=(0,.5),scale=1,color=GREEN,factor=.65):
 start=pos(PROBE,center,scale);end=pos(PROBE+factor*s_at(PROBE,r),center,scale)
 return Arrow(start,end,buff=0,color=color,stroke_width=5,max_tip_length_to_length_ratio=.22,max_stroke_width_to_length_ratio=80)
def probe_mark(center=(0,.5),scale=1):
 p=pos(PROBE,center,scale)
 return VGroup(Dot(p,color=GOLD,radius=.06),Circle(radius=.16,color=GOLD,stroke_width=1.5).move_to(p))
def vector_readout(r,x=4.6,y=-1.8):
 v=s_at(PROBE,r)
 return txt(f's = ({v[0]:.3f}, {v[1]:.3f})',x,y,29,GREEN)

class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('노이즈 수준과 스코어 벡터장',-4.9,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
  self.caprows=[r for r in DATA['sentences'] if row['start']<=r['start']<row['end']]
  caps=VGroup();audit=[]
  for r in self.caprows:
   c=txt('\n'.join(textwrap.wrap(r['text'],width=44,break_long_words=False)),0,-3.65,25).set_z_index(101)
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
  for r,x in [(0,-5),(.5,0),(1,5)]:
   self.add(heatmap(r,(x,.65),.34),field(r,(x,.65),.34),txt(f'r = {r:g}',x,2.6,27,DIM))
  self.play(FadeIn(txt('pₜ(x)  →  ∇ log pₜ(x)',0,3.15,30,BLUE)),run_time=.6)
  self.add(txt('각 중간 분포에 대응하는 벡터장',0,-1.75,32,GREEN))
 def s2(self):
  t=ValueTracker(0);center=(-3.7,.6);scale=.55
  h=always_redraw(lambda:heatmap(t.get_value(),center,scale))
  f=always_redraw(lambda:field(t.get_value(),center,scale))
  ax,_=previous.previous.graph(lambda x:previous.forward_marginal(x,0),3.7,.6,5.9,2.9,(0,.5),xrange=(-6,6))
  curve=always_redraw(lambda:ax.plot(lambda x:previous.forward_marginal(x,t.get_value()),x_range=[-6,6,.06],color=BLUE,stroke_width=3))
  self.add(h,f,ax,curve,txt('분포와 함께 변하는 스코어',0,3.05,31,GREEN))
  self.add(always_redraw(lambda:txt(f'노이즈 수준 r = {t.get_value():.2f}',0,-1.65,29,DIM)))
  self.add(txt('표시 배율은 고정 · 방향과 크기를 실제 계산',0,-2.35,25,DIM))
  self.play(t.animate.set_value(.5),run_time=3,rate_func=linear)
  self.play(t.animate.set_value(1),run_time=4,rate_func=linear)
 def s3(self):
  self.add(heatmap(0),field(0,opacity=.3))
  self.play(FadeIn(probe_mark()),run_time=.5)
  self.play(GrowArrow(probe_arrow(0)),run_time=.7)
  self.add(txt('고정된 위치  x* = (1.15, 0.30)',0,3.05,32,GOLD),txt('관측점의 위치는 움직이지 않습니다',0,-2.3,27,DIM))
 def s4(self):
  t=ValueTracker(0)
  h=always_redraw(lambda:heatmap(t.get_value()))
  f=always_redraw(lambda:field(t.get_value(),opacity=.25))
  a=always_redraw(lambda:probe_arrow(t.get_value()))
  centers=always_redraw(lambda:VGroup(*[Dot(pos([mu*np.sqrt(1-t.get_value()),0]),color=BLUE,radius=.065) for mu in [-2.2,2.2]]))
  self.add(h,f,centers,probe_mark(),a,Dot(pos([0,0]),color=DIM,radius=.035),txt('O',-.25,.2,24,DIM))
  self.add(txt('고정 위치  (1.15, 0.30)',0,3.05,30,GOLD))
  self.add(always_redraw(lambda:vector_readout(t.get_value(),0,-1.9)),always_redraw(lambda:txt(f'r = {t.get_value():.2f}',0,2.45,27,DIM)))
  self.to(2)
  self.play(t.animate.set_value(.6),run_time=3,rate_func=linear)
  self.play(t.animate.set_value(1),run_time=3,rate_func=linear)
  self.add(txt('표준정규분포에서는 s(x) = −x',0,-2.55,28,GREEN))
 def s5(self):
  p=pos(PROBE,(-3.8,.65),.7)
  self.add(Dot(p,color=GOLD,radius=.07),txt('위치는 동일',-3.8,2.75,30,GOLD))
  for r,col in [(0,GREEN),(.6,PURPLE),(1,DIM)]:
   a=probe_arrow(r,(-3.8,.65),.7,col,.8)
   self.play(GrowArrow(a),run_time=.5)
  graphmod=previous.previous
  ax,_=graphmod.graph(lambda r:s_at(PROBE,r)[0],3.7,.6,5.8,2.9,(-1.5,3.3),xrange=(0,1))
  c1=ax.plot(lambda r:s_at(PROBE,r)[0],x_range=[0,1,.01],color=BLUE,stroke_width=3)
  c2=ax.plot(lambda r:s_at(PROBE,r)[1],x_range=[0,1,.01],color=GREEN,stroke_width=3)
  self.play(FadeIn(ax),Create(c1),Create(c2),run_time=1)
  self.add(txt('첫째 성분',2.3,-1.65,25,BLUE),txt('둘째 성분',5.1,-1.65,25,GREEN),txt('노이즈 수준 r',3.7,-2.25,24,DIM),txt('같은 위치 · 서로 다른 스코어',0,3.2,31))
 def s6(self):
  left=RoundedRectangle(width=4.4,height=1.2,corner_radius=.15,color=BLUE).move_to([-3.5,2,0]);right=left.copy().set_color(DIM).move_to([3.5,2,0])
  box=RoundedRectangle(width=5,height=1.35,corner_radius=.15,color=GREEN).move_to([0,-.1,0])
  self.play(Create(left),Create(right),FadeIn(txt('x = (x₁, x₂)',-3.5,2,33,BLUE)),FadeIn(txt('t',3.5,2,36,DIM)),run_time=.8)
  self.play(Create(Line([-3.5,1.4,0],[-3.5,.8,0],color=DIM)),Create(Line([3.5,1.4,0],[3.5,.8,0],color=DIM)),Create(Line([-3.5,.8,0],[3.5,.8,0],color=DIM)),run_time=.6)
  self.play(Create(box),GrowArrow(Arrow([0,.8,0],[0,.575,0],buff=0,color=DIM)),FadeIn(txt('s(x, t)',0,-.1,38,GREEN)),run_time=.7)
  self.add(txt('s(x, t) = ∇ₓ log pₜ(x)',0,-1.55,35,GREEN))
  self.to(4)
  self.play(FadeIn(txt('t：확산의 진행 정도 → 노이즈 수준',0,-2.35,27,DIM)),run_time=.6)
  self.add(txt('공간의 위치',-3.5,3.05,26,BLUE),txt('확산 시간',3.5,3.05,26,DIM))
 def s7(self):
  for r,x in [(0,-5),(.6,0),(1,5)]:
   self.add(heatmap(r,(x,.75),.34),field(r,(x,.75),.34),txt(f's(x, t)   ·   r = {r:g}',x,2.6,25,GREEN))
  self.play(Create(DashedLine([6,-1.65,0],[-6,-1.65,0],color=GOLD)),run_time=.8)
  self.add(txt('분포를 역순으로 연결하려면, 각 시간의 스코어가 필요합니다',0,-2.35,28,GOLD))
 def s8(self):
  w=shared.wire().scale(.45).move_to([-3.8,.6,0]);samples=previous.cloud(previous.X0,BLUE,(3.8,.6),.45)
  title=txt('알고 있던 밀도함수',-3.8,2.9,29,BLUE)
  formula=txt('pₜ(x) → log pₜ(x) → s(x,t)',0,-1.5,30,GREEN)
  self.add(w,samples,title,txt('실제로 주어진 표본',3.8,2.9,29,BLUE),formula)
  self.to(4)
  unknown=txt('pₜ(x) ?',-3.8,.6,42,GOLD)
  self.play(FadeOut(w),FadeOut(formula),FadeIn(unknown),run_time=.7)
  self.to(7)
  # Conceptual image tiles, not a claim to display a real training dataset.
  tiles=Group()
  base=shared.landscape()
  for i in range(6):
   arr=np.clip(base*np.array([.8+i*.035,.95,1.05-i*.025]),0,255).astype(np.uint8)
   tile=ImageMobject(arr).set_height(.85).move_to([-5.1+(i%3)*1.2,.95-(i//3)*1.05,0]);tiles.add(tile)
  self.play(FadeOut(unknown),FadeIn(tiles),Transform(title,txt('이미지 데이터도 표본만 주어집니다',-3.8,2.9,26,BLUE)),run_time=.7)
  self.add(txt('이미지 표본의 개념도',-3.9,-1,23,DIM),txt('알려진 것: 표본   /   알려지지 않은 것: 밀도함수',0,-2.35,28))
 def s9(self):
  samples=previous.cloud(previous.X0,BLUE,(-3.8,.6),.45);f=field(0,(3.8,.6),.48,opacity=.4)
  self.add(samples,f,txt('데이터 표본',-3.8,2.8,30,BLUE),txt('학습할 스코어',3.8,2.8,30,GREEN))
  self.play(Create(DashedLine([-1.25,.6,0],[1.25,.6,0],color=DIM)),FadeIn(txt('?',0,1.25,52,GOLD)),run_time=.7)
  self.add(txt('밀도를 직접 계산하지 않고 배울 수 있을까?',0,-1.75,34,GOLD))
  self.to(3.5)
  self.play(FadeOut(f),run_time=.5)
  p=pos(previous.X0[350],(-3.8,.6),.45);self.add(Dot(p,color=GOLD,radius=.06))
class Shot01(ChapterScene):shot=1
class Shot02(ChapterScene):shot=2
class Shot03(ChapterScene):shot=3
class Shot04(ChapterScene):shot=4
class Shot05(ChapterScene):shot=5
class Shot06(ChapterScene):shot=6
class Shot07(ChapterScene):shot=7
class Shot08(ChapterScene):shot=8
class Shot09(ChapterScene):shot=9
