"""174-second prime waves short; 12 replaceable scenes; actual zero-pair sums."""
import os,sys,json,math
from pathlib import Path
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists():os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
PREVIEW=os.getenv('QCS_PREVIEW')=='1'
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if PREVIEW else (1080,1920)
config.frame_rate=60
config.background_color='#101218'
BLUE,RED,GOLD,GREEN,INK,MUTED,DIM='#58C4DD','#FC6255','#F5D76E','#83C167','#ECECE6','#A0A6B0','#343A45'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def t(s,y=0,size=30,color=INK,x=0,width=7.3):return text(s,x,y,size,color,width)
def e(s,y=0,size=47,color=INK,x=0,width=7.3):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
from episodes.riemann01_prime_waves.math_data import GAMMAS,PRIMES,WEIGHTS,PSI,pair_wave,correction
WAVES=np.load(HERE/'waves.npz')
ORANGE='#F0AC5F'
def ax(xmax=40,ymin=-6,ymax=6,y=1,w=7,h=4.3,xmin=0,step=None):
 step=step or (10 if xmax<=40 else xmax/5)
 a=Axes(x_range=[xmin,xmax,step],y_range=[ymin,ymax,(ymax-ymin)/4],x_length=w,y_length=h,tips=False,axis_config=dict(color=MUTED,stroke_width=1.2)).move_to([0,y,0])
 labels=VGroup(*[e(str(int(v)),size=22,color=MUTED).move_to(a.c2p(v,ymin)+DOWN*.3) for v in np.arange(xmin,xmax+.01,step)])
 return a,labels
def linecurve(a,x,y,color=BLUE,width=2.4):
 m=VMobject(color=color,stroke_width=width);m.set_points_as_corners([a.c2p(float(u),float(v)) for u,v in zip(x,y)]);return m
def stairs(a,n=40,alpha=0):
 points=[a.c2p(0,0)]
 for k in range(1,n+1):points.extend([a.c2p(k,PSI[k-1]-alpha*k),a.c2p(k,PSI[k]-alpha*k)])
 return VMobject(color=GREEN,stroke_width=2.6).set_points_as_corners(points)
def zero_plane(y=2,height=3.6,symmetric=False):
 lo=-40 if symmetric else 0
 a=Axes(x_range=[0,1,1],y_range=[lo,40,20],x_length=4.3,y_length=height,tips=False,axis_config=dict(color=MUTED,stroke_width=1.2)).move_to([0,y,0])
 line=DashedLine(a.c2p(.5,lo),a.c2p(.5,40),color=GOLD,stroke_width=1.4)
 labels=VGroup(e('0',size=23,color=MUTED).move_to(a.c2p(0,0)+DOWN*.3),e(r'\frac12',size=27,color=GOLD).move_to(a.c2p(.5,0)+DOWN*.4),e('1',size=23,color=MUTED).move_to(a.c2p(1,0)+DOWN*.3),t('Re',a.c2p(1,0)[1]-.3,18,MUTED,x=2.65),t('Im',a.get_top()[1]+.18,18,MUTED,x=-2.3))
 dots=VGroup(*[Dot(a.c2p(.5,g),radius=.065,color=ORANGE) for g in GAMMAS[:6]],*[Dot(a.c2p(.5,-g),radius=.065,color=ORANGE) for g in GAMMAS[:6] if symmetric])
 return a,VGroup(line,labels,dots)
def numberline(n=20,y=0):
 a=NumberLine(x_range=[1,n,1],length=7,include_numbers=False,color=MUTED,stroke_width=1.2).move_to([0,y,0]);dots=VGroup(*[Dot(a.n2p(k),radius=.08 if k in PRIMES else .035,color=GREEN if k in PRIMES else MUTED) for k in range(1,n+1)])
 labels=VGroup(*[t(str(k),y-.4,18,MUTED,x=a.n2p(k)[0],width=.35) for k in range(1,n+1)]) if n<=20 else VGroup()
 return VGroup(a,dots,labels)

