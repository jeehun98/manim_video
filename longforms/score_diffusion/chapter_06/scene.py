"""69-second chapter: supervised noise regression and ambiguous observations."""
import os,sys,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('noise_chapter',HERE.parent/'chapter_04/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
shared=previous.shared
txt=previous.txt;density=previous.density;gradient=previous.gradient
BLUE=previous.BLUE;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;PURPLE=previous.PURPLE
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0C111B'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ORIGINAL=np.array([2.,.5]);EPSILON=np.array([-1.,1.]);A=.8;B=.6
OBSERVATION=A*ORIGINAL+B*EPSILON
PREDICTION=np.array([-.4,.7]);SQUARED_ERROR=float(np.sum((PREDICTION-EPSILON)**2))
BATCH_X=np.array([[-2,.3],[2,.5],[2.5,-.7],[-1.9,-.2]])
BATCH_R=np.array([.15,.36,.7,.9]);BATCH_E=np.array([[.4,.5],[-1,1],[-.9,.6],[1.2,-.8]])
BATCH_Y=np.sqrt(1-BATCH_R[:,None])*BATCH_X+np.sqrt(BATCH_R[:,None])*BATCH_E
AMBIGUOUS_X=np.array([[-1.5,0],[1.5,0]])
AMBIGUOUS_E=np.array([[2.,0],[-2.,0]])
AMBIGUOUS_Y=A*AMBIGUOUS_X+B*AMBIGUOUS_E
def box(label,x,y,w=3.5,h=.9,color=INK,size=28):
 return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.12,color=color,stroke_width=1.5),txt(label,0,0,size,color)).move_to([x,y,0])
def xy(v,center=(0,.5),scale=1.3):return np.r_[np.asarray(center)+scale*np.asarray(v),0]
def vector(v,start=(0,.5,0),scale=1.3,color=DIM):
 return Arrow(start,np.asarray(start)+np.r_[scale*np.asarray(v),0],buff=0,color=color,stroke_width=4,max_tip_length_to_length_ratio=.25,max_stroke_width_to_length_ratio=80)
def neural(x=0,y=0,scale=1):
 g=VGroup();layers=[]
 for xx,n in [(-1.6,3),(-.55,4),(.55,4),(1.6,2)]:
  layer=VGroup(*[Dot([xx,yy,0],radius=.055,color=PURPLE) for yy in np.linspace(-.65,.65,n)])
  layers.append(layer)
 for a,b in zip(layers,layers[1:]):
  for p in a:
   for q in b:g.add(Line(p.get_center(),q.get_center(),color=PURPLE,stroke_width=.7,stroke_opacity=.4))
 g.add(*layers)
 return g.scale(scale).move_to([x,y,0])
def coord(v):return f'({v[0]:.2f}, {v[1]:.2f})'

