import os,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('score_long',ROOT/'longforms/score_diffusion/chapter_11/scene.py')
visual=importlib.util.module_from_spec(spec);spec.loader.exec_module(visual)
long=visual.previous;core=long.previous.experiment
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('SD_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30;config.background_color='#0C111B'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
BLUE=visual.BLUE;GOLD=visual.GOLD;DIM=visual.DIM;INK=visual.INK;GREEN=visual.GREEN;PURPLE=visual.PURPLE;ORANGE=visual.ORANGE
GEN=long.GEN;ORIGINAL=GEN['original'][:240]
NOISE=np.random.default_rng(1701).standard_normal(ORIGINAL.shape)

def txt(s,x=0,y=0,size=29,color=INK):return visual.txt(s,x,y,size,color)
def box(s,x,y,w=6.5,h=.85,color=INK,size=28):
 return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.1,color=color,stroke_width=1.3),txt(s,0,0,size,color)).move_to([x,y,0])
def pos(v,center=(-.2,1.5),scale=.85):return np.r_[np.asarray(center)+scale*np.asarray(v),0]
def arrow(v,start,scale=1,color=GREEN):return long.arrow(v,start,scale,color)
def cloud(points,center=(-.2,1.5),scale=.85,color=BLUE):return VGroup(*[Dot(pos(p,center,scale),radius=.032,color=color) for p in points])
def graph(fn,center=(-.2,1),width=6.7,height=2.5,xrange=(-4,4),yrange=(0,.5),color=BLUE):
 return long.graph(fn,x=center[0],y=center[1],width=width,height=height,xrange=xrange,yrange=yrange,color=color)
def score(points,r=0):return core.score(np.asarray(points),-.5*np.log(max(1-r,1e-12)))
GRID=np.array([[x,y] for x in np.linspace(-3.5,3.5,11) for y in np.linspace(-1.7,1.7,7)])
def field(r=0,center=(-.2,1.5),spatial=.9,vs=.12,mode='score'):
 values=score(GRID,r)
 if mode=='noise':values=-np.sqrt(r)*values
 return VGroup(*[arrow(v if np.linalg.norm(v)>.001 else [1e-5,0],pos(p,center,spatial),vs,PURPLE if mode=='noise' else GREEN).set_stroke(width=2) for p,v in zip(GRID,values)])
def dynamic_field(scene,r,center=(-.2,1.5),spatial=.9,vs=.12):
 g=field(r.get_value(),center,spatial,vs)
 def update(group):
  values=score(GRID,r.get_value())
  for a,p,v in zip(group,GRID,values):
   start=pos(p,center,spatial);a.put_start_and_end_on(start,start+np.r_[vs*v,0])
 g.add_updater(update);scene.add(g);return g

def remove_body(scene):scene.remove(*[m for m in scene.mobjects if m not in scene.fixed and not any(sm.z_index>=99 for sm in m.get_family())])
def generation(scene,tracker,center=(-.2,1.5),scale=.85,count=320):
 data=GEN['trajectory'][:,:count];g=cloud(data[0],center,scale,GOLD)
 def update(group):
  z=np.clip(tracker.get_value(),0,500);i=min(int(z),499);f=z-i
  for dot,p in zip(group,data[i]*(1-f)+data[i+1]*f):dot.move_to(pos(p,center,scale))
 g.add_updater(update);scene.add(g);return g
ASCENT=[ORIGINAL.copy()]
for _ in range(200):ASCENT.append(ASCENT[-1]+.02*score(ASCENT[-1],0))
ASCENT=np.array(ASCENT)

def number_line(y=1):
 ax=NumberLine(x_range=[-1.5,1.5,.5],length=6.4,color=DIM).move_to([-.2,y,0]);return ax

