"""74 seconds: Gaussian convolution and a family connecting data to standard normal."""
import os,sys,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('score_chapter',HERE.parent/'chapter_02/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
shared=previous.shared
txt=previous.txt;density=previous.density;gradient=previous.gradient;score=previous.score
BLUE=previous.BLUE;GREEN=previous.GREEN;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;PURPLE=previous.PURPLE
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0C111B'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
rng=np.random.default_rng(600)
X0=np.r_[shared.SAMPLES,rng.normal([-2.2,0],.6,(30,2)),rng.normal([2.2,0],.6,(70,2))]
EPSILON=np.random.default_rng(404).standard_normal(X0.shape)
NEW_NOISE=np.random.default_rng(409).standard_normal((180,2))
def coefficients(r):return np.sqrt(1-r),np.sqrt(r)
def additive(sigma):return X0+sigma*EPSILON
def forward(r):
 a,b=coefficients(r);return a*X0+b*EPSILON
def marginal(x,alpha=1,noise=0):
 var=.36*alpha**2+noise**2
 return sum(w*np.exp(-(np.asarray(x)-alpha*mu)**2/(2*var))/np.sqrt(2*np.pi*var) for w,mu in [(.3,-2.2),(.7,2.2)])
def forward_marginal(x,r):
 a,b=coefficients(r);return marginal(x,a,b)
def pos(p,center=(0,.5),scale=1):return np.array([center[0]+1.32*scale*p[0],center[1]+scale*p[1],0])
def cloud(points,color=GOLD,center=(0,.5),scale=.7):
 return VGroup(*[Dot(pos(p,center,scale),radius=.025,color=color,fill_opacity=.8) for p in points])
def moving_cloud(fn,tracker,center=(-3.8,.65),scale=.45):
 g=cloud(fn(tracker.get_value()),center=center,scale=scale)
 def update(group):
  for dot,p in zip(group,fn(tracker.get_value())):dot.move_to(pos(p,center,scale))
 g.add_updater(update);return g
def score_panel(r,center):
 a,b=coefficients(r);g=VGroup()
 for x in np.arange(-4,4.1,.8):
  for y in np.arange(-2,2.1,.8):
   v=score(x,y,a,b)*.12;v[0]*=1.32
   start=np.array([x*1.32,y,0]);length=np.linalg.norm(v)
   if length<.003:continue
   g.add(Arrow(start,start+np.r_[v,0],buff=0,color=GREEN,stroke_width=2,max_tip_length_to_length_ratio=.3,max_stroke_width_to_length_ratio=80))
 return g.scale(.34,about_point=ORIGIN).shift(center)

class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('노이즈를 이용한 확률분포의 변환',-4.8,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  original=cloud(X0,BLUE,scale=.65);self.add(original,txt('Y = X₀ + σ ε',0,3.05,34),txt('ε ~ N(0, I) · 원본과 독립',0,-2.35,27,DIM))
  arrows=VGroup(*[Arrow(pos(X0[i],scale=.65),pos(additive(.45)[i],scale=.65),buff=0,color=DIM,stroke_width=2) for i in [15,75,230,420,510]])
  self.play(FadeIn(arrows),run_time=.6)
  self.play(Transform(original,cloud(additive(.45),GOLD,scale=.65)),run_time=1.4)
 def s2(self):
  t=ValueTracker(.3);g=moving_cloud(additive,t,(-3.8,.65),.36);self.add(g)
  ax,c=previous.graph(lambda x:marginal(x,noise=.3),3.65,.65,6,3.2,(0,.5),xrange=(-8,8));self.add(ax)
  line=always_redraw(lambda:ax.plot(lambda x:marginal(x,noise=t.get_value()),x_range=[-8,8,.05],color=BLUE,stroke_width=3));self.add(line)
  self.add(txt('노이즈가 더해진 데이터',-3.8,3,28,GOLD),txt('첫 번째 좌표의 확률밀도',3.65,3,28,BLUE))
  self.add(always_redraw(lambda:txt(f'σ = {t.get_value():.2f}',0,-2.35,30,GOLD)))
  self.play(t.animate.set_value(.8),run_time=3,rate_func=linear)
  self.play(t.animate.set_value(1.5),run_time=3,rate_func=linear)
  self.play(FadeIn(txt('현재 범위에서 군집 사이의 밀도 증가',0,-1.65,27,DIM)),run_time=.6)
 def s3(self):
  origin=np.array([1.5,.1]);observations=origin+.75*np.random.default_rng(412).standard_normal((250,2))
  center=(-3.8,.5);p=pos(origin,center,.65)
  self.add(Dot(p,color=BLUE,radius=.09),txt('같은 원본을 고정',-3.8,2.9,29,BLUE))
  arrows=VGroup(*[Arrow(p,pos(q,center,.65),buff=0,color=DIM,stroke_width=2) for q in observations[:14]])
  self.play(LaggedStart(*[GrowArrow(a) for a in arrows],lag_ratio=.05),run_time=1.6)
  pts=cloud(observations,GOLD,center,.65);self.play(FadeIn(pts),run_time=.7)
  ax,c=previous.graph(lambda y:np.exp(-(y-origin[0])**2/(2*.75**2))/(np.sqrt(2*np.pi)*.75),3.7,.5,5.6,3,(0,.6),PURPLE,(-2,5))
  self.play(FadeIn(ax),Create(c),run_time=1)
  self.add(txt('Y | X₀ = x  ~  N(x, σ²I)',0,-1.8,34,PURPLE),txt('오른쪽 곡선은 첫 번째 좌표의 조건부 밀도',0,-2.5,24,DIM))
 def s4(self):
  locations=[-2.9,-1.8,1.5,2.2,2.9];sigma=.65
  ax,_=previous.graph(lambda x:0,0,.6,12,3.2,(0,.7),xrange=(-5,5));self.add(ax)
  kernels=VGroup(*[ax.plot(lambda x,mu=mu:np.exp(-(x-mu)**2/(2*sigma**2))/(np.sqrt(2*np.pi)*sigma),x_range=[-5,5,.04],color=PURPLE,stroke_width=2,stroke_opacity=.65) for mu in locations])
  originals=VGroup(*[Dot(ax.c2p(mu,0),color=BLUE,radius=.065) for mu in locations]);self.add(originals)
  self.play(LaggedStart(*[Create(k) for k in kernels],lag_ratio=.15),run_time=1.8)
  self.add(txt('다섯 표본에 같은 폭의 가우시안 커널',0,3.05,29,PURPLE))
  average=ax.plot(lambda x:sum(np.exp(-(x-mu)**2/(2*sigma**2))/(np.sqrt(2*np.pi)*sigma) for mu in locations)/5,x_range=[-5,5,.04],color=BLUE,stroke_width=4)
  self.play(Create(average),kernels.animate.set_opacity(.2),run_time=1.4)
  formula=txt('표본에서:  p̂σ(y) = (1/N) Σᵢ N(y; x⁽ⁱ⁾, σ²)',0,-1.7,30,BLUE)
  self.play(FadeIn(formula),run_time=.6);self.to(6)
  self.play(Transform(formula,txt('모집단에서:  pσ(y) = ∫ p₀(x) φσ(y − x) dx',0,-1.7,29,BLUE)),run_time=.6)
  self.play(FadeIn(txt('pσ = p₀ ∗ φσ',0,-2.55,32,GOLD)),run_time=.5)
 def s5(self):
  ax,_=previous.graph(lambda x:0,0,.65,12,3.6,(0,.5),xrange=(-15,15));self.add(ax)
  self.add(txt('노이즈만 더하면 폭은 계속 증가합니다',0,3.05,29))
  for sigma,col in [(0,BLUE),(1.5,PURPLE),(3,DIM),(6,GOLD)]:
   curve=ax.plot(lambda x,sigma=sigma:marginal(x,noise=sigma),x_range=[-15,15,.08],color=col,stroke_width=3)
   self.play(Create(curve),run_time=.65)
  self.add(txt('σ = 0, 1.5, 3, 6 · 동일한 좌표축과 배율',0,-1.65,25,DIM),txt('Cov(Y) = Cov(X₀) + σ² I',0,-2.35,31,GOLD))
  self.to(7)
  self.play(FadeIn(txt('X₀ + σ ε   →   aₜ X₀ + bₜ ε',0,2.55,30,BLUE)),run_time=.6)
 def s6(self):
  p=np.array([-4,-.5,0]);original=np.array([4,1.7,0]);noise=np.array([-1,1.3,0])
  original_arrow=Arrow(p,p+original,buff=0,color=BLUE,stroke_width=4)
  self.add(original_arrow,txt('X₀',.3,1.25,28,BLUE),txt('Xₜ = aₜ X₀ + bₜ ε',0,3,35))
  short=Arrow(p,p+.55*original,buff=0,color=BLUE,stroke_width=4)
  self.play(Transform(original_arrow,short),run_time=1)
  self.play(GrowArrow(Arrow(p+.55*original,p+.55*original+noise,buff=0,color=DIM,stroke_width=4)),run_time=.8)
  self.play(Create(DashedLine(p,p+.55*original+noise,color=GOLD)),run_time=.7)
  self.add(txt('원본 축소',-4.5,1.9,28,BLUE),txt('노이즈 추가',1.5,1.9,28,DIM),txt('aₜ = √(1 − r)    bₜ = √r    aₜ² + bₜ² = 1',0,-2.3,28))
  self.to(6)
  # The coefficient example gives way to the complete distribution.
  keep=[m for m in self.mobjects if any(sm.z_index>=99 for sm in m.get_family()) or m in self.mobjects[:2]]
  self.play(*[FadeOut(m) for m in list(self.mobjects) if m not in keep],run_time=.5)
  t=ValueTracker(0);g=moving_cloud(forward,t,(-3.8,.7),.5);self.add(g)
  ax,_=previous.graph(lambda x:forward_marginal(x,0),3.6,.7,6,3,(0,.5),xrange=(-6,6));self.add(ax)
  curve=always_redraw(lambda:ax.plot(lambda x:forward_marginal(x,t.get_value()),x_range=[-6,6,.05],color=BLUE,stroke_width=3));self.add(curve)
  self.add(always_redraw(lambda:txt(f'aₜ = {np.sqrt(1-t.get_value()):.2f}     bₜ = {np.sqrt(t.get_value()):.2f}',0,3.05,31,GOLD)))
  self.add(txt('고정 난수로 분포 수준을 연결 · 실제 SDE 경로가 아님',0,-2.35,23,DIM))
  self.play(t.animate.set_value(1),run_time=5.5,rate_func=linear)
 def s7(self):
  rs=[0,.25,.5,.8,1]
  for x,r in zip([-6,-3,0,3,6],rs):
   points=cloud(forward(r)[::5],BLUE,(x,1.3),.13)
   ax,c=previous.graph(lambda y,r=r:forward_marginal(y,r),x,-.9,2.5,1.25,(0,.5),xrange=(-6,6))
   group=VGroup(points,ax,c,txt(f'r = {r:g}',x,2.6,23,DIM))
   self.play(FadeIn(group),run_time=.45)
  self.play(GrowArrow(Arrow([-6.7,-2.25,0],[6.7,-2.25,0],color=DIM)),run_time=.7)
  self.add(txt('데이터 분포',-5.7,-2.65,23,BLUE),txt('표준정규분포',5.5,-2.65,23,BLUE),txt('중간 분포들의 연결',0,3.2,29))
 def s8(self):
  points=cloud(NEW_NOISE,GOLD,(4,.65),.75);self.add(points)
  self.add(txt('새로운 표준정규 표본',4,2.9,27,GOLD))
  target=cloud(X0[::3],BLUE,(-4,.65),.45)
  self.play(FadeIn(target),FadeIn(txt('데이터의 분포',-4,2.9,29,BLUE)),run_time=1)
  self.to(4)
  self.play(GrowArrow(Arrow([-1.5,1.6,0],[1.5,1.6,0],color=DIM)),FadeIn(txt('순방향',0,2.35,25,DIM)),run_time=.6)
  self.play(Create(DashedLine([1.6,-.65,0],[-1.6,-.65,0],color=GOLD)),FadeIn(txt('?',0,-.1,52,GOLD)),run_time=.7)
  self.add(txt('N(0, I)   → ? →   데이터 분포',0,-1.7,32,GOLD),txt('새 난수에서 출발하는 역방향 규칙이 필요합니다',0,-2.45,25,DIM))
 def s9(self):
  for r,x in [(0,-5),(.5,0),(1,5)]:
   panel=score_panel(r,[x,.5,0]);self.add(panel,txt(f'r = {r:g}',x,2.45,27,DIM))
   point=np.array([1.6,-.4]);a,b=coefficients(r);v=score(*point,a,b)*.9
   start=np.array([x+point[0]*1.32*.34,.5+point[1]*.34,0]);end=start+np.array([v[0]*1.32,v[1],0])*.34
   self.add(Dot(start,color=GOLD,radius=.045));self.play(GrowArrow(Arrow(start,end,buff=0,color=GOLD,stroke_width=4)),run_time=.4)
  self.add(txt('동일한 위치에서도 달라지는 스코어',0,3.1,31,GREEN),txt('sₜ(x) = ∇ log pₜ(x)',0,-1.9,35,GREEN),txt('세 화면에 같은 선형 표시 배율 적용',0,-2.55,23,DIM))
class Shot01(ChapterScene):shot=1
class Shot02(ChapterScene):shot=2
class Shot03(ChapterScene):shot=3
class Shot04(ChapterScene):shot=4
class Shot05(ChapterScene):shot=5
class Shot06(ChapterScene):shot=6
class Shot07(ChapterScene):shot=7
class Shot08(ChapterScene):shot=8
class Shot09(ChapterScene):shot=9