class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('노이즈를 예측하는 학습 문제',-5,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  samples=previous.cloud(previous.X0,BLUE,(-3.8,.5),.45)
  noise=previous.cloud(np.random.default_rng(601).normal(size=(250,2)),DIM,(3.8,.5),.55)
  self.add(samples,txt('학습 데이터',-3.8,2.9,30,BLUE),txt('표준정규분포에서 독립 추출',3.8,2.9,27,DIM))
  self.play(FadeIn(noise),run_time=.7)
  p=previous.pos(ORIGINAL,(-3.8,.5),.45);self.play(Create(Circle(radius=.16,color=GOLD).move_to(p)),run_time=.5)
  self.play(GrowArrow(vector(EPSILON,start=[3.8,.5,0],scale=.8)),run_time=.7)
  self.add(txt('x₀ = (2, 0.5)',-3.8,-1.65,29,BLUE),txt('ε = (−1, 1)',3.8,-1.65,29,DIM),txt('표시된 좌표는 설명을 위한 예시',0,-2.4,24,DIM))
 def s2(self):
  start=np.array([-2,-.6,0]);original=vector(ORIGINAL,start,color=BLUE)
  self.add(original,txt('xₜ = aₜ x₀ + bₜ ε',0,3.05,34))
  self.play(Transform(original,vector(A*ORIGINAL,start,color=BLUE)),run_time=1.1)
  joint=start+np.r_[1.3*A*ORIGINAL,0]
  self.play(GrowArrow(vector(B*EPSILON,joint,color=DIM)),run_time=1)
  end=start+np.r_[1.3*OBSERVATION,0]
  self.play(Create(DashedLine(start,end,color=GOLD)),FadeIn(Dot(end,color=GOLD,radius=.07)),run_time=.7)
  self.add(txt('aₜ x₀ = (1.6, 0.4)',-3.6,-1.5,28,BLUE),txt('bₜ ε = (−0.6, 0.6)',3.6,-1.5,28,DIM),txt('aₜ = 0.8    bₜ = 0.6    →    xₜ = (1, 1)',0,-2.35,30,GOLD))
 def s3(self):
  left=np.array([-3.6,.2,0]);right=np.array([3.6,.2,0]);t=ValueTracker(.6)
  self.add(Dot(left,color=INK),Dot(right,color=INK),vector(EPSILON,left),txt('처음 뽑은 표준정규 벡터',-3.6,2.9,29,DIM),txt('실제로 더해진 변위',3.6,2.9,29,DIM))
  scaled=always_redraw(lambda:vector(t.get_value()*EPSILON,right));self.add(scaled)
  self.add(txt('ε = (−1, 1)',-3.6,-1.3,31,GOLD),always_redraw(lambda:txt(f'bₜ ε = ({-t.get_value():.2f}, {t.get_value():.2f})',3.6,-1.3,29,DIM)))
  self.play(t.animate.set_value(.2),run_time=1.3)
  self.play(t.animate.set_value(.9),run_time=1.5)
  self.play(t.animate.set_value(.6),run_time=1)
  self.add(txt('신경망의 학습 정답은 ε',-3.6,-2.35,28,GOLD),txt('축소된 원본에 더하는 이동량',3.6,-2.35,25,DIM))
 def s4(self):
  self.add(box('입력: (xₜ, t)',-4.5,1.25,4,1.2,GOLD,32),neural(0,1.25,1.1),box('ε̂ = εθ(xₜ, t)',4.5,1.25,4,1.2,PURPLE,31))
  self.play(GrowArrow(Arrow([-2.4,1.25,0],[-1.9,1.25,0],buff=0,color=GOLD)),GrowArrow(Arrow([1.9,1.25,0],[2.4,1.25,0],buff=0,color=PURPLE)),run_time=.8)
  self.add(txt('신경망',0,2.8,29,PURPLE),txt('입력 3개 → 출력 2개',0,.1,28,DIM),txt('원본 x₀와 정답 ε는 신경망 입력에 넣지 않습니다',0,-1.1,28,DIM))
  self.to(3.5)
  self.play(FadeIn(box('별도 보관한 정답  ε = (−1, 1)',0,-2.05,9,.9,DIM,28)),run_time=.6)
  self.add(txt('개념도 · 실제 학습 결과가 아님',0,3.25,23,DIM))
 def s5(self):
  p=np.array([-3.6,.25,0]);truth=vector(EPSILON,p,1.4,DIM);pred=vector(PREDICTION,p,1.4,PURPLE)
  self.add(truth,pred,Dot(p,color=INK),txt('정답  ε = (−1, 1)',-3.8,2.95,29,DIM),txt('가상 예측  ε̂ = (−0.4, 0.7)',3.4,2.95,27,PURPLE))
  self.play(Create(DashedLine(p+np.r_[1.4*EPSILON,0],p+np.r_[1.4*PREDICTION,0],color=GOLD)),run_time=.7)
  loss=VGroup(txt('ε̂ − ε = (0.6, −0.3)',3.6,1.5,30,GOLD),txt('L = 0.6² + (−0.3)²',3.6,.5,31),txt('= 0.45',3.6,-.4,38,GOLD))
  self.play(FadeIn(loss),run_time=.8);self.to(4)
  self.play(FadeIn(txt('θ ← θ − γ ∇θ L',0,-1.6,34,PURPLE)),run_time=.6)
  self.add(txt('오차가 작아지는 방향으로 파라미터 조정 · 개념적 연출',0,-2.45,24,DIM))
 def s6(self):
  headers=['원본 x₀','노이즈 수준 r','입력 위치 xₜ','정답 ε'];xs=[-5.5,-1.9,1.8,5.4]
  for x,h in zip(xs,headers):self.add(txt(h,x,3.05,27,BLUE if x==-5.5 else GOLD if x==1.8 else DIM))
  for i in range(4):
   y=1.9-i*.85
   vals=[coord(BATCH_X[i]),f'{BATCH_R[i]:.2f}',coord(BATCH_Y[i]),coord(BATCH_E[i])]
   group=VGroup(*[box(v,x,y,3.1,.67,col,24) for x,v,col in zip(xs,vals,[BLUE,DIM,GOLD,DIM])])
   self.play(FadeIn(group),run_time=.5)
  self.add(txt('다양한 원본·시간·새 노이즈로 반복',0,-1.85,29,PURPLE),txt('입력 (xₜ, t) → 예측 벡터 εθ(xₜ, t)',0,-2.5,29,PURPLE))
 def s7(self):
  self.add(previous.cloud(previous.X0,BLUE,(-4,.9),.4),previous.cloud(np.random.default_rng(607).normal(size=(250,2)),DIM,(4,.9),.6))
  self.add(txt('데이터 표본',-4,2.8,32,BLUE),txt('직접 생성한 노이즈',4,2.8,30,DIM))
  self.play(GrowArrow(Arrow([-3,-.8,0],[-1,-1.35,0],color=BLUE)),GrowArrow(Arrow([3,-.8,0],[1,-1.35,0],color=DIM)),run_time=.8)
  self.play(FadeIn(box('입력 (Xₜ, t)  /  정답 ε',0,-1.55,8.5,.9,GOLD,32)),run_time=.6)
  self.add(txt('학습 데이터 구성에 확률밀도 계산은 필요하지 않습니다',0,-2.45,27))
 def s8(self):
  self.play(FadeIn(txt('같은 입력에 서로 다른 정답이 있다면?',0,.9,38,GOLD)),run_time=.5)
  self.add(txt('(xₜ, t)  →  εθ(xₜ, t)',0,-.4,36,PURPLE))
 def s9(self):
  center=np.array([0,.5,0]);s=1.8
  self.add(Line([-5.6,.5,0],[5.6,.5,0],color=DIM,stroke_width=1),txt('같은 시간: aₜ = 0.8, bₜ = 0.6',0,3.1,29,DIM))
  for i,x in enumerate([-1.5,1.5]):
   original=center+[s*x,0,0];scaled=center+[s*.8*x,0,0]
   self.add(Dot(original,color=BLUE,radius=.07),txt(f'x₀ = ({x:g}, 0)',original[0],1.6,27,BLUE))
   self.play(Create(DashedLine(original,scaled,color=BLUE)),GrowArrow(Arrow(scaled,center,buff=0,color=DIM,stroke_width=4)),run_time=.7)
  self.add(Dot(center,color=GOLD,radius=.09),Circle(radius=.2,color=GOLD).move_to(center),txt('같은 관측 위치  xₜ = (0, 0)',0,-.35,30,GOLD))
  self.add(box('정답 A: ε = (2, 0)',-3.6,-1.45,5.5,.85,DIM,29),box('정답 B: ε = (−2, 0)',3.6,-1.45,5.5,.85,DIM,29))
  self.to(5)
  self.play(FadeIn(txt('신경망에 보이는 입력은 동일합니다',0,2.35,30,PURPLE)),run_time=.6)
  self.add(txt('동일 관측값을 설명하는 서로 다른 분해의 수학적 예시',0,-2.45,23,DIM))
 def s10(self):
  self.add(NumberLine(x_range=[-2.5,2.5,1],length=10,include_ticks=True,color=DIM).move_to([0,.2,0]))
  self.add(txt('−2',-4,-.4,26,DIM),txt('2',4,-.4,26,DIM),Dot([-4,.2,0],color=DIM,radius=.065),Dot([4,.2,0],color=DIM,radius=.065))
  self.play(FadeIn(txt('?',0,1.9,76,PURPLE)),run_time=.5)
  self.add(txt('제곱오차를 줄이는 예측값은 무엇일까?',0,-1.5,35,GOLD),txt('여러 가능한 정답 중 하나의 출력을 선택해야 합니다',0,-2.4,26,DIM))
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
