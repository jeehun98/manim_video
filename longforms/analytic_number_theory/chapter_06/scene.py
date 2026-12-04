"""Analytic number theory, Chapter 6. 205s, 16:9, native landscape layout."""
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
config.tex_dir=str(ROOT/'media/analytic_number_theory_06/tex')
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
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 6',4.12,16,MUTED)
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
  f=e(r'F(s)=\sum_{n=1}^{\infty}\frac{a(n)}{n^s}',1.6,57,BLUE);self.show(f)
  row=coefficient_bars(DIV,0,TEAL);self.show(row,t('자연수의 산술 정보 a(n)',2.7,27,MUTED),run_time=1);self.to(5)
  self.play(Indicate(f,color=GOLD),run_time=.8);self.show(e(r'F(s)\quad\longrightarrow\quad\sum_{n<x}a(n)\;?',-1.8,45,GOLD),run_time=.8)
 def s02(self):
  f=e(r'x^sF(s)=\sum_{n\ge1}a(n)\frac{x^s}{n^s}',1.35,54,BLUE);self.show(f);self.to(14)
  g=e(r'x^sF(s)=\sum_{n\ge1}a(n)\left(\frac{x}{n}\right)^s',1.35,54,TEAL)
  self.play(TransformMatchingTex(f,g),run_time=1.4);self.show(e(r'y=\frac{x}{n}\qquad x=6.5',-.6,53,GOLD),t('계수'+' a(n) × 범위에 따라 달라지는 거듭제곱',-2.1,28,MUTED),run_time=.7)
 def s03(self):
  a=Axes(x_range=[0,13,1],y_range=[0,7,1],x_length=12.8,y_length=3.8,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([0,.2,0]);bars=VGroup()
  for n in range(1,13):
   col=TEAL if n<6.5 else MUTED;h=6.5/n
   bars.add(Polygon(a.c2p(n-.3,0),a.c2p(n+.3,0),a.c2p(n+.3,h),a.c2p(n-.3,h),stroke_width=0,fill_color=col,fill_opacity=.9),t(str(n),size=20,color=MUTED).move_to(a.c2p(n,0)+DOWN*.24))
  self.show(a,bars,DashedLine(a.c2p(6.5,0),a.c2p(6.5,7),color=GOLD),t('1',size=20,color=GOLD).next_to(a.c2p(0,1),LEFT,buff=.15),DashedLine(a.c2p(0,1),a.c2p(12.6,1),color=GOLD),t('x = 6.5 · 밑 x/n',2.65,30,GOLD),run_time=1)
  self.show(e(r'n<x\Rightarrow x/n>1',-2.25,35,TEAL,x=-3.4,width=6),e(r'n>x\Rightarrow x/n<1',-2.25,35,BLUE,x=3.4,width=6),run_time=.8)
 def s04(self):
  a=plane(0,10,4.25);v=Arrow(a.c2p(1,-2.3),a.c2p(1,2.3),buff=0,color=PURPLE,stroke_width=4)
  self.show(a,e(r'\left(\frac{x}{n}\right)^s\quad\longrightarrow\quad\frac{(x/n)^s}{s}',2.65,40),run_time=.7);self.play(GrowArrow(v),run_time=1.2)
  self.show(e(r's=c+it,\quad c>0',-2.25,34,PURPLE),t('위로 진행하는 수직 경로',.4,25,PURPLE,x=4.2,width=4),Dot(a.c2p(0,0),color=RED),run_time=.6)
 def s05(self):
  sigma=ValueTracker(-2);items=[]
  self.show(e(r's=\sigma+it\quad\Rightarrow\quad |(x/n)^s|=(x/n)^\sigma',2.6,35),run_time=.7)
  for x,y,col,label in [(-3.6,1.625,TEAL,'n=4 · x/n=1.625'),(3.6,.8125,BLUE,'n=8 · x/n=0.8125')]:
   a=Axes(x_range=[-3,3,1],y_range=[0,4.5,1],x_length=5.8,y_length=3,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([x,.3,0])
   curve=a.plot(lambda q:y**q,x_range=[-3,3],color=col);dot=Dot(color=GOLD)
   dot.add_updater(lambda m,dt=0,a=a,y=y:m.move_to(a.c2p(sigma.get_value(),y**sigma.get_value())))
   items.append(dot);self.show(a,curve,t(label,1.95,25,col,x=x,width=6),t('σ',-1.55,24,MUTED,x=x+2.8),run_time=.5);self.add(dot)
   direction=LEFT if y>1 else RIGHT;self.add(Arrow([x-direction[0]*1.1,-.9,0],[x+direction[0]*1.1,-.9,0],buff=0,color=col),t('크기 감소',-2.15,26,col,x=x))
  self.play(sigma.animate.set_value(2),run_time=4,rate_func=linear)
  for dot in items:dot.clear_updaters()
  self.show(e(r'\sigma\to-\infty:\;1.625^\sigma\to0\qquad\sigma\to+\infty:\;0.8125^\sigma\to0',-2.7,26,GOLD),run_time=.6)
 def s06(self):
  self.show(t('n < x : 왼쪽으로 닫기',2.65,28,TEAL,x=-3.6),t('n > x : 오른쪽으로 닫기',2.65,28,BLUE,x=3.6),run_time=.6)
  for x,left,col in [(-3.6,True,TEAL),(3.6,False,BLUE)]:
   a=plane(x,6.2,3.6);self.add(a);c=a.c2p(.8,0);lo=a.c2p(.8,-1.7);hi=a.c2p(.8,1.7)
   self.play(GrowArrow(Arrow(lo,hi,buff=0,color=PURPLE)),run_time=.6)
   side=-1 if left else 2;path=VMobject(color=col).set_points_as_corners([hi,a.c2p(side,1.7),a.c2p(side,-1.7),lo]);self.play(Create(path),run_time=1)
   self.add(Arrow(a.c2p((.8+side)/2+.15,1.7),a.c2p((.8+side)/2-.15 if left else (.8+side)/2+.45,1.7),buff=0,color=col,stroke_width=3))
  self.to(45)
  for x,left,col in [(-3.6,True,TEAL),(3.6,False,BLUE)]:
   a=plane(x,6.2,3.6);dot=Dot(a.c2p(0,0),color=RED,radius=.09);self.show(dot,e('0',size=24,color=RED).next_to(dot,DOWN,buff=.14),t('원점 포함 · 반시계 방향' if left else '원점 제외 · 시계 방향',-2.1,25,col,x=x,width=6.5),run_time=.6)
  self.show(t('유한 경로는 개념도 · 보조 경로의 기여는 극한에서 처리',-2.7,20,MUTED),run_time=.5)
 def s07(self):
  self.show(e(r'I_n(x)=\frac1{2\pi i}\lim_{T\to\infty}\int_{c-iT}^{c+iT}\frac{(x/n)^s}{s}\,ds',2.2,39,PURPLE),e(r'\underset{s=0}{\operatorname{Res}}\frac{(x/n)^s}{s}=(x/n)^0=1',.7,42,GOLD),run_time=.9)
  self.show(e(r'n<x:\quad I_n(x)=1',-1.05,48,TEAL,x=-3.6,width=6.6),e(r'n>x:\quad I_n(x)=0',-1.05,48,BLUE,x=3.6,width=6.6),t('c>0 · x>0 · x는 자연수가 아님 · 수직 적분은 대칭 극한',-2.5,24,MUTED),run_time=1)
 def s08(self):
  top=coefficient_bars(DIV,1.15,BLUE);bot=coefficient_bars([v if n<6.5 else 0 for n,v in enumerate(DIV,1)],-1.2,TEAL)
  self.show(top,t('원래 계수 a(n)=d(n)',2.65,27,BLUE),run_time=.6)
  masks=VGroup(*[t('1' if n<6.5 else '0',0,25,TEAL if n<6.5 else MUTED,x=-6.05+(n-1)*1.1) for n in range(1,13)])
  self.show(masks,run_time=.8);self.show(bot,e(r'\sum_{n<6.5}d(n)=1+2+2+3+2+4=14',-2.4,28,GOLD),run_time=1)
 def s09(self):
  self.show(e(r'I_n(x)=\mathbf{1}_{n<x}',2.2,48,TEAL),e(r'\sum_{n\ge1}a(n)I_n(x)',.8,43,BLUE),run_time=.8)
  self.show(e(r'=\frac1{2\pi i}\lim_{T\to\infty}\int_{c-iT}^{c+iT}\left(\sum_{n\ge1}\frac{a(n)}{n^s}\right)\frac{x^s}{s}\,ds',-.5,38),run_time=1);self.to(73)
  self.clear();self.show(e(r'\boxed{\sum_{n<x}a(n)=\frac1{2\pi i}\lim_{T\to\infty}\int_{c-iT}^{c+iT}F(s)\frac{x^s}{s}\,ds}',.8,43,GOLD),t('페론 공식  ·  Perron’s formula',-1,35,TEAL),t('x>0, x∉ℕ · c는 절대수렴 영역 · 극한과 교환의 조건 아래',-2.3,23,MUTED),run_time=.8)
 def s10(self):
  self.show(e(r'F(s)=\sum_{n\ge1}\frac{a(n)}{n^s}',2.15,45,BLUE),e(r'a(n)=\Lambda(n)\quad\Rightarrow\quad F(s)=-\frac{\zeta\prime(s)}{\zeta(s)}',.55,45,TEAL),run_time=1);self.to(81)
  self.show(e(r'\psi(x)=\sum_{n<x}\Lambda(n)=\frac1{2\pi i}\lim_{T\to\infty}\int_{c-iT}^{c+iT}-\frac{\zeta\prime(s)}{\zeta(s)}\frac{x^s}{s}\,ds',-1.25,36,GOLD),t('c>1 · x는 자연수가 아님',-2.55,24,MUTED),run_time=1)
 def s11(self):
  a=zero_plane();self.show(a,zero_dots(a),run_time=.7);c=Line(a.c2p(2,-30),a.c2p(2,30),color=PURPLE,stroke_width=4);self.play(Create(c),run_time=.6)
  self.show(t('기존 경로 c>1',2.7,25,PURPLE,x=4),t('T는 영점의 높이를 피해서 선택',-2.55,23,MUTED),Dot(a.c2p(1,0),color=GOLD,radius=.11),run_time=.6)
  new=Line(a.c2p(.75,-30),a.c2p(.75,30),color=TEAL,stroke_width=4);self.play(Transform(c,new),run_time=1.7)
  self.show(DashedLine(a.c2p(.75,30),a.c2p(2,30),color=MUTED),DashedLine(a.c2p(.75,-30),a.c2p(2,-30),color=MUTED),e(r's=1',size=27,color=GOLD).next_to(Dot(a.c2p(1,0)),RIGHT),t('경로 사이의 극점 기여 + 남은 경로 적분',2.7,25,TEAL,x=-2.5,width=8),run_time=.7)
 def s12(self):
  self.show(e(r's=1',1.1,70,RED),Circle(radius=.8,color=GOLD).move_to([0,1.1,0]),run_time=.7);self.play(self.camera.frame.animate.set_width(11),run_time=1.2);self.to(97);self.clear();self.play(self.camera.frame.animate.set_width(16),run_time=.6)
  self.show(e(r'-\frac{\zeta\prime(s)}{\zeta(s)}=\frac1{s-1}+h(s)',1.5,53,RED),t('h(s)는 s=1 주변에서 해석적',.15,25,MUTED),run_time=.8);self.to(102)
  self.show(e(r'\underset{s=1}{\operatorname{Res}}\left[-\frac{\zeta\prime(s)}{\zeta(s)}\frac{x^s}{s}\right]=\left.\frac{x^s}{s}\right|_{s=1}=x',-1.45,45,GOLD),run_time=1)
 def s13(self):
  a,graph=series_plot('psi',100,TEAL);line=Line(a.c2p(0,0),a.c2p(100,100),color=GOLD,stroke_width=3)
  self.show(a,graph,e(r'\underset{s=1}{\operatorname{Res}}=x',2.6,39,GOLD),run_time=.7);self.play(Create(line),run_time=1.5);self.show(e(r'y=x',size=30,color=GOLD).next_to(a.c2p(82,82),UP),e(r'\psi(x)',size=30,color=TEAL).next_to(a.c2p(55,values['psi'][55]),DOWN),run_time=.6);self.to(115)
  self.show(e(r'\psi(x)=x+R(x)',-2.55,36,PURPLE),run_time=.7)
 def s14(self):
  a=zero_plane();self.show(a,zero_dots(a),run_time=.7)
  line=Line(a.c2p(1,-31),a.c2p(1,31),color=GOLD,stroke_width=3);pole=Dot(a.c2p(1,0),color=RED,radius=.11)
  self.show(line,pole,e(r'\zeta(1+it)\ne0\quad(t\ne0)',2.65,37,GOLD),t('s=1은 영점이 아니라 극점',.5,24,RED,x=4,width=5),run_time=.8)
  self.to(125);self.show(e(r'\text{zero-free line}\; +\;\text{estimates}\quad\Longrightarrow\quad R(x)=o(x)',-2.55,30,TEAL),t('표시한 점은 실제 비자명 영점 중 일부',-2.05,21,MUTED),run_time=.7)
 def s15(self):
  a=Axes(x_range=[0,10000,2500],y_range=[-.7,.15,.2],x_length=12,y_length=3.5,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([0,.1,0]);nn=np.arange(2,10001);err=(values['psi'][nn]-nn)/nn
  a.add(ticks(a,[0,2500,5000,7500,10000],[-.6,-.4,-.2,0]));curve=polyline(a,nn,err,RED);self.show(a,curve,e(r'\frac{\psi(x)}x=1+\frac{R(x)}x\;\longrightarrow\;1',2.55,43,TEAL),t('상대 오차'+' (ψ(x)−x)/x · 실제 데이터, x≤10,000',2.0,18,MUTED),run_time=1)
  self.show(e(r'\lim_{x\to\infty}\frac{\psi(x)}x=1',-2.5,24,GOLD),run_time=.7)
 def s16(self):
  self.show(e(r'\psi(x)=\vartheta(x)+\sum_{\substack{p^k\le x\\k\ge2}}\ln p',2.05,45),e(r'\psi(x)-\vartheta(x)=O(\sqrt{x}\,(\ln x)^2)=o(x)',.7,33,MUTED),run_time=.9)
  self.show(e(r'\psi(x)\sim x\quad\Longrightarrow\quad\vartheta(x)\sim x',-.5,42,TEAL),run_time=.8);self.to(144);self.clear()
  self.show(t('부분합 공식으로 로그 가중치 제거',2.55,29,TEAL),e(r'\pi(x)=\frac{\vartheta(x)}{\ln x}+\int_2^x\frac{\vartheta(t)}{t(\ln t)^2}\,dt',1.15,42),e(r'\boxed{\pi(x)\sim\frac{x}{\ln x}}',-1,62,GOLD),run_time=1);self.to(150);self.show(t('소수 정리  ·  Prime Number Theorem',-2.55,29,GOLD),run_time=.6)
 def s17(self):
  self.show(e(r'\sum_{n\ge1}\frac{a(n)}{n^s}\quad\longrightarrow\quad\sum_{n<x}a(n)',1.8,48,PURPLE),run_time=.8);self.to(156)
  self.show(e(r'\zeta(s)^2=\sum_{n\ge1}\frac{d(n)}{n^s}',.1,49,GOLD),coefficient_bars(DIV,-1.5,GOLD),run_time=.9)
 def s18(self):
  for x,k,col in [(-3.6,1,BLUE),(3.6,2,RED)]:
   a=Axes(x_range=[.3,2,.5],y_range=[0,5,1],x_length=5.4,y_length=3.3,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([x,.2,0]);curve=a.plot(lambda s:1/(s-1)**k,x_range=[1+5**(-1/k),2],color=col)
   self.show(a,curve,DashedLine(a.c2p(1,0),a.c2p(1,5),color=MUTED),e(r'\zeta(s)' if k==1 else r'\zeta(s)^2',2.55,43,col,x=x),e(r'\sim\frac1{s-1}' if k==1 else r'\sim\frac1{(s-1)^2}',-2.2,36,col,x=x),run_time=.8)
  self.show(t('s→1⁺에서의 국소적 크기 · 같은 위치, 다른 차수',-2.75,21,MUTED),run_time=.5)
 def s19(self):
  self.show(e(r'\zeta(s)^2=\frac1{(s-1)^2}+\frac{2\gamma}{s-1}+\cdots',2.2,42,RED),e(r'\underset{s=1}{\operatorname{Res}}\frac{\zeta(s)^2x^s}{s}=\left.\frac{d}{ds}\frac{x^s}{s}\right|_{s=1}+2\gamma x',.7,40),run_time=.9)
  self.to(169);self.show(e(r'=x\ln x+(2\gamma-1)x',-.7,47,GOLD),e(r'D(x)=\sum_{n\le x}d(n)\sim x\ln x',-2.2,43,TEAL),run_time=1)
 def s20(self):
  a=Axes(x_range=[0,10000,2500],y_range=[0,11,2],x_length=12,y_length=3.2,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([0,.35,0]);nn=np.arange(2,10001);actual=values['divisor_sum'][nn]/nn;a.add(ticks(a,[0,2500,5000,7500,10000],[0,5,10]))
  self.show(a,polyline(a,nn,actual,BLUE),polyline(a,nn,np.log(nn),GOLD),t('실제 평균 D(N)/N',2.65,27,BLUE,x=-3.5),t('주된 증가 경향 ln N',2.65,27,GOLD,x=3.5),e(r'\frac1N\sum_{n\le N}d(n)\sim\ln N',-2.25,33),run_time=1)
  self.show(t(f'N=10,000   평균 {actual[-1]:.4f}   ·   ln N={np.log(10000):.4f}',-2.8,16,MUTED),run_time=.6)
 def s21(self):
  for x,k,col in [(-4.8,1,BLUE),(0,2,TEAL),(4.8,3,GOLD)]:
   self.show(e(r'\zeta(s)'+('' if k==1 else f'^{k}'),2.2,43,col,x=x,width=4),e(r'\frac1{(s-1)^{'+str(k)+'}}',.8,40,col,x=x,width=4),e(r'\downarrow',-.25,35,MUTED,x=x),e([r'x',r'x\ln x',r'\frac12x(\ln x)^2'][k-1],-1.4,40,col,x=x,width=4.4),run_time=.7)
  self.show(t('극점의 주된 부분 → 누적합의 주항 · 잔여항 추정 조건 아래',-2.6,25,MUTED),run_time=.7)
 def s22(self):
  a,graph=series_plot('psi',100,TEAL);self.show(a,graph,Line(a.c2p(0,0),a.c2p(100,100),color=GOLD),e(r'\psi(x)\sim x',2.6,43,GOLD),run_time=.8);self.to(198);self.clear()
  a=Axes(x_range=[0,100,25],y_range=[-10,6,4],x_length=6.8,y_length=3.7,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([3.6,.1,0]);nn=np.arange(1,101)
  a.add(ticks(a,[0,25,50,75,100],[-8,-4,0,4]));z=zero_plane(-3.7,5.8);self.show(z,zero_dots(z),a,polyline(a,nn,values['psi'][nn]-nn,RED),e(r'\zeta(\rho)=0',2.65,37,BLUE,x=-3.7,width=6),e(r'E(x)=\psi(x)-x',2.65,37,RED,x=3.6,width=7),t('영점의 위치와 분포의 변동은 어떻게 연결될까?',-2.55,29,INK),run_time=1)

values=np.load(HERE/'math_values.npz')
def coefficient_bars(nums,y,col):
 g=VGroup();mx=max(nums) or 1
 for i,v in enumerate(nums):
  x=-6.05+i*1.1;h=v/mx*1.05
  if h:g.add(Rectangle(width=.7,height=h,stroke_width=0,fill_color=col,fill_opacity=.85).move_to([x,y+h/2,0]))
  g.add(t(str(i+1),y-.23,18,MUTED,x=x))
 return g

def plane(x=0,w=6,h=4):
 a=Axes(x_range=[-1.5,2.5,1],y_range=[-2.5,2.5,1],x_length=w,y_length=h,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([x,0,0]);return a

def zero_plane(x=0,w=11):
 a=Axes(x_range=[-.3,2.3,.5],y_range=[-33,33,10],x_length=w,y_length=4.1,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([x,0,0])
 for n in [-30,-15,15,30]:a.add(t(str(n),size=16,color=MUTED).move_to(a.c2p(0,n)+LEFT*.25))
 for n in [0,.5,1,1.5,2]:a.add(t(str(n),size=19,color=MUTED).move_to(a.c2p(n,0)+DOWN*.25))
 return a

def zero_dots(a):return VGroup(*[Dot(a.c2p(z.real,z.imag),radius=.065,color=BLUE) for z in np.concatenate([values['zeros'],values['zeros'].conjugate()])])

def polyline(a,x,y,col):
 idx=np.unique(np.linspace(0,len(x)-1,min(len(x),1800)).astype(int));return VMobject(color=col,stroke_width=2).set_points_as_corners([a.c2p(float(x[i]),float(y[i])) for i in idx])

def series_plot(key,N,col):
 a=Axes(x_range=[0,N,N/4],y_range=[0,N,N/4],x_length=12,y_length=3.8,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([0,.1,0]);xx=[];yy=[]
 for n in range(N+1):
  if n:xx.append(n);yy.append(values[key][n-1])
  xx.append(n);yy.append(values[key][n])
 a.add(ticks(a,[0,25,50,75,100],[25,50,75,100]));return a,polyline(a,np.array(xx),np.array(yy),col)

def ticks(a,xs,ys):
 g=VGroup()
 for x in xs:g.add(t(f'{x:,}',size=17,color=MUTED).move_to(a.c2p(x,a.y_range[0])+DOWN*.2))
 for y in ys:g.add(t(f'{y:g}',size=17,color=MUTED).move_to(a.c2p(a.x_range[0],y)+LEFT*.3))
 return g

for i in range(22):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
