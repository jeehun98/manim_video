"""137-second Chapter 1: fixed chapter HUD and shared visual states."""
import os,sys,json
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
from longforms.computation_structure.layout import ChapterCamera
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#10151F'
BG='#10151F';INK='#EEECE5';MUTED='#95A1B3';BLUE='#5089DB';GREEN='#209B88';GOLD='#DC9B32';PURPLE='#A18CDE';RED='#D97757'
@lru_cache(None)
def ct(s,size,color):return text(s,0,0,size,color)
def txt(s,x=0,y=0,size=30,color=INK,width=14):
 m=ct(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
@lru_cache(None)
def ce(s,size,color):return MathTex(s,font_size=size,color=color)
def eq(s,x=0,y=0,size=42,color=INK,width=14):
 m=ce(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def num(v,x,y,color=GOLD,size=36,sign=False):
 return DecimalNumber(v,num_decimal_places=2,font_size=size,color=color,include_sign=sign).move_to([x,y,0])
def pair(x=0,y=.3,a=1):
 o=np.array([x-.8,y,0]);unit=1.4
 def p(i,j):return o+unit*np.array([np.sqrt(a)*i,j,0])
 grid=VGroup(*[Line(p(i,-1.5),p(i,1.5),color=MUTED,stroke_opacity=.14,stroke_width=1) for i in [-1,0,1,2]],*[Line(p(-1,j),p(2,j),color=MUTED,stroke_opacity=.14,stroke_width=1) for j in [-1,0,1]],Line(p(-1,0),p(2,0),color=MUTED,stroke_width=1),Line(p(0,-1.5),p(0,1.5),color=MUTED,stroke_width=1))
 u=Arrow(p(0,0),p(1,1),buff=0,color=BLUE,stroke_width=5)
 v=Arrow(p(0,0),p(1,-1),buff=0,color=GREEN,stroke_width=5)
 th=np.arctan(1/np.sqrt(a));arc=Arc(radius=.55,start_angle=-th,angle=2*th,color=GOLD).move_arc_center_to(p(0,0))
 labs=VGroup(eq(r'Tu' if a>1.000001 else 'u',x=p(1,1)[0]+.3,y=p(1,1)[1]+.25,size=28,color=BLUE),eq(r'Tv' if a>1.000001 else 'v',x=p(1,-1)[0]+.3,y=p(1,-1)[1]-.3,size=28,color=GREEN))
 return VGroup(grid,u,v,arc,labs)
def coords(x=0,y=-1.9):
 return VGroup(eq(r'\begin{pmatrix}\sqrt3u_1\\u_2\end{pmatrix}',x=-1.8+x,y=y,size=36,color=BLUE),eq(r'\cdot',x=x,y=y,size=38),eq(r'\begin{pmatrix}\sqrt3v_1\\v_2\end{pmatrix}',x=1.8+x,y=y,size=36,color=GREEN))
def area_pair(a=1):
 base=Line([-5.1,.3,0],[5.1,.3,0],color=MUTED,stroke_width=1)
 pos=Rectangle(width=1.3*a,height=1.3,color=BLUE,fill_color=BLUE,fill_opacity=.27).move_to([-4.8+1.3*a/2,.95,0])
 neg=Square(1.3,color=RED,fill_color=RED,fill_opacity=.27).move_to([3.2,-.35,0])
 labels=VGroup(num(a,-4.8+1.3*a/2,.95,BLUE,40,True),eq('-1',x=3.2,y=-.35,color=RED,size=40))
 return VGroup(base,pos,neg,labels)
def factor_state():
 r=Rectangle(width=1.3*np.sqrt(3),height=1.3*np.sqrt(3),color=BLUE,fill_color=BLUE,fill_opacity=.27).move_to([0,.95,0])
 return VGroup(r,eq('3',y=.95,size=44,color=BLUE),eq(r'\sqrt3',y=2.55,size=32,color=GOLD),eq(r'\sqrt3',x=1.9,y=.95,size=32,color=GOLD),eq(r'3u_1v_1=(\sqrt3u_1)(\sqrt3v_1)',y=-.65,size=42),coords(y=-2))
def radial(a=1,x=-2.5,y=.25,r=2.1,color=BLUE):
 o=np.array([x,y,0]);angs=np.linspace(0,TAU,25);points=[]
 for t in angs:
  d=np.array([np.cos(t),np.sin(t),0]);points.append(o+r*d/np.sqrt(a*d[0]**2+d[1]**2))
 smooth_points=[]
 for t in np.linspace(0,TAU,241):
  d=np.array([np.cos(t),np.sin(t),0]);smooth_points.append(o+r*d/np.sqrt(a*d[0]**2+d[1]**2))
 outline=VMobject(color=color,stroke_width=3).set_points_as_corners(smooth_points)
 rays=VGroup(*[Line(o,p,color=color,stroke_opacity=.35,stroke_width=1.4) for p in points[:-1]])
 dots=VGroup(*[Dot(p,radius=.035,color=color) for p in points[:-1]])
 grid=VGroup(Line(o+[-2.6,0,0],o+[2.6,0,0],color=MUTED,stroke_width=1),Line(o+[0,-2.4,0],o+[0,2.4,0],color=MUTED,stroke_width=1))
 return VGroup(grid,outline,rays,dots)
def ellipse_matrix(phi=0,x=-3.2,y=.15):
 R=np.array([[np.cos(phi),-np.sin(phi)],[np.sin(phi),np.cos(phi)]])
 pts=[np.array([x,y,0])+np.r_[2.1*(R@np.array([np.cos(t)/np.sqrt(3),np.sin(t)])),0] for t in np.linspace(0,TAU,151)]
 shape=VMobject(color=PURPLE,stroke_width=3).set_points_as_corners(pts)
 axes=VGroup(*[DashedLine(np.array([x,y,0])-np.r_[2.1*R[:,i],0],np.array([x,y,0])+np.r_[2.1*R[:,i],0],color=BLUE if i==0 else GREEN,stroke_width=1.5) for i in range(2)])
 return VGroup(shape,axes)
def space_definition():
 return VGroup(txt('벡터 공간',x=-4,y=.2,size=40,color=BLUE),eq('+',x=-1.25,y=.2,size=40),txt('내적',x=.6,y=.2,size=40,color=GOLD),eq('=',x=2.4,y=.2,size=40),txt('내적 공간',x=5,y=.2,size=40,color=PURPLE))
class ChapterScene(Scene):
 shot=0
 def __init__(self,**kwargs):super().__init__(camera_class=ChapterCamera,**kwargs)
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.records=[];self.body_bounds=[];self.key=None
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('내적과 공간의 기하학적 구조',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 1',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(136.999999,self.offset+self.time)
  i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now)-1);s=DATA['sentences'][i]
  j=min(len(s['cards'])-1,int((now-s['start'])/(s['end']-s['start'])*len(s['cards'])))
  if (i,j)==self.key:return
  self.key=(i,j);m.become(txt(s['cards'][j],y=-3.65,size=29,width=14)).set_z_index(60)
  self.records.append(dict(sentence=i+1,card=j,left=float(m.get_left()[0]),right=float(m.get_right()[0]),bottom=float(m.get_bottom()[1]),top=float(m.get_top()[1])))
 def audit(self):
  for m in self.mobjects:
   if m in [self.header,self.panel,self.cap] or not m.width or not m.height:continue
   b=dict(left=float(m.get_left()[0]*.86),right=float(m.get_right()[0]*.86),bottom=float(m.get_bottom()[1]*.86-.35),top=float(m.get_top()[1]*.86-.35))
   assert b['left']>-7.8 and b['right']<7.8 and b['top']<2.9 and b['bottom']>-3.06,b
   self.body_bounds.append(b)
 def show(self,*objs,duration=.6):
  self.play(*[FadeIn(o,shift=UP*.05) for o in objs],run_time=duration);self.audit()
 def to(self,t):
  n=round((t-self.offset-self.time)*30)
  if n<0:raise RuntimeError(f'overrun {self.offset+self.time}>{t}')
  if n:self.wait(n/30,frozen_frame=False)
 def clear_body(self,duration=.5):
  objs=[m for m in self.mobjects if m not in [self.header,self.panel,self.cap]]
  if objs:self.play(*[FadeOut(m) for m in objs],run_time=duration)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.audit();self.cap.clear_updaters()
  assert all(c['bottom']>-4.35 and c['top']<-3.05 for c in self.records)
  out=Path(os.environ.get('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/f'{self.shot+1:02}.json').write_text(json.dumps(dict(captions=self.records,body=self.body_bounds),indent=2),encoding='utf-8')
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  v=pair();self.add(v)
  self.play(v.animate.shift(LEFT*4),run_time=1)
  u=eq(r'\begin{pmatrix}u_1\\u_2\end{pmatrix}',x=1.3,y=1.6,size=40,color=BLUE)
  w=eq(r'\begin{pmatrix}v_1\\v_2\end{pmatrix}',x=4.5,y=1.6,size=40,color=GREEN)
  self.play(TransformFromCopy(v[1],u),TransformFromCopy(v[2],w),run_time=1.2)
  formula=eq(r'\langle u,v\rangle=u_1v_1+u_2v_2',x=2.8,y=-.2,size=39,width=7)
  self.play(TransformFromCopy(VGroup(u,w),formula),run_time=1.2);self.to(5)
  length=eq(r'\|u\|=\sqrt{\langle u,u\rangle}',x=2.8,y=-1.8,size=38,width=7);self.show(length)
  self.to(7.5);self.play(Transform(length,eq(r'\cos\theta=\frac{\langle u,v\rangle}{\|u\|\|v\|}',x=2.8,y=-1.8,size=38,width=7)),Indicate(v[3],color=GOLD),run_time=1)
  self.to(9.5);self.play(Transform(length,eq(r'u\perp v\iff\langle u,v\rangle=0',x=2.8,y=-1.8,size=36,width=7)),run_time=1)
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  v=pair(x=-4.3);self.add(v)
  self.show(eq(r'u=(1,1),\quad v=(1,-1)',x=2.7,y=2.65,size=37,width=7))
  calc=eq(r'1\times1+1\times(-1)',x=2.7,y=1.5,size=40,width=7);self.play(TransformFromCopy(v[4],calc),run_time=1.2)
  self.to(17)
  ap=area_pair();ap.scale(.63).move_to([2.9,-.4,0])
  self.play(TransformFromCopy(calc,ap[1]),run_time=1);self.play(TransformFromCopy(calc,ap[2]),run_time=1)
  self.show(ap[0],ap[3],duration=.4)
  self.to(21);clone=ap[2].copy();self.add(clone);self.play(clone.animate.move_to(ap[1]),run_time=.8)
  self.play(FadeOut(clone),run_time=.5)
  self.show(eq(r'1+(-1)=0',x=2.8,y=-2.15,size=44,color=GREEN),duration=.6)
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  ap=area_pair();self.add(ap)
  self.show(txt('u=(1,1),  v=(1,−1)  —  좌표는 그대로',y=2.9,size=27,color=MUTED))
  a=ValueTracker(1);ap.add_updater(lambda m:m.become(area_pair(a.get_value())))
  self.play(a.animate.set_value(3),run_time=4,rate_func=smooth);ap.clear_updaters();self.to(29)
  equation=eq(r'\langle u,v\rangle_M=3\cdot1+(-1)=2',y=-2.45,size=43,color=GOLD);self.show(equation)
  residual=Rectangle(width=2.6,height=1.3,color=GREEN,fill_color=GREEN,fill_opacity=.25).move_to([-1,-1.05,0])
  self.play(TransformFromCopy(ap[1],residual),run_time=1)
  self.show(eq('+2',x=-1,y=-1.05,size=42,color=GREEN),txt('상쇄되지 않고 남은 기여',x=3.5,y=-1.3,size=28,width=5.5))
  self.to(33);self.show(eq(r'\langle u,v\rangle_M\ne0\quad\Rightarrow\quad u\not\perp_M v',y=2.2,size=36,color=GOLD))
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  ap=area_pair(3);self.add(ap)
  r=ap[1];others=VGroup(ap[0],ap[2],ap[3]);self.play(r.animate.move_to([0,.95,0]),FadeOut(others),run_time=.7)
  value=eq('3',y=.95,size=44,color=BLUE);self.show(value,txt('넓이 3은 일정',y=2.95,size=28,color=MUTED),duration=.4)
  t=ValueTracker(0)
  r.add_updater(lambda m:m.become(Rectangle(width=1.3*3**(1-t.get_value()/2),height=1.3*3**(t.get_value()/2),color=BLUE,fill_color=BLUE,fill_opacity=.27).move_to([0,.95,0])))
  self.play(t.animate.set_value(1),run_time=2.8,rate_func=smooth);r.clear_updaters();self.to(42)
  self.show(eq(r'\sqrt3',y=2.55,size=32,color=GOLD),eq(r'\sqrt3',x=1.9,y=.95,size=32,color=GOLD))
  formula=eq(r'3u_1v_1',y=-.65,size=42)
  self.show(formula,duration=.4)
  self.play(TransformMatchingTex(formula,eq(r'3u_1v_1=(\sqrt3u_1)(\sqrt3v_1)',y=-.65,size=42)),run_time=1.2)
  self.to(46);self.play(TransformFromCopy(r,coords(y=-2)),run_time=1.5)
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  state=factor_state();self.add(state);plane=pair()
  self.play(FadeOut(VGroup(*state[:5])),TransformFromCopy(state[5][0],plane[1]),TransformFromCopy(state[5][2],plane[2]),FadeOut(state[5]),Create(plane[0]),FadeIn(plane[3]),FadeIn(plane[4]),run_time=1.5)
  self.remove(*plane.submobjects);self.add(plane)
  ghost=VGroup(plane[1].copy(),plane[2].copy()).set_opacity(.18);self.add(ghost)
  a=ValueTracker(1);plane.add_updater(lambda m:m.become(pair(a=a.get_value())))
  metrics=VGroup(txt('가로 확대 비율',x=5,y=2.4,size=24,color=MUTED),num(1,5,1.75),txt('두 벡터 사이의 각도',x=5,y=.8,size=24,color=MUTED),num(90,5,.15),txt('가중 내적',x=5,y=-.8,size=24,color=MUTED),num(0,5,-1.45))
  for index,fn in [(1,lambda:np.sqrt(a.get_value())),(3,lambda:np.degrees(np.arccos((a.get_value()-1)/(a.get_value()+1)))),(5,lambda:a.get_value()-1)]:
   metrics[index].add_updater(lambda m,fn=fn:m.set_value(fn()))
  self.show(metrics,txt('새 내적의 기하학을 유클리드 평면에 펼친 표현',y=3.05,size=23,color=MUTED),duration=.5)
  self.to(53);self.play(a.animate.set_value(3),run_time=4,rate_func=smooth);plane.clear_updaters()
  for m in metrics:m.clear_updaters()
  self.to(58)
  self.show(eq(r'T=\begin{pmatrix}\sqrt3&0\\0&1\end{pmatrix},\qquad (Tu)\cdot(Tv)=2',y=-2.6,size=35))
  o=np.array([-.8,.3,0]);hx=Line(o,o+[1.4*np.sqrt(3),0,0],color=GOLD,stroke_width=5);hy=Line(o,o+[0,1.4,0],color=PURPLE,stroke_width=5)
  self.play(Create(hx),run_time=.7);self.to(60);self.play(Create(hy),run_time=.7)
  self.to(64);self.show(txt('가로는 √3배, 세로는 1배',x=-2.2,y=2.55,size=27,color=GOLD,width=6))
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  mini=pair(a=3).scale(.38).move_to([4.5,1.7,0]);self.add(mini)
  ball=radial();self.show(ball,duration=.8);self.to(69)
  self.show(txt('원래 좌표계는 고정',x=3.8,y=2.8,size=26,color=MUTED,width=6))
  circle=Circle(radius=2.1,color=MUTED,stroke_opacity=.3).move_to([-2.5,.25,0]);ref=DashedVMobject(circle,num_dashes=48);self.add(ref)
  label=eq(r'x^2+y^2=1',x=3.6,y=1.5,size=42)
  self.show(label,duration=.6);self.to(75)
  self.play(FadeOut(mini),run_time=.4)
  a=ValueTracker(1);ball.add_updater(lambda m:m.become(radial(a.get_value())))
  theta=35*DEGREES;d=np.array([np.cos(theta),np.sin(theta),0]);o=np.array([-2.5,.25,0])
  selected=always_redraw(lambda:VGroup(Arrow(o,o+2.1*d/np.sqrt(a.get_value()*d[0]**2+d[1]**2),buff=0,color=GOLD,stroke_width=5),Dot(o+2.1*d/np.sqrt(a.get_value()*d[0]**2+d[1]**2),color=GOLD,radius=.055)))
  self.add(selected)
  self.play(a.animate.set_value(3),Transform(label,eq(r'3x^2+y^2=1',x=3.6,y=1.5,size=42,color=GOLD)),run_time=4.5,rate_func=smooth);ball.clear_updaters();selected.clear_updaters()
  r=1/np.sqrt(3*d[0]**2+d[1]**2)
  self.show(eq(r'\|v\|_M=\sqrt{3x^2+y^2}=1',x=3.6,y=.15,size=37,color=BLUE,width=6.5),eq(fr'\|v\|_2={r:.3f}',x=3.6,y=-1.2,size=37,color=GOLD),txt('같은 방향을 유지하며 재정규화',x=3.6,y=-2.35,size=25,color=MUTED,width=6.5))
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  ball=radial(3);self.add(ball)
  top=eq(r'3u_1v_1+u_2v_2',x=3.1,y=2.2,size=42)
  self.show(top)
  matrix=eq(r'\begin{pmatrix}u_1&u_2\end{pmatrix}\begin{pmatrix}3&0\\0&1\end{pmatrix}\begin{pmatrix}v_1\\v_2\end{pmatrix}',x=3.1,y=.6,size=36,width=7)
  self.play(TransformFromCopy(top,matrix),run_time=1.3)
  compact=eq(r'\langle u,v\rangle_M=u^{\mathsf T}Mv',x=3.1,y=-1.7,size=41,color=PURPLE,width=7)
  self.play(TransformFromCopy(matrix,compact),run_time=1);self.to(91)
  shape=ellipse_matrix();self.play(ReplacementTransform(ball,shape),FadeOut(top),FadeOut(matrix),compact.animate.move_to([3.1,-2.2,0]),run_time=.8)
  phi=ValueTracker(0);shape.add_updater(lambda m:m.become(ellipse_matrix(phi.get_value())))
  def M():
   c=np.cos(phi.get_value());s=np.sin(phi.get_value());R=np.array([[c,-s],[s,c]])
   return R@np.diag([3.,1.])@R.T
  values=VGroup(*[num(float(M()[i,j]),2.2+j*1.8,1.5-i*.9,INK,33) for i in range(2) for j in range(2)])
  for k,m in enumerate(values):m.add_updater(lambda m,k=k:m.set_value(float(M()[k//2,k%2])))
  brackets=VGroup(VMobject(color=INK,stroke_width=1.5).set_points_as_corners([[1.5,2,0],[1.25,2,0],[1.25,.1,0],[1.5,.1,0]]),VMobject(color=INK,stroke_width=1.5).set_points_as_corners([[4.7,2,0],[4.95,2,0],[4.95,.1,0],[4.7,.1,0]]))
  self.show(brackets,values,eq(r'M=R_\varphi\begin{pmatrix}3&0\\0&1\end{pmatrix}R_\varphi^{\mathsf T}',x=3.1,y=2.8,size=31,width=7),txt('대칭 양의 정부호  ·  고유값 3, 1',x=3.1,y=-.6,size=25,color=PURPLE,width=7),duration=.5)
  self.play(phi.animate.set_value(PI/4),run_time=3,rate_func=smooth);shape.clear_updaters()
  for m in values:m.clear_updaters()
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  self.show(txt('실수 벡터 공간에서의 내적',y=2.8,size=29,color=MUTED))
  xs=[-4.8,0,4.8];heads=VGroup(*[txt(t,x=x,y=2,size=29,color=c,width=4.5) for t,x,c in zip(['선형성','대칭성','양의 정부호성'],xs,[BLUE,GREEN,PURPLE])])
  self.show(heads);self.to(102)
  linear=VGroup(Arrow([-6.3,.5,0],[-4.7,.5,0],color=BLUE,buff=0),Arrow([-4.7,.5,0],[-3.7,1.6,0],color=GREEN,buff=0),Arrow([-6.3,.5,0],[-3.7,1.6,0],color=PURPLE,buff=0),eq(r'\langle au+bv,w\rangle',x=-4.8,y=-.65,size=29,width=4.4),eq(r'=a\langle u,w\rangle+b\langle v,w\rangle',x=-4.8,y=-1.5,size=27,width=4.4))
  symmetric=VGroup(eq(r'\langle u,v\rangle',x=0,y=.8,size=35,color=GREEN),eq('=',x=0,y=0,size=35),eq(r'\langle v,u\rangle',x=0,y=-.8,size=35,color=GREEN))
  positive=VGroup(Square(.9,color=BLUE,fill_color=BLUE,fill_opacity=.25).move_to([4.3,.8,0]),Square(.65,color=GREEN,fill_color=GREEN,fill_opacity=.25).move_to([5.25,.675,0]),eq(r'\langle u,u\rangle>0\quad(u\ne0)',x=4.8,y=-.65,size=29,color=PURPLE,width=4.5),eq(r'\langle0,0\rangle=0',x=4.8,y=-1.55,size=28,color=MUTED))
  self.play(LaggedStart(FadeIn(linear),FadeIn(symmetric),FadeIn(positive),lag_ratio=.25),run_time=2)
  self.to(110);self.clear_body(.6)
  geometry=VGroup(eq(r'\|u\|=\sqrt{\langle u,u\rangle}',x=-3.7,y=1.55,size=35,width=6.7),eq(r'd(u,v)=\|u-v\|',x=3.7,y=1.55,size=35,width=6.7),eq(r'\cos\theta=\frac{\langle u,v\rangle}{\|u\|\|v\|}',x=-3.7,y=-.65,size=35,width=6.7),eq(r'u\perp v\iff\langle u,v\rangle=0',x=3.7,y=-.65,size=35,width=6.7))
  self.show(txt('길이',x=-3.7,y=2.5,size=25,color=BLUE),txt('거리',x=3.7,y=2.5,size=25,color=GREEN),txt('각도  ·  u,v ≠ 0',x=-3.7,y=.5,size=25,color=GOLD),txt('직교성',x=3.7,y=.5,size=25,color=PURPLE),geometry,duration=.8)
  self.to(117);self.clear_body(.4);self.show(space_definition(),duration=.8)
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  state=space_definition();self.add(state);self.play(state.animate.scale(.72).move_to([0,2.5,0]),run_time=.7)
  top=RoundedRectangle(width=13.2,height=1.7,corner_radius=.12,color=BLUE,stroke_width=1.5).move_to([0,.85,0])
  ops=VGroup(eq(r'u+v',x=-3.3,y=.85,size=44,color=BLUE),eq(r'\alpha u',x=3.3,y=.85,size=44,color=GREEN))
  self.show(top,ops,txt('덧셈과 스칼라 곱셈',y=-.4,size=28,color=MUTED))
  self.to(125)
  self.show(txt('내적의 정의',x=0,y=-1.25,size=30,color=GOLD))
  ellipses=VGroup()
  for x,angle,a in [(-4.3,0,1),(0,0,3),(4.3,PI/4,3)]:
   e=Ellipse(width=1.7/np.sqrt(a),height=1.7,color=PURPLE if angle else GREEN if a>1 else BLUE).rotate(angle).move_to([x,-2.3,0]);ellipses.add(e)
  self.play(TransformFromCopy(ops,ellipses),run_time=1.5)
class Shot10(ChapterScene):
 shot=9
 def s10(self):
  arrow=Arrow([-6.3,-.3,0],[-5,1.5,0],color=BLUE,buff=0)
  col=eq(r'\begin{pmatrix}x_1\\x_2\end{pmatrix}',x=-1.8,y=.8,size=43,color=BLUE)
  ncol=eq(r'\begin{pmatrix}x_1\\x_2\\\vdots\\x_n\end{pmatrix}',x=2,y=.8,size=35,color=BLUE)
  self.add(arrow);self.play(TransformFromCopy(arrow,col),run_time=.8);self.play(TransformFromCopy(col,ncol),run_time=.8)
  axis=Line([-6.3,-1.6,0],[6.3,-1.6,0],color=MUTED,stroke_width=1)
  curve=VMobject(color=BLUE,stroke_width=3).set_points_as_corners([[x,-1.6+.8*np.sin(x*.6),0] for x in np.linspace(-6.3,6.3,160)])
  dots=VGroup(*[Dot([x,-1.6+.8*np.sin(x*.6),0],color=GOLD,radius=.05) for x in np.linspace(-6.3,6.3,13)])
  self.play(TransformFromCopy(ncol,dots),Create(axis),Create(curve),run_time=1.5)
  self.show(eq('f(x)',x=5.5,y=.7,size=40,color=GREEN),duration=.5)
