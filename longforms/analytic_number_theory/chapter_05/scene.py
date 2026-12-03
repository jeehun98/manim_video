"""Analytic number theory, Chapter 5. 148s, 16:9, native landscape layout."""
import os,sys,json,math
from pathlib import Path
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists():os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
PREVIEW=os.getenv('QCS_PREVIEW')=='1'
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if PREVIEW else (1920,1080)
config.frame_rate=60
config.background_color='#101218'
config.tex_dir=str(ROOT/'media/analytic_number_theory_05/tex')
BLUE,RED,GOLD,GREEN,INK,MUTED,DIM='#58C4DD','#FC6255','#F5D76E','#83C167','#ECECE6','#A0A6B0','#343A45'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def t(s,y=0,size=30,color=INK,x=0,width=14.4):return text(s,x,y,size,color,width)
def e(s,y=0,size=47,color=INK,x=0,width=14.4):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
TEAL='#55BBA8'
BLUE='#71A7E8'
PURPLE="#B29AD9"
DIV=[sum(n%d==0 for d in range(1,n+1)) for n in range(1,13)]
PRIME=[int(n>1 and all(n%d for d in range(2,int(n**.5)+1))) for n in range(1,13)]

class IntroScene(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 5',4.12,16,MUTED)
  self.title=t(self.info['title'],3.42,30)
  self.panel=Rectangle(width=15.7,height=1.15,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.65,0]).set_z_index(30)
  self.caption=VGroup().set_z_index(40)
  self.caption.add_updater(self.caption_update)
  self.add(self.header,self.title,self.panel,self.caption)
  for hud in [self.header,self.title,self.panel]:
   template=hud.copy();center=hud.get_center().copy()
   hud._last_frame=None
   def fixed(m,dt=0,template=template,center=center):
    scale=self.camera.frame.width/16;position=self.camera.frame.get_center();key=(scale,*position)
    if m._last_frame==key:return
    m.become(template.copy().scale(scale).move_to(position+center*scale));m._last_frame=key
   hud.add_updater(fixed)
  self.caption._hudscale=1
  def follow(m,dt=0):
   scale=self.camera.frame.width/16;m.scale(scale/m._hudscale);m._hudscale=scale
   m.move_to(self.camera.frame.get_center()+np.array([0,-3.65,0])*scale)
  self.caption.add_updater(follow)
  self.caption_update(self.caption)
 def caption_update(self,mob,dt=0):
  now=self.offset+self.time;idx=bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1
  if idx==self.cap_index:return
  self.cap_index=idx;s=DATA['sentences'][idx]['text'];lines=[];line=''
  for w in s.split():
   if line and len(line)+len(w)+1>53:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  lines.append(line);cap=t('\n'.join(lines),-3.65,25,x=0,width=14.2)
  if cap.height>1:cap.scale_to_fit_height(1)
  assert cap.height<1.05,(idx,cap.height)
  mob.become(cap).set_z_index(40);mob._hudscale=1
  self.audit.append(dict(sentence=idx+1,at=now,left=cap.get_left()[0],right=cap.get_right()[0],bottom=cap.get_bottom()[1],top=cap.get_top()[1]))
 def to(self,target):
  while True:
   now=self.offset+self.time;frames=round((target-now)*60)
   if frames<0:raise RuntimeError(f'overrun {now} > {target}')
   if frames==0:
    self.caption_update(self.caption);return
   boundary=min([target]+[s['start'] for s in DATA['sentences'] if now+1/120<s['start']<target])
   self.caption_update(self.caption);self.wait(round((boundary-now)*60)/60-1e-9,frozen_frame=True)
 def show(self,*m,run_time=.65):self.play(*[FadeIn(x) for x in m],run_time=run_time)
 def clear(self):
  keep=[self.header,self.title,self.panel,self.caption]
  objs=[m for m in self.mobjects if m not in keep]
  if objs:self.play(*[FadeOut(m) for m in objs],run_time=.35)
 def construct(self):
  getattr(self,'s'+self.info['id'])();self.to(self.info['end']);self.caption.clear_updaters()
  for hud in [self.header,self.title,self.panel]:hud.clear_updaters()
  for m in self.mobjects:
   if m in [self.caption,self.panel,self.camera.frame] or not m.width or not m.height:continue
   assert m.get_left()[0]>=-7.7 and m.get_right()[0]<=7.7,(self.shot,'horizontal',m)
   assert m.get_bottom()[1]>=-2.95 and m.get_top()[1]<=4.4,(self.shot,'vertical',m)
  out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def s01(self):
  a=Axes(x_range=[-1,3,1],y_range=[-1.5,2,1],x_length=8,y_length=4,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([0,.25,0]);point=a.c2p(1.5,1)
  self.show(a,Dot(point,color=GOLD,radius=.09),Line(a.c2p(0,0),a.c2p(1.5,0),color=BLUE,stroke_width=4),Line(a.c2p(1.5,0),point,color=PURPLE,stroke_width=4),DashedLine(a.c2p(0,1),point,color=PURPLE),e(r'\sigma',size=34,color=BLUE).move_to(a.c2p(.75,0)+DOWN*.35),e('t',size=34,color=PURPLE).move_to(a.c2p(1.5,.5)+RIGHT*.35),e(r's=\sigma+it',-2.5,48,GOLD),run_time=1)
 def s02(self):
  f=e(r'n^{-s}',1.75,64,INK);self.show(f)
  self.play(TransformMatchingTex(f,e(r'n^{-(\sigma+it)}',1.75,64,INK)),run_time=1)
  self.show(e(r'=e^{-\sigma\ln n-it\ln n}',.25,53,PURPLE),run_time=.8)
  self.show(e(r'=n^{-\sigma}\,e^{-it\ln n}',-1.2,61,TEAL),t('크기 n⁻σ',-2.5,29,BLUE,x=-3),t('회전 : 각도 −t ln n',-2.5,29,PURPLE,x=3),run_time=.8)
 def s03(self):
  sigma=ValueTracker(1.2);center=np.array([3.5,.25,0]);self.show(unit_axes(center,1.5),t('n = 2, t = 1.5',2.5,28,MUTED),t('실수부 σ가 커지면 길이는 감소',-.9,29,BLUE,x=-3.5,width=6.5),e(r'|2^{-s}|=2^{-\sigma}',-1.9,35,BLUE,x=-3.5,width=6.5))
  val=DecimalNumber(1.2,num_decimal_places=2,font_size=45,color=BLUE).move_to([-3.5,.6,0]);val.add_updater(lambda m:m.set_value(sigma.get_value()))
  vec=Line(center,center+np.array([1,0,0]),color=GOLD,stroke_width=4);vec.add_updater(lambda m:m.put_start_and_end_on(center,center+1.5*complex_point(2**complex(-sigma.get_value(),-1.5))))
  self.add(val,vec);self.play(sigma.animate.set_value(2.2),run_time=3,rate_func=linear);val.clear_updaters();vec.clear_updaters();self.to(20);self.clear()
  tt=ValueTracker(1.5);vectors=VGroup()
  for x,n,col in [(-4.8,2,BLUE),(0,3,PURPLE),(4.8,5,RED)]:
   c=np.array([x,.4,0]);self.add(unit_axes(c,1.25),t(f'n = {n}',-1.3,28,col,x=x),e(rf'\omega=-\ln {n}',-2.1,29,col,x=x,width=4))
   v=Line(c,c+RIGHT,color=col,stroke_width=4);v.add_updater(lambda m,dt=0,c=c,n=n:m.put_start_and_end_on(c,c+1.25*complex_point(np.exp(-1j*tt.get_value()*np.log(n)))));vectors.add(v)
  self.add(vectors);self.show(t('회전율 비교를 위해 길이를 1로 정규화',2.5,25,MUTED),run_time=.4)
  self.play(tt.animate.set_value(5),run_time=3.3,rate_func=linear)
  for v in vectors:v.clear_updaters()
 def s04(self):
  a=Axes(x_range=[0,3.4,1],y_range=[-1.2,1.2,.6],x_length=12,y_length=3.6,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([0,.2,0]);tt=ValueTracker(0)
  chain=VGroup(*[Line(ORIGIN,RIGHT,color=[BLUE,PURPLE,TEAL,RED][i%4],stroke_width=3) for i in range(20)]);result=Line(ORIGIN,RIGHT,color=GOLD,stroke_width=2)
  def upd(g):
   acc=0j
   for n,line in enumerate(g,1):
    v=n**complex(-1.3,-tt.get_value());line.put_start_and_end_on(a.c2p(acc.real,acc.imag),a.c2p((acc+v).real,(acc+v).imag));acc+=v
   result.put_start_and_end_on(a.c2p(0,0),a.c2p(acc.real,acc.imag))
  chain.add_updater(upd);self.show(a,t('20항의 유한 부분합 · σ=1.3',2.6,27,MUTED),e(r'S_{20}(s)=\sum_{n=1}^{20}n^{-s}',-2.4,28,GOLD),run_time=.7);self.add(chain,result)
  self.play(tt.animate.set_value(3),run_time=4.5,rate_func=linear);chain.clear_updaters()
 def s05(self):
  self.show(e(r'\ln2+\ln6=\ln12',2.45,45,GOLD),run_time=.7)
  for x,angle,col,label in [(-4.7,-.8*np.log(2),BLUE,'−t ln 2'),(0,-.8*np.log(6),PURPLE,'−t ln 6'),(4.7,-.8*np.log(12),GOLD,'−t ln 12')]:
   c=np.array([x,.3,0]);self.add(unit_axes(c,1.2),Line(c,c+1.2*complex_point(np.exp(1j*angle)),color=col,stroke_width=4),t(label,-1.3,26,col,x=x,width=4.5))
  self.show(t('회전각은 합해진다 · 표시 벡터는 단위 길이',-2.1,24,MUTED),run_time=.6);self.to(37)
  self.show(e(r'2^{-s}6^{-s}=12^{-s}\qquad m^{-s}n^{-s}=(mn)^{-s}',-2.65,32,TEAL),run_time=.7)
 def s06(self):
  a,shade,edge=domain_plane();self.show(a,shade,edge,t('원래 급수의 수렴 영역 : Re(s)>1',2.6,28,TEAL),e(r'\zeta(s)=\sum_{n\ge1}n^{-s}\quad(\operatorname{Re}s>1)',-2.4,28,TEAL),run_time=.8)
  dot=Dot(a.c2p(2,.8),color=PURPLE,radius=.09);self.add(dot);self.to(49)
  self.play(dot.animate.move_to(a.c2p(.2,.8)),run_time=1.5)
  self.show(t('이 바깥에서는 함수를 연구할 수 없을까?',1.3,27,INK,x=-2.5,width=7),run_time=.7)
 def s07(self):
  for x in [-3.6,3.6]:self.add(unit_axes(np.array([x,.3,0]),1.4))
  left=Circle(radius=1.4,color=TEAL,fill_color=TEAL,fill_opacity=.08).move_to([-3.6,.3,0]);right=Rectangle(width=4.7,height=3.8,stroke_width=0,fill_color=TEAL,fill_opacity=.08).move_to([3.6,.3,0])
  self.show(left,right,e(r'\sum_{k=0}^{\infty}z^k\quad(|z|<1)',2.65,32,BLUE,x=-3.6,width=6.7),e(r'\frac1{1-z}\quad(z\ne1)',2.65,36,TEAL,x=3.6,width=6.7),Circle(radius=.09,color=RED,fill_color=config.background_color,fill_opacity=1).move_to([5,.3,0]),t('같은 함수, 더 넓은 정의 영역',-2.5,29,TEAL),run_time=1)
  self.to(62);self.clear();a,shade,edge=domain_plane();self.show(a,shade,edge,Dot(a.c2p(1,0),color=RED,radius=.1),t('제타함수는 s=1을 제외한 복소평면으로 확장',2.6,29,TEAL),run_time=.8)
  self.play(GrowArrow(Arrow(a.c2p(2,1),a.c2p(-2.8,1),color=TEAL,buff=0)),GrowArrow(Arrow(a.c2p(2,-1),a.c2p(-2.8,-1),color=TEAL,buff=0)),run_time=1)
  self.show(t('원래 무한급수 자체가 수렴하게 되는 것은 아니다',-2.5,27,MUTED),run_time=.6)
 def s08(self):
  self.show(e(r'\zeta(s)=\frac1{s-1}+\text{analytic part}',2.3,39,TEAL),run_time=.7)
  c=np.array([-3.6,.1,0]);d=np.array([3.6,.1,0]);self.add(unit_axes(c,1.5),unit_axes(d,1.5));r=ValueTracker(.9)
  v=Line(c,c+RIGHT,color=PURPLE,stroke_width=4);w=Line(d,d+RIGHT,color=GOLD,stroke_width=4)
  v.add_updater(lambda m:m.put_start_and_end_on(c,c+1.5*r.get_value()*complex_point(np.exp(.6j))))
  w.add_updater(lambda m:m.put_start_and_end_on(d,d+.3/r.get_value()*complex_point(np.exp(-.6j))))
  self.add(v,w,t('입력 : s−1',-1.8,27,PURPLE,x=-3.6),t('출력 : 1/(s−1)',-1.8,27,GOLD,x=3.6));self.to(72)
  self.play(r.animate.set_value(.16),run_time=3.4,rate_func=linear);v.clear_updaters();w.clear_updaters()
  self.show(e(r'|s-1|\to0\quad\Longrightarrow\quad|\zeta(s)|\to\infty',-2.45,29,GOLD),run_time=.6);self.to(77);self.show(t('극점 · 두 벡터는 서로 다른 척도',1.5,24,MUTED),run_time=.4)
 def s09(self):
  a=zero_plane(x=-3.7,w=5.5);self.show(a,zero_points(a),t('실제 계산한 첫 세 쌍의 영점 예시',2.6,26,BLUE),run_time=.8)
  self.show(e(r's=\rho',-2.45,33,BLUE,x=-3.7),e(r'\zeta(\rho)=0',.3,58,BLUE,x=3.5),Arrow([-1,.3,0],[1,.3,0],color=GOLD),t('전체 비자명 영점의 위치를 가정하지 않는다',-2.45,22,MUTED,x=3,width=8),run_time=.8)
 def s10(self):
  f=e(r'-\frac{\zeta\prime(s)}{\zeta(s)}=\sum_{n\ge1}\frac{\Lambda(n)}{n^s}',1.4,49,TEAL);self.show(f,t('산술 정보가 담긴 음의 로그미분',2.6,27,TEAL),run_time=.8);self.to(90)
  self.play(f.animate.scale(.7).move_to([0,2,0]),run_time=.7)
  self.show(e(r'-\frac{f\prime(s)}{f(s)}',-.5,66,PURPLE),t('함수의 영점에서는 어떤 일이 일어날까?',-2.2,31,INK),run_time=.8)
 def s11(self):
  self.show(e(r'f(s)=(s-a)^m g(s),\qquad g(a)\ne0',2.0,43,TEAL),run_time=.7)
  r=ValueTracker(.9);base=np.array([-5.8,.3,0]);bar=Rectangle(width=3.6,height=.45,stroke_width=0,fill_color=BLUE,fill_opacity=.8).move_to([-4,.3,0])
  bar.add_updater(lambda b:b.stretch_to_fit_width(4*r.get_value()).move_to(base+RIGHT*2*r.get_value()))
  self.add(bar,t('|s−a|',1.1,28,BLUE,x=-3.8),Rectangle(width=3.6,height=.45,color=TEAL,fill_color=TEAL,fill_opacity=.6).move_to([3.8,.3,0]),t('|g(s)| → |g(a)| ≠ 0',1.1,28,TEAL,x=3.8,width=6.7))
  self.play(r.animate.set_value(.12),run_time=3,rate_func=linear);bar.clear_updaters();self.show(t('영점을 만드는 인수만 0으로 간다',-1.7,30,MUTED),run_time=.7)
 def s12(self):
  self.show(e(r'f(s)=(s-a)^m g(s)',2.25,43,TEAL),e(r'\frac{f\prime(s)}{f(s)}=\frac{m}{s-a}+\frac{g\prime(s)}{g(s)}',.8,48,INK),run_time=.9)
  self.show(e(r'-\frac{f\prime(s)}{f(s)}=-\frac{m}{s-a}-\frac{g\prime(s)}{g(s)}',-1,49,RED),t('m차 영점 → 계수 −m인 단순극',-2.5,30,RED),run_time=1)
  self.to(109);self.play(Indicate(self.mobjects[-2],color=GOLD),run_time=1)
 def s13(self):
  self.show(e(r'f(s)=\frac{g(s)}{(s-a)^q},\qquad g(a)\ne0',2.25,43,TEAL),e(r'-\frac{f\prime(s)}{f(s)}=\frac{q}{s-a}-\frac{g\prime(s)}{g(s)}',.6,49,GOLD),run_time=1)
  self.show(t('원래 영점 : −m',-1.2,31,RED,x=-3.5),t('원래 극점 : +q',-1.2,31,GOLD,x=3.5),t('둘 다 단순극 · 부호와 계수로 구분',-2.5,29,MUTED),run_time=.8)
 def s14(self):
  a=zero_plane(x=-3.7,w=5.5,trivial=True);points=zero_points(a,trivial=True);pole=Dot(a.c2p(1,0),color=RED,radius=.09)
  self.show(a,points,pole,t('제타함수의 영점과 극점',2.65,28,MUTED),run_time=.8)
  self.show(e(r'-\zeta\prime/\zeta',1.7,47,PURPLE,x=3.4),t('m차 영점 → 계수 −m',.5,29,RED,x=3.4,width=6.5),t('s=1 → 계수 +1',-.5,29,GOLD,x=3.4,width=6.5),t('유리형 함수의 영점·극점에 관한 결과',-2.6,25,MUTED),run_time=.8)
  self.play(*[p.animate.set_color(RED) for p in points],pole.animate.set_color(GOLD),run_time=1)
  self.show(t('같은 위치에서 단순극으로 변환',-1.65,25,TEAL,x=3.4,width=6.5),run_time=.6)
 def s15(self):
  c=np.array([0,.3,0]);circle=Circle(radius=1.65,color=GOLD,stroke_width=3).move_to(c);dot=Dot(c+RIGHT*1.65,color=GOLD,radius=.07)
  self.show(circle,Dot(c,color=RED,radius=.1),e('a',.3,32,RED,x=-.4),t('극점을 반시계 방향으로 둘러싼다',2.65,29,GOLD),run_time=.7)
  self.play(MoveAlongPath(dot,circle),run_time=2.2,rate_func=linear)
  self.show(e(r'\frac1{2\pi i}\oint_C\frac{c}{s-a}\,ds=c',-2.35,30,GOLD),run_time=.7)
 def s16(self):
  self.show(e(r'F(s)=\sum_{n\ge1}\frac{a(n)}{n^s}',2.15,45,TEAL),run_time=.7)
  self.show(t('극점·영점 → 복소적분',.5,35,PURPLE),e(r'\sum_{n\le x}a(n)=\ ?',-1.4,56,GOLD),t('복소적분으로 산술 정보를 복원할 수 있을까?',-2.6,29,INK),run_time=1)

D=np.load(HERE/'math_values.npz');ZEROS=D['zeros']
def complex_point(z):return np.array([z.real,z.imag,0.])
def unit_axes(c,r):return VGroup(Line(c+LEFT*r*1.2,c+RIGHT*r*1.2,color=DIM,stroke_width=1),Line(c+DOWN*r*1.2,c+UP*r*1.2,color=DIM,stroke_width=1),Circle(radius=r,color=DIM,stroke_width=1).move_to(c))
def domain_plane():
 a=Axes(x_range=[-3,4,1],y_range=[-2,2,1],x_length=12,y_length=3.8,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([0,.1,0])
 p=a.c2p(1,0);right=a.c2p(4,0);shade=Rectangle(width=right[0]-p[0],height=3.8,stroke_width=0,fill_color=TEAL,fill_opacity=.08).move_to([(right[0]+p[0])/2,.1,0]);edge=DashedLine(a.c2p(1,-2),a.c2p(1,2),color=GOLD)
 a.add(e('1',size=22,color=GOLD).move_to(p+DOWN*.3));return a,shade,edge

def zero_plane(x,w,trivial=False):
 a=Axes(x_range=[-5 if trivial else -1,2,1],y_range=[-32,32,10],x_length=w,y_length=4.2,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([x,.1,0])
 for v in ([-4,-2,0,1] if trivial else [0,1]):a.add(e(str(v),size=18,color=MUTED).move_to(a.c2p(v,0)+DOWN*.23))
 for v in [-25,25]:a.add(e(str(v),size=18,color=MUTED).move_to(a.c2p(-5 if trivial else -1,v)+LEFT*.3))
 return a

def zero_points(a,trivial=False):
 g=VGroup(*[Dot(a.c2p(z.real,sign*z.imag),color=BLUE,radius=.055) for z in ZEROS for sign in [-1,1]])
 if trivial:g.add(*[Dot(a.c2p(n,0),color=BLUE,radius=.06) for n in [-2,-4]])
 return g

for i in range(16):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
