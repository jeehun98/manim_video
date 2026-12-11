import os,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('ch8',HERE.parent/'chapter_08/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
sp=importlib.util.spec_from_file_location('experiment',HERE/'simulation.py')
experiment=importlib.util.module_from_spec(sp);sp.loader.exec_module(experiment)
txt=previous.txt;box=previous.box;graph=previous.graph;arrow=previous.arrow
BLUE=previous.BLUE;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;GREEN=previous.GREEN;PURPLE=previous.PURPLE;ORANGE='#F49B45'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
SIM=np.load(HERE/'simulation.npz');REPORT=json.loads((HERE/'simulation_report.json').read_text())

def position(v,center=(0,.5),scale=.8):return np.r_[np.asarray(center)+scale*np.asarray(v),0]
def cloud(points,center=(0,.5),scale=.8,color=GOLD):
 return VGroup(*[Dot(position(p,center,scale),radius=.026,color=color) for p in points])
def path(points,center=(0,.5),scale=.8,color=DIM):
 return VMobject(color=color,stroke_width=1.6).set_points_as_corners([position(p,center,scale) for p in points])
def moving_cloud(scene,key,tracker,center=(0,.5),scale=.8,color=GOLD):
 data=SIM[key];g=cloud(data[0],center,scale,color)
 def update(group):
  z=np.clip(tracker.get_value(),0,100);i=min(int(z),99);f=z-i
  pts=data[i]*(1-f)+data[i+1]*f
  for dot,p in zip(group,pts):dot.move_to(position(p,center,scale))
 g.add_updater(update);scene.add(g);return g

def field(center=(0,.5),t=.5,mode='score',spatial=.72,vs=.12):
 g=VGroup()
 for x in np.linspace(-3.7,3.7,13):
  for y in np.linspace(-1.65,1.65,7):
   p=np.array([x,y]);s=experiment.score(p,t)
   v=s if mode=='score' else p+s if mode=='ode' else -p if mode=='drift' else p
   if np.linalg.norm(v)<.005:continue
   g.add(arrow(v,position(p,center,spatial),vs,GREEN if mode=='score' else ORANGE).set_stroke(width=1.7))
 return g

def density1(x,t):
 a=np.exp(-t);v=1-.64*a*a
 return (.3*np.exp(-(x+2.2*a)**2/(2*v))+.7*np.exp(-(x-2.2*a)**2/(2*v)))/np.sqrt(2*np.pi*v)

def snapshot(scene,key,index,center,scale=.38,color=GOLD):scene.add(cloud(SIM[key][index],center,scale,color))
class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('확산 과정을 역전시키는 수학',-5,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  p=np.array([2.4,1.4]);start=position(p,(-1,.1),1.1);drift=-p*.25;noise=np.array([.3,-.65])
  self.add(Dot(start,color=BLUE),txt('현재 위치',start[0]+.3,start[1]+.45,27,BLUE),Line([-5,-1.3,0],[5,-1.3,0],color=DIM,stroke_width=1))
  self.play(GrowArrow(arrow(drift,start,1.1,ORANGE)),run_time=.7)
  joint=start+np.r_[1.1*drift,0];self.play(GrowArrow(arrow(noise,joint,1.1,DIM)),run_time=.7)
  self.add(Dot(joint+np.r_[1.1*noise,0],color=GOLD),txt('축소에 의한 이동',-3,2.9,30,ORANGE),txt('새로운 가우시안 변위',3,2.9,30,DIM),txt('ΔX ≈ −X h + √(2h) z',0,-1.8,37),txt('작은 시간 간격마다 반복  ·  z ~ N(0,I)',0,-2.55,27,DIM))
 def s2(self):
  self.add(field((-3.6,.7),mode='drift'),txt('정해진 이동: Drift',-3.6,2.9,31,ORANGE))
  rng=np.random.default_rng(902);g=VGroup()
  for x in np.linspace(1.3,5.8,7):
   for y in np.linspace(-.8,2,5):g.add(arrow(rng.normal(size=2),[x,y,0],.25,DIM).set_stroke(width=2))
  self.play(FadeIn(g),run_time=.8)
  self.add(txt('무작위 변화: Diffusion',3.6,2.9,29,DIM),txt('f(Xₜ,t) dt',-3.6,-1.4,34,ORANGE),txt('g(t) dWₜ',3.6,-1.4,34,DIM));self.to(5)
  self.play(FadeIn(box('dXₜ = f(Xₜ,t) dt + g(t) dWₜ',0,-2.35,11,.9,INK,32)),run_time=.7)
 def s3(self):
  for x,i,t in [(-4.8,0,0),(0,30,1.5),(4.8,100,5)]:
   snapshot(self,'forward',i,(x,1.15),.36,BLUE)
   ax,c=graph(lambda z,t=t:density1(z,t),x=x,y=-1,width=3.6,height=1,yrange=(0,.5),xrange=(-4,4));self.add(ax,c,txt(f't = {t:g}',x,2.9,27,BLUE))
  self.add(Arrow([-5,-2.2,0],[5,-2.2,0],color=BLUE),txt('개별 입자의 운동 → 전체 분포의 변화',0,-2.65,26,DIM))
 def s4(self):
  self.add(field((-3.7,.7),mode='drift'),field((3.7,.7),mode='expand'),txt('순방향 축소',-3.7,2.9,30,ORANGE),txt('축소 방향만 반전',3.7,2.9,30,ORANGE))
  self.to(3)
  clear=[m for m in self.mobjects[2:] if not any(sm.z_index>=99 for sm in m.get_family())];self.remove(*clear)
  initial=SIM['sde'][0][:160];g=cloud(initial,(0,.3),.3);self.add(g,txt('팽창만으로는 퍼짐을 되돌릴 수 없습니다',0,2.9,33,ORANGE))
  self.play(Transform(g,cloud(initial*np.exp(.8),(0,.3),.3)),run_time=2)
  self.add(txt('순방향의 무작위 운동이 만든 확산 효과도 보정해야 합니다',0,-2.4,28,GOLD))
 def s5(self):
  self.add(field(t=.22),txt('현재 분포의 구조를 알려주는 스코어',0,3,33,GREEN),txt('sₜ(x) = ∇ₓ log pₜ(x)',0,-2.1,39,GREEN))
 def s6(self):
  self.add(txt('순방향: dXₜ = f dt + g dWₜ',0,2.9,34),txt('시간 증가: dt > 0',0,1.95,27,DIM));self.to(2.5)
  self.play(FadeIn(box('역방향: dXₜ = [f − g²sₜ] dt + g dW̄ₜ',0,.55,13.8,1.1,GREEN,32)),run_time=.7)
  self.add(txt('시간 감소: dt < 0',0,-.4,29,GOLD));self.to(6)
  self.play(FadeIn(txt('실제 계산: τ = T−t,   dτ > 0',0,-1.5,30,GOLD)),run_time=.6)
  self.add(txt('ΔY ≈ [−f + g²sₜ] h + g√h z',0,-2.4,32,ORANGE))
 def s7(self):
  self.add(txt('순방향의 시점별 분포',0,3.05,31,BLUE),txt('정확한 스코어 · 정확한 pT 시작 · 수치 적분',0,-2.6,24,DIM))
  for x,i in [(-5.2,0),(-1.75,10),(1.75,30),(5.2,100)]:
   snapshot(self,'forward',i,(x,1.45),.28,BLUE)
   snapshot(self,'sde',100-i,(x,-.9),.28,GOLD)
  self.add(Arrow([-5.5,.35,0],[5.5,.35,0],color=BLUE),Arrow([5.5,-1.9,0],[-5.5,-1.9,0],color=GOLD),txt('0 → T',6.3,.35,23,BLUE),txt('T → 0',-6.2,-1.9,23,GOLD))
 def s8(self):
  self.add(txt('같은 시작점에서도 새 노이즈에 따라 다른 경로',0,2.9,32,DIM))
  # Independent reverse SDE paths from one identical initial point.
  x=np.tile([.3,.25],(6,1));paths=[x.copy()];rng=np.random.default_rng(908);h=.01
  for i in range(500):
   t=5-i*h;x=x+(x+2*experiment.score(x,t))*h+np.sqrt(2*h)*rng.normal(size=x.shape);paths.append(x.copy())
  paths=np.array(paths)
  lines=VGroup(*[path(paths[:,j],center=(0,.3),scale=.72) for j in range(6)])
  self.play(Create(lines),run_time=3)
  self.add(cloud(paths[-1],center=(0,.3),scale=.72),txt('새 노이즈  √(2h) z  +  보정된 이동  [x+2sₜ(x)]h',0,-1.9,29),txt('개별 경로는 불규칙해도 전체 분포는 데이터 구조로 변화',0,-2.55,27,GREEN))
 def s9(self):
  self.add(txt('무작위 운동 없이도 같은 분포 흐름을 만들 수 있을까?',0,.8,38,GOLD),txt('확률 흐름 ODE',0,-.6,37,ORANGE))
 def s10(self):
  self.add(txt('SDE에서 무작위 항만 빼는 것으로는 충분하지 않습니다',0,3,29,DIM),txt('dXₜ / dt = f(Xₜ,t) − ½g(t)²sₜ(Xₜ)',0,1.9,34,ORANGE),txt('스코어 계수도 g² → ½g²로 조정',0,.9,28,GOLD));self.to(3.5)
  self.play(FadeIn(field((0,-.6),t=.22,mode='ode',spatial=.66,vs=.13)),run_time=.7)
  self.add(txt('생성 방향 τ=T−t:  dY/dτ = −f + ½g²sₜ',0,-2.45,31,ORANGE))
 def s11(self):
  self.add(txt('출발점을 고정하면 경로도 결정',0,2.9,34,ORANGE))
  p=SIM['ode'][:,5];self.play(Create(path(p,(-3.5,.6),.8,ORANGE)),run_time=2)
  self.add(Dot(position(p[0],(-3.5,.6),.8),color=GOLD),Dot(position(p[-1],(-3.5,.6),.8),color=GOLD),txt('하나의 출발점 → 하나의 경로',-3.6,-1.7,27,ORANGE))
  self.to(4)
  for j in range(0,120,8):self.add(path(SIM['ode'][:,j],(3.3,.6),.6,ORANGE).set_stroke(opacity=.5))
  self.add(txt('무작위 출발점들 → 확률분포',3.5,-1.7,27,GOLD),txt('운동은 결정론적 · 초기 조건은 확률적',0,-2.5,30))
 def s12(self):
  self.add(txt('역방향 SDE',-3.7,3,33,GOLD),txt('확률 흐름 ODE',3.7,3,33,ORANGE))
  t=ValueTracker(0);moving_cloud(self,'sde',t,(-3.7,.6),.65);moving_cloud(self,'ode',t,(3.7,.6),.65)
  self.add(txt('동일한 pT 표본에서 출발',0,-1.7,28,DIM),txt('해석적 스코어 · 1,000 스텝 · 표시 240개 / 계산 12,000개',0,-2.5,24,DIM))
  self.play(t.animate.set_value(100),run_time=6,rate_func=linear)
  self.add(txt('왼쪽 비율 30.56%',-3.7,2.1,28,GOLD),txt('왼쪽 비율 30.41%',3.7,2.1,28,ORANGE),txt('목표 30% · 유한 표본과 적분 오차로 수치는 다릅니다',0,-2.05,24,DIM))
 def s13(self):
  self.add(cloud(SIM['ascent'][-1],(-3.7,.6),.65,GREEN),cloud(SIM['ode'][-1],(3.7,.6),.65,GOLD),txt('고정 스코어 상승',-3.7,2.9,32,GREEN),txt('시간별 확률 흐름',3.7,2.9,32,ORANGE),txt('봉우리로 집중',-3.7,-1.8,30,GREEN),txt('군집의 퍼짐 재현',3.7,-1.8,30,GOLD))
 def s14(self):
  right=field((3.7,.6),t=.22,mode='ode')
  self.add(field((-3.7,.6),t=0),right,txt('고정 스코어 s₀(x)',-3.7,2.9,32,GREEN),txt('실제 생성 속도 x+sₜ(x)',3.7,2.9,30,ORANGE),txt('고정된 밀도를 높이는 최적화',-3.7,-1.6,27,GREEN),txt('시간별 분포 전체를 옮기는 속도',3.7,-1.6,27,ORANGE));self.to(3)
  self.play(Transform(right,field((3.7,.6),t=1.2,mode='ode')),run_time=1.3)
  self.add(box('표준정규 상태: s(x)=−x  →  x+s(x)=0',0,-2.4,12,.8,GOLD,29))
 def s15(self):
  for x,k,c,title in [(-4.6,'ascent',GREEN,'고정 스코어 상승'),(0,'ode',ORANGE,'확률 흐름 ODE'),(4.6,'sde',GOLD,'역방향 SDE')]:
   snapshot(self,k,100,(x,.6),.5,c);self.add(txt(title,x,2.9,28,c))
  self.add(txt('세로 분산 ≈ 0',-4.6,-1.5,28,GREEN),txt('세로 분산 0.362',0,-1.5,28,ORANGE),txt('세로 분산 0.359',4.6,-1.5,28,GOLD),txt('목표 분산 0.36 · 위치와 퍼짐, 군집 비율을 함께 재현',0,-2.45,29))
 def s16(self):
  start=np.array([-4.3,.3,0]);self.add(Dot(start,color=GOLD),arrow([1.8,1.3],start,1,GREEN),arrow([1.65,.9],start,1,PURPLE),txt('정확한 스코어',-3.7,2.9,30,GREEN),txt('학습된 근사',-3.7,-1.2,29,PURPLE))
  smooth=VMobject(color=BLUE).set_points_smoothly([[1,-.6,0],[2,-.45,0],[3,.7,0],[4,1.3,0],[5.5,1.5,0]])
  discrete=VMobject(color=ORANGE).set_points_as_corners([[1,-.6,0],[2.2,-.65,0],[3.25,.55,0],[4.2,1.1,0],[5.5,1.3,0]])
  self.add(smooth,txt('연속 운동과 유한 시간 간격 계산',3.5,2.9,29,BLUE));self.play(Create(discrete),run_time=1.2)
  self.add(txt('학습 오차',-3.7,-2.2,32,PURPLE),txt('수치 적분 오차',3.5,-2.2,32,ORANGE),txt('오차의 개념도 · 실제 학습 결과가 아님',0,-2.7,22,DIM))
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
class Shot15(ChapterScene):shot=15
class Shot16(ChapterScene):shot=16
