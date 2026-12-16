import os,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('ch7',HERE.parent/'chapter_07/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
txt=previous.txt;box=previous.box;neural=previous.neural;graph=previous.graph
BLUE=previous.BLUE;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;PURPLE=previous.PURPLE;GREEN=previous.GREEN
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
A=.8;B=.6;X0=np.array([2.,.5]);EPS=np.array([-1.,1.]);MU=A*X0;OBS=MU+B*EPS
WEIGHTS=np.array([.3,.7]);CENTERS=np.array([[-2.2,0],[2.2,0]])
def mixture(x,y,a=A,b=B):
 var=.36*a*a+b*b
 return float(np.sum(WEIGHTS*np.exp(-np.sum((a*CENTERS-np.array([x,y]))**2,axis=1)/(2*var)))/(2*np.pi*var))
def score(x,y,a=A,b=B):
 var=.36*a*a+b*b;point=np.array([x,y]);logits=np.log(WEIGHTS)-np.sum((a*CENTERS-point)**2,axis=1)/(2*var)
 w=np.exp(logits-logits.max());w/=w.sum()
 return (a*(w@CENTERS)-point)/var
def noise_mean(x,y,a=A,b=B):
 # Compute the posterior expectation of epsilon directly from Gaussian conditioning.
 var=.36*a*a+b*b;point=np.array([x,y]);logits=np.log(WEIGHTS)-np.sum((a*CENTERS-point)**2,axis=1)/(2*var)
 w=np.exp(logits-logits.max());w/=w.sum()
 return b/var*(point-a*(w@CENTERS))
def frac(top,bottom,x=0,y=0,color=INK,size=29):
 return previous.previous.previous.previous.frac(top,bottom,x,y,color,size)
def arrow(v,start=(0,.5,0),scale=1,color=GREEN):
 v=np.asarray(v)*scale;s=np.asarray(start,dtype=float)
 return Arrow(s,s+np.r_[v,0],buff=0,color=color,stroke_width=4,max_tip_length_to_length_ratio=.25)
def rings(center=(0,.6),scale=1):
 return VGroup(*[Circle(radius=r*scale,color=BLUE,stroke_width=1,stroke_opacity=.35).move_to([*center,0]) for r in [.6,1.2,1.8]])
def field(center=(0,.5),mode='noise',a=A,b=B,spatial=.9,vector_scale=.13):
 g=VGroup()
 for x in np.linspace(-3.6,3.6,13):
  for y in np.linspace(-1.6,1.6,7):
   v=noise_mean(x,y,a,b) if mode=='noise' else score(x,y,a,b)
   if mode=='flip':v=-noise_mean(x,y,a,b)
   start=np.array([center[0]+spatial*x,center[1]+spatial*y,0])
   if np.linalg.norm(v)<.01:g.add(Dot(start,radius=.008,color=PURPLE if mode=='noise' else GREEN))
   else:g.add(arrow(v,start,vector_scale,PURPLE if mode!='score' else GREEN).set_stroke(width=1.7))
 return g
def clear_body(scene):
 scene.remove(*[m for m in scene.mobjects[2:] if not any(sm.z_index>=99 for sm in m.get_family())])
class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('노이즈 예측에서 스코어 함수로',-5,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  cloud=previous.previous.previous.cloud(previous.previous.previous.X0,BLUE,(0,.5),.65)
  self.add(cloud,txt('원본 x₀ = (2, 0.5)',0,2.9,35,BLUE),txt('고정 시간: aₜ = 0.8    bₜ = 0.6',0,-2.1,32,GOLD))
  self.play(Create(Circle(radius=.18,color=GOLD).move_to([1.32*.65*2,.5+.65*.5,0])),run_time=.5)
 def s2(self):
  center=np.array([2.8,.6,0]);original=arrow(X0,[-4.8,.1,0],1.05,BLUE)
  self.add(original,txt('원점에서 원본 축소',-3.7,2.9,30,BLUE),txt('고정 원본의 조건부 분포',3.1,2.9,30,BLUE))
  self.play(Transform(original,arrow(MU,[-4.8,.1,0],1.05,BLUE)),run_time=1.1)
  self.add(rings((2.8,.6),1.1),Dot(center,color=BLUE),txt('aₜ x₀ = (1.6, 0.4)',-3.7,-.9,29,BLUE))
  pts=np.random.default_rng(808).normal(size=(160,2))*B
  cloud=VGroup(*[Dot(center+np.r_[1.1*v,0],radius=.02,color=GOLD) for v in pts])
  self.play(FadeIn(cloud),run_time=1.2)
  self.add(txt('각 좌표의 표준편차 bₜ = 0.6',3.1,-1.6,26,DIM),txt('Xₜ | X₀=x₀  ~  N(aₜx₀, bₜ²I)',0,-2.4,34))
 def s3(self):
  center=np.array([-3.5,.6,0]);point=center+[-1.1,.9,0]
  self.add(rings((-3.5,.6),.8),Dot(center,color=BLUE),Dot(point,color=GOLD),txt('aₜ x₀',-3.3,.1,24,BLUE),txt('x',point[0]-.2,point[1]+.35,27,GOLD))
  self.play(GrowArrow(Arrow(center,point,buff=0,color=DIM)),run_time=.7)
  self.add(txt('변위',-4.7,2.4,27,DIM),txt('log pₜ(x | x₀) = log Cₜ −',2.4,2.45,29),frac('‖x − aₜx₀‖²','2bₜ²',2.4,1.35))
  self.to(3)
  self.play(FadeIn(VGroup(txt('∇ₓ log pₜ(x | x₀) =',2.5,-.1,30,GREEN),frac('−(x − aₜx₀)','bₜ²',2.5,-1.1,GREEN,31))),GrowArrow(Arrow(point,point+1.05*(center-point),buff=0,color=GREEN)),run_time=1)
  self.add(txt('관측점에서 중심을 향하는 방향',0,-2.4,28,GREEN))
 def s4(self):
  self.add(txt('실제 더한 변위',-4.4,2.9,29,DIM),txt('표준정규 벡터',0,2.9,29,DIM),txt('조건부 스코어',4.4,2.9,29,GREEN))
  for x,v,c in [(-4.4,B*EPS,DIM),(0,EPS,DIM),(4.4,-EPS/B,GREEN)]:self.add(Dot([x,.8,0],color=INK),arrow(v,[x,.8,0],.8,c))
  self.add(txt('bₜ ε',-4.4,-.7,32),txt('ε',0,-.7,32),frac('−ε','bₜ',4.4,-.7,GREEN,32),txt('x − aₜx₀ = bₜ ε',0,-1.7,34,GOLD))
  self.to(4)
  self.play(FadeIn(txt('−(x − aₜx₀) / bₜ² = −bₜε / bₜ² = −ε / bₜ',0,-2.5,30,GREEN)),run_time=.7)
 def s5(self):
  mus=[-2.6,-2.1,1.6,2.3,2.9];weights=[.15,.15,.2,.25,.25]
  ax,c=graph(lambda z:sum(w*np.exp(-(z-m)**2/(2*.6**2))/(.6*np.sqrt(2*np.pi)) for m,w in zip(mus,weights)),y=.4,width=11,height=2.6,yrange=(0,.5),xrange=(-4.5,4.5))
  self.add(ax,txt('가능한 원본마다 하나의 조건부 가우시안',0,3,31,BLUE))
  curves=VGroup(*[ax.plot(lambda z,m=m,w=w:w*np.exp(-(z-m)**2/(2*.6**2))/(.6*np.sqrt(2*np.pi)),x_range=[-4.5,4.5],color=DIM,stroke_opacity=.5) for m,w in zip(mus,weights)])
  self.play(Create(curves),run_time=1.1);self.to(4)
  self.play(Create(c),run_time=1.2)
  self.add(txt('pₜ(x) = ∫ p₀(x₀) pₜ(x | x₀) dx₀',0,-1.75,34,BLUE),txt('원본의 확률 × 그 원본에서 관측 위치에 도달할 밀도',0,-2.5,27,DIM))
 def s6(self):
  self.add(txt('전체 확률밀도의 로그 기울기',0,2.85,35,GREEN),txt('sₜ(x) = ∇ₓ log pₜ(x)',0,1.7,37,GREEN),frac('∇ₓ pₜ(x)','pₜ(x)',0,.45,GREEN,34))
  self.to(2)
  self.play(FadeIn(VGroup(txt('=',-5,-1.3,34),frac('∫ p₀(x₀) ∇ₓpₜ(x | x₀) dx₀','pₜ(x)',0,-1.3,INK,32))),run_time=.7)
  self.add(txt('정규 교란 · 미분과 적분을 교환할 수 있는 조건',0,-2.55,24,DIM))
 def s7(self):
  self.add(txt('밀도 미분을 로그 미분으로 바꾸면',0,2.95,31),txt('∇ₓpₜ(x | x₀) = pₜ(x | x₀) ∇ₓ log pₜ(x | x₀)',0,1.9,31))
  self.play(FadeIn(VGroup(txt('sₜ(x) = ∫',-5.6,.4,32,GREEN),frac('p₀(x₀) pₜ(x | x₀)','pₜ(x)',-2.7,.4,GOLD,29),txt('∇ₓ log pₜ(x | x₀) dx₀',2.7,.4,30))),run_time=.8)
  self.to(3)
  self.play(FadeIn(box('베이즈 정리: p(x₀ | x, t)',0,-1.25,10.5,1.05,GOLD,33)),run_time=.7)
  self.add(txt('현재 위치를 만들었을 원본의 조건부 가능성이 가중치',0,-2.45,28,GOLD))
 def s8(self):
  self.add(txt('관측 y = 3  ·  P(X=2)=0.8, P(X=4)=0.2  ·  b=1',0,3,28,GOLD))
  self.add(txt('조건부 스코어 −1',-3.5,2,28,GREEN),txt('조건부 스코어 +1',3.5,2,28,GREEN),arrow([-1,0],[-2.5,1,0],1.3),arrow([1,0],[2.5,1,0],1.3),txt('80%',-3.5,.2,27),txt('20%',3.5,.2,27))
  self.play(GrowArrow(arrow([-.6,0],[0,-.7,0],2)),run_time=.8)
  self.add(txt('0.8 × (−1) + 0.2 × (+1) = −0.6',0,-1.5,31,GREEN),txt('sₜ(x) = E[∇ₓ log pₜ(x | X₀) | Xₜ=x]',0,-2.4,32,GREEN))
 def s9(self):
  self.add(txt('조건부 스코어: ∇ₓ log pₜ(x | x₀) = −ε / bₜ',0,2.9,31,GREEN),txt('sₜ(x) = E[∇ₓ log pₜ(x | X₀) | Xₜ=x]',0,1.65,32))
  self.to(2)
  self.play(FadeIn(txt('= E[−ε / bₜ | Xₜ=x]',0,.35,37)),run_time=.7)
  self.add(txt('고정한 시간의 bₜ는 원본에 따라 달라지지 않습니다',0,-.7,26,DIM));self.to(6)
  result=VGroup(txt('sₜ(x) =',-3.6,-1.9,39,GREEN),frac('−1','bₜ',-1.7,-1.9,GREEN,32),txt('E[ε | Xₜ=x]',1.9,-1.9,39,PURPLE))
  self.play(FadeIn(result),run_time=.7)
  self.add(txt('bₜ > 0',5.7,-2.45,23,DIM))
 def s10(self):
  self.add(txt('제곱오차를 최소화하는 이상적인 예측',0,2.8,33,PURPLE),txt('ε*(x,t) = E[ε | Xₜ=x]',0,1.5,39,PURPLE))
  self.play(FadeIn(VGroup(txt('sₜ(x) =',-2.5,-.2,39,GREEN),frac('−ε*(x,t)','bₜ',1,-.2,PURPLE,35))),run_time=.8)
  self.add(txt('실제 신경망은 이 이상적인 함수를 근사합니다',0,-2.15,28,DIM))
 def s11(self):
  g=field();phase=txt('① 노이즈 예측 ε*(x,t)',0,3.05,31,PURPLE);self.add(g,phase,txt('모든 화살표에 공통 선형 배율 적용',0,-2.5,24,DIM))
  self.to(2)
  pivot=[0,.5,0];flipped=field(mode='flip')
  # Each arrow rotates about its own fixed start; the field itself does not rotate.
  animations=[]
  for old,new in zip(g,flipped):
   if isinstance(old,Arrow):animations.append(Rotate(old,PI,about_point=old.get_start()))
  self.play(*animations,run_time=1.2)
  self.play(Transform(phase,txt('② 방향 반전: −ε*(x,t)',0,3.05,31,PURPLE)),run_time=.2)
  self.add(txt('② 방향 반전: −ε*',-3.8,-1.75,27,PURPLE))
  target=field(mode='score')
  self.play(Transform(g,target),Transform(phase,txt('③ 크기 조정: 스코어 sₜ(x)',0,3.05,31,GREEN)),run_time=1.2)
  self.add(txt('③ × 1/bₜ = 1.667',3.6,-1.75,27,GREEN),txt('스코어와 방향·크기 일치',0,2.5,28,GREEN))
 def s12(self):
  self.add(txt('직접 계산',-3.7,2.9,32,DIM),txt('노이즈 예측 학습',3.7,2.9,32,PURPLE),txt('pₜ(x)',-3.7,1.6,39,BLUE),txt('↓ 로그 미분',-3.7,.5,29,DIM),txt('sₜ(x)',-3.7,-.6,39,GREEN))
  self.add(txt('Xₜ = aₜX₀ + bₜε',3.7,1.6,32,GOLD),neural(3.7,.2,.75),txt('정답: 직접 추출한 ε',3.7,-1.1,29,PURPLE))
  self.to(4)
  self.play(FadeIn(txt('데이터와 생성한 노이즈로 제곱오차 최소화',0,-2.3,31,GOLD)),run_time=.7)
 def s13(self):
  self.add(box('(xₜ, t)',-5,1.9,3,.9,GOLD),neural(-1.5,1.9,.85),box('εθ(xₜ,t)',2,1.9,3,.9,PURPLE),box('sθ(xₜ,t)',5.2,.3,3.5,.9,GREEN),Arrow([-3.4,1.9,0],[-3,1.9,0],color=GOLD),Arrow([.1,1.9,0],[.4,1.9,0],color=PURPLE),txt('× (−1/bₜ)',5.2,1.65,29,GREEN))
  self.add(txt('sθ(x,t) := −εθ(x,t) / bₜ  ≈  ∇ₓ log pₜ(x)',0,-.5,34,GREEN),txt('실제 학습 결과를 가정하지 않는 함수 구성도',0,3,23,DIM));self.to(6)
  clear_body(self)
  for x,r in [(-4.8,.08),(0,.45),(4.8,.85)]:
   self.add(field((x,.7),mode='score',a=np.sqrt(1-r),b=np.sqrt(r),spatial=.46,vector_scale=.07),txt(f'노이즈 분산 r = {r:.2f}',x,2.9,27,GREEN))
  self.add(txt('노이즈 수준에 따라 달라지는 스코어',0,-1.65,32,GREEN),txt('해석적으로 계산한 기준 벡터장 · 신경망 출력의 목표',0,-2.4,24,DIM))
 def s14(self):
  self.add(txt('높은 노이즈',-4.8,2.9,29,DIM),txt('중간 노이즈',0,2.9,29,DIM),txt('데이터 분포',4.8,2.9,29,BLUE))
  for x,r in [(-4.8,.9),(0,.45),(4.8,.08)]:self.add(field((x,.9),'score',np.sqrt(1-r),np.sqrt(r),.46,.07))
  self.play(GrowArrow(Arrow([-5,-1.2,0],[5,-1.2,0],color=GOLD,buff=0)),run_time=.8)
  self.add(txt('스코어를 이용한 역방향 분포 변화',0,-2.05,32,GOLD),txt('분포 흐름의 개념도',0,-2.65,22,DIM))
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
