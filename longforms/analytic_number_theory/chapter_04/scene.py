"""Analytic number theory, Chapter 4. 179s, 16:9, native landscape layout."""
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
config.tex_dir=str(ROOT/'media/analytic_number_theory_04/tex')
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
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 4',4.12,16,MUTED)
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
  self.show(e(r'\ln\zeta(s)=\sum_p\sum_{k\ge1}\frac1{kp^{ks}}',2.35,34,TEAL),run_time=.6)
  term=e(r'\frac1{kp^{ks}}',.6,64,PURPLE);self.show(term)
  self.play(TransformMatchingTex(term,e(r'\frac1k e^{-ks\ln p}',.6,64,PURPLE)),run_time=1)
  self.to(5)
  derivative=e(r'\frac1k(-k\ln p)e^{-ks\ln p}',-.65,53,GOLD)
  self.show(derivative,t('s에 대해 미분',1.45,25,MUTED),run_time=1)
  self.to(11)
  self.play(TransformMatchingTex(derivative,e(r'-(\ln p)p^{-ks}',-.65,57,GOLD)),run_time=1)
  self.show(t('k가 약분된다 · 실수 s > 1',-2.35,27,MUTED),run_time=.6)
 def s02(self):
  old=None
  for negative,target in [(False,19),(True,24)]:
   obj=prime_terms(negative)
   if old:self.play(ReplacementTransform(old,obj),run_time=1)
   else:self.show(obj,run_time=.8)
   old=obj;self.to(target)
  self.play(Indicate(old.rows[0],color=GOLD),run_time=1)
  self.show(e(r'2,4,8,16\quad\longmapsto\quad\ln2',-2.55,34,GOLD),run_time=.6)
 def s03(self):
  terms=VGroup(*[e(rf'\frac{{\ln {p}}}{{{n}^s}}',1.9,29,BLUE if p==2 else PURPLE if p==3 else RED,x=x) for p,n,x in [(2,2,-5.7),(2,4,-3.8),(2,8,-1.9),(2,16,0),(3,3,1.9),(3,9,3.8),(5,5,5.7)]])
  a=axis(24,3.3,x=0,y=-.55,w=12.8,h=2.7);self.show(terms,a,run_time=.7)
  self.to(32)
  bars=VGroup()
  for n in range(1,25):
   if LAM[n]>0:bars.add(Line(a.c2p(n,0),a.c2p(n,LAM[n]),color=RED if ISPRIME[n] else TEAL,stroke_width=10))
   else:bars.add(Dot(a.c2p(n,0),color=DIM,radius=.025))
  self.play(LaggedStart(*[GrowFromPoint(m,a.c2p(n,0)) for n,m in enumerate(bars,1)],lag_ratio=.045),run_time=2)
  self.play(FadeOut(terms),run_time=.4)
  self.show(e(r'\Lambda(n)=\begin{cases}\ln p,&n=p^k,\ k\ge1\\0,&\text{otherwise}\end{cases}',1.8,35,TEAL),run_time=.8)
  self.to(39)
  self.show(t('폰 망골트 함수',2.65,31,TEAL),e(r'-\frac{\zeta\prime(s)}{\zeta(s)}=\sum_{n=1}^{\infty}\frac{\Lambda(n)}{n^s}',-2.45,28,PURPLE),run_time=.7)
 def s04(self):
  self.show(t('소수마다 1을 더하면?',2.5,31,BLUE),run_time=.6);self.to(48)
  a=axis(100,30,x=0,y=-.25,w=12.5,h=2.7);line=step_curve(a,PI,100,BLUE)
  self.show(a,prime_spikes(100,False),run_time=.6)
  self.play(Create(line),run_time=2.8);self.to(53)
  tracker=ValueTracker(3);dot=Dot(a.c2p(3,PI[3]),color=GOLD,radius=.07)
  dot.add_updater(lambda m:m.move_to(a.c2p(tracker.get_value(),PI[int(tracker.get_value())])))
  self.add(dot);self.play(tracker.animate.set_value(100),run_time=6,rate_func=linear);dot.clear_updaters()
  self.show(e(r'\pi(x)=\sum_{p\le x}1\qquad\pi(100)=25',-2.48,27,BLUE),run_time=.6)
 def s05(self):
  a=axis(100,105,x=0,y=-.25,w=12.5,h=2.7);old=step_curve(a,PI,100,BLUE);new=step_curve(a,THETA,100,RED)
  spikes=prime_spikes(100,False);self.show(a,old,spikes,t('계단의 간격은 그대로, 높이만 ln p로',2.65,28,MUTED),run_time=.7)
  self.play(ReplacementTransform(spikes,prime_spikes(100,True)),ReplacementTransform(old,new),run_time=1.6)
  self.show(e(r'\vartheta(x)=\sum_{p\le x}\ln p',-2.48,27,RED),run_time=.6)
  self.to(67);self.clear()
  self.show(prime_windows(),t('같은 길이의 구간 · 빈도 감소와 가중치 증가',-2.55,29,GOLD),run_time=.9)
 def s06(self):
  a=axis(100,105,x=0,y=.15,w=12.5,h=3.2);theta=step_curve(a,THETA,100,RED);psi=step_curve(a,PSI,100,TEAL)
  self.show(a,theta,t('소수만 누적 ϑ(x)',2.6,26,RED,x=-3.6),t('소수 거듭제곱까지 누적 ψ(x)',2.6,26,TEAL,x=3.3,width=7),run_time=.7)
  self.play(Create(psi),run_time=1.7)
  self.show(e(r'\psi(x)=\sum_{n\le x}\Lambda(n)=\sum_{p^k\le x}\ln p',-2.5,27,TEAL),run_time=.6)
  self.to(80);self.play(Indicate(psi,color=GOLD),run_time=.6)
 def s07(self):
  old=None
  for n,target in [(100,86),(1000,88),(10000,91)]:
   obj=growth_panel(n)
   if old:self.play(ReplacementTransform(old,obj),run_time=.8)
   else:self.show(obj,run_time=.8)
   old=obj;self.to(target)
  self.play(FadeOut(old),run_time=.35)
  a=Axes(x_range=[1,5,1],y_range=[.7,1.2,.1],x_length=12,y_length=3,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([0,.25,0])
  xx=np.unique(np.geomspace(10,100000,1800).astype(int));curve=VMobject(color=TEAL,stroke_width=1.5).set_points_as_corners([a.c2p(np.log10(x),PSI[x]/x) for x in xx])
  self.show(a,curve,DashedLine(a.c2p(1,1),a.c2p(5,1),color=GOLD),t('ψ(x)/x · 가로축은 log₁₀ x',2.6,27,TEAL),*[e(str(10**k),-1.65,20,MUTED,x=a.c2p(k,.7)[0]) for k in range(1,6)],e(r'\lim_{x\to\infty}\frac{\psi(x)}x=1',-2.5,25,TEAL),run_time=.8)
  self.show(t('소수정리와 동치인 알려진 결과 · 그래프는 수치 관찰',2.0,21,MUTED),e('1',size=20,color=GOLD).move_to(a.c2p(1,1)+LEFT*.3),run_time=.5)
 def s08(self):
  old=None
  for n,target in [(100,99),(1000,104)]:
   a=axis(n,n*1.05,x=0,y=.1,w=12.5,h=3.7)
   obj=VGroup(a,step_curve(a,PI,n,BLUE),step_curve(a,THETA,n,RED),step_curve(a,PSI,n,TEAL),DashedLine(a.c2p(0,0),a.c2p(n,n),color=GOLD),t(f'같은 좌표계 · x ≤ {n:,}',2.65,26,MUTED),t('π(x)  소수 개수     ϑ(x)  소수 로그 누적     ψ(x)  소수 거듭제곱 포함     y=x',-2.5,22,MUTED))
   if old:self.play(ReplacementTransform(old,obj),run_time=.8)
   else:self.show(obj,run_time=.8)
   old=obj;self.to(target)
 def s09(self):
  a=pole_axes();z=pole_curve(a,ZZ,BLUE);ref=a.plot(lambda x:1/(x-1),x_range=[1.02,2,.005],color=GOLD,use_smoothing=False)
  self.show(a,z,DashedVMobject(ref,num_dashes=65),t('ζ(s) 와 1/(s−1)',2.65,28,BLUE),run_time=.8)
  s=ValueTracker(1.7);dot=Dot(a.c2p(1.7,Z(1.7)),color=PURPLE,radius=.07);dot.add_updater(lambda m:m.move_to(a.c2p(s.get_value(),Z(s.get_value()))));self.add(dot)
  self.play(s.animate.set_value(1.1),run_time=5.6,rate_func=linear);self.to(112)
  self.play(s.animate.set_value(1.02),run_time=2.5,rate_func=linear);dot.clear_updaters()
  self.show(e(r'(s-1)\zeta(s)\longrightarrow1\qquad(s\to1^+)',-2.48,29,BLUE),run_time=.7)
 def s10(self):
  a=pole_axes();z=pole_curve(a,ZZ,BLUE);f=pole_curve(a,FF,TEAL);ref=a.plot(lambda x:1/(x-1),x_range=[1.02,2,.005],color=GOLD,use_smoothing=False)
  self.show(a,z,DashedVMobject(ref,num_dashes=65),t('ζ(s)  청색',2.65,25,BLUE,x=-4),t('−ζ′(s)/ζ(s)  청록색',2.65,25,TEAL,x=2.5,width=7),run_time=.7)
  self.play(Create(f),run_time=1.5)
  self.show(e(r'\zeta(s)\sim-\frac{\zeta\prime(s)}{\zeta(s)}\sim\frac1{s-1}\qquad(s\to1^+)',-2.48,29,TEAL),run_time=.7)
 def s11(self):
  a=pole_axes(x=-3.8,w=5.4,h=3);a.move_to([-3.8,.25,0]);f=pole_curve(a,FF,TEAL)
  b=axis(100,105,x=3.8,y=.25,w=5.4,h=3);g=step_curve(b,PSI,100,TEAL)
  self.show(a,f,b,g,DashedLine(b.c2p(0,0),b.c2p(100,100),color=GOLD),t('함수의 발산',2.65,27,PURPLE,x=-3.8),t('산술 정보의 누적',2.65,27,TEAL,x=3.8),run_time=.8)
  self.show(e(r'\sim\frac1{s-1}',-1.8,35,PURPLE,x=-3.8),e(r'\psi(x)\sim x',-1.8,35,TEAL,x=3.8),e('?',.2,63,GOLD),t('연결에는 추가적인 해석학적 조건이 필요하다',-2.65,27,MUTED),run_time=.9)
 def s12(self):
  cards=VGroup()
  entries=[('산술 정보의 함수 표현',r'F(s)=\sum a(n)n^{-s}',BLUE),('곱셈 구조를 보존하는 표현',r'm^{-s}n^{-s}=(mn)^{-s}',GOLD),('함수의 곱셈 · 오일러 곱과 로그',r'\zeta(s)^2\ \longrightarrow\ d(n)\qquad\sum_p1/p=\infty',RED),('미분에서 새로운 산술함수로',r'-\zeta\prime/\zeta\ \longrightarrow\ \Lambda(n)',TEAL)]
  for i,(label,f,col) in enumerate(entries):
   x=-3.75 if i%2==0 else 3.75;y=1.35 if i<2 else -1.2
   cards.add(VGroup(RoundedRectangle(width=6.8,height=1.8,corner_radius=.1,color=col,stroke_width=1,fill_color=col,fill_opacity=.03).move_to([x,y,0]),t(label,y+.47,25,col,x=x,width=6.3),e(f,y-.32,33,col,x=x,width=6.2)))
  self.show(cards[0],run_time=.8);self.to(137);self.show(cards[1],run_time=.8);self.to(145);self.show(cards[2],run_time=.8);self.to(153);self.show(cards[3],run_time=.8)
 def s13(self):
  coeff=VGroup(*[Rectangle(width=.65,height=v*.22,stroke_width=0,fill_color=GOLD,fill_opacity=.8).move_to([-5.5+i,1.1+v*.11,0]) for i,v in enumerate([1,2,2,3,2,4,2,4,3,4,2,6])]);self.show(coeff,t('산술함수의 계수',.55,26,GOLD),run_time=.8);self.to(163)
  self.clear()
  zero=VGroup(e(r'F(\rho)=0',1.5,45,RED,x=-3.6),t('영점',.65,28,RED,x=-3.6));pole=VGroup(e(r'\frac1{s-1}',1.5,45,PURPLE,x=3.6),t('발산',.65,28,PURPLE,x=3.6))
  self.show(zero,pole,t('함수 구조의 개념도',2.65,24,MUTED),run_time=.8)
  self.show(e(r'\psi(x)=x+\bigl(\psi(x)-x\bigr)',-1,44,TEAL),t('성장률과 근사 오차는 어떤 구조에서 나올까?',-2.55,29,INK),run_time=.8)
 def s14(self):
  line=NumberLine(x_range=[-2,2,1],length=5.5,include_numbers=True,font_size=22,color=MUTED).move_to([-3.8,.25,0]);dot=Dot(line.n2p(1.5),color=PURPLE,radius=.09)
  self.show(line,dot,e(r's\in\mathbb R',-1.8,35,PURPLE,x=-3.8),run_time=.7)
  a=Axes(x_range=[-2,2,1],y_range=[-1.6,1.6,1],x_length=5.4,y_length=4,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([3.6,.3,0]);point=Dot(a.c2p(1.5,.9),color=PURPLE,radius=.09)
  self.show(a,t('Re',.25,22,MUTED,x=6.6,width=1),t('Im',2.45,22,MUTED,x=3.7,width=1),e(r's=\sigma+it',-2.45,39,PURPLE,x=3.6),run_time=.7)
  self.play(TransformFromCopy(dot,point),run_time=1)
  self.show(DashedLine(a.c2p(1.5,0),a.c2p(1.5,.9),color=PURPLE),DashedLine(a.c2p(0,.9),a.c2p(1.5,.9),color=PURPLE),e(r'\sigma',-.15,25,BLUE,x=a.c2p(1.5,0)[0]),e('t',1.45,25,RED,x=3.3),run_time=.6)

D=np.load(HERE/'math_values.npz');PRIMES=D['primes'];ISPRIME=D['prime'];LAM=D['Lambda'];PSI=D['psi'];THETA=D['theta'];PI=D['pi'];SS=D['s'];ZZ=D['zeta'];FF=D['negative_log_derivative']
def Z(s):return float(np.interp(s,SS,ZZ))
def axis(n,ymax,x,y,w,h):
 a=Axes(x_range=[0,n,n/4],y_range=[0,ymax,ymax/4],x_length=w,y_length=h,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([x,y,0])
 for k in np.linspace(0,n,5):a.add(e(f'{k:,.0f}',size=18,color=MUTED).move_to(a.c2p(k,0)+DOWN*.25))
 for k in np.linspace(0,ymax,3):a.add(e(f'{k:,.2f}'.rstrip('0').rstrip('.'),size=18,color=MUTED).move_to(a.c2p(0,k)+LEFT*.32))
 return a

def step_curve(a,values,n,color):
 idx=np.arange(n+1) if n<=1000 else np.unique(np.linspace(0,n,1400,dtype=int));pts=[]
 for prev,k in zip(idx[:-1],idx[1:]):pts.extend([a.c2p(k,values[prev]),a.c2p(k,values[k])])
 return VMobject(color=color,stroke_width=2.1).set_points_as_corners([a.c2p(0,0)]+pts)

def prime_terms(negative):
 g=VGroup();g.rows=VGroup()
 for j,p in enumerate([2,3,5]):
  y=1.7-j*1.4;row=VGroup(t(f'p = {p}',y,24,MUTED,x=-6.4,width=1.5))
  for k in range(1,5):
   x=-4.6+(k-1)*3.1;num=rf'\ln {p}' if negative else ('1' if k==1 else rf'1/{k}')
   row.add(e(rf'\frac{{{num}}}{{{p**k}^s}}',y,40,GOLD if negative else PURPLE,x=x,width=2.3))
  g.rows.add(row)
 g.add(g.rows,t('음의 로그미분 : 계수 ln p' if negative else '로그 제타함수 : 계수 1/k',2.65,27,TEAL if negative else PURPLE));return g

def prime_spikes(n,weighted):
 return VGroup(*[Line([-6.25+12.5*p/n,1.6,0],[-6.25+12.5*p/n,1.6+(.6*np.log(p)/np.log(n) if weighted else .18),0],color=RED,stroke_width=3) for p in PRIMES[PRIMES<=n]])

def prime_windows():
 g=VGroup()
 for x,start in [(-3.6,100),(3.6,10000)]:
  primes=PRIMES[(PRIMES>=start)&(PRIMES<start+100)]
  g.add(t(f'{start:,}–{start+99:,}',2.3,29,MUTED,x=x,width=6),Line([x-2.8,-.6,0],[x+2.8,-.6,0],color=MUTED,stroke_width=1))
  for p in primes:
   px=x-2.8+5.6*(p-start)/100;g.add(Line([px,-.6,0],[px,-.6+np.log(p)*.23,0],color=RED,stroke_width=2.5))
  g.add(t(f'{len(primes)}개의 소수',-1.3,28,RED,x=x),t(f'가중치 ln p ≈ {np.log(start):.2f}',-2.0,23,MUTED,x=x,width=6))
 return g

def growth_panel(n):
 a=axis(n,n*1.05,x=0,y=.05,w=12.5,h=3.8);curve=step_curve(a,PSI,n,TEAL)
 return VGroup(a,curve,DashedLine(a.c2p(0,0),a.c2p(n,n),color=GOLD),t(f'ψ(x) 와 y=x · x ≤ {n:,}',2.65,28,TEAL),t(f'ψ({n:,})/{n:,} = {PSI[n]/n:.6f}',-2.45,26,GOLD),t('큰 범위는 실제 누적값을 추출해 표시',-2.8,17,MUTED))

def pole_axes(x=0,w=12.5,h=3.3):
 a=Axes(x_range=[1,2,.25],y_range=[0,55,10],x_length=w,y_length=h,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([x,.2,0])
 for k in [1,1.5,2]:a.add(e(str(k),size=20,color=MUTED).move_to(a.c2p(k,0)+DOWN*.25))
 return a

def pole_curve(a,values,color):
 xx=np.linspace(1.02,2,400);return VMobject(color=color,stroke_width=2.2).set_points_as_corners([a.c2p(s,float(np.interp(s,SS,values))) for s in xx])

for i in range(14):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
