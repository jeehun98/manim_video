"""51-second inner-product introduction, with continuous camera exploration."""
import os,sys,json
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from quantum_series.shared.theme import text
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#10151F'
BG='#10151F';INK='#EEECE5';MUTED='#95A1B3';BLUE='#5089DB';GREEN='#209B88';GOLD='#DC9B32';PURPLE='#A18CDE';RED='#D97757'
GEO=np.array([-8.,3.,0]);LEFT=GEO+[-.7,0,0];RIGHT=GEO+[6.3,0,0];COMP=GEO+[2.8,0,0]
FUN=np.array([8.,3.,0]);PRO=np.array([-8.,-5.,0]);QUA=np.array([8.,-5.,0]);HUB=np.array([0.,-1.,0])
@lru_cache(None)
def cached_text(s,size,color):return text(s,0,0,size,color)
def txt(s,pos=ORIGIN,size=30,color=INK,width=12):
 m=cached_text(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to(pos)
@lru_cache(None)
def cached_eq(s,size,color):return MathTex(s,font_size=size,color=color)
def eq(s,pos=ORIGIN,size=40,color=INK,width=13):
 m=cached_eq(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to(pos)
def vec_panel(center,a=1,labels=True):
 origin=center+[-.9,-.1,0];unit=1.35
 def p(x,y):return origin+unit*np.array([np.sqrt(a)*x,y,0])
 grid=VGroup()
 for i in range(-1,3):
  grid.add(Line(p(i,-1.5),p(i,1.6),color=MUTED,stroke_width=1,stroke_opacity=.16))
 for i in [-1,0,1]:
  grid.add(Line(p(-1,i),p(2,i),color=MUTED,stroke_width=1,stroke_opacity=.16))
 grid.add(Line(p(-1,0),p(2,0),color=MUTED,stroke_width=1.3),Line(p(0,-1.5),p(0,1.6),color=MUTED,stroke_width=1.3))
 u=Arrow(p(0,0),p(1,1),buff=0,color=BLUE,stroke_width=5)
 v=Arrow(p(0,0),p(1,-1),buff=0,color=GREEN,stroke_width=5)
 theta=np.arctan(1/np.sqrt(a));arc=Arc(radius=.46,start_angle=-theta,angle=2*theta,color=GOLD).move_arc_center_to(p(0,0))
 angle=eq(fr'{np.degrees(2*theta):.0f}^\circ',p(0,0)+[.9,0,0],28,GOLD)
 lab=VGroup()
 if labels:lab.add(eq(r'u=(1,1)',p(1,1)+[.55,.35,0],27,BLUE,width=2.9),eq(r'v=(1,-1)',p(1,-1)+[.6,-.35,0],27,GREEN,width=2.9))
 return VGroup(grid,u,v,arc,angle,lab)
def comparison(a=3):
 left=vec_panel(LEFT);right=vec_panel(RIGHT,a)
 notes=VGroup(txt('기존 내적',LEFT+[0,2.65,0],25,MUTED),txt('새 내적의 기하학',RIGHT+[0,2.65,0],25,GOLD),txt('오른쪽은 새 기하학을 유클리드 평면에 펼친 표현',COMP+[0,-2.5,0],20,MUTED,width=12))
 return VGroup(left,right,notes)
def unit_ball(center,a=3):
 grid=VGroup(Line(center+[-2.5,0,0],center+[2.5,0,0],color=MUTED,stroke_width=1),Line(center+[0,-2.3,0],center+[0,2.3,0],color=MUTED,stroke_width=1))
 reference=DashedVMobject(Circle(radius=1.9,color=MUTED,stroke_opacity=.35).move_to(center),num_dashes=40)
 ellipse=Ellipse(width=3.8/np.sqrt(a),height=3.8,color=BLUE,stroke_width=3,fill_color=BLUE,fill_opacity=.06).move_to(center)
 spokes=VGroup(*[Line(center,center+[1.9*np.cos(t)/np.sqrt(a),1.9*np.sin(t),0],color=BLUE,stroke_opacity=.35,stroke_width=1) for t in np.linspace(0,TAU,12,endpoint=False)])
 return VGroup(grid,reference,ellipse,spokes)
def function_panel(center):
 a=Axes(x_range=[0,TAU,PI],y_range=[-1,1,1],x_length=6.5,y_length=3.2,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to(center)
 f=a.plot(np.sin,color=BLUE,stroke_width=3);g=a.plot(np.cos,color=GREEN,stroke_width=3)
 return VGroup(a,f,g,txt('함수 공간',center+[0,2.45,0],30),eq(r'\langle f,g\rangle=\int_a^b f(x)g(x)\,dx',center+[0,-2.15,0],32))
def product_bars(center,n=8):
 w=6.5/n;base=center[1];out=VGroup()
 for i in range(n):
  v=np.sin((i+.5)*TAU/n)*np.cos((i+.5)*TAU/n)*2.5;c=BLUE if v>=0 else RED
  out.add(Rectangle(width=w,height=max(.001,abs(v)),color=c,stroke_width=1,fill_color=c,fill_opacity=.3).move_to([center[0]-3.25+(i+.5)*w,base+v/2,0]))
 return out
def probability_panel(center):
 p=np.array([.15,.3,.2,.35]);vals=np.array([1,-.6,.8,-.4]);x=center[0]-3.2;bars=VGroup();labs=VGroup()
 for i,(weight,v) in enumerate(zip(p,vals)):
  w=6.4*weight;h=v*1.8;c=BLUE if v>=0 else RED
  bars.add(Rectangle(width=w,height=abs(h),color=c,fill_color=c,fill_opacity=.3,stroke_width=1.5).move_to([x+w/2,center[1]+h/2,0]))
  labs.add(eq(fr'p_{i+1}',[x+w/2,center[1]-1.65,0],25,GOLD));x+=w
 return VGroup(Line(center+[-3.3,0,0],center+[3.3,0,0],color=MUTED,stroke_width=1),bars,labs,txt('확률변수',center+[0,2.45,0],30),eq(r'\langle X,Y\rangle=\mathbb E[XY]=\sum_i p_iX_iY_i',center+[0,-2.35,0],31))
def quantum_panel(center):
 o=center+[-2.3,-.6,0];scale=2.3;end=o+scale*np.array([np.sqrt(3)/2,.5,0])
 axes=VGroup(Line(o,o+[2.7,0,0],color=MUTED,stroke_width=1),Line(o,o+[0,2.7,0],color=MUTED,stroke_width=1),DashedVMobject(Arc(radius=scale,angle=PI/2,color=MUTED,stroke_opacity=.3).shift(o)))
 state=Arrow(o,end,buff=0,color=PURPLE,stroke_width=5)
 parts=VGroup(Line(o,o+[scale*np.sqrt(3)/2,0,0],color=BLUE,stroke_width=5),Line(o+[scale*np.sqrt(3)/2,0,0],end,color=GREEN,stroke_width=5))
 labs=VGroup(eq(r'|0\rangle',o+[2.9,0,0],25,BLUE),eq(r'|1\rangle',o+[0,2.9,0],25,GREEN),eq(r'|\psi\rangle',end+[.45,.35,0],28,PURPLE))
 bx=center[0]+2;by=center[1]-.8
 meter=VGroup(Rectangle(width=1.1,height=1.8,color=BLUE,fill_color=BLUE,fill_opacity=.5).move_to([bx,by+.9,0]),Rectangle(width=1.1,height=.6,color=GREEN,fill_color=GREEN,fill_opacity=.5).move_to([bx,by+2.1,0]),txt('75%',[bx,by+.9,0],27),txt('25%',[bx,by+2.1,0],24))
 return VGroup(axes,state,parts,labs,meter,txt('양자 상태',center+[0,3,0],30),eq(r'P(k)=|\langle k|\psi\rangle|^2',center+[0,-1.85,0],33),eq(r'\langle A\rangle_\psi=\langle\psi|\hat A|\psi\rangle',center+[0,-2.65,0],33,PURPLE))
def dim(m,opacity):
 target=m.copy();target.set_opacity(opacity)
 for source,dest in zip(m.get_family(),target.get_family()):
  if isinstance(source,VMobject):dest.set_fill(opacity=float(source.get_fill_opacity())*opacity,family=False)
 return Transform(m,target)
def projection_panel():
 o=GEO+[-1.6,-.5,0];end=o+3*np.array([np.sqrt(3)/2,.5,0])
 return VGroup(VGroup(Line(o+[-1,0,0],o+[5,0,0],color=MUTED),Line(o+[0,-1.3,0],o+[0,2.8,0],color=MUTED)),Arrow(o,o+[4,0,0],color=BLUE,buff=0),Arrow(o,end,color=GREEN,buff=0),Arc(radius=.7,angle=PI/6,color=PURPLE).shift(o),DashedLine(end,[end[0],o[1],0],color=MUTED),Line(o,[end[0],o[1],0],color=GOLD,stroke_width=7),eq(r'\theta',o+[1,.2,0],32,PURPLE),txt('정사영 성분',GEO+[0,-1.3,0],29,GOLD),eq(r'\langle u,v\rangle=\|u\|\|v\|\cos\theta',GEO+[0,-2.4,0],44))
class Intro(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.records=[];self.caption_key=None
  self.panel=Rectangle(width=16,height=1.25,stroke_width=0,fill_color=BG,fill_opacity=1).set_z_index(100)
  self.cap=VGroup().set_z_index(101)
  self.add(self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  absolute=min(50.999999,self.offset+self.time);s=DATA['sentences'][min(7,bisect_right([v['start'] for v in DATA['sentences']],absolute)-1)]
  j=min(len(s['cards'])-1,int((absolute-s['start'])/(s['end']-s['start'])*len(s['cards'])))
  frame=self.camera.frame;k=frame.width/16;center=frame.get_center()
  m.become(txt(s['cards'][j],size=29,width=14).scale(k).move_to(center+[0,-3.65*k,0])).set_z_index(101)
  self.panel.stretch_to_fit_width(frame.width).stretch_to_fit_height(1.25*k).move_to(center+[0,-3.875*k,0])
  key=(s['start'],j)
  if key!=self.caption_key:
   self.caption_key=key;self.records.append(dict(sentence=DATA['sentences'].index(s)+1,card=j,bottom=float((m.get_bottom()[1]-center[1])/k),top=float((m.get_top()[1]-center[1])/k)))
 def view(self,center,width=16):self.camera.frame.set(width=width).move_to(center)
 def go(self,center,width=16,duration=1,animations=()):
  self.play(self.camera.frame.animate.set(width=width).move_to(center),*animations,run_time=duration,rate_func=smooth)
 def to(self,t):
  frames=round((t-self.offset-self.time)*30)
  if frames<0:raise RuntimeError(f'overrun {self.offset+self.time}>{t}')
  if frames:self.wait(frames/30,frozen_frame=False)
 def show(self,*m,duration=.6):self.play(*[FadeIn(x) for x in m],run_time=duration)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.cap.clear_updaters()
  assert all(r['bottom']>-4.35 and r['top']<-3 for r in self.records),self.records
  out=Path(os.environ.get('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/f'{self.shot+1:02}.json').write_text(json.dumps(dict(captions=self.records,final_camera=dict(center=self.camera.frame.get_center().tolist(),width=self.camera.frame.width)),indent=2),encoding='utf-8')
class Shot01(Intro):
 shot=0
 def s01(self):
  self.view(LEFT);v=vec_panel(LEFT)
  self.play(Create(v[0]),run_time=.7);self.play(GrowArrow(v[1]),GrowArrow(v[2]),run_time=1.1)
  self.show(v[3],v[4],v[5],duration=.7)
  self.go(LEFT,13.6,1.5)
class Shot02(Intro):
 shot=1
 def s02(self):
  self.view(LEFT,13.6);left=vec_panel(LEFT);self.add(left)
  self.play(Circumscribe(left[5],color=GOLD),run_time=.7)
  right=vec_panel(RIGHT);notes=comparison()[2]
  self.go(COMP,16,1.3,animations=(FadeIn(right),FadeIn(notes)))
  tracker=ValueTracker(1)
  right.add_updater(lambda m:m.become(vec_panel(RIGHT,tracker.get_value())))
  self.play(tracker.animate.set_value(3),run_time=3,rate_func=smooth);right.clear_updaters()
  self.show(eq(r'u=(1,1),\quad v=(1,-1)',COMP+[0,-1.85,0],28,width=12),duration=.5)
class Shot03(Intro):
 shot=2
 def s03(self):
  self.view(COMP);v=comparison();self.add(v)
  old=eq(r'\langle u,v\rangle=u_1v_1+u_2v_2=0',COMP+[0,-.4,0],42)
  new=eq(r'\langle u,v\rangle_M=3u_1v_1+u_2v_2=2',COMP+[0,-.4,0],42,GOLD)
  self.go(COMP+[0,-1.4,0],16,.7,animations=(v.animate.set_opacity(.15),FadeIn(old)))
  self.play(TransformMatchingTex(old,new),run_time=1.3)
  self.show(eq(r'M=\begin{pmatrix}3&0\\0&1\end{pmatrix},\qquad\langle u,v\rangle_M=u^{\mathsf T}Mv',COMP+[0,-2,0],34),duration=.7)
class Shot04(Intro):
 shot=3
 def s04(self):
  self.view(COMP+[0,-1.4,0]);f=eq(r'\langle u,v\rangle_M=3u_1v_1+u_2v_2=2',COMP+[0,-.4,0],42,GOLD);self.add(f)
  o=GEO+[-1.6,-.5,0];unit=3;end=o+np.array([np.sqrt(3)/2,.5,0])*unit
  grid=VGroup(Line(o+[-1,0,0],o+[5,0,0],color=MUTED),Line(o+[0,-1.3,0],o+[0,2.8,0],color=MUTED))
  u=Arrow(o,o+[4,0,0],color=BLUE,buff=0);v=Arrow(o,end,color=GREEN,buff=0)
  self.go(GEO,16,1,animations=(FadeOut(f),Create(grid),GrowArrow(u),GrowArrow(v)))
  theta=Arc(radius=.7,angle=PI/6,color=PURPLE).shift(o);drop=DashedLine(end,[end[0],o[1],0],color=MUTED)
  comp=Line(o,[end[0],o[1],0],color=GOLD,stroke_width=7)
  self.play(Create(theta),Create(drop),Create(comp),run_time=1.2)
  self.show(eq(r'\theta',o+[1,.2,0],32,PURPLE),txt('정사영 성분',GEO+[0,-1.3,0],29,GOLD),eq(r'\langle u,v\rangle=\|u\|\|v\|\cos\theta',GEO+[0,-2.4,0],44),duration=.8)
class Shot05(Intro):
 shot=4
 def s05(self):
  self.view(GEO);ball=unit_ball(GEO,1);prior=projection_panel();self.add(prior);self.play(ReplacementTransform(prior,ball),run_time=1)
  label=eq(r'x^2+y^2=1',GEO+[0,-2.6,0],40)
  note=txt('새 내적에서 길이가 1인 벡터들',GEO+[0,2.65,0],30)
  self.show(label,note,duration=.5)
  t=ValueTracker(1)
  ball[2].add_updater(lambda m:m.become(unit_ball(GEO,t.get_value())[2]));ball[3].add_updater(lambda m:m.become(unit_ball(GEO,t.get_value())[3]))
  self.play(t.animate.set_value(3),Transform(label,eq(r'3x^2+y^2=1',GEO+[0,-2.6,0],40,GOLD)),run_time=3)
  ball[2].clear_updaters();ball[3].clear_updaters()
  self.show(eq(r'\|v\|_M=\sqrt{\langle v,v\rangle_M}',GEO+[4,0,0],34,width=5),duration=.6)
class Shot06(Intro):
 shot=5
 def s06(self):
  self.view(GEO);ball=unit_ball(GEO);self.add(ball,eq(r'3x^2+y^2=1',GEO+[0,-2.6,0],40,GOLD),txt('새 내적에서 길이가 1인 벡터들',GEO+[0,2.65,0],30))
  f=function_panel(FUN);coarse=product_bars(FUN,4)
  self.go(FUN,16,1.1,animations=(FadeIn(coarse),))
  fine=product_bars(FUN,32);self.play(Transform(coarse,fine),run_time=.9)
  self.play(FadeOut(coarse),Create(f[0]),Create(f[1]),Create(f[2]),FadeIn(f[3]),FadeIn(f[4]),run_time=1.2)
  self.to(31)
  pro=probability_panel(PRO);self.go(PRO,16,1.4,animations=(TransformFromCopy(f[1],pro[1]),FadeIn(VGroup(pro[0],pro[2],pro[3],pro[4]))))
  self.show(txt('구간의 폭 대신 확률을 가중치로',PRO+[0,1.65,0],27,GOLD),duration=.5)
class Shot07(Intro):
 shot=6
 def s07(self):
  self.view(PRO);pro=probability_panel(PRO);self.add(pro,txt('구간의 폭 대신 확률을 가중치로',PRO+[0,1.65,0],27,GOLD))
  q=quantum_panel(QUA)
  self.go(QUA+[0,.2,0],16,1.3,animations=(FadeIn(q[0]),GrowArrow(q[1]),FadeIn(q[3]),FadeIn(q[5])))
  self.play(Create(q[2]),TransformFromCopy(q[2],q[4]),run_time=1.4)
  self.show(q[6],duration=.7)
  self.show(q[7],duration=.7)
  self.show(txt('정규화한 상태 · 정규직교 측정기저 · 에르미트 관측량',QUA+[0,-.95,0],20,MUTED,width=11),duration=.5)
class Shot08(Intro):
 shot=7
 def s08(self):
  self.view(QUA+[0,.2,0]);q=quantum_panel(QUA);self.add(q)
  geom=VGroup(unit_ball(GEO),txt('기하학',GEO+[0,2.65,0],30));f=function_panel(FUN);p=probability_panel(PRO)
  hub=VGroup(RoundedRectangle(width=5.1,height=2.6,corner_radius=.25,color=MUTED,fill_color=BG,fill_opacity=1).move_to(HUB),eq(r'\langle\,\cdot,\cdot\,\rangle',HUB+[0,.35,0],70),txt('내적',HUB+[0,-.65,0],35))
  links=VGroup(*[DashedLine(HUB,c,color=MUTED,stroke_opacity=.5,dash_length=.14) for c in [GEO,FUN,PRO,QUA]]).set_z_index(-1)
  self.go(HUB+[0,-.5,0],35,3.4,animations=(FadeIn(geom),FadeIn(f),FadeIn(p),FadeIn(links),FadeIn(hub)))
  self.to(47)
  title=VGroup(txt('내적이라는 연산에서 발견하는 수학적 세계',HUB+[0,.1,0],40,width=13),txt('기하학에서 양자역학까지',HUB+[0,-.85,0],28,MUTED))
  self.go(HUB,18,1.1,animations=(FadeOut(hub),FadeOut(links),FadeIn(title),dim(geom,.12),dim(f,.12),dim(p,.12),dim(q,.12)))
  self.to(49.2)
  original=vec_panel(LEFT)
  self.go(LEFT,16,1.8,animations=(FadeOut(title),FadeOut(geom),FadeIn(original)))
