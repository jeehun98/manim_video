"""Analytic number theory, Chapter 3. 152s, 16:9, native landscape layout."""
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
config.tex_dir=str(ROOT/'media/analytic_number_theory_03/tex')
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
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 3',4.12,16,MUTED)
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
  prime=VGroup(Circle(radius=.42,color=BLUE,fill_color=BLUE,fill_opacity=.12).move_to([0,2.45,0]),e('2',2.45,38,BLUE));self.show(prime)
  self.to(4)
  xs=np.linspace(-5.6,5.6,5);cards=VGroup()
  for k in range(1,5):cards.add(number_card(2**k,xs[k],1.05,BLUE),e(rf'2^{k}',1.85,25,MUTED,x=xs[k]))
  self.play(LaggedStart(*[FadeIn(m) for m in cards],lag_ratio=.08),run_time=2)
  self.to(10)
  self.show(number_card(1,xs[0],1.05,BLUE),e('2^0',1.85,25,MUTED,x=xs[0]),run_time=.5)
  row=fraction_row([1,2,4,8,16],y=-.6);self.show(row,run_time=1)
  self.show(t('공비 2⁻ˢ · 처음 항은 2⁰ = 1',-2.2,30,PURPLE),e(r's>1',-2.75,22,MUTED,x=6.4),run_time=.6)
 def s02(self):
  left=e(r'1+2^{-s}+2^{-2s}+\cdots',1.8,35,BLUE,x=-3.6,width=6.7);self.show(left)
  self.show(e(r'\sum_{k=0}^{\infty}2^{-ks}=\frac1{1-2^{-s}}',.35,40,BLUE,x=-3.6,width=6.7),t('공비 2⁻ˢ',-1.15,27,MUTED,x=-3.6),run_time=.8)
  self.to(19)
  self.show(e(r'1+3^{-s}+3^{-2s}+\cdots',1.8,35,PURPLE,x=3.6,width=6.7),e(r'\sum_{k=0}^{\infty}3^{-ks}=\frac1{1-3^{-s}}',.35,40,PURPLE,x=3.6,width=6.7),t('공비 3⁻ˢ',-1.15,27,MUTED,x=3.6),run_time=.9)
  self.show(t('같은 등비급수 구조 · 실수 s > 1',-2.5,26,MUTED),run_time=.5)
 def s03(self):
  self.show(e(r'\frac1{1-2^{-s}}\times\frac1{1-3^{-s}}',1.9,41,TEAL,x=3.25,width=7),run_time=.7);self.to(27)
  g=power_grid(x=-3.7,y=-.1,cell=.76);self.play(LaggedStart(*[FadeIn(m) for m in g],lag_ratio=.006),run_time=1.5)
  self.show(t('2의 거듭제곱 × 3의 거듭제곱',-2.65,24,MUTED,x=-3.5,width=7),run_time=.6)
  self.to(34)
  row=SurroundingRectangle(g.rows[1],buff=.02,color=PURPLE);col=SurroundingRectangle(g.cols[2],buff=.02,color=BLUE)
  self.play(Create(row),Create(col),g.cells[(1,2)].animate.set_fill(GOLD,.85),run_time=.8)
  self.show(e(r'2^2\times3^1=12',.15,43,GOLD,x=3.25,width=6.8),e(r'\frac1{4^s}\cdot\frac1{3^s}=\frac1{12^s}',-1.5,42,TEAL,x=3.25,width=6.8),run_time=.8)
 def s04(self):
  old=ordinary_grid(x=-3.7,y=.1,cell=.35);new=power_grid(x=3.4,y=.1,cell=.78)
  self.show(old,new,t('제타함수의 제곱',2.65,27,MUTED,x=-3.7,width=6.5),t('소수별 급수의 곱',2.65,27,MUTED,x=3.4,width=6.5),run_time=.8)
  self.play(*[old.cells[(d,12//d)].animate.set_fill(GOLD,.9) for d in [1,2,3,4,6,12]],new.cells[(1,2)].animate.set_fill(GOLD,.9),run_time=.8)
  self.show(e(r'\frac6{12^s}',-2.45,39,GOLD,x=-3.7),e(r'\frac1{12^s}',-2.45,39,TEAL,x=3.4),run_time=.6)
  self.to(47)
  self.play(old.animate.set_opacity(.3),run_time=.5)
  self.show(e(r'12=2^2\times3',-.1,47,TEAL,x=-3.6,width=6.5),t('소수의 지수 조합은 유일하다',-1.3,24,TEAL,x=-3.6,width=6.5),run_time=.7)
 def s05(self):
  old=None
  for primes,target in [([2,3],54),([2,3,5],56),([2,3,5,7],58),([2,3,5,7,11,13,17,19,23,29,31],62)]:
   obj=generated_numbers(primes)
   if old:self.play(ReplacementTransform(old,obj),run_time=.65)
   else:self.show(obj,run_time=.65)
   old=obj;self.to(target)
  self.show(e(r'\zeta(s)=1+\frac1{2^s}+\frac1{3^s}+\cdots',-2.45,29,TEAL),run_time=.7)
 def s06(self):
  formula=e(r'\sum_{n=1}^{\infty}\frac1{n^s}=\prod_{p\ \mathrm{prime}}\frac1{1-p^{-s}}',.55,56,TEAL)
  self.show(formula,t('자연수 전체의 무한합',2.2,29,BLUE,x=-3.5),t('소수별 인수의 무한곱',2.2,29,RED,x=3.6),t('실수 s > 1',-1.3,26,MUTED),run_time=1.1)
  self.to(72)
  self.show(SurroundingRectangle(formula,buff=.4,color=TEAL,stroke_width=1.3),t('오일러 곱 공식',-2.35,35,TEAL),run_time=.7)
 def s07(self):
  top=e(r'\zeta(s)=\prod_p(1-p^{-s})^{-1}',1.95,43,TEAL);self.show(top);self.to(79)
  middle=e(r'\ln\zeta(s)=-\sum_p\ln(1-p^{-s})',.55,43,PURPLE);self.show(middle,run_time=.8)
  self.to(82)
  self.show(e(r'-\ln(1-u)=\sum_{k=1}^{\infty}\frac{u^k}{k}\quad(0<u<1)',-1.05,35,MUTED),run_time=.8)
  self.show(e(r'\ln\zeta(s)=\sum_p\sum_{k=1}^{\infty}\frac1{kp^{ks}}',-2.3,34,TEAL),run_time=1)
 def s08(self):
  rows=VGroup()
  for i,p in enumerate([2,3,5]):
   y=1.8-i*1.05;rows.add(e(str(p),y,28,MUTED,x=-6.4),e(rf'\frac1{{{p}^s}}',y,36,RED,x=-4.8),e(rf'\frac1{{2\cdot{p*p}^s}}+\frac1{{3\cdot{p**3}^s}}+\frac1{{4\cdot{p**4}^s}}+\cdots',y,34,TEAL,x=1.8,width=9.5))
  self.show(rows,run_time=.7)
  redbox=Rectangle(width=1.8,height=3.25,color=RED,stroke_width=1.3).move_to([-4.8,.75,0]);greenbox=Rectangle(width=10.1,height=3.25,color=TEAL,stroke_width=1.3).move_to([1.7,.75,0])
  self.show(redbox,greenbox,t('k = 1 : 소수 자체',-1.4,25,RED,x=-4.7,width=4.5),t('k ≥ 2 : 소수의 제곱 이상',-1.4,25,TEAL,x=1.8,width=8),run_time=.7)
  self.show(e(r'\ln\zeta(s)=\underbrace{\sum_p p^{-s}}_{P(s)}+\underbrace{\sum_p\sum_{k\ge2}\frac1{kp^{ks}}}_{R(s)}',-2.25,30,INK),run_time=.7)
 def s09(self):
  a1=plot_axes(110,-3.8,BLUE);a2=plot_axes(5,3.8,TEAL)
  c1=a1.plot(lambda x:Z(x),x_range=[1.01,2,.005],color=BLUE,use_smoothing=False);c2=a2.plot(lambda x:np.log(Z(x)),x_range=[1.01,2,.005],color=TEAL,use_smoothing=False)
  self.show(a1,a2,c1,c2,t('ζ(s)',2.6,29,BLUE,x=-3.8),t('ln ζ(s)',2.6,29,TEAL,x=3.8),t('다른 세로 척도 · 실수 s > 1',-1.8,21,MUTED),run_time=.8)
  s=ValueTracker(2);dots=VGroup(Dot(a1.c2p(2,Z(2)),color=PURPLE,radius=.07),Dot(a2.c2p(2,np.log(Z(2))),color=PURPLE,radius=.07))
  dots.add_updater(lambda g:[g[i].move_to(a.c2p(s.get_value(),Z(s.get_value()) if i==0 else np.log(Z(s.get_value())))) for i,a in enumerate([a1,a2])])
  value=DecimalNumber(2,num_decimal_places=3,font_size=27,color=PURPLE).move_to([0,2.65,0]);value.add_updater(lambda m:m.set_value(s.get_value()));self.add(dots,value,e('s=',2.65,25,PURPLE,x=-.85))
  self.play(s.animate.set_value(1.15),run_time=3.6,rate_func=linear);self.to(102)
  self.play(s.animate.set_value(1.01),run_time=4.4,rate_func=linear);dots.clear_updaters();value.clear_updaters()
  self.show(e(r'\zeta(s)\ge\int_1^{\infty}x^{-s}\,dx=\frac1{s-1}\longrightarrow\infty',-2.45,31,BLUE),run_time=.6)
 def s10(self):
  self.show(e(r'R(s)=\sum_p\sum_{k\ge2}\frac1{kp^{ks}}',2.15,39,TEAL),t('s > 1、 k ≥ 2'.replace('、',' ·'),2.7,22,MUTED,x=5.2,width=3.5),run_time=.5)
  self.show(e(r'R(s)\le\frac12\sum_p\sum_{k\ge2}p^{-ks}\le\frac12\sum_p\frac1{p(p-1)}',.8,38,TEAL),t('1/k ≤ 1/2 · 등비급수의 합',-.05,23,MUTED),run_time=.8)
  self.show(e(r'\le\frac12\sum_{n=2}^{\infty}\left(\frac1{n-1}-\frac1n\right)=\frac12<1',-1.25,39,GOLD),run_time=.8)
  self.show(t('중간 항이 상쇄되는 망원급수 · s에 관계없는 상한',-2.55,25,MUTED),run_time=.6)
 def s11(self):
  s=ValueTracker(1.6);bars=decomposition_bars(1.6);note=t('수치 예시 · R은 p≤200,000으로 근사, P=ln ζ−R',2.0,18,MUTED);self.show(bars,t('ln ζ(s) = P(s) + R(s)',2.6,31,INK),note,run_time=.7)
  def upd(g):
   sigma=s.get_value();vals=[np.log(Z(sigma)),np.log(Z(sigma))-R(sigma),R(sigma)]
   for bar,v in zip(g.bars,vals):h=max(.001,v*.65);bar.stretch_to_fit_height(h).move_to([bar.get_x(),-1.8+h/2,0])
   for label,v,bar in zip(g.values,vals,g.bars):label.set_value(v).move_to([bar.get_x(),bar.get_top()[1]+.25,0])
  bars.add_updater(upd)
  self.play(s.animate.set_value(1.01),run_time=3.6,rate_func=linear);bars.clear_updaters();self.to(123)
  self.show(e(r'P(s)\ge\ln\zeta(s)-\frac12\longrightarrow\infty',-2.6,33,RED),run_time=.6)
  self.play(FadeOut(bars),FadeOut(note),run_time=.35)
  self.show(e(r'\sum_p\frac1p\ \ge\ P(s)\ \longrightarrow\infty',.25,57,RED),t('따라서 소수 역수의 합도 발산',-1.35,29,RED),run_time=.7)
 def s12(self):
  g=VGroup();left=-6.3;w=12.6;N=64
  for y,name,col,vals in [(1.65,'자연수',BLUE,range(1,65)),(.1,'소수',RED,[p for p in PRIMES if p<=64]),(-1.45,'2의 거듭제곱',GOLD,[1,2,4,8,16,32,64])]:
   g.add(t(name,y+.47,25,col,x=-5.1,width=3),Line([left,y,0],[left+w,y,0],color=MUTED,stroke_width=1))
   for n in vals:g.add(Line([left+w*n/N,y,0],[left+w*n/N,y+.3,0],color=col,stroke_width=1.5))
   g.add(t('역수 합 : 수렴' if col==GOLD else '역수 합 : 발산',y-.4,23,col,x=4.8,width=4.8))
  self.show(g,e(r'\sum_p\frac1p=\infty\qquad\qquad\sum_{k=0}^{\infty}2^{-k}=2',-2.48,26,INK),run_time=1)
 def s13(self):
  old=coefficient_chart(np.ones(32),BLUE);label=t('ζ(s) : 모든 자연수의 계수가 1',2.65,28,BLUE);self.show(old,label,run_time=.7);self.to(141)
  new=coefficient_chart(LOGCOEF[1:33],None)
  self.play(ReplacementTransform(old,new),Transform(label,t('ln ζ(s) : 소수 거듭제곱 pᵏ에서만 계수 1/k',2.65,25,TEAL)),run_time=1.2)
  self.show(e(r'\ln\zeta(s)=\sum_p\sum_{k\ge1}\frac{1/k}{(p^k)^s}',-2.45,29,TEAL),run_time=.7)
  self.to(147);self.clear()
  self.show(e(r'\ln\zeta(s)=\sum_p\sum_{k\ge1}\frac1{kp^{ks}}',1.3,46,TEAL),Arrow([0,.5,0],[0,-.35,0],color=MUTED),e(r'\frac{d}{ds}\ln\zeta(s)=\ ?',-1.3,57,PURPLE),run_time=.9)

D=np.load(HERE/'math_values.npz');PRIMES=D['primes'];LOGCOEF=D['log_coefficients']
from scipy.special import zeta as hzeta
def Z(s):return float(hzeta(s,1))
def R(s):return float(np.interp(s,D['s'],D['R']))
def number_card(n,x,y,color):return VGroup(RoundedRectangle(width=1.65,height=.8,corner_radius=.06,color=color,stroke_width=1.4,fill_color=color,fill_opacity=.05).move_to([x,y,0]),e(str(n),y,34,color,x=x))
def fraction_row(ns,y):
 xs=np.linspace(-5.6,5.6,len(ns));g=VGroup()
 for i,(n,x) in enumerate(zip(ns,xs)):
  g.add(e(rf'\frac1{{{n}^s}}',y,39,BLUE,x=x))
  if i<len(ns)-1:g.add(e('+',y,27,MUTED,x=(x+xs[i+1])/2))
 return g

def power_grid(x,y,cell):
 g=VGroup();g.cells={};g.rows=[VGroup() for _ in range(5)];g.cols=[VGroup() for _ in range(5)]
 for b in range(5):
  for a in range(5):
   px=x+(a-2)*cell;py=y+(2-b)*cell;rect=Rectangle(width=cell*.94,height=cell*.94,color=DIM,stroke_width=.7,fill_color='#1D2A3A',fill_opacity=.8).move_to([px,py,0]);g.cells[(b,a)]=rect;g.rows[b].add(rect);g.cols[a].add(rect)
   g.add(rect,e(str(2**a*3**b),py,23,MUTED,x=px,width=cell*.86))
 for k in range(5):g.add(e(str(2**k),y+2.85*cell,23,BLUE,x=x+(k-2)*cell,width=cell*.9),e(str(3**k),y+(2-k)*cell,23,PURPLE,x=x-2.9*cell,width=cell*.9))
 return g

def ordinary_grid(x,y,cell):
 g=VGroup();g.cells={}
 for m in range(1,13):
  for n in range(1,13):
   px=x+(n-6.5)*cell;py=y+(6.5-m)*cell;rect=Rectangle(width=cell*.94,height=cell*.94,color=DIM,stroke_width=.5,fill_color='#1D2A3A',fill_opacity=.8).move_to([px,py,0]);g.cells[(m,n)]=rect;g.add(rect)
 for k in range(1,13):g.add(e(str(k),y+6.4*cell,16,BLUE,x=x+(k-6.5)*cell),e(str(k),y+(6.5-k)*cell,16,PURPLE,x=x-6.4*cell))
 return g

def generated_numbers(primes):
 g=VGroup();active=[]
 for n in range(1,33):
  rem=n
  for p in primes:
   while rem%p==0:rem//=p
  on=rem==1;active.append(on);x=-5.6+((n-1)%8)*1.6;y=1.55-((n-1)//8)*.95
  g.add(RoundedRectangle(width=1.42,height=.72,corner_radius=.06,color=TEAL if on else DIM,stroke_width=1,fill_color=TEAL if on else '#1D2A3A',fill_opacity=.65 if on else .4).move_to([x,y,0]),e(str(n),y,29,INK if on else MUTED,x=x))
 g.add(t('포함한 소수 : '+', '.join(map(str,primes)),2.65,23,TEAL),t(f'표시 범위 1–32 · 생성된 수 {sum(active)}/32',-1.95,23,MUTED))
 return g

def plot_axes(maxy,x,color):
 a=Axes(x_range=[1,2,.25],y_range=[0,maxy,maxy/4],x_length=5.7,y_length=3.2,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([x,.25,0])
 for k in [1,1.5,2]:a.add(e(str(k),size=20,color=MUTED).move_to(a.c2p(k,0)+DOWN*.25))
 for v in [0,maxy/2,maxy]:a.add(e(str(int(v)) if v==int(v) else str(v),size=18,color=MUTED).move_to(a.c2p(1,v)+LEFT*.3))
 return a

def decomposition_bars(s):
 g=VGroup();g.bars=VGroup();g.values=VGroup();xs=[-4.4,0,4.4];vals=[np.log(Z(s)),np.log(Z(s))-R(s),R(s)];colors=[BLUE,RED,TEAL]
 g.add(Line([-6.6,-1.8,0],[6.6,-1.8,0],color=MUTED,stroke_width=1))
 for x,v,col,label in zip(xs,vals,colors,['ln ζ(s)','P(s)','R(s)']):
  h=v*.65;bar=Rectangle(width=1.8,height=h,stroke_width=0,fill_color=col,fill_opacity=.8).move_to([x,-1.8+h/2,0]);g.bars.add(bar);g.values.add(DecimalNumber(v,num_decimal_places=3,font_size=27,color=col).move_to([x,-1.8+h+.25,0]));g.add(t(label,-2.15,26,col,x=x))
 g.add(g.bars,g.values,e('=',.1,35,MUTED,x=-2.2),e('+',.1,35,MUTED,x=2.2),DashedLine([3.4,-1.8+.5*.65,0],[5.4,-1.8+.5*.65,0],color=TEAL),t('R(s) ≤ 1/2',-.85,23,TEAL,x=4.4,width=3.4))
 return g

def coefficient_chart(values,color):
 g=VGroup();base=-1.2;height=2.4;xs=np.linspace(-6.4,6.4,32)
 g.add(Line([-6.7,base,0],[6.7,base,0],color=MUTED,stroke_width=1))
 for n,(x,v) in enumerate(zip(xs,values),1):
  col=color if color else RED if n in PRIMES else TEAL
  if v:g.add(Rectangle(width=.27,height=v*height,stroke_width=0,fill_color=col,fill_opacity=.9).move_to([x,base+v*height/2,0]))
  else:g.add(Dot([x,base,0],radius=.025,color=DIM))
  if n in [1,2,4,8,12,16,20,24,28,32]:g.add(e(str(n),base-.3,18,MUTED,x=x))
 if not color:g.add(e(r'4=2^2:\ \frac12\qquad8=2^3:\ \frac13\qquad12:\ 0',1.75,27,MUTED))
 return g

for i in range(13):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
