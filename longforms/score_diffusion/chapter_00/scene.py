"""53-second introduction. Projected density geometry, exact Gaussian gradient."""
import os, sys, json, textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30
config.background_color='#0C111B'
BLUE='#58C4DD'; GREEN='#55D6A9'; GOLD='#F4D35E'; INK='#E8EDF2'; DIM='#94A3B8'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
RNG=np.random.default_rng(20261210)
SAMPLES=np.r_[RNG.normal([-2.2,0],.6,(150,2)),RNG.normal([2.2,0],.6,(350,2))]
def txt(s,x=0,y=0,size=28,color=INK):return text(s,x,y,size,color)
def density(x,y):
 return sum(w*np.exp(-((x-m)**2+y*y)/.72)/(2*np.pi*.36) for w,m in [(.3,-2.2),(.7,2.2)])
def gradient(x,y):
 return sum((w*np.exp(-((x-m)**2+y*y)/.72)/(2*np.pi*.36))*np.array([m-x,-y])/.36 for w,m in [(.3,-2.2),(.7,2.2)])
def project(x,y,z=0,tilt=0):return np.array([1.32*x+.42*tilt*y,.35+(1-.64*tilt)*y+z*tilt*7,0])
def dots(tilt=0):return VGroup(*[Dot(project(x,y,tilt=tilt),radius=.023,color=BLUE,fill_opacity=.75) for x,y in SAMPLES])
def axes(tilt=0):
 return VGroup(Line(project(-5,0,tilt=tilt),project(5,0,tilt=tilt),color=DIM,stroke_opacity=.35),Line(project(0,-2.4,tilt=tilt),project(0,2.4,tilt=tilt),color=DIM,stroke_opacity=.35),txt('x₁',6.85,.12,23,DIM),txt('x₂',.25,2.95,23,DIM))
def contours():
 g=VGroup();xs=np.linspace(-4.8,4.8,1400)
 for level in [.006,.018,.04,.075,.12,.2,.275]:
  mask=density(xs,0)>level
  for ids in np.split(np.flatnonzero(mask),np.where(np.diff(np.flatnonzero(mask))>1)[0]+1):
   if len(ids)<3:continue
   xx=xs[ids];yy=np.sqrt(.72*np.log(density(xx,0)/level))
   points=[project(x,y) for x,y in zip(xx,yy)]+[project(x,-y) for x,y in zip(xx[::-1],yy[::-1])]
   g.add(VMobject(color=BLUE,stroke_width=1.2,stroke_opacity=.48).set_points_as_corners(points+[points[0]]))
 return g
def field():
 g=VGroup()
 for x in np.arange(-4.8,4.9,.4):
  for y in np.arange(-2,2.1,.4):
   v=gradient(x,y);v[0]*=1.32;v*=1.25
   if np.linalg.norm(v)<.018:continue
   p=project(x,y)
   g.add(Arrow(p,p+np.r_[v,0],buff=0,color=GREEN,stroke_width=2,max_tip_length_to_length_ratio=.32))
 return g
def wire(tilt=1,height=1):
 g=VGroup()
 for y in np.linspace(-2.3,2.3,25):
  xs=np.linspace(-4.7,4.7,150)
  g.add(VMobject(color=BLUE,stroke_width=1.1,stroke_opacity=.72).set_points_as_corners([project(x,y,density(x,y)*height,tilt) for x in xs]))
 for x in np.linspace(-4.6,4.6,37):
  ys=np.linspace(-2.3,2.3,70)
  g.add(VMobject(color=BLUE,stroke_width=.65,stroke_opacity=.3).set_points_as_corners([project(x,y,density(x,y)*height,tilt) for y in ys]))
 return g
def landscape(n=112):
 yy,xx=np.mgrid[0:n,0:n];a=np.zeros((n,n,3));a[:]=[44,70,91]
 a[yy>n*.68]=[101,137,145]
 a[((xx-n*.72)**2+(yy-n*.25)**2)<(n*.12)**2]=[242,211,157]
 a[yy>n*.3+.95*np.abs(xx-n*.3)]=[76,106,124]
 a[yy>n*.48+1.2*np.abs(xx-n*.77)]=[30,51,65]
 a[yy>n*.86+.035*n*np.sin(xx/n*5)]=[96,139,147]
 return a
IMAGE=landscape(); NOISE=np.random.default_rng(4).normal(128,60,IMAGE.shape)
def picture(mix=0):
 return ImageMobject(np.uint8(np.clip((1-mix)*NOISE+mix*IMAGE,0,255))).set_height(4.8).move_to([0,.35,0])