class RiemannScene(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
  self.header=t('NUMBER THEORY  /  PRIMES & WAVES',7.15,17,MUTED)
  self.title=t(self.info['title'],5.9,35)
  self.panel=Rectangle(width=8.3,height=2.3,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([-.15,-6,0]).set_z_index(30)
  self.caption=VGroup().set_z_index(40)
  self.caption.add_updater(self.caption_update)
  self.add(self.header,self.title,self.panel,self.caption)
  for hud in [self.header,self.title,self.panel]:
   template=hud.copy();center=hud.get_center().copy()
   hud._last_frame=None
   def fixed(m,dt=0,template=template,center=center):
    scale=self.camera.frame.width/9;position=self.camera.frame.get_center();key=(scale,*position)
    if m._last_frame==key:return
    m.become(template.copy().scale(scale).move_to(position+center*scale));m._last_frame=key
   hud.add_updater(fixed)
  self.caption._hudscale=1
  def follow(m,dt=0):
   scale=self.camera.frame.width/9;m.scale(scale/m._hudscale);m._hudscale=scale
   m.move_to(self.camera.frame.get_center()+np.array([-.2,-6,0])*scale)
  self.caption.add_updater(follow)
 def caption_update(self,mob,dt=0):
  now=self.offset+self.time;idx=bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1
  if idx==self.cap_index:return
  self.cap_index=idx;s=DATA['sentences'][idx]['text'];lines=[];line=''
  for w in s.split():
   if line and len(line)+len(w)+1>28:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  lines.append(line);cap=t('\n'.join(lines),-6,29,x=-.2,width=7.05)
  if cap.height>2:cap.scale_to_fit_height(2)
  assert cap.height<2.05,(idx,cap.height)
  mob.become(cap).set_z_index(40);mob._hudscale=1
  self.audit.append(dict(sentence=idx+1,at=now,left=cap.get_left()[0],right=cap.get_right()[0],bottom=cap.get_bottom()[1],top=cap.get_top()[1]))
 def to(self,target):
  while True:
   now=self.offset+self.time;frames=round((target-now)*60)
   if frames<0:raise RuntimeError(f'overrun {now} > {target}')
   if frames==0:return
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
   assert m.get_left()[0]>=-4.35 and m.get_right()[0]<=4.35,(self.shot,'horizontal',m)
   assert m.get_bottom()[1]>=-4.65 and m.get_top()[1]<=7.6,(self.shot,'vertical',m)
  out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def s01(self):
  xs=np.linspace(0,4*PI,600)
  a,l=ax(4*PI,-1.8,1.8,y=3.1,h=1.5,step=4);f=linecurve(a,xs,np.sin(xs))
  self.show(a);self.play(Create(f),run_time=1.8);self.to(4)
  b,l=ax(4*PI,-1.8,1.8,y=.8,h=1.5,step=4);g=linecurve(b,xs,.7*np.sin(2.3*xs),GREEN)
  self.show(b);self.play(Create(g),run_time=1.6);self.to(8)
  c,l=ax(4*PI,-2.3,2.3,y=-2,h=2,step=4);summ=linecurve(c,xs,np.sin(xs)+.7*np.sin(2.3*xs))
  self.show(c);track=ValueTracker(.45)
  guide=always_redraw(lambda:VGroup(Line(a.c2p(track.get_value(),0),a.c2p(track.get_value(),np.sin(track.get_value())),color=GOLD,stroke_width=4),Line(b.c2p(track.get_value(),0),b.c2p(track.get_value(),.7*np.sin(2.3*track.get_value())),color=GOLD,stroke_width=4),DashedLine(a.c2p(track.get_value(),1.7),c.c2p(track.get_value(),-2),color=MUTED,stroke_width=1)))
  self.add(guide);sign=t('같은 부호 → 강화',4.7,26,GOLD);self.show(sign);self.play(track.animate.set_value(1),run_time=1.5);self.to(11)
  self.play(track.animate.set_value(2.2),Transform(sign,t('다른 부호 → 상쇄',4.7,26,GOLD)),run_time=2);self.to(15)
  self.play(Create(summ),run_time=2);self.to(18)
  for j in (3,4,5):
   vals=np.sin(xs)+.7*np.sin(2.3*xs)+sum(.65/k*np.sin((k+1.4)*xs+.4*k) for k in range(2,j))
   self.play(Transform(summ,linecurve(c,xs,vals)),run_time=.6)
  guide.clear_updaters();self.show(e(r'F(x)=f_1(x)+f_2(x)+\cdots',-4,36))
 def s02(self):
  a,l=ax(4*PI,-2,2,y=3,h=1.8,step=4);xs=np.linspace(0,4*PI,700)
  c=linecurve(a,xs,np.sin(xs)+.7*np.sin(2.3*xs)+.3*np.sin(4.1*xs));self.add(a,c)
  nl=numberline(20,-.5);self.show(nl,run_time=1.2);self.to(29)
  self.show(t('소수: 2, 3, 5, 7, 11, 13, 17, 19',-2.3,29,GREEN))
  self.camera.frame.save_state();self.play(self.camera.frame.animate.scale(.94).shift(DOWN*.2),run_time=1.2);self.play(Restore(self.camera.frame),run_time=1)
  self.show(t('간격은 일정하지 않습니다',-3.8,29,MUTED))
 def s03(self):
  a,l=ax(20,0,4,y=3.1,h=2,step=4);self.show(a,l)
  bars={}
  for k in range(2,21):
   if WEIGHTS[k]:bars[k]=Line(a.c2p(k,0),a.c2p(k,WEIGHTS[k]),color=BLUE if k in (2,4,8,16) else ORANGE if k in (3,9) else GREEN,stroke_width=6)
  self.play(LaggedStart(*[GrowFromEdge(m,DOWN) for k,m in bars.items() if k in PRIMES],lag_ratio=.12),run_time=1.1);self.to(36)
  arrows=VGroup(*[CurvedArrow(a.c2p(2,3),a.c2p(k,3),angle=-.4,color=BLUE,stroke_width=1.4,tip_length=.1) for k in (4,8,16)])
  self.show(arrows,*[bars[k] for k in (4,8,16)],run_time=1);self.to(39)
  self.show(*[bars[k] for k in (9,)],run_time=.4);self.show(e(r'2,4,8,16\;\longmapsto\ln2',4.7,31,BLUE));self.to(41)
  b,labels=ax(20,0,22,y=-1.1,h=3.3,step=4);self.show(b,labels)
  st=stairs(b,20);self.play(Create(st),*[TransformFromCopy(v,Line(b.c2p(k,PSI[k-1]),b.c2p(k,PSI[k]),color=GREEN,stroke_width=3)) for k,v in bars.items()],run_time=2.7);self.to(46)
  self.show(e(r'\psi(x)=\sum_{p^k\le x}\ln p',-3.8,43,GREEN))
 def s04(self):
  old=None
  for n,target in [(20,50),(100,52),(1000,54)]:
   a,l=ax(n,0,n*1.05,y=1,h=5.7,step=n/5);st=stairs(a,n);obj=VGroup(a,l,st,t(f'x ≤ {n}',4.6,27,MUTED))
   if old:self.play(ReplacementTransform(old,obj),run_time=1)
   else:self.show(obj,run_time=.6)
   old=obj;self.to(target)
  self.play(Create(Line(a.c2p(0,0),a.c2p(n,n),color=GOLD,stroke_width=2.2)),run_time=.8)
  self.show(e(r'\psi(x)\sim x',-3.5,49,GOLD))
 def s05(self):
  a,l=ax(40,-7,42,y=1.3,h=5.3,step=10);st=stairs(a,40);trend=Line(a.c2p(0,0),a.c2p(40,40),color=GOLD,stroke_width=2)
  self.add(a,l,st,trend);self.show(e(r'F_\alpha(x)=\psi(x)-\alpha x',-2.6,40,GREEN));alpha=ValueTracker(0)
  st.add_updater(lambda m:m.become(stairs(a,40,alpha.get_value())))
  trend.add_updater(lambda m:m.put_start_and_end_on(a.c2p(0,0),a.c2p(40,(1-alpha.get_value())*40)))
  self.play(alpha.animate.set_value(1),run_time=3,rate_func=smooth);st.clear_updaters();trend.clear_updaters();self.to(60)
  b,bl=ax(40,-7,5,y=1.3,h=5.3,step=10)
  self.play(Transform(a,b),Transform(l,bl),Transform(st,stairs(b,40,1)),Transform(trend,Line(b.c2p(0,0),b.c2p(40,0),color=GOLD)),run_time=1.4)
  self.show(e(r'E(x)=\psi(x)-x',-3.8,49,BLUE));self.to(67)
  self.play(Indicate(st,color=BLUE,scale_factor=1.02),run_time=1.4);self.show(t('이 변동도 여러 파동의 합일까?',4.8,28,BLUE))
 def s06(self):
  self.show(e(r'\zeta(s)=1+\frac1{2^s}+\frac1{3^s}+\cdots',3.4,43),e(r'\operatorname{Re}s>1',2.1,29,MUTED));self.to(77)
  self.show(t('리만 제타함수',.7,37,ORANGE));self.to(79);self.clear()
  a,g=zero_plane(y=1.4,height=5.7);self.show(a,g,run_time=1.4)
  self.show(t('해석적으로 연속한 함수의 영점',4.8,26,MUTED),e(r'\zeta(\rho)=0',-2.8,51,ORANGE));self.to(85)
  self.show(e(r'\rho_1\approx\frac12+14.134725i',-4,37,ORANGE))
 def s07(self):
  a,g=zero_plane(y=3,height=2.8,symmetric=True);self.add(a,g)
  formula=e(r'-\frac{x^\rho}{\rho}-\frac{x^{\bar\rho}}{\bar\rho}',.5,43,ORANGE);self.play(TransformFromCopy(VGroup(g[2][0],g[2][6]),formula),run_time=.65)
  self.camera.frame.save_state();self.play(self.camera.frame.animate.scale(.88).shift(UP*.6),run_time=1.3);self.play(Restore(self.camera.frame),run_time=1);self.to(93)
  xs=np.linspace(2,40,1500);lanes=[]
  for i,(y,col) in enumerate([( -1,BLUE),(-2.35,GREEN),(-3.7,ORANGE)]):
   b,l=ax(40,-1.1,1.1,y=y,h=1.05,step=10,xmin=2);wave=linecurve(b,xs,pair_wave(xs,GAMMAS[i]),col)
   lane=VGroup(b,wave,t(f'ρ{i+1}  ·  {GAMMAS[i]:.2f}i',y+.7,21,col,x=-1.7,width=3.5));lanes.append(lane)
   self.show(lane,run_time=1.2)
   if i==0:self.to(98)
   elif i==2:self.to(102)
  self.show(t('같은 축척 · x축에서는 간격이 넓어지는 진동',-4.48,18,MUTED))
 def s08(self):
  a,l=ax(40,-6,4,y=1,h=5.4,xmin=2,step=8);actual=stairs(a,40,1)
  # Restrict the exact stair path to the plotted x>=2 domain.
  points=[]
  for k in range(2,41):points.extend([a.c2p(k,PSI[k-1]-k),a.c2p(k,PSI[k]-k)])
  actual.set_points_as_corners(points).set_stroke(opacity=.5)
  self.add(a,l,actual);xs=WAVES['x'][::3];current=linecurve(a,xs,WAVES['n1'][::3]);counter=t('영점 1쌍',4.7,31,BLUE);self.show(current,counter)
  self.show(t('초록: 실제 변동   파랑: 영점으로 얻은 근사',-2.5,24,MUTED),t('보정항 포함 · 유한 합의 근사',-3.4,26,MUTED),t('점프에서는 중간값 · 주변에 진동과 오차',-4.3,23,MUTED));self.to(109)
  for n,target in [(3,111),(10,114),(20,115.5),(50,117),(100,118.5),(200,120),(500,122)]:
   self.play(Transform(current,linecurve(a,xs,WAVES[f'n{n}'][::3])),Transform(counter,t(f'영점 {n}쌍',4.7,31,BLUE)),run_time=.8);self.to(target)
 def s09(self):
  xs=WAVES['x'][::3];err=WAVES['n500'][::3]
  a,l=ax(40,-7,42,y=1.4,h=5.5,xmin=2,step=8);self.add(a,l)
  current=linecurve(a,xs,err);actual=stairs(a,40,1);self.add(current)
  tr=ValueTracker(0)
  current.add_updater(lambda m:m.become(linecurve(a,xs,err+tr.get_value()*xs)))
  trend=always_redraw(lambda:Line(a.c2p(2,2*tr.get_value()),a.c2p(40,40*tr.get_value()),color=GOLD,stroke_width=1.7))
  self.add(trend);self.play(tr.animate.set_value(1),run_time=3.4);current.clear_updaters();trend.clear_updaters()
  exact=stairs(a,40).set_stroke(opacity=.45);self.show(exact,e(r'E_{500}(x)+x\approx\psi_0(x)',-3.1,45,BLUE),t('500쌍의 유한 근사 · 실제 계단과 비교',-4.2,24,MUTED),run_time=.5)
 def s10(self):
  a,g=zero_plane(y=3,height=2.5);self.add(a,g)
  self.show(e(r'\rho=\beta+i\gamma',.65,40,ORANGE));self.to(131)
  b,l=ax(100,-5,5,y=-1.2,h=2.4,xmin=2,step=20);self.add(b,l)
  xs=np.linspace(2,100,2000);beta=ValueTracker(.5);gamma=ValueTracker(GAMMAS[0])
  wave=always_redraw(lambda:linecurve(b,xs,pair_wave(xs,gamma.get_value(),beta.get_value())))
  virtual=always_redraw(lambda:Dot(a.c2p(beta.get_value(),gamma.get_value()),radius=.09,color=RED))
  self.add(wave,virtual);self.show(t('가상 좌표 실험 · 실제 영점을 이동한 것이 아님',4.85,22,RED))
  self.show(t('세로 γ → log x에서 진동의 빠르기',-3.25,26,BLUE));self.play(gamma.animate.set_value(30),run_time=2);self.to(136)
  self.show(t('가로 β → 진폭의 성장률',-4.2,26,GOLD));self.play(beta.animate.set_value(.8),run_time=2);wave.clear_updaters();virtual.clear_updaters()
 def s11(self):
  xs=np.linspace(2,100,2000);gamma=GAMMAS[0]
  for beta,y,col,label in [(.5,2.5,BLUE,'실제 첫 번째 영점'),(.8,-1.2,RED,'가상의 영점')]:
   a,l=ax(100,-6,6,y=y,h=2.5,xmin=2,step=20);wave=linecurve(a,xs,pair_wave(xs,gamma,beta),col)
   envelope=2*xs**beta/abs(beta+1j*gamma)
   self.show(a,l,wave,linecurve(a,xs,envelope,col,1),linecurve(a,xs,-envelope,col,1),t(label,y+1.65,26,col,x=-1.2),e(rf'\beta={beta}',y+1.65,29,col,x=2.2),run_time=.7)
  self.show(t('동일한 x 범위 · 동일한 세로 축척',-3.1,25,MUTED),e(r'A(x)=\frac{2x^\beta}{|\rho|}',-3.95,38,GOLD));self.to(148)
  self.play(Indicate(self.mobjects[-6],color=RED,scale_factor=1.02),run_time=1)
 def s12(self):
  a,g=zero_plane(y=3,height=3.3,symmetric=True);self.show(a,g,run_time=1)
  self.show(e(r'\boxed{\operatorname{Re}(\rho)=\frac12}',.4,51,GOLD),t('리만 가설 · 아직 증명되지 않은 명제',-.8,27,GOLD));self.to(163)
  self.show(numberline(20,-2.5),t('복소평면의 영점 ↔ 자연수 위의 소수',-4.2,28,GREEN))
for i in range(12):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(RiemannScene,),{'shot':i,'__module__':__name__})
