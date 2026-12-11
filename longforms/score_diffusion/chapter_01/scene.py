"""Exact 71s chapter: samples -> histogram -> density -> partials -> gradient."""
import os,sys,json,textwrap,importlib.util
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('density_intro',HERE.parent/'chapter_00/scene.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30
config.background_color='#0C111B'
txt=shared.txt;density=shared.density;gradient=shared.gradient;project=shared.project
wire=shared.wire;contours=shared.contours;field=shared.field;axes=shared.axes
BLUE=shared.BLUE;GREEN=shared.GREEN;GOLD=shared.GOLD;DIM=shared.DIM;INK=shared.INK;PURPLE='#B18CFF'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
rng=np.random.default_rng(251)
extra=rng.normal(0,.6,(23500,2));extra[:,0]+=np.where(rng.random(23500)<.3,-2.2,2.2)
SAMPLES=np.r_[shared.SAMPLES,extra]
A=np.array([1.6,-.4]);B=np.array([4.,1.5])
def dots(tilt=0):return VGroup(*[Dot(project(x,y,tilt=tilt),radius=.022,color=BLUE,fill_opacity=.7) for x,y in SAMPLES[:600]])
def grid(tilt=0,dx=.5):
 return VGroup(*[Line(project(x,-2.5,tilt=tilt),project(x,2.5,tilt=tilt),color=DIM,stroke_width=.65,stroke_opacity=.3) for x in np.arange(-5,5.01,dx)],*[Line(project(-5,y,tilt=tilt),project(5,y,tilt=tilt),color=DIM,stroke_width=.65,stroke_opacity=.3) for y in np.arange(-2.5,2.51,dx)])
def hist(n=600,dx=.5,height=1):
 edgesx=np.arange(-5,5+dx*.1,dx);edgesy=np.arange(-2.5,2.5+dx*.1,dx)
 counts,_,_=np.histogram2d(SAMPLES[:n,0],SAMPLES[:n,1],bins=(edgesx,edgesy))
 g=VGroup()
 # Back-to-front order in the projected view.
 for j in reversed(range(len(edgesy)-1)):
  for i in range(len(edgesx)-1):
   count=counts[i,j]
   if count==0:continue
   x,y=edgesx[i],edgesy[j];z=count/(n*dx*dx)*height
   base=[project(xx,yy,0,1) for xx,yy in [(x,y),(x+dx,y),(x+dx,y+dx),(x,y+dx)]]
   top=[project(xx,yy,z,1) for xx,yy in [(x,y),(x+dx,y),(x+dx,y+dx),(x,y+dx)]]
   for pts,col in [([base[0],base[1],top[1],top[0]],'#29657A'),([base[1],base[2],top[2],top[1]],'#347D94'),(top,BLUE)]:
    g.add(Polygon(*pts,fill_color=col,fill_opacity=.82,stroke_color='#163B4B',stroke_width=.45))
 return g
def mark(point=A,tilt=1):
 x,y=point;p=project(x,y,tilt=tilt);q=project(x,y,density(x,y),tilt)
 return VGroup(Dot(p,color=GOLD,radius=.055),DashedLine(p,q,color=GOLD,stroke_width=1.5),Dot(q,color=GOLD,radius=.065))
def frac(top,bottom,x=0,y=0,color=INK,size=28):
 a=txt(top,0,.25,size,color);b=txt(bottom,0,-.25,size,color)
 line=Line([-max(a.width,b.width)/2-.1,0,0],[max(a.width,b.width)/2+.1,0,0],color=color)
 return VGroup(a,line,b).move_to([x,y,0])
def curve(direction=0,tilt=1,color=PURPLE):
 vals=np.linspace(-4.7,4.7,180) if direction==0 else np.linspace(-2.4,2.4,150)
 pairs=[(v,A[1]) if direction==0 else (A[0],v) for v in vals]
 return VMobject(color=color,stroke_width=4).set_points_as_corners([project(x,y,density(x,y),tilt) for x,y in pairs])
def partial_panel(direction,x):
 color=PURPLE if direction==0 else GOLD
 vals=np.linspace(-4.7,4.7,200) if direction==0 else np.linspace(-2.4,2.4,200)
 scale=.55 if direction==0 else 1.0
 def p(v):
  d=density(v,A[1]) if direction==0 else density(A[0],v)
  return np.array([x+v*scale,-.3+8*d,0])
 c=VMobject(color=color,stroke_width=3).set_points_as_corners([p(v) for v in vals])
 v=A[direction];q=p(v);slope=gradient(*A)[direction]*8/scale
 tangent=Line(q+[-.5,-.5*slope,0],q+[.5,.5*slope,0],color=GREEN,stroke_width=2)
 base=Line([x-2.7,-.3,0],[x+2.7,-.3,0],color=DIM,stroke_opacity=.5)
 return VGroup(c,tangent,base,Dot(q,color=GOLD,radius=.055),txt('x₂ = −0.4  고정' if direction==0 else 'x₁ = 1.6  고정',x,2.8,25,DIM),txt('첫 번째 좌표 방향' if direction==0 else '두 번째 좌표 방향',x,-1.1,27,color),frac('∂p','∂x₁' if direction==0 else '∂x₂',x,-2,color,28),txt(f'= {gradient(*A)[direction]:.3f}',x+1.3,-2,27,color))
class ChapterScene(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def caption(self,s):
  cap=txt('\n'.join(textwrap.wrap(s,width=38,break_long_words=False)),0,-3.65,25)
  assert cap.width<14.8 and cap.get_bottom()[1]>-4.35
  cap.set_z_index(100)
  return cap
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row
  self.add(txt('확률밀도와 기울기',-5.65,4.02,22,DIM),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.2))
  self.caprows=[r for r in DATA['sentences'] if row['start']<=r['start']<row['end']]
  self.caps=[self.caption(r['text']) for r in self.caprows]
  plate=Rectangle(width=15.2,height=1.65,fill_color='#0C111B',fill_opacity=.98,stroke_width=0).move_to([0,-3.7,0]).set_z_index(99)
  self.add(plate,self.caps[0]);getattr(self,'s'+str(self.shot))();self.to(row['end']-row['start'])
  audit=[dict(**r,bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]) for r,c in zip(self.caprows,self.caps)]
  out=Path(os.getenv('SD_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(row['id']+'.json')).write_text(json.dumps(audit,ensure_ascii=False),encoding='utf-8')
 def s1(self):
  self.play(FadeIn(axes()),run_time=1)
  d=dots();self.play(FadeIn(d),run_time=2)
  x,y=SAMPLES[510];p=project(x,y);dot=Dot(p,color=GOLD,radius=.07)
  self.play(FadeIn(dot),d.animate.set_opacity(.4),run_time=.7)
  self.play(Create(DashedLine(project(x,0),p,color=GOLD)),Create(DashedLine(project(0,y),p,color=GOLD)),run_time=.8)
  self.play(FadeIn(txt('x⁽ⁱ⁾ = (x₁⁽ⁱ⁾, x₂⁽ⁱ⁾)',3.9,2.8,32,GOLD)),run_time=.5)
 def s2(self):
  d=dots();a=axes();g=grid();self.add(d,a)
  self.play(Create(g),run_time=1.5)
  scene=VGroup(d,a,g);self.play(scene.animate.scale(.6).shift([-2.5,.5,0]),run_time=.7)
  edges=np.arange(-5,5.01,.5);ey=np.arange(-2.5,2.51,.5)
  h,_,_=np.histogram2d(SAMPLES[:600,0],SAMPLES[:600,1],bins=(edges,ey))
  ids=[(i,j) for i in range(12,18) for j in range(3,7)]
  i,j=min(ids,key=lambda ij:abs(h[ij]-12));count=int(h[i,j]);x,y=edges[i],ey[j]
  corners=[project(xx,yy)*.6+[-2.5,.5,0] for xx,yy in [(x,y),(x+.5,y),(x+.5,y+.5),(x,y+.5)]]
  box=Polygon(*corners,color=GOLD,fill_color=GOLD,fill_opacity=.12,stroke_width=2)
  panel=VGroup(txt('선택한 영역',4.6,2.7,27,GOLD),txt(f'{count}개 / 전체 600개',4.6,1.9,28),txt('넓이 = 0.5 × 0.5 = 0.25',4.6,1.1,25),frac(f'{count} / 600','0.25',4.2,.05,BLUE),txt(f'= {count/150:.3f}',5.8,.05,29,BLUE),txt('비율 ÷ 넓이 = 밀도',4.6,-1,25,DIM))
  self.play(Create(box),FadeIn(panel),run_time=.8);self.to(6)
  self.play(FadeOut(box),FadeOut(panel),Transform(scene,VGroup(dots(),axes(),grid())),run_time=.6)
  self.play(Transform(scene,VGroup(dots(1),axes(1),grid(1))),run_time=.6)
  bars=hist(height=.001);self.add(bars);self.play(Transform(bars,hist()),run_time=2)
  self.add(txt('높이 = 영역의 데이터 비율 / 영역의 넓이',0,-2.3,26,BLUE))
 def s3(self):
  bars=hist();self.add(grid(1),bars)
  label=txt('N = 600     Δx = 0.50',0,3.1,27,BLUE);self.add(label)
  self.play(Transform(bars,hist(4000,.35)),Transform(label,txt('N = 4,000     Δx = 0.35',0,3.1,27,BLUE)),run_time=2)
  self.to(3)
  self.play(Transform(bars,hist(24000,.25)),Transform(label,txt('N = 24,000     Δx = 0.25',0,3.1,27,BLUE)),run_time=2)
  self.to(6)
  self.play(FadeOut(bars),FadeIn(wire()),Transform(label,txt('원래의 매끄러운 밀도 p(x₁, x₂)',0,3.1,27,BLUE)),run_time=1.5)
 def s4(self):
  self.add(wire(),axes(1));m=mark();self.play(FadeIn(m),run_time=.7)
  p=project(*A,tilt=1)
  arrows=VGroup(*[Arrow(p,p+np.array([np.cos(t),.4*np.sin(t),0])*.65,buff=0,color=DIM,stroke_width=2) for t in np.arange(0,2*np.pi,np.pi/4)])
  self.play(FadeIn(arrows),FadeIn(txt('같은 거리, 어느 방향?',0,3.1,31,GOLD)),run_time=.7)
  moving=Dot(project(*A,density(*A),1),color=GOLD,radius=.065);self.add(moving)
  for v in [np.array([.3,.2]),np.array([-.3,-.2])]:
   q=A+v;self.play(moving.animate.move_to(project(*q,density(*q),1)),run_time=.7)
   self.play(moving.animate.move_to(project(*A,density(*A),1)),run_time=.4)
 def s5(self):
  w=VGroup(wire().set_opacity(.18),mark(),curve(0));self.add(w)
  self.to(.5)
  left=partial_panel(0,-3.6);self.play(FadeOut(w),FadeIn(left),run_time=.7)
  self.add(txt('다른 좌표를 고정하고 미분',0,3.2,27,DIM));self.to(4)
  self.play(FadeIn(partial_panel(1,3.6)),run_time=.7)
  self.to(8)
 def s6(self):
  self.add(contours(),axes());p=project(*A);v=gradient(*A)*5;v[0]*=1.32
  ex=np.array([v[0],0,0]);ey=np.array([0,v[1],0])
  self.add(Dot(p,color=GOLD,radius=.06))
  x=Arrow(p,p+ex,buff=0,color=PURPLE);y=Arrow(p,p+ey,buff=0,color=GOLD)
  self.play(GrowArrow(x),GrowArrow(y),run_time=1)
  self.add(txt(f'∂p/∂x₁ = {gradient(*A)[0]:.3f}',-4.8,2.9,27,PURPLE),txt(f'∂p/∂x₂ = {gradient(*A)[1]:.3f}',4.6,2.9,27,GOLD))
  self.play(Create(DashedLine(p+ex,p+ex+ey,color=GOLD)),Create(DashedLine(p+ey,p+ex+ey,color=PURPLE)),run_time=1)
  self.play(GrowArrow(Arrow(p,p+ex+ey,buff=0,color=GREEN,stroke_width=5)),run_time=1)
  self.play(x.animate.set_opacity(.35),y.animate.set_opacity(.35),run_time=.5)
  formula=VGroup(txt('∇p(x) =',-1.2,-2.05,32,GREEN),frac('∂p/∂x₁','∂p/∂x₂',1,-2.05,size=27))
  # Stack components with brackets; no fraction bar between vector entries.
  formula[1][1].set_opacity(0)
  formula.add(txt('[',.2,-2.05,54),txt(']',1.8,-2.05,54))
  self.play(FadeIn(formula),run_time=.7);self.to(7)
  self.remove(self.caps[0]);self.add(self.caps[1]);self.play(FadeIn(txt('그래디언트 · 기울기 벡터',0,2.15,34,GREEN)),run_time=.5)
 def s7(self):
  w=wire();a=axes(1);m=mark();self.add(w,a,m);self.play(Transform(w,wire(tilt=0)),Transform(a,axes()),FadeOut(m),run_time=1.5)
  self.play(FadeOut(w),FadeIn(contours()),run_time=.6)
  f=field();self.play(LaggedStart(*[GrowArrow(ar) for ar in f],lag_ratio=.006),run_time=2)
  self.to(6)
  self.play(FadeIn(txt('방향: 가장 빠른 밀도 증가',-3.7,2.95,27,GREEN)),FadeIn(txt('길이: 그 증가율의 크기',3.7,2.95,27,GREEN)),run_time=.6)
  self.add(txt('모든 화살표에 동일한 길이 배율 적용',0,-2.35,24,DIM))
 def s8(self):
  self.add(contours(),axes(),field())
  pa,pb=project(*A),project(*B)
  for name,p,col in [('A',pa,GREEN),('B',pb,GOLD)]:self.add(Dot(p,color=col,radius=.05),txt(name,p[0]+.2,p[1]-.35,25,col))
  ga,gb=np.linalg.norm(gradient(*A)),np.linalg.norm(gradient(*B))
  self.play(FadeIn(txt(f'A: |∇p| = {ga:.3f}',-3.8,2.95,29,GREEN)),FadeIn(txt(f'B: |∇p| = {gb:.6f}',3.8,2.95,29,GOLD)),run_time=.7)
  self.to(2.5)
  # Equal physical scale: the outer arrow is deliberately almost invisible.
  comparison=VGroup()
  for xx,n,col in [(-3.8,ga,GREEN),(3.8,gb,GOLD)]:
   comparison.add(Line([xx-1,-1.75,0],[xx-1+8*n,-1.75,0],color=col,stroke_width=4),txt('기울기의 크기 · 같은 배율',xx,-2.3,23,DIM))
  self.play(FadeIn(comparison),run_time=.7)
  self.play(Create(Circle(radius=.23,color=GOLD).move_to(pb)),run_time=.5)
  self.to(5.5)
  self.play(FadeIn(txt('바깥쪽에서는 곡면이 거의 평평합니다',0,2.15,27,GOLD)),run_time=.6)
 def s9(self):
  self.add(field().set_opacity(.35),contours().set_stroke(opacity=.15))
  self.play(FadeIn(txt('밀도가 낮은 영역에서도',0,1.2,36,GOLD)),FadeIn(txt('분포의 구조를 뚜렷하게 표현할 수 있을까?',0,.25,34)),run_time=.8)
  self.add(txt('?',0,-1.1,62,GOLD))
class Shot01(ChapterScene):shot=1
class Shot02(ChapterScene):shot=2
class Shot03(ChapterScene):shot=3
class Shot04(ChapterScene):shot=4
class Shot05(ChapterScene):shot=5
class Shot06(ChapterScene):shot=6
class Shot07(ChapterScene):shot=7
class Shot08(ChapterScene):shot=8
class Shot09(ChapterScene):shot=9
