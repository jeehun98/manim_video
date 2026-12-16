import os,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('ch9',HERE.parent/'chapter_09/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
txt=previous.txt;box=previous.box;cloud=previous.cloud;path=previous.path;arrow=previous.arrow;graph=previous.graph
neural=previous.previous.neural
BLUE=previous.BLUE;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;GREEN=previous.GREEN;PURPLE=previous.PURPLE;ORANGE=previous.ORANGE
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
GEN=np.load(HERE/'generation.npz');WEIGHTS=np.load(HERE/'weights.npz');REPORT=json.loads((HERE/'training_report.json').read_text())

def predict_noise(x,r):
 x=np.asarray(x);single=x.ndim==1;x=np.atleast_2d(x)
 r=np.broadcast_to(np.asarray(r).reshape(-1,1),(len(x),1))
 h=np.concatenate([x,r],axis=1)
 for i in range(4):
  h=h@WEIGHTS['w'+str(i)].T+WEIGHTS['b'+str(i)]
  if i<3:h=h/(1+np.exp(-np.clip(h,-80,80)))
 out=np.sqrt(r)*x+np.sqrt(1-r)*h
 return out[0] if single else out

def learned_score(x,t):
 r=1-np.exp(-2*t);return -predict_noise(x,r)/np.sqrt(r)
def velocity(x,t):return np.asarray(x)+learned_score(x,t)
def remove_body(scene):
 scene.remove(*[m for m in scene.mobjects[2:] if not any(sm.z_index>=99 for sm in m.get_family())])
def histogram(x,ax,color):
 counts,edges=np.histogram(x,bins=np.linspace(-4.5,4.5,46),density=True)
 pts=[]
 for i,h in enumerate(counts):pts.extend([ax.c2p(edges[i],h),ax.c2p(edges[i+1],h)])
 return VMobject(color=color,stroke_width=2).set_points_as_corners(pts)
def percent_bar(scene,ratio,center=(0,-1.9),width=10,label='',color=GOLD):
 x,y=center;left=x-width/2
 scene.add(Rectangle(width=width*ratio,height=.35,fill_color=color,fill_opacity=.85,stroke_width=0).move_to([left+width*ratio/2,y,0]),Rectangle(width=width*(1-ratio),height=.35,fill_color=color,fill_opacity=.35,stroke_width=0).move_to([left+width*ratio+width*(1-ratio)/2,y,0]),txt(f'{label}   왼쪽 {100*ratio:.2f}%  /  오른쪽 {100-round(100*ratio,2):.2f}%',x,y-.48,25,color))
class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('확률분포에서 새로운 표본 생성하기',-5,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  data=cloud(GEN['original'][:500],(0,.6),.7,BLUE);net=neural(0,.8,1.2)
  self.add(data,txt('노이즈 예측 신경망',0,2.95,34,PURPLE));self.play(FadeIn(net),run_time=.6)
  self.play(FadeOut(data),run_time=1)
  self.add(box('θ* 고정 · 학습 종료',0,-1.1,7,1,GOLD,33),txt('실제 학습: 64 → 64 → 64  ·  10,000회 업데이트',0,-2.3,28,DIM))
 def s2(self):
  g=cloud(GEN['initial'][:320],(0,.35),.8,GOLD)
  self.add(txt('새로운 표준정규 난수',0,3.05,35,GOLD),Circle(radius=1.6,color=DIM,stroke_opacity=.3).move_to([0,.35,0]))
  self.play(FadeIn(g,lag_ratio=.002),run_time=1.5)
  self.add(txt('Xₜ ~ N(0,I)    ·    6,000개 새 초기 조건',0,-2.25,32,GOLD),txt('기존 학습 표본과 독립적으로 추출',0,-2.7,23,DIM))
 def s3(self):
  ax,c=graph(lambda x:previous.density1(x,5),y=.5,width=10,height=2.7,yrange=(0,.45),xrange=(-4,4))
  n=ax.plot(lambda x:np.exp(-x*x/2)/np.sqrt(2*np.pi),x_range=[-4,4],color=GOLD,stroke_width=2)
  self.add(ax,c,DashedVMobject(n,num_dashes=70),txt('순방향 마지막 분포 pT ≈ N(0,I)',0,3.05,35,BLUE),txt('aT = e⁻⁵ ≈ 0.00674    bT ≈ 0.99998',0,-1.65,30,DIM),txt('유한한 T에서는 정확히 같은 분포는 아닙니다',0,-2.4,28,GOLD))
 def s4(self):
  labels=[('(x, t)',GOLD),('εθ(x,t)',PURPLE),('sθ = −εθ/bₜ',GREEN),('vθ = x+sθ',ORANGE)]
  xs=[-5.4,-1.8,1.8,5.4]
  for x,(label,color) in zip(xs,labels):self.add(box(label,x,2.65,3.25,.95,color,27))
  for x in [-3.6,0,3.6]:self.add(Arrow([x-.15,2.65,0],[x+.15,2.65,0],buff=0,color=DIM))
  self.add(neural(-1.8,1.1,.7),txt('고정된 신경망',-1.8,.15,26,PURPLE),txt('역방향 시간 τ = T−t',3.8,.95,29,ORANGE))
  self.to(4)
  p=np.array([0.,.4]);t=.3;b=np.sqrt(1-np.exp(-2*t));epsilon=predict_noise(p,b*b);s=learned_score(p,t);v=velocity(p,t)
  for x,value,color,label in [(-4.5,epsilon,PURPLE,'예측 노이즈'),(0,s,GREEN,'변환한 스코어'),(4.5,v,ORANGE,'실제 이동 속도')]:
   self.add(Dot([x,-.85,0],color=GOLD),arrow(value,[x,-.85,0],.75,color),txt(label,x,-1.9,27,color),txt(f'({value[0]:.2f}, {value[1]:.2f})',x,-2.5,24,color))
  self.add(txt('같은 위치 x=(0,0.4), 시간 t=0.3에서 실제 신경망으로 계산',0,3.35,22,DIM))
 def s5(self):
  self.add(txt('현재 위치와 시간',0,3,31,GOLD),txt('(xₖ, tₖ) → εθ → sθ → vθ',0,1.7,38,PURPLE),txt('xₖ₊₁ ≈ xₖ + h vθ(xₖ,tₖ)',0,.1,37,ORANGE),txt('tₖ₊₁ = tₖ − h',0,-1.1,34,GOLD),txt('작은 시간 간격으로 반복 · 실제 적분에는 중점법 사용',0,-2.35,27,DIM))
 def s6(self):
  track=ValueTracker(0);data=GEN['trajectory'];g=cloud(data[0],(0,.4),.8,GOLD)
  def update(group):
   z=np.clip(track.get_value(),0,500);i=min(int(z),499);f=z-i
   for dot,p in zip(group,data[i]*(1-f)+data[i+1]*f):dot.move_to(previous.position(p,(0,.4),.8))
  g.add_updater(update);self.add(g,txt('학습된 신경망을 이용한 실제 생성',0,3.05,33,GOLD),txt('동일한 320개 입자 표시 · 전체 6,000개 계산',0,-2.5,25,DIM))
  phase=txt('t: 5 → 2',5.6,2.5,26,DIM);self.add(phase)
  self.play(track.animate.set_value(300),run_time=2,rate_func=linear)
  phase.become(txt('t: 2 → 0.5',5.6,2.5,26,DIM))
  self.play(track.animate.set_value(450),run_time=3,rate_func=linear)
  phase.become(txt('t: 0.5 → 0.005',5.4,2.5,25,DIM))
  self.play(track.animate.set_value(500),run_time=4,rate_func=linear)
 def s7(self):
  self.add(cloud(GEN['generated'][:500],(0,1.1),.67,GOLD),txt('위치 · 폭과 모양 · 상대적인 비율',0,3.05,34,GOLD))
  for c in REPORT['generated']['clusters']:
   center=np.array([.67*c['mean'][0],1.1,0]);self.add(Circle(radius=.67*.6*2,color=GOLD,stroke_opacity=.45).move_to(center))
  self.to(3)
  percent_bar(self,REPORT['source']['left'],(0,-.85),11,'학습 데이터 24,000개',BLUE)
  self.to(6)
  percent_bar(self,REPORT['generated']['left'],(0,-1.95),11,'생성 표본 6,000개',GOLD)
 def s8(self):
  self.add(cloud(GEN['original'][:400],(-3.7,1.5),.45,BLUE),cloud(GEN['generated'][:400],(3.7,1.5),.45,GOLD),txt('원본 학습 데이터',-3.7,3,31,BLUE),txt('실제 생성 표본',3.7,3,31,GOLD))
  for x,j,label in [(-3.7,0,'첫 번째 좌표의 밀도'),(3.7,1,'두 번째 좌표의 밀도')]:
   ax,_=graph(lambda z:0,x=x,y=-.9,width=5.5,height=1.25,yrange=(0,.8),xrange=(-4.5,4.5))
   self.add(ax,histogram(GEN['original'][:,j],ax,BLUE),histogram(GEN['generated'][:,j],ax,GOLD),txt(label,x,-1.9,25,DIM))
  self.add(txt('같은 축과 구간으로 비교한 히스토그램 · 근사 오차가 남습니다',0,-2.55,24,DIM))
 def s9(self):
  self.add(txt('학습',-5.9,3.05,29,BLUE),box('원본 데이터',-4.5,1.9,3.5,.9,BLUE,28),neural(0,1.9,.85),box('고정된 θ*',4.5,1.9,3.5,.9,PURPLE,28))
  self.add(Arrow([-2.6,1.9,0],[-1.8,1.9,0],color=BLUE),Arrow([1.8,1.9,0],[2.6,1.9,0],color=PURPLE));self.to(2)
  self.add(Line([-6.7,.5,0],[6.7,.5,0],color=DIM,stroke_opacity=.3),txt('생성',-5.9,-.15,29,GOLD),box('새 난수',-4.5,-1,3.5,.9,GOLD,28),box('θ* + ODE',0,-1,4,.9,ORANGE,29),box('새 표본',4.5,-1,3.5,.9,GOLD,28),Arrow([-2.6,-1,0],[-2.1,-1,0],color=GOLD),Arrow([2.1,-1,0],[2.6,-1,0],color=GOLD),txt('생성 계산은 원본 표본을 읽지 않습니다',0,-2.35,30,GOLD))
 def s10(self):
  self.add(cloud(GEN['generated'][:240],(-3.7,.9),.5,GOLD),cloud(GEN['second'][:240],(3.7,.9),.5,GOLD),txt('새 난수 A에서 생성',-3.7,2.95,31,GOLD),txt('새 난수 B에서 생성',3.7,2.95,31,GOLD),txt('서로 다른 표본 · 같은 확률적 구조를 목표로 학습',0,-.8,31,PURPLE));self.to(4)
  self.play(FadeIn(box('새 난수에서 출발  ≠  비암기의 증명',0,-1.8,12,1,GOLD,32)),run_time=.7)
  self.add(txt('학습 목표: 데이터가 나타나는 확률적 구조의 추정',0,-2.65,27,BLUE))
 def s11(self):
  self.add(txt('하나의 데이터 = 하나의 좌표 벡터',0,3.05,34),txt('(x₁, x₂)',-4.5,1.5,41,BLUE),Arrow([-2.8,1.5,0],[-1.2,1.5,0],color=DIM),txt('(x₁, x₂, …, x_d)',1.6,1.5,40,GOLD))
  self.to(3)
  grid=VGroup()
  for i in range(8):
   for j in range(8):
    value=.22+.55*np.exp(-((i-2.5)**2+(j-5)**2)/7)
    color=interpolate_color(ManimColor('#183040'),ManimColor('#D8C879'),value)
    grid.add(Square(side_length=.29,fill_color=color,fill_opacity=1,stroke_color='#0C111B',stroke_width=.5).move_to([3.5+(j-3.5)*.3,-.7+(3.5-i)*.3,0]))
  self.play(FadeIn(grid),run_time=.7)
  self.add(txt('좌표가 픽셀의 값이라면?',-3.3,-.7,34,GOLD),txt('d = 512 × 512 × 3 = 786,432',-2.6,-1.8,30,BLUE),txt('이미지 공간의 개념도',3.5,-2.4,24,DIM))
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
