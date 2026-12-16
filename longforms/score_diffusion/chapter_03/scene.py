"""76-second chapter; actual gradient ascent and Langevin trajectories."""
import os,sys,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('score_chapter',HERE.parent/'chapter_02/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
shared=previous.shared
txt=previous.txt;density=previous.density;gradient=previous.gradient;score=previous.score;project=previous.project
BLUE=previous.BLUE;GREEN=previous.GREEN;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0C111B'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ETA=.01
rng=np.random.default_rng(403)
first=previous.RANDOM_PARTICLES.copy()
left_needed=300-int(np.sum(first[:,0]<0));right_needed=535-left_needed
INITIAL=np.r_[first,rng.uniform([-4.5,-2],[-.2,2],(left_needed,2)),rng.uniform([.2,-2],[4.5,2],(right_needed,2))]
def scores(points):
 mus=np.array([[-2.2,0],[2.2,0]])
 logw=np.log([.3,.7])[None,:]-np.sum((points[:,None,:]-mus[None,:,:])**2,axis=2)/.72
 w=np.exp(logw-logw.max(axis=1,keepdims=True));w/=w.sum(axis=1,keepdims=True)
 return (w@mus-points)/.36
def ascent_step(points,eta=ETA):return points+eta*scores(points)
def langevin_step(points,rng,eta=ETA):return ascent_step(points,eta)+np.sqrt(2*eta)*rng.standard_normal(points.shape)
ASCENT=[INITIAL.copy()]
for _ in range(250):ASCENT.append(ascent_step(ASCENT[-1]))
ASCENT=np.asarray(ASCENT)
noise_rng=np.random.default_rng(507)
LANGEVIN=[ASCENT[-1].copy()]
for _ in range(2000):LANGEVIN.append(langevin_step(LANGEVIN[-1],noise_rng))
LANGEVIN=np.asarray(LANGEVIN)
target_rng=np.random.default_rng(600)
TARGET=np.r_[shared.SAMPLES,target_rng.normal([-2.2,0],.6,(30,2)),target_rng.normal([2.2,0],.6,(70,2))]
MOTION_AUDIT={'eta':ETA,'n':600,'initial_left':int(np.sum(INITIAL[:,0]<0)),'initial_right':int(np.sum(INITIAL[:,0]>=0)),'trajectory_seed':507,'checkpoints':{str(k):{'left':int(np.sum(LANGEVIN[k,:,0]<0)),'right':int(np.sum(LANGEVIN[k,:,0]>=0)),'vertical_std':float(np.std(LANGEVIN[k,:,1]))} for k in [0,100,250,500,1000,2000]}}
def point_position(p,center=(0,.35),scale=1):return np.array([center[0]+1.32*scale*p[0],center[1]+scale*p[1],0])
def particles(points,color=GOLD,center=(0,.35),scale=1):
 return VGroup(*[Dot(point_position(p,center,scale),radius=.028*min(1,scale*1.4),color=color,fill_opacity=.8) for p in points])
def backdrop(center=(0,.35),scale=1,arrows=False):
 g=VGroup(shared.contours().set_stroke(opacity=.22))
 if arrows:g.add(previous.field())
 return g.scale(scale,about_point=[0,.35,0]).shift(np.r_[np.asarray(center)-[0,.35],0])
def motion_cloud(path,start=0,center=(0,.35),scale=1):
 tracker=ValueTracker(start);cloud=particles(path[start],center=center,scale=scale)
 def update(group):
  t=np.clip(tracker.get_value(),0,len(path)-1);k=int(t);a=t-k
  points=(1-a)*path[k]+a*path[min(k+1,len(path)-1)]
  for dot,p in zip(group,points):dot.move_to(point_position(p,center,scale))
 cloud.add_updater(update)
 return cloud,tracker
def ratio_bar(left,total,x,y,width=10,color=GOLD):
 f=left/total
 bar=VGroup(Rectangle(width=width*f,height=.34,fill_color=color,fill_opacity=.75,stroke_width=0).move_to([x-width/2+width*f/2,y,0]),Rectangle(width=width*(1-f),height=.34,fill_color=('#9EDBE8' if color==BLUE else BLUE),fill_opacity=.8,stroke_width=0).move_to([x+width/2-width*(1-f)/2,y,0]))
 bar.add(txt(f'{100*f:.1f}%  :  {100*(1-f):.1f}%',x,y+.48,25,color))
 return bar
def marginal(x,noise=0):
 var=.36+noise**2
 return sum(w*np.exp(-(np.asarray(x)-mu)**2/(2*var))/np.sqrt(2*np.pi*var) for w,mu in [(.3,-2.2),(.7,2.2)])

class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('기울기를 따라가는 것만으로 충분할까?',-4.3,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  self.add(backdrop(arrows=True),particles(INITIAL[:65]),txt('스코어 벡터장과 새로운 시작점',0,3.05,29,GREEN))
  self.to(2)
  self.play(FadeIn(particles(INITIAL[65:])),run_time=.5)
  self.add(txt('총 600개 · 초기 좌우 300 : 300',0,-2.3,24,DIM))
  p=point_position(INITIAL[18]);v=ETA*scores(INITIAL[18:19])[0];v[0]*=1.32
  self.play(GrowArrow(Arrow(p,p+np.r_[v*5,0],buff=0,color=GOLD)),run_time=.5)
  self.to(4)
  # Replace the static dots while retaining the identical coordinates.
  for m in list(self.mobjects):
   if isinstance(m,VGroup) and len(m) in [65,535]:self.remove(m)
  cloud,t=motion_cloud(ASCENT);self.add(cloud)
  self.play(t.animate.set_value(20),run_time=2,rate_func=linear)
 def s2(self):
  self.add(backdrop(arrows=True));cloud,t=motion_cloud(ASCENT,20);self.add(cloud)
  label=always_redraw(lambda:txt(f'기울기 상승  k = {int(t.get_value())}',0,3.05,30,GOLD));self.add(label)
  self.play(t.animate.set_value(100),run_time=3,rate_func=linear)
  self.play(t.animate.set_value(250),run_time=3,rate_func=linear)
 def s3(self):
  self.add(backdrop((-3.8,.6),.46),backdrop((3.8,.6),.46))
  self.add(particles(TARGET,BLUE,(-3.8,.6),.46),particles(ASCENT[-1],GOLD,(3.8,.6),.46))
  self.play(FadeIn(txt('원래 데이터의 분포',-3.8,2.7,29,BLUE)),FadeIn(txt('기울기 상승의 결과',3.8,2.7,29,GOLD)),run_time=.6)
  self.to(3)
  self.add(txt('봉우리 주변에 일정한 퍼짐',-3.8,-1.6,26,BLUE),txt('봉우리 근처로 집중',3.8,-1.6,26,GOLD))
  self.play(Create(Circle(radius=.55,color=BLUE).move_to(point_position([2.2,0],(-3.8,.6),.46))),Create(Circle(radius=.13,color=GOLD).move_to(point_position([2.2,0],(3.8,.6),.46))),run_time=.7)
 def s4(self):
  self.add(txt('최적화',-3.8,2.9,35,GOLD),txt('표본 추출',3.8,2.9,35,BLUE))
  left=particles(ASCENT[-1],GOLD,(-3.8,.8),.45);right=particles(TARGET,BLUE,(3.8,.8),.45)
  self.add(backdrop((-3.8,.8),.45),backdrop((3.8,.8),.45),left,right)
  self.add(txt('밀도가 높은 위치 찾기',-3.8,-.7,26,GOLD));self.to(4)
  self.play(FadeIn(txt('위치 · 퍼짐 · 군집의 비중',3.8,-.7,27,BLUE)),run_time=.6)
  self.play(FadeIn(ratio_bar(180,600,3.8,-1.75,5.2,BLUE)),run_time=.7)
  self.add(txt('목표 30 : 70',3.8,-2.45,24,BLUE),txt('봉우리만 찾으면 분포는 재현되지 않습니다',-3.8,-2,23,DIM))
 def s5(self):
  p=np.array([-2.8,.2,0]);drift=np.array([1.5,1.,0]);noise=np.array([.8,-1.6,0])
  self.add(txt('xₖ',p[0]-.3,p[1]-.3,28,GOLD),Dot(p,color=GOLD,radius=.07))
  green=Arrow(p,p+drift,buff=0,color=GREEN,stroke_width=5)
  gray=Arrow(p+drift,p+drift+noise,buff=0,color=DIM,stroke_width=5)
  yellow=DashedLine(p,p+drift+noise,color=GOLD,stroke_width=3)
  self.play(GrowArrow(green),FadeIn(txt('η s(xₖ)',-2,1.8,30,GREEN)),run_time=.8)
  self.play(GrowArrow(gray),FadeIn(txt('√(2η) zₖ',.5,.7,30,DIM)),run_time=.8)
  self.play(Create(yellow),FadeIn(txt('실제 이동',-1.7,-1,28,GOLD)),run_time=.7)
  self.add(txt('xₖ₊₁ = xₖ + η s(xₖ) + √(2η) zₖ',0,3,32),txt('zₖ ~ N(0, I) · 점마다, 매번 새로 추출',0,-2.3,25,DIM))
  self.to(4)
  self.play(FadeIn(txt('스코어: 밀도가 높은 방향',4.6,1.6,27,GREEN)),run_time=.5)
  self.play(FadeIn(txt('무작위 운동: 주변으로 퍼짐',4.6,.6,27,DIM)),run_time=.5)
  self.add(txt('벡터 합의 개념도',4.6,-.4,22,DIM))
 def s6(self):
  self.add(backdrop());cloud,t=motion_cloud(LANGEVIN);self.add(cloud)
  self.add(txt('스코어에 의한 이동 + 무작위 운동',0,3.05,29,GREEN))
  label=always_redraw(lambda:txt(f'η = 0.01   |   랑주뱅 {int(t.get_value())}회',0,-2.35,25,DIM));self.add(label)
  self.play(t.animate.set_value(100),run_time=5,rate_func=linear)
  self.play(t.animate.set_value(180),run_time=4,rate_func=linear)
  self.play(t.animate.set_value(250),FadeIn(txt('랑주뱅 동역학',0,2.4,32,GREEN)),run_time=3,rate_func=linear)
  self.to(14)
 def s7(self):
  rng=np.random.default_rng(74);dt=.01;dw=np.sqrt(dt)*rng.normal(size=(100,2));fine=[np.array([2.5,.3])]
  for v in dw:fine.append(fine[-1]+dt*score(*fine[-1])+np.sqrt(2)*v)
  coarse=[fine[0].copy()]
  for chunk in dw.reshape(10,10,2):coarse.append(coarse[-1]+.1*score(*coarse[-1])+np.sqrt(2)*chunk.sum(axis=0))
  paths=[]
  for x,arr,col in [(-3.8,coarse,GOLD),(3.8,fine,GREEN)]:
   arr=np.asarray(arr);arr=arr-arr[0]
   paths.append(VMobject(color=col,stroke_width=2).set_points_as_corners([np.array([x+p[0],.8+p[1],0]) for p in arr]))
  self.add(txt('큰 이동 간격  η = 0.1',-3.8,2.8,29,GOLD),txt('작은 이동 간격  η = 0.01',3.8,2.8,29,GREEN))
  self.play(*[Create(p) for p in paths],run_time=1.7)
  self.add(txt('같은 브라운 운동 · 같은 총 운동 시간',0,-1.5,27,DIM),txt('고정된 이동 간격에는 근사 오차가 남을 수 있습니다',0,-2.35,25,DIM))
 def s8(self):
  bg=backdrop();self.add(bg)
  cloud,t=motion_cloud(LANGEVIN,250);self.add(cloud)
  band=Rectangle(width=1.15,height=4.4,fill_color=DIM,fill_opacity=.07,stroke_color=DIM,stroke_width=1).move_to([0,.35,0])
  self.add(band,txt('저밀도 영역 · 이동 불가능한 벽은 아닙니다',0,3.1,27,DIM))
  self.play(t.animate.set_value(400),run_time=4,rate_func=linear)
  self.play(FadeOut(bg),FadeOut(cloud),FadeOut(band),FadeIn(shared.wire()),run_time=.7)
  self.add(txt(f'p(0,0) = {density(0,0):.6f}',-3.7,-1.5,27,GOLD),txt(f'p(2.2,0) = {density(2.2,0):.4f}',3.7,-1.5,27,BLUE))
  self.to(8)
  # Replace the density view by ratios computed from the same trajectory.
  for m in list(self.mobjects):
   if m not in self.mobjects[:2] and not any(sm.z_index>=99 for sm in m.get_family()):self.remove(m)
  left=int(np.sum(LANGEVIN[500,:,0]<0))
  self.add(txt('목표 비중',-6,2.3,25,BLUE),ratio_bar(180,600,0,1.5,11,BLUE),txt('초기 비중',-6,.6,25,GOLD),ratio_bar(300,600,0,-.15,11,GOLD),txt('500회 이후',-6,-1.1,25,GOLD),ratio_bar(left,600,0,-1.8,11,GOLD))
  self.add(txt(f'실제 계산: 왼쪽 {left}개 / 오른쪽 {600-left}개',0,2.95,28),txt('고정 시드의 수치 실험 · 수렴 속도의 일반적 보장 아님',0,-2.55,21,DIM))
 def s9(self):
  a,c=previous.graph(lambda x:marginal(x),-3.6,.7,5.7,3,(0,.5),xrange=(-6,6))
  b,d=previous.graph(lambda x:marginal(x),3.6,.7,5.7,3,(0,.5),xrange=(-6,6))
  self.add(a,b,c,d,txt('기존 분포',-3.6,2.9,30,BLUE),txt('분포를 부드럽게 만들면?',3.6,2.9,30,GOLD))
  smooth=b.plot(lambda x:marginal(x,1.2),x_range=[-6,6,.04],color=BLUE,stroke_width=3)
  self.play(Transform(d,smooth),run_time=1.4)
  self.add(txt('동일한 혼합분포의 첫 번째 좌표 주변밀도',0,-2.3,24,DIM))
class Shot01(ChapterScene):shot=1
class Shot02(ChapterScene):shot=2
class Shot03(ChapterScene):shot=3
class Shot04(ChapterScene):shot=4
class Shot05(ChapterScene):shot=5
class Shot06(ChapterScene):shot=6
class Shot07(ChapterScene):shot=7
class Shot08(ChapterScene):shot=8
class Shot09(ChapterScene):shot=9