class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  brand=txt('확률분포의 기울기로 데이터 생성',-.2,7.35,22,DIM)
  title=txt('\n'.join(textwrap.wrap(row['title'],width=19,break_long_words=False)),-.2,6.4,32,INK)
  assert title.width<7.7
  self.fixed=[brand,title];self.add(*self.fixed)
  caprows=[r for r in DATA['sentences'] if row['start']<=r['start']<row['end']]
  caps=VGroup();audit=[]
  for r in caprows:
   c=txt('\n'.join(textwrap.wrap(r['text'],width=22,break_long_words=False)),-.2,-5.8,26).set_z_index(101)
   assert c.get_left()[0]>-4 and c.get_right()[0]<3.55 and c.get_bottom()[1]>-7 and c.get_top()[1]<-4.5,(r,c.width,c.height)
   audit.append(dict(**r,bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]))
   c.set_opacity(1 if r is caprows[0] else 0);caps.add(c)
  def update_captions(group):
   absolute=row['start']+self.time
   for c,r in zip(group,caprows):c.set_opacity(1 if r['start']<=absolute<r['end'] else 0)
  caps.add_updater(update_captions)
  plate=Rectangle(width=8.2,height=3.2,fill_color='#0C111B',fill_opacity=.99,stroke_width=0).move_to([-.2,-5.85,0]).set_z_index(100)
  self.add(plate,caps);getattr(self,'s'+str(self.shot))();self.to(row['end']-row['start'])
  out=Path(os.getenv('SD_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(row['id']+'.json')).write_text(json.dumps(audit,ensure_ascii=False),encoding='utf-8')
 def s1(self):
  g=field();self.add(cloud(ORIGINAL),g,txt('새로운 표본을 만들 수 있습니다',-.2,4.7,30,GOLD));self.to(4)
  self.play(FadeOut(g),run_time=.8)
  self.add(txt('우리에게 주어진 것은\n데이터 표본뿐이라면?',-.2,-1.6,34,GOLD),txt('밀도함수를 몰라도 가능할까?',-.2,-3.55,29))
 def s2(self):
  self.add(cloud(ORIGINAL,(-.2,2),.8),txt('두 군집의 데이터',-.2,4.9,31,BLUE));self.to(4)
  remove_body(self)
  ax,c=graph(lambda x:long.previous.density1(x,0),(-.2,3.6),height=1.6)
  self.add(ax,c,txt('확률밀도의 한 좌표 단면',-.2,5.15,26,BLUE))
  self.play(FadeIn(field(center=(-.2,.3))),run_time=.7)
  self.add(txt('로그밀도의 기울기',-.2,-2.25,31,GREEN));self.to(10)
  self.add(box('s(x) = ∇ log p(x)',-.2,-3.45,6.9,.9,GREEN,34))
 def s3(self):
  tracker=ValueTracker(0);data=ASCENT;g=cloud(data[0],(-.2,2.8),.8,GOLD)
  def update(group):
   z=np.clip(tracker.get_value(),0,200);i=min(int(z),199);f=z-i
   for dot,p in zip(group,data[i]*(1-f)+data[i+1]*f):dot.move_to(pos(p,(-.2,2.8),.8))
  g.add_updater(update);self.add(g,txt('고정된 스코어를 따라 이동',-.2,5.05,30,GREEN))
  self.play(tracker.animate.set_value(200),run_time=3,rate_func=linear)
  for x in [-2.2,2.2]:self.add(Circle(radius=.14,color=GOLD,stroke_width=2).move_to(pos([x,0],(-.2,2.8),.8)))
  self.to(6)
  self.add(cloud(ORIGINAL,(-.2,-.6),.8,BLUE),txt('원하는 것은 분포의 재현',-.2,1.0,30,BLUE),txt('위치 + 모양 + 퍼짐 + 상대적 비율',-.2,-3.45,27,GOLD))
 def s4(self):
  r=ValueTracker(0);g=cloud(ORIGINAL,(-.2,1.8),.8)
  def update(group):
   value=r.get_value();points=np.sqrt(1-value)*ORIGINAL+np.sqrt(value)*NOISE
   for dot,p in zip(group,points):dot.move_to(pos(p,(-.2,1.8),.8))
  g.add_updater(update);self.add(g);f=dynamic_field(self,r,(-.2,1.8),.86,.1)
  self.add(txt('원본 축소 + 가우시안 노이즈',-.2,5.1,29,GOLD),txt('xₜ = aₜx₀ + bₜε',-.2,-3.5,33,GOLD))
  self.play(r.animate.set_value(.45),run_time=4,rate_func=linear)
  self.play(r.animate.set_value(.995),run_time=4,rate_func=linear)
  f.clear_updaters();g.clear_updaters();self.to(11)
  self.add(txt('표준정규분포에 가까워짐',-.2,-.8,29,DIM),txt('시점별 교란과 정확한 스코어',-.2,-1.5,24,DIM));self.to(17)
  self.add(box('모든 중간 분포의 스코어가 필요',-.2,-2.45,7.3,.8,GREEN,27))
 def s5(self):
  self.add(box('직접 만든 정답: 표준정규 ε',-.2,4.7,7,.9,GOLD,28));self.to(5)
  self.add(box('원본 x₀ = (2, 0.5)',-.2,3.25,6.6,.85,BLUE,28),box('노이즈 ε = (−1, 1)',-.2,2.05,6.6,.85,DIM,28),box('xₜ = 0.8x₀ + 0.6ε = (1,1)',-.2,.75,7.2,.95,GOLD,27),txt('입력은 (xₜ, t)만',-.2,-.35,28,GOLD),visual.neural(-.2,-1.6,.72))
  self.to(12)
  remove_body(self)
  self.add(box('입력 (xₜ, t)',-.2,4.5,5.5,.9,GOLD,31),visual.neural(-.2,2.8,1),box('예측 ε̂ = εθ(xₜ,t)',-.2,.9,6.5,.9,PURPLE,30),box('별도 보관한 정답 ε와 비교',-.2,-.65,7.1,.9,DIM,27),txt('‖ε̂ − ε‖² 최소화',-.2,-2.2,35,GOLD),txt('원본과 정답 노이즈는 입력에 넣지 않습니다',-.2,-3.5,24,DIM))
 def s6(self):
  self.add(txt('같은 입력, 서로 다른 가능한 정답',-.2,4.9,29,GOLD),box('하나의 출력은 무엇이어야 할까?',-.2,2.2,7.1,1,PURPLE,28));self.to(5)
  remove_body(self)
  self.add(txt('관측 Y = 3',-.2,4.8,36,GOLD),txt('원본 축소 없음 · ε ~ N(0,1)',-.2,3.95,23,DIM),Line([-3.3,2,0],[2.9,2,0],color=DIM))
  for x,label,c in [(-2.6,'2',BLUE),(-.2,'3',GOLD),(2.2,'4',BLUE)]:self.add(Dot([x,2,0],color=c,radius=.08),txt(label,x,1.4,30,c))
  self.add(arrow([2.3,0],[-2.6,2.3,0],1,DIM),arrow([-2.3,0],[2.2,2.65,0],1,DIM),txt('+1',-1.4,3,31),txt('−1',1,3.35,31),txt('2 + 1 = 3',-.2,.2,34),txt('4 − 1 = 3',-.2,-.9,34),txt('독립적인 1차원 예제 · Y=X+ε',-.2,-3.5,25,DIM));self.to(11)
  remove_body(self)
  ax,c=graph(lambda u:u*u+1,(-.2,2),height=3,xrange=(-1.5,1.5),yrange=(0,3.5),color=PURPLE)
  self.add(ax,c,txt('두 정답이 각각 50%라면',-.2,5,32,PURPLE))
  for u in [-1,0,1]:self.add(Dot(ax.c2p(u,u*u+1),color=GOLD if u==0 else PURPLE),txt(str(u),ax.c2p(u,0)[0],ax.c2p(u,0)[1]-.4,27,DIM))
  self.add(txt('최적의 예측 u* = 0',-.2,-.8,36,GOLD),txt('L(u) = ½(u−1)² + ½(u+1)²',-.2,-2.2,27),txt('= u² + 1',-.2,-3.3,32,PURPLE));self.to(17)
  remove_body(self)
  ax=number_line(2.8);self.add(ax)
  for u,p in [(-1,.2),(1,.8)]:self.add(Dot(ax.n2p(u),radius=.06+.22*np.sqrt(p),color=DIM),txt(f'{u:+d}  ({p:.0%})',ax.n2p(u)[0],3.7,28,DIM))
  self.add(Dot(ax.n2p(.6),color=PURPLE,radius=.09),txt('최적의 예측 +0.6',-.2,1.1,35,PURPLE),txt('P(X=2 | Y=3) = 80%',-.2,-.3,29,BLUE),txt('0.8 × (+1) + 0.2 × (−1) = 0.6',-.2,-2,27),txt('관측3에서 두 우도가 같은 경우',-.2,-3.5,25,DIM))
 def s7(self):
  self.add(txt('가능한 노이즈를 확률에 따라 평균',-.2,4.7,30,PURPLE),box('ε*(xₜ,t) = E[ε | Xₜ=xₜ]',-.2,2.5,7.2,1.2,PURPLE,30),txt('관측 위치와 원본 분포가\n평균을 결정합니다',-.2,.3,33),txt('단순한 전체 평균이 아닌 조건부 평균',-.2,-3.5,25,DIM));self.to(6)
  remove_body(self)
  rng=np.random.default_rng(1707)
  for y,p,label in [(3.2,.3,'원본 30 : 70'),(-.15,.7,'원본 70 : 30')]:
   points=np.r_[rng.normal([-2.2,0],.6,(round(240*p),2)),rng.normal([2.2,0],.6,(240-round(240*p),2))]
   self.add(cloud(points,(-.2,y),.65),txt(label,-.2,y+1.35,29,BLUE),Dot([-.2,y,0],color=GOLD))
   mean=visual.previous.previous.previous.previous.score2(0,0,p)*(-.6)
   self.add(arrow(mean,[-.2,y,0],1.2,PURPLE))
  self.add(txt('같은 관측 위치 · 같은 가우시안 노이즈',-.2,-2.5,25,DIM),txt('원본 분포에 따라 달라지는 예측',-.2,-3.55,28,PURPLE))
 def s8(self):
  self.add(txt('원본 하나에 대한 가우시안',-.2,4.9,29,DIM),txt('∇ log pₜ(x | x₀)',-.2,3.8,33),txt('= −(x−aₜx₀) / bₜ²',-.2,2.6,33,GREEN),txt('= −ε / bₜ',-.2,1.3,37,GREEN));self.to(4)
  self.add(txt('↓ 베이즈 정리로 조건부 평균',-.2,-.1,28,GOLD),txt('sₜ(x) = E[−ε/bₜ | Xₜ=x]',-.2,-1.45,30,GREEN));self.to(8)
  self.add(box('sₜ(x) = −ε*(x,t) / bₜ',-.2,-3.15,7.2,1,PURPLE,32));self.to(11)
  remove_body(self)
  self.add(field(.36,(-.2,3.2),.86,.12,'noise'),field(.36,(-.2,-.3),.86,.12,'score'),txt('이상적인 노이즈 예측',-.2,5.1,29,PURPLE),txt('스코어 벡터장',-.2,-2.5,30,GREEN),txt('× (−1/bₜ)  ·  bₜ=0.6',-.2,-3.55,28,GOLD))
 def s9(self):
  self.add(cloud(GEN['initial'][:320],(-.2,1.4),.8,GOLD),box('θ* 고정 · 새로운 난수에서 시작',-.2,4.9,7.2,.9,PURPLE,27),txt('X_T ~ N(0,I)',-.2,-2.2,35,GOLD));self.to(6)
  remove_body(self)
  for y,label,c in [(4.7,'현재 위치와 시간 (xₜ,t)',GOLD),(3.2,'노이즈 예측 εθ(xₜ,t)',PURPLE),(1.7,'스코어 sθ = −εθ/bₜ',GREEN)]:self.add(box(label,-.2,y,7,.95,c,28))
  self.to(11)
  self.add(box('이동 속도 vθ = −f + ½g²sθ',-.2,-.1,7.2,1,ORANGE,27),txt('τ=T−t  ·  시간이 거꾸로 진행',-.2,-1.6,27,GOLD),txt('현재 예제에서는 vθ = x+sθ',-.2,-3.5,28,ORANGE))
 def s10(self):
  progress=ValueTracker(0);generation(self,progress,(-.2,2.0),.8)
  self.add(txt('실제로 학습한 신경망의 생성 결과',-.2,5.2,27,GOLD),txt('같은 입자들이 새 위치에서 계산을 반복',-.2,-3.55,25,DIM))
  self.play(progress.animate.set_value(300),run_time=2,rate_func=linear)
  self.play(progress.animate.set_value(450),run_time=2,rate_func=linear)
  self.play(progress.animate.set_value(500),run_time=2,rate_func=linear)
  self.add(txt('학습 데이터: 왼쪽 29.93%',-.2,-.9,29,BLUE),txt('새 생성 표본: 왼쪽 31.30%',-.2,-2,29,GOLD))
 def s11(self):
  self.add(visual.picture(visual.RGB,(-.2,3.4),2.7),txt('(R₁,G₁,B₁, …, Rₙ,Gₙ,Bₙ)',-.2,1.1,29,BLUE),txt('512 × 512 × 3',-.2,-.3,36),txt('= 786,432개의 좌표',-.2,-1.55,34,GOLD),txt('이미지 한 장은 고차원 점 하나',-.2,-3.5,28));self.to(6)
  remove_body(self)
  u=ValueTracker(0);image=visual.picture(visual.illustrative_picture(0),(-.2,2.3),4.3)
  image.add_updater(lambda m:m.become(visual.picture(visual.illustrative_picture(u.get_value()),(-.2,2.3),4.3)))
  self.add(image,txt('고차원 공간에서의 운동',-.2,5.2,30,ORANGE),txt('무작위 노이즈 → 이미지',-.2,-1.15,30,GOLD),txt('이미지 전환은 개념도이며\n실제 이미지 모델의 생성 결과가 아닙니다',-.2,-3,23,DIM))
  self.play(u.animate.set_value(1),run_time=4,rate_func=linear)
 def s12(self):
  self.add(txt('학습: 공간의 구조를 알아내기',-.2,5.3,29,PURPLE),cloud(ORIGINAL[:120],(-1.9,4),.35,BLUE),visual.neural(1.65,4,.45),Arrow([-.4,4,0],[.5,4,0],color=PURPLE),field(0,(-.2,2),.47,.06),Line([-3.7,.65,0],[3.3,.65,0],color=DIM,stroke_opacity=.3),txt('생성: 그 구조로 점들을 이동',-.2,.15,29,ORANGE))
  progress=ValueTracker(0)
  for j in range(0,150,20):self.add(long.path(GEN['trajectory'][:,j],(-.2,-1.65),.5,ORANGE).set_stroke(opacity=.3))
  generation(self,progress,(-.2,-1.65),.5,240)
  self.play(progress.animate.set_value(500),run_time=6,rate_func=linear)
  self.add(txt('확률분포의 구조를 배우고,\n그 구조로 새로운 표본을 만든다.',-.2,-3.45,28,GOLD))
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
