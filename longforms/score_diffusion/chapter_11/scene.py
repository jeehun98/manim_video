import os,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('ch10',HERE.parent/'chapter_10/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
txt=previous.txt;box=previous.box;cloud=previous.cloud;path=previous.path;arrow=previous.arrow;neural=previous.neural
BLUE=previous.BLUE;GOLD=previous.GOLD;DIM=previous.DIM;INK=previous.INK;GREEN=previous.GREEN;PURPLE=previous.PURPLE;ORANGE=previous.ORANGE
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
GEN=previous.GEN
# Preserve the exact illustration geometry introduced in chapter zero.
landscape=previous.previous.previous.previous.previous.previous.previous.shared.landscape
RGB=np.uint8(landscape(512));X0=RGB.astype(np.float32)/127.5-1
EPS=np.random.default_rng(1111).standard_normal(RGB.shape).astype(np.float32)
Z=np.random.default_rng(1112).standard_normal(RGB.shape).astype(np.float32)
DIMENSION=512*512*3
SELECTED=(64,64);SELECTED_RGB=RGB[SELECTED]

def display_array(x):return np.uint8(np.rint(np.clip((x+1)*127.5,0,255)))
def forward_array(r):return np.sqrt(1-r)*X0+np.sqrt(r)*EPS
def picture(array=RGB,center=(0,.4),height=3.4):
 return ImageMobject(np.asarray(array,dtype=np.uint8)).set_resampling_algorithm(RESAMPLING_ALGORITHMS['nearest']).set_height(height).move_to([*center,0])
def illustrative_picture(u):
 # Explicit concept transition, not learned image sampling and not a new generated image.
 return display_array((1-u)*Z+u*X0)
def remove_body(scene):
 scene.remove(*[m for m in scene.mobjects[2:] if not any(sm.z_index>=99 for sm in m.get_family())])
def symbol_space(center=(0,.6),scale=1,color=BLUE):
 rng=np.random.default_rng(1114);p=np.concatenate([rng.normal(loc=mu,scale=.3,size=(80,2)) for mu in [[-2,-.3],[0,1],[2,-.2]]])
 return cloud(p,center,scale,color)
def vector_column(labels,x,y=.6,color=INK,size=32):
 g=VGroup(*[txt(label,x,y+1.25-i*.62,size,color) for i,label in enumerate(labels)])
 g.add(Line([x-1, y-1.6,0],[x-1,y+1.6,0],color=color),Line([x+1,y-1.6,0],[x+1,y+1.6,0],color=color))
 for xx,sign in [(x-1,1),(x+1,-1)]:
  for yy in [y-1.6,y+1.6]:g.add(Line([xx,yy,0],[xx+.2*sign,yy,0],color=color))
 return g

def generation_cloud(scene,tracker,center=(3.3,-.8),scale=.38):
 points=GEN['trajectory'];g=cloud(points[0],center,scale,GOLD)
 def update(group):
  z=np.clip(tracker.get_value(),0,500);i=min(int(z),499);f=z-i
  for dot,p in zip(group,points[i]*(1-f)+points[i+1]*f):dot.move_to(previous.previous.position(p,center,scale))
 g.add_updater(update);scene.add(g);return g
class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('이미지 생성과 고차원 확률공간',-5,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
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
  self.add(picture(height=4.8),txt('512 × 512 RGB 이미지',0,3.1,34,GOLD),Line([-2.4,-2.1,0],[2.4,-2.1,0],color=DIM),txt('512 pixels',0,-2.5,28,DIM),txt('512',-3.1,.4,28,DIM))
 def s2(self):
  image=picture(center=(-4.6,.7),height=2.6)
  rgb=SELECTED_RGB;swatch='#'+''.join(f'{int(v):02x}' for v in rgb)
  pixel=Square(side_length=1.4,fill_color=swatch,fill_opacity=1,color=GOLD).move_to([-1.7,.7,0])
  self.add(image,pixel,txt('선택한 1픽셀',-1.7,-.3,26,GOLD),txt(f'R = {rgb[0]}',2.3,1.6,34,'#DD7777'),txt(f'G = {rgb[1]}',2.3,.65,34,GREEN),txt(f'B = {rgb[2]}',2.3,-.3,34,BLUE),txt('한 픽셀에 세 개의 값',0,3.05,34))
  self.to(3);remove_body(self)
  for x,j,label,c in [(-4.8,0,'R','#DD7777'),(0,1,'G',GREEN),(4.8,2,'B',BLUE)]:
   channel=np.zeros_like(RGB);channel[:,:,j]=RGB[:,:,j]
   self.add(picture(channel,(x,.6),3),txt(label,x,2.8,31,c))
  self.add(txt('이미지 전체를 세 개의 채널 배열로 분리',0,-2.3,31))
  self.to(6);remove_body(self)
  self.add(txt('모든 픽셀의 RGB 값을 순서대로 나열',0,2.9,33,GOLD))
  for x,label,c in zip(np.linspace(-5.6,5.6,8),['R₁','G₁','B₁','R₂','G₂','B₂','…','B₂₆₂₁₄₄'],['#DD7777',GREEN,BLUE,'#DD7777',GREEN,BLUE,DIM,BLUE]):self.add(box(label,x,.8,1.4,1.05,c,27))
  self.add(txt('x = (R₁,G₁,B₁, R₂,G₂,B₂, …, B₂₆₂₁₄₄)',0,-.8,34),txt('하나의 배열을 하나의 벡터로 펼칩니다',0,-2.25,29,DIM))
  self.to(9);remove_body(self)
  self.add(txt('가로 × 세로 × 색상 채널',0,2.7,35),txt('512 × 512 × 3',0,1.2,49,BLUE),txt('= 786,432',0,-.35,57,GOLD),txt('한 이미지를 나타내는 좌표의 개수',0,-2,32))
 def s3(self):
  self.add(vector_column(['x₁','x₂','x₃','⋮','x_d'],-4.5,.5,BLUE),Arrow([-2.8,.5,0],[-.7,.5,0],color=GOLD),Dot([2.7,.5,0],color=GOLD,radius=.12),Circle(radius=.3,color=GOLD).move_to([2.7,.5,0]),txt('이미지 하나 = 점 하나',2.7,2.5,35,GOLD),txt('x ∈ R⁷⁸⁶⁴³²',2.7,-.7,39),txt('고차원 공간을 상징적으로 표시',2.7,-2.2,25,DIM))
 def s4(self):
  self.add(txt('여러 이미지가 이루는 복잡한 확률적 구조',0,3.1,33,BLUE))
  for x,k in [(-4.8,0),(-1.6,1),(1.6,2),(4.8,3)]:
   variant=np.roll(RGB,shift=k*28,axis=1)
   if k==2:variant=np.uint8(np.clip(variant.astype(float)*[.9,1.05,.9],0,255))
   self.add(picture(variant,(x,1.65),1.45))
  self.play(FadeIn(symbol_space((0,-.65),.9)),run_time=1)
  self.add(txt('고차원 데이터 분포의 개념도 · 실제 좌표 투영이나 분류 결과가 아님',0,-2.55,24,DIM))
 def s5(self):
  r=ValueTracker(.05);noisy=picture(display_array(forward_array(.05)),(-3.8,.6),3.4)
  cached=[None]
  def update(m):
   value=r.get_value()
   if cached[0]!=value:m.become(picture(display_array(forward_array(value)),(-3.8,.6),3.4));cached[0]=value
  noisy.add_updater(update);self.add(noisy,txt('픽셀에서 보는 변화',-3.8,3.05,31,GOLD),txt('공간에서 보는 변화',3.5,3.05,31,BLUE))
  origin=np.array([2,-.5,0]);mu=np.array([4,.3,0]);epsilon=np.array([-.9,1.3])
  self.add(Dot(mu,color=BLUE),txt('x₀',4.3,.3,26,BLUE))
  scaled=always_redraw(lambda:arrow(np.sqrt(1-r.get_value())*(mu-origin)[:2],origin,1,BLUE))
  displacement=always_redraw(lambda:arrow(np.sqrt(r.get_value())*epsilon,origin+np.sqrt(1-r.get_value())*(mu-origin),1,DIM))
  point=always_redraw(lambda:Dot(origin+np.sqrt(1-r.get_value())*(mu-origin)+np.r_[np.sqrt(r.get_value())*epsilon,0],color=GOLD,radius=.08))
  self.add(scaled,displacement,point,txt('xₜ = √(1−r) x₀ + √r ε',3.5,-1.5,29,GOLD),txt('계산: 정규화한 실수 좌표 · 색상 범위 제한은 화면 표시에만 적용',0,-2.6,22,DIM))
  self.add(txt('벡터 연산의 저차원 개념도',3.5,-2.05,23,DIM))
  self.play(r.animate.set_value(.8),run_time=3)
  self.play(r.animate.set_value(.2),run_time=2.5)
  self.add(txt('같은 표준정규 ε를 고정한 시점별 교란 예시',0,3.4,21,DIM))
 def s6(self):
  self.add(picture(RGB,(-5,1.5),1.65),picture(display_array(EPS),(0,1.5),1.65),picture(display_array(forward_array(.35)),(5,1.5),1.65),txt('원본',-5,2.9,28,BLUE),txt('표준정규 노이즈 ε',0,2.9,28,DIM),txt('노이즈가 섞인 입력',5,2.9,28,GOLD))
  self.add(box('(xₜ, t)',-4.5,-.55,3,.9,GOLD,29),neural(0,-.55,.8),box('예측 εθ(xₜ,t)',4.5,-.55,4,.9,PURPLE,28),Arrow([-2.9,-.55,0],[-1.8,-.55,0],color=GOLD),Arrow([1.8,-.55,0],[2.4,-.55,0],color=PURPLE))
  self.to(4)
  self.add(box('직접 더한 ε와 비교 · MSE 학습',0,-1.85,11,.9,GOLD,30),txt('이미지 노이즈 예측 학습의 개념도',0,-2.65,23,DIM))
 def s7(self):
  self.add(vector_column(['ε̂₁','ε̂₂','ε̂₃','⋮','ε̂_d'],-3.7,.65,PURPLE),vector_column(['s₁','s₂','s₃','⋮','s_d'],3.7,.65,GREEN),Arrow([-1.8,.65,0],[1.8,.65,0],color=GOLD),txt('× (−1/bₜ)',0,1.4,31,GOLD),txt('예측 노이즈',-3.7,-1.5,30,PURPLE),txt('고차원 스코어',3.7,-1.5,30,GREEN),txt('sθ(x,t) = −εθ(x,t) / bₜ     (bₜ > 0)',0,-2.5,32,GREEN))
 def s8(self):
  self.add(vector_column(['z₁','z₂','z₃','⋮','z_d'],-4.4,.6,GOLD),picture(display_array(Z),(3.3,.6),3.4),Arrow([-2.8,.6,0],[.9,.6,0],color=DIM),txt('같은 벡터를 픽셀 배열로 표시',3.3,2.95,30,GOLD),txt('z ~ N(0,I_d)',-4.4,2.95,33,GOLD),txt('εθ  →  sθ  →  vθ',0,-2.25,35,ORANGE))
 def s9(self):
  progress=ValueTracker(0);image=picture(illustrative_picture(0),(-4.2,.6),3.25)
  image.add_updater(lambda m:m.become(picture(illustrative_picture(progress.get_value()/500),(-4.2,.6),3.25)))
  self.add(image,txt('화면: 하나의 이미지',-4.2,3.05,31,GOLD),txt('공간: 한 표본의 경로',3.3,3.05,30,ORANGE))
  points=GEN['trajectory'][:,212];line=path(points,(2.5,1.25),.75,ORANGE);self.add(line)
  dot=Dot(previous.previous.position(points[0],(2.5,1.25),.75),color=GOLD,radius=.07)
  def update_dot(m):
   z=np.clip(progress.get_value(),0,500);i=min(int(z),499);f=z-i;m.move_to(previous.previous.position(points[i]*(1-f)+points[i+1]*f,(2.5,1.25),.75))
  dot.add_updater(update_dot);self.add(dot,txt('여러 표본이 이루는 분포',3.3,.45,27,BLUE));generation_cloud(self,progress,(3.3,-.8),.38)
  self.add(txt('이미지 전환은 개념도 · 실제 이미지 모델의 생성 결과가 아님',0,-2.25,22,DIM),txt('오른쪽은 2차원 생성 예제 · 이미지 공간의 실제 투영이 아님',0,-2.65,22,DIM))
  self.play(progress.animate.set_value(300),run_time=2,rate_func=linear)
  self.play(progress.animate.set_value(500),run_time=5,rate_func=linear)
 def s10(self):
  self.add(txt('픽셀 공간에서의 확산',0,3.1,34,ORANGE),picture(display_array(Z),(-5,1.6),1.4),box('노이즈 예측 + 역방향 운동',0,1.6,6,.9,ORANGE,28),picture(RGB,(5,1.6),1.4),txt('512 × 512 × 3 = 786,432',0,.65,30,DIM))
  self.add(Arrow([-4.2,1.6,0],[-3.1,1.6,0],color=ORANGE),Arrow([3.1,1.6,0],[4.2,1.6,0],color=ORANGE))
  self.to(3)
  self.add(Line([-7,.1,0],[7,.1,0],color=DIM,stroke_opacity=.3),txt('압축된 잠재공간에서의 확산',0,-.45,32,BLUE))
  for x,label,c in [(-5,'이미지',BLUE),(-2.4,'Encoder',BLUE),(1.2,'잠재공간 확산',ORANGE),(5,'Decoder',PURPLE)]:self.add(box(label,x,-1.35,2.1,.8,c,24))
  for x in [-3.7,-.6,3.1]:self.add(Arrow([x-.18,-1.35,0],[x+.18,-1.35,0],color=DIM,buff=0))
  self.add(txt('잠재 표현의 크기 예시: 64 × 64 × 4 = 16,384',0,-2.3,28,DIM));self.to(9)
  remove_body(self)
  self.add(txt('픽셀 공간 또는 잠재공간',0,2.8,35,BLUE),txt('분포의 구조 학습',0,1.5,37,PURPLE),txt('↓',0,.7,28,DIM),txt('시간별 스코어 추정',0,0,37,GREEN),txt('↓',0,-.8,28,DIM),txt('역방향 운동으로 새로운 표본 생성',0,-1.8,35,ORANGE),txt('잠재 표현의 크기는 모델마다 다릅니다',0,-2.65,23,DIM))
 def s11(self):
  self.add(txt('밀도함수를 몰라도 벡터장을 배울 수 있을까?',0,1.5,36,GREEN),txt('그 벡터장으로 새로운 표본을 만들 수 있을까?',0,-.5,36,GOLD))
 def s12(self):
  self.add(txt('직접 만들 수 있는 학습 정답: 더한 노이즈 ε',0,2.95,32,GOLD),txt('MSE 최소화 → ε*(x,t) = E[ε | Xₜ=x]',0,1.55,36,PURPLE))
  self.play(FadeIn(box('∇ log pₜ(x) = −ε*(x,t) / bₜ',0,-.05,12,1.3,GREEN,38)),run_time=.8)
  self.add(txt('신경망은 이상적인 예측 함수를 근사',0,-1.4,29,DIM),txt('sθ(x,t) ≈ ∇ log pₜ(x)',0,-2.3,36,GREEN))
 def s13(self):
  self.add(txt('노이즈 수준마다 달라지는 스코어',0,3.1,34,GREEN))
  for x,t in [(-4.8,.05),(0,.5),(4.8,3)]:self.add(previous.previous.field((x,1.1),t=t,spatial=.42,vs=.07),txt(f't = {t:g}',x,2.65,25,DIM))
  self.add(txt('적절한 운동 방정식과 결합',0,-.15,32,ORANGE),txt('dY/dτ = −f + ½g²sθ     ·     τ = T−t',0,-1.2,34,ORANGE),Arrow([-4.5,-2.1,0],[4.5,-2.1,0],color=GOLD,buff=0),txt('단순한 분포     →     데이터 분포',0,-2.6,30,GOLD))
 def s14(self):
  progress=ValueTracker(0);image=picture(illustrative_picture(0),(-4.1,.6),3.4)
  image.add_updater(lambda m:m.become(picture(illustrative_picture(progress.get_value()/500),(-4.1,.6),3.4)))
  self.add(image,txt('화면에서의 변화',-4.1,3.05,32,GOLD),txt('공간에서의 분포 변화',3.3,3.05,32,ORANGE))
  particles=generation_cloud(self,progress,(3.3,.7),.55)
  self.add(txt('이미지 전환 개념도 · 점구름은 별도의 2차원 생성 예제',0,-2.25,23,DIM))
  self.play(progress.animate.set_value(500),run_time=5,rate_func=linear)
  image.clear_updaters()
  self.play(image.animate.set_opacity(.22),particles.animate.set_opacity(.3),run_time=.8)
  self.add(txt('확률분포를 학습하고,\n그 분포를 따라 공간을 움직인다.',0,.6,40,INK).set_z_index(20))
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
