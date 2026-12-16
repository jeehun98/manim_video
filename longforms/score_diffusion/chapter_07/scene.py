import os,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('ch6',HERE.parent/'chapter_06/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
txt=previous.txt;box=previous.box;neural=previous.neural
BLUE=previous.BLUE;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;PURPLE=previous.PURPLE;GREEN='#55D6A9'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
graph=previous.previous.previous.graph

def normal(x):return np.exp(-np.asarray(x)**2/2)/np.sqrt(2*np.pi)
def posterior(y,p=.5):
 a=p*normal(y-2);b=(1-p)*normal(y-4)
 return a/(a+b)
def mean_noise(y,p=.5):return y-4+2*posterior(y,p)
def loss(u,p=.5):return p*(u-1)**2+(1-p)*(u+1)**2
def score2(x,y,p=.3):
 point=np.array([x,y]);centers=np.array([[-1.76,0],[1.76,0]]);var=.5904
 logits=np.log([p,1-p])-np.sum((centers-point)**2,axis=1)/(2*var)
 weights=np.exp(logits-logits.max());weights/=weights.sum()
 return (weights@centers-point)/var
def field2(center,p=.3,score=False):
 g=VGroup()
 for x in np.linspace(-3.5,3.5,13):
  for y in np.linspace(-1.7,1.7,7):
   v=score2(x,y,p)*(1 if score else -.6)
   length=np.linalg.norm(v)
   if length<.03:continue
   v=v*.23/(1+.18*length)
   start=np.array([center[0]+.72*x,center[1]+.72*y,0])
   g.add(Arrow(start,start+np.r_[v,0],buff=0,color=GREEN if score else PURPLE,stroke_width=2,max_tip_length_to_length_ratio=.35))
 for x in [-1.76,1.76]:g.add(Circle(radius=.31,color=BLUE,stroke_opacity=.45).move_to([center[0]+.72*x,center[1],0]))
 return g

def numberline(y=.5):
 ax=NumberLine(x_range=[-2,2,1],length=10,color=DIM).move_to([0,y,0])
 labels=VGroup(*[txt(str(i),ax.n2p(i)[0],y-.45,25,DIM) for i in [-2,-1,0,1,2]])
 return ax,labels
class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('조건부 기댓값과 노이즈 예측',-5,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  self.add(txt('하나의 관측값, 여러 가능한 원본',0,2.5,36,GOLD),txt('일차원 예제로 살펴보기',0,.9,40),txt('X ∈ {2, 4}     →     Y = X + ε',0,-.8,38,BLUE))
 def s2(self):
  ax,curve=graph(normal,x=3.6,y=.4,width=6,height=2.8,yrange=(0,.45))
  self.add(ax,curve,txt('원본의 확률분포',-3.8,2.8,32,BLUE),txt('독립인 가우시안 노이즈',3.6,2.8,30,DIM))
  for x,label in [(-5,'2'),(-2.6,'4')]:
   self.add(Line([x,-.8,0],[x,1.4,0],color=BLUE,stroke_width=5),Dot([x,1.4,0],color=BLUE),txt('50%',x,1.8,26,BLUE),txt(label,x,-1.2,29))
  self.add(txt('P(X=2) = P(X=4) = 1/2',-3.8,-2.1,27),txt('ε ~ N(0, 1)',3.6,-1.6,31,DIM),txt('Y = X + ε  ·  원본 축소 없음',3.6,-2.35,26,GOLD))
 def s3(self):
  self.add(txt('관측값 Y = 3',0,2.9,37,GOLD),Line([-5,.5,0],[5,.5,0],color=DIM))
  for x,label,c in [(-3,'2',BLUE),(0,'3',GOLD),(3,'4',BLUE)]:self.add(Dot([x,.5,0],color=c,radius=.09),txt(label,x,-.1,31,c))
  self.play(GrowArrow(Arrow([-3,.7,0],[-.1,.7,0],buff=0,color=DIM)),GrowArrow(Arrow([3,1,0],[.1,1,0],buff=0,color=DIM)),run_time=.8)
  self.add(txt('+1',-1.5,1.3,31),txt('−1',1.5,1.6,31),txt('2 + 1 = 3',-3,-1.5,33,BLUE),txt('4 − 1 = 3',3,-1.5,33,BLUE),txt('원본은 관측되지 않습니다',0,-2.45,28,DIM))
 def s4(self):
  ax,c=graph(lambda y:normal(y-2),y=.5,width=11,height=2.5,yrange=(0,.45),xrange=(0,6))
  c2=ax.plot(lambda y:normal(y-4),x_range=[0,6],color=PURPLE)
  self.add(ax,c,c2,DashedLine(ax.c2p(3,0),ax.c2p(3,.43),color=GOLD),Dot(ax.c2p(3,float(normal(1))),color=GOLD))
  self.add(txt('p(y | X=2)',-3.7,2.8,29,BLUE),txt('p(y | X=4)',3.7,2.8,29,PURPLE),txt('같은 사전확률 × 같은 우도',0,-1.6,31,GOLD),txt('P(X=2 | Y=3) = P(X=4 | Y=3) = 1/2',0,-2.4,29))
 def s5(self):
  self.add(box('관측 Y = 3',0,2.5,4,1,GOLD),box('εθ(3) = ?',0,.8,5,1.2,PURPLE),txt('가능한 정답',0,-.7,29,DIM),txt('−1  (50%)',-3,-1.7,35),txt('+1  (50%)',3,-1.7,35))
 def s6(self):
  ax,c=graph(loss,y=-.1,width=10,height=3,yrange=(0,5.2),xrange=(-2,2),color=GOLD)
  u=ValueTracker(1.4);dot=always_redraw(lambda:Dot(ax.c2p(u.get_value(),loss(u.get_value())),color=PURPLE,radius=.09))
  self.add(ax,c,dot,txt('L(u) = ½(u−1)² + ½(u+1)² = u² + 1',0,2.9,32,GOLD),always_redraw(lambda:txt(f'예측 u = {u.get_value():.2f}     L(u) = {loss(u.get_value()):.2f}',0,-2.15,31,PURPLE)))
  self.play(u.animate.set_value(-.8),run_time=2.2);self.play(u.animate.set_value(0),run_time=2)
  self.add(txt('최솟값: u* = 0',0,1.9,31,PURPLE))
 def s7(self):
  ax,labels=numberline(1);self.add(ax,labels)
  for u,c in [(-1,DIM),(0,PURPLE),(1,DIM)]:self.add(Dot(ax.n2p(u),radius=.09,color=c))
  self.add(txt('가능한 정답',-2.5,2.1,28,DIM),txt('가능한 정답',2.5,2.1,28,DIM),txt('최적의 예측',0,-.1,31,PURPLE))
  for i,(u,l) in enumerate([(-1,2),(0,1),(1,2)]):
   y=-1.1-i*.55;self.add(txt(f'u = {u:+d}',-4.8,y,25,DIM),Rectangle(width=l*3,height=.23,color=PURPLE if u==0 else DIM,fill_opacity=.8).move_to([-2+l*1.5,y,0]),txt(f'L = {l}',5,y,25))
 def s8(self):
  p=ValueTracker(.5)
  def display():
   v=p.get_value();g=VGroup(txt('원본의 사전확률',-3.4,2.9,30,BLUE),txt('Y=3에서 가능한 노이즈',3.3,2.9,28,DIM))
   for x,h,label in [(-4.5,v,'X=2'),(-2.3,1-v,'X=4')]:
    g.add(Rectangle(width=.8,height=max(.01,2.4*h),color=BLUE,fill_opacity=.7).move_to([x,.2+1.2*h,0]),txt(f'{h:.0%}',x,.6+2.4*h,26,BLUE),txt(label,x,-.3,27))
   g.add(txt(f'ε=+1: {v:.0%}     ε=−1: {1-v:.0%}',3.3,1.6,29),txt(f'u* = {v:.2f} × 1 + {1-v:.2f} × (−1)',3.3,.3,28,PURPLE),txt(f'= {2*v-1:+.2f}',3.3,-.65,38,PURPLE),txt('Y=3에서는 두 우도가 같으므로 사후확률 = 사전확률',0,-2.25,26,DIM))
   return g
  self.add(always_redraw(display));self.to(3);self.play(p.animate.set_value(.8),run_time=3);self.to(9)
 def s9(self):
  y=ValueTracker(3)
  ax,c=graph(lambda z:.8*normal(z-2),y=1,width=10.5,height=2.2,yrange=(0,.35),xrange=(0,6))
  self.add(ax,c,ax.plot(lambda z:.2*normal(z-4),x_range=[0,6],color=PURPLE),txt('사전확률 × 우도',0,3.05,32,GOLD),txt('0.8 × p(y | X=2)',-3,2.5,25,BLUE),txt('0.2 × p(y | X=4)',3,2.5,25,PURPLE))
  self.add(always_redraw(lambda:DashedLine(ax.c2p(y.get_value(),0),ax.c2p(y.get_value(),.33),color=GOLD)),always_redraw(lambda:txt(f'관측 y = {y.get_value():.2f}     사후확률: {posterior(y.get_value(),.8):.1%} / {1-posterior(y.get_value(),.8):.1%}',0,-1.05,28)),always_redraw(lambda:txt(f'최적 노이즈 예측 = {mean_noise(y.get_value(),.8):.3f}',0,-2,32,PURPLE)))
  self.play(y.animate.set_value(4),run_time=3.5)
 def s10(self):
  w=float(posterior(4,.8))
  self.add(box('관측 Y = 4',0,2.8,4,.9,GOLD),box(f'X=2 → ε=2\n확률 {w:.3f}',-3.4,1,5.2,1.5,BLUE),box(f'X=4 → ε=0\n확률 {1-w:.3f}',3.4,1,5.2,1.5,BLUE))
  self.play(FadeIn(box(f'2 × {w:.3f} + 0 × {1-w:.3f} ≈ 0.702',0,-.9,10,1.1,PURPLE,31)),run_time=.7)
  self.add(txt('E[ε | Y=4] ≈ 0.702',0,-2.25,34,PURPLE))
 def s11(self):
  self.add(txt('가능한 정답들의 확률적 무게중심',0,2.5,35,PURPLE),txt('m(y) = E[ε | Y=y]',0,1.2,37,PURPLE))
  self.play(FadeIn(txt('E[(u−ε)² | Y=y] = (u−m(y))² + Var(ε | Y=y)',0,-.2,30)),run_time=.8)
  self.add(txt('u에 따라 변하는 항',-3.3,-1.1,26,GOLD),txt('u와 무관한 항',4,-1.1,26,DIM),box('최소화하는 답: u*(y) = E[ε | Y=y]',0,-2.15,11,.95,PURPLE,31))
 def s12(self):
  self.add(box('관측 y',-4.8,1.5,3,.9,GOLD),neural(0,1.5,1.15),box('εθ(y)',4.8,1.5,3,.9,PURPLE),Arrow([-3.2,1.5,0],[-2,1.5,0],color=GOLD),Arrow([2,1.5,0],[3.2,1.5,0],color=PURPLE))
  self.add(txt('εθ(y) ≈ E[ε | Y=y]',0,-.3,38,PURPLE),txt('시간을 포함한 문제에서는',0,-1.35,27,DIM),txt('εθ(xₜ, t) ≈ E[ε | Xₜ=xₜ]',0,-2.2,34,PURPLE),txt('학습 목표의 개념도',0,3,24,DIM))
 def s13(self):
  p=ValueTracker(.5)
  ax,c=graph(lambda z:mean_noise(z),x=0,y=.6,width=10,height=2.4,yrange=(-2,2),xrange=(0,6),color=PURPLE)
  dynamic=always_redraw(lambda:ax.plot(lambda z:mean_noise(z,p.get_value()),x_range=[0,6],color=PURPLE))
  self.add(ax,dynamic,txt('각 관측값에서 가능한 노이즈의 조건부 평균',0,2.95,30,PURPLE),always_redraw(lambda:txt(f'P(X=2) = {p.get_value():.0%}     P(X=4) = {1-p.get_value():.0%}',0,-1.4,29,BLUE)),txt('동일한 가우시안 노이즈 · 원본의 분포만 변경',0,-2.3,28,DIM))
  self.play(p.animate.set_value(.85),run_time=2)
  self.to(4)
  self.remove(*[m for m in self.mobjects if not any(sm.z_index>=99 for sm in m.get_family()) and m not in self.mobjects[:2]])
  self.add(field2((-3.6,.7),.3),field2((3.6,.7),.7),txt('원본 분포 30 : 70',-3.6,2.8,29,BLUE),txt('원본 분포 70 : 30',3.6,2.8,29,BLUE),txt('2차원에서도 원본의 분포가 예측 벡터장을 바꿉니다',0,-1.65,29,PURPLE),txt('이상적인 노이즈 예측 · 해석적 계산 · aₜ=0.8, bₜ=0.6',0,-2.35,24,DIM))
 def s14(self):
  self.add(field2((-3.6,.8),.3),field2((3.6,.8),.3,True),txt('노이즈 예측 벡터장',-3.6,2.9,30,PURPLE),txt('스코어 벡터장',3.6,2.9,30,GREEN),txt('E[ε | Xₜ=xₜ]',-3.6,-1.1,30,PURPLE),txt('∇ log pₜ(xₜ)',3.6,-1.1,30,GREEN),txt('같은 관측 분포에서 직접 연결되는 두 벡터장',0,-2,30,GOLD),txt('표시 길이는 가독성을 위해 압축 · 두 장의 방향은 반대',0,-2.6,22,DIM))
class Shot01(ChapterScene):shot=1
class Shot02(ChapterScene):shot=2
class Shot03(ChapterScene):shot=3
class Shot04(ChapterScene):shot=4
class Shot05(ChapterScene):shot=5
class Shot06(ChapterScene):shot=6
class Shot07(ChapterScene):shot=7
class Shot08(ChapterScene):shot=8
class Shot09(ChapterScene):shot=9
class Shot10(ChapterScene):shot=10
class Shot11(ChapterScene):shot=11
class Shot12(ChapterScene):shot=12
class Shot13(ChapterScene):shot=13
class Shot14(ChapterScene):shot=14