class Intro(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('생성 AI의 수학',-5.95,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
  caption=txt('\n'.join(textwrap.wrap(row['text'],width=38,break_long_words=False)),0,-3.65,25)
  assert caption.width<14.8 and caption.get_bottom()[1]>-4.35
  plate=Rectangle(width=15.2,height=max(.95,caption.height+.22),fill_color='#0C111B',fill_opacity=.96,stroke_width=0).move_to(caption)
  plate.set_z_index(50);caption.set_z_index(51);self.add(plate,caption)
  getattr(self,'s'+str(self.shot))()
  self.to(row['end']-row['start'])
  out=Path(os.getenv('SD_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(row['id']+'.json')).write_text(json.dumps(dict(start=row['start'],end=row['end'],caption=row['text'],bounds=[float(caption.get_left()[0]),float(caption.get_right()[0]),float(caption.get_bottom()[1]),float(caption.get_top()[1])])),encoding='utf-8')
 def s1(self):
  im=picture();self.add(im,txt('가우시안 노이즈 → 이미지',0,-2.45,24,DIM),txt('생성 과정의 개념 시각화',5.2,3.2,19,DIM))
  self.to(2)
  for v in [.2,.4,.6,.8,1]:self.play(Transform(im,picture(v)),run_time=.6)
  self.to(7)
 def s2(self):
  im=picture(1);self.add(im,txt('생성 과정의 개념 시각화',5.2,3.2,19,DIM))
  self.play(Transform(im,picture(.45)),run_time=2)
  self.play(im.animate.set_height(4.2).move_to([-3.3,.5,0]),run_time=1)
  box=Square(side_length=.3,color=GOLD).move_to([-3.45,.65,0]);self.play(Create(box),run_time=.6)
  crop=np.uint8(np.clip(.55*NOISE[48:56,48:56]+.45*IMAGE[48:56,48:56],0,255))
  patch=ImageMobject(crop).set_resampling_algorithm(RESAMPLING_ALGORITHMS['nearest']).set_height(2.45).move_to([3.1,1,0])
  self.play(FadeIn(patch),Create(DashedLine(box.get_right(),[1.85,1,0],color=GOLD)),run_time=.8)
  self.play(FadeIn(txt('무엇이 노이즈인가?',3,-.65,30,GOLD)),run_time=.6)
  self.to(7)
  self.play(FadeIn(txt('어느 방향으로 보정할까?',3,-1.45,28)),run_time=.6)
 def s3(self):
  im=picture(.45).set_height(2.5).move_to([-4.8,.5,0]);self.add(im)
  self.play(FadeOut(im),FadeIn(axes()),run_time=1.5)
  self.play(FadeIn(dots()),run_time=2)
  self.add(txt('원리를 살펴보기 위한 2차원 예제',0,-2.45,23,DIM))
 def s4(self):
  d=dots();a=axes();self.add(d,a)
  self.play(Transform(d,dots(1)),Transform(a,axes(1)),run_time=1)
  w=wire(height=0);self.add(w)
  self.play(Transform(w,wire()),run_time=2)
  label=txt('p(x₁, x₂)',4.9,2.8,30,BLUE);self.play(FadeIn(label),run_time=.4)
  self.to(5.5)
  self.play(Transform(w,wire(tilt=0)),Transform(d,dots()),Transform(a,axes()),FadeOut(label),run_time=1.5)
  c=contours();self.play(FadeOut(w),FadeIn(c),run_time=.6)
  f=field();self.play(LaggedStart(*[GrowArrow(ar) for ar in f],lag_ratio=.005),run_time=2)
  self.add(txt('∇p(x)',5.8,2.8,30,GREEN))
 def s5(self):
  d=dots();c=contours();self.add(axes(),d,c,field(),txt('∇p(x)',5.8,2.8,30,GREEN))
  self.play(FadeOut(d),run_time=2)
  self.play(FadeOut(c),run_time=2)
 def s6(self):
  self.add(axes(),field(),txt('∇p(x)',5.8,2.8,30,GREEN))
  rng=np.random.default_rng(35)
  new=VGroup(*[Dot(project(x,y),radius=.037,color=GOLD) for x,y in rng.uniform([-4.5,-1.8],[4.5,1.8],(65,2))])
  self.play(FadeIn(new),run_time=.7)
  self.play(FadeIn(txt('벡터장 → 새로운 표본?',0,2.95,32,GOLD)),run_time=.7)
  self.to(3)
  self.play(FadeIn(txt('?',0,.45,72,GOLD)),run_time=.5)
 def s7(self):
  left=dots().scale(.43).move_to([-4,.7,0]);right=field().scale(.43).move_to([4,.7,0])
  unknown=wire().scale(.35).move_to([4,.7,0]).set_opacity(.2)
  label=txt('알 수 없는 밀도',4,-1.35,28,DIM);formula=txt('p(x) ?',4,2.55,35,GOLD)
  self.add(left,unknown,txt('주어진 데이터',-4,-1.35,28,BLUE),label,formula)
  self.to(2)
  self.play(FadeOut(unknown),FadeIn(right),Transform(label,txt('학습할 기울기 벡터장',4,-1.35,28,GREEN)),Transform(formula,txt('∇p(x) ?',4,2.55,35,GOLD)),FadeIn(Arrow([-1.1,.7,0],[1.1,.7,0],color=DIM)),run_time=.7)
  self.play(FadeIn(txt('?',0,1.3,46,GOLD)),FadeIn(txt('데이터만으로 방향을 학습할 수 있을까?',0,-2.4,30)),run_time=.6)
 def s8(self):
  self.add(field().set_opacity(.12),txt('THE MATHEMATICS OF GENERATIVE AI',0,2.3,22,BLUE))
  title=VGroup(txt('생성 AI의 수학',0,1,48),txt('확률분포의 기울기로',0,-.1,34),txt('데이터를 만드는 법',0,-.85,34))
  self.play(FadeIn(title),run_time=.7)
  self.add(Line([-1,-1.65,0],[1,-1.65,0],color=BLUE,stroke_width=2))
  self.to(4)
class Shot01(Intro):shot=1
class Shot02(Intro):shot=2
class Shot03(Intro):shot=3
class Shot04(Intro):shot=4
class Shot05(Intro):shot=5
class Shot06(Intro):shot=6
class Shot07(Intro):shot=7
class Shot08(Intro):shot=8

