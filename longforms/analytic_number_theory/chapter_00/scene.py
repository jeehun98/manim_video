"""Analytic number theory, Chapter 0. 120s, 16:9, native landscape layout."""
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
BLUE,RED,GOLD,GREEN,INK,MUTED,DIM='#58C4DD','#FC6255','#F5D76E','#83C167','#ECECE6','#A0A6B0','#343A45'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def t(s,y=0,size=30,color=INK,x=0,width=14.4):return text(s,x,y,size,color,width)
def e(s,y=0,size=47,color=INK,x=0,width=14.4):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
TEAL='#55BBA8'
BLUE='#71A7E8'
D=np.load(HERE/'math_values.npz');H=D['harmonic'];DIV=D['divisors'];PRIME=D['prime'];PRIME_SUM=D['prime_reciprocal']
def axes(xmax,ymin,ymax,center=(0,0),w=12,h=4,step=1,xmin=0,loglabels=False,base=10):
 a=Axes(x_range=[xmin,xmax,step],y_range=[ymin,ymax,(ymax-ymin)/4],x_length=w,y_length=h,tips=False,axis_config=dict(color=MUTED,stroke_width=1.2)).move_to([*center,0])
 labels=VGroup(*[e(f'{int(base**v):,}' if loglabels else str(int(v)),size=21,color=MUTED).move_to(a.c2p(v,ymin)+DOWN*.3) for v in np.arange(xmin,xmax+.01,step)])
 return a,labels
def poly(a,x,y,color):return VMobject(color=color,stroke_width=2.8).set_points_as_corners([a.c2p(float(u),float(v)) for u,v in zip(x,y)])
def distribution(n,powers):
 g=VGroup();left=-6.5;width=13
 for y,name,col in [(1.15,'자연수',BLUE),(-.6,'2의 거듭제곱' if powers else '소수',GOLD if powers else RED)]:
  g.add(Line([left,y,0],[left+width,y,0],color=MUTED,stroke_width=1),t(name,y+.6,28,col,x=-5.5,width=3))
  values=range(1,n+1) if y>0 else [2**k for k in range(int(np.log2(n))+1)] if powers else np.flatnonzero(PRIME[:n+1])
  for k in values:g.add(Line([left+width*k/n,y,0],[left+width*k/n,y+.32,0],color=col,stroke_width=1 if n>128 else 1.6))
  for k in np.linspace(0,n,5):g.add(e(str(int(k)),y-.32,22,MUTED,x=left+width*k/n))
 count=int(np.log2(n))+1 if powers else int(PRIME[:n+1].sum())
 g.add(t(f'관찰 범위 1–{n:,}',2.25,26,MUTED),t(f'자연수 {n:,}개',-1.65,28,BLUE,x=-3.7),t(f'{"2의 거듭제곱" if powers else "소수"} {count}개',-1.65,28,GOLD if powers else RED,x=3.3),t('동일한 선형 척도 · 1부터 포함' if powers else f'해당 범위의 소수 비율 {100*count/n:.1f}%',-2.5,25,MUTED))
 return g
def bar_sums(n):
 g=VGroup();unit=1.45;left=-6.4
 for row,y,color in [(0,.7,BLUE),(1,-1,GOLD)]:
  acc=0
  for j in range(n):
   val=1/(j+1) if row==0 else 2.**(-j)
   if val*unit<.0008:continue
   rect=Rectangle(width=val*unit,height=.55,color=DIM,stroke_width=.6,fill_color=color,fill_opacity=.9).move_to([left+(acc+val/2)*unit,y,0]);g.add(rect)
   if j<3:g.add(e('1' if j==0 else rf'\frac1{{{j+1 if row==0 else 2**j}}}',size=24,color='#101218').move_to(rect))
   acc+=val
  total=H[n] if row==0 else 2*(1-2.**(-n))
  g.add(t(f'합 ≈ {total:.4f}',y,30,color,x=4.5))
  if row:g.add(DashedLine([left+2*unit,y-.5,0],[left+2*unit,y+.5,0],color=GOLD),e('2',y,25,GOLD,x=left+2*unit+.28))
 g.add(t(f'각각 {n}항',1.65,26,MUTED),e(r'\sum_{j=1}^{N}\frac1j',-2.28,30,BLUE,x=-3.5),e(r'\sum_{k=0}^{N-1}\frac1{2^k}',-2.28,30,GOLD,x=3.5))
 return g

class IntroScene(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 0',4.12,16,MUTED)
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
 def caption_update(self,mob,dt=0):
  now=self.offset+self.time;idx=bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1
  if idx==self.cap_index:return
  self.cap_index=idx;s=DATA['sentences'][idx]['text'];lines=[];line=''
  for w in s.split():
   if line and len(line)+len(w)+1>65:lines.append(line);line=w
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
   assert m.get_left()[0]>=-7.7 and m.get_right()[0]<=7.7,(self.shot,'horizontal',m)
   assert m.get_bottom()[1]>=-2.95 and m.get_top()[1]<=4.4,(self.shot,'vertical',m)
  out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def s01(self):
  line=NumberLine(x_range=[-2,12,1],length=13,include_numbers=True,font_size=22,color=MUTED).move_to([0,1.9,0]);self.play(Create(line),run_time=1.4);self.to(5)
  six=Dot(line.n2p(6),color=GOLD,radius=.1);self.show(six)
  card=VGroup(t('약수',.8,27,MUTED,x=-4.6),e('6',.05,45,GOLD,x=-4.6),e(r'1,\;2,\;3,\;6',-1.05,35,GOLD,x=-4.6),e(r'd(6)=4',-2,36,x=-4.6));self.show(card,run_time=.7)
  self.camera.frame.save_state();self.play(self.camera.frame.animate.scale(.94).shift(LEFT*.35),run_time=.6);self.play(Restore(self.camera.frame),run_time=.6);self.to(8)
  plane=Axes(x_range=[-2.7,2.7,1],y_range=[-2.7,2.7,1],x_length=2.5,y_length=2.5,tips=False,axis_config=dict(color=DIM,stroke_width=1)).move_to([0,-.6,0])
  circle=ParametricFunction(lambda a:plane.c2p(np.sqrt(5)*np.cos(a),np.sqrt(5)*np.sin(a)),t_range=[0,TAU],color=BLUE,stroke_width=1.5)
  points=VGroup(*[Dot(plane.c2p(a,b),color=GOLD,radius=.045) for a in range(-2,3) for b in range(-2,3) if a*a+b*b==5])
  self.show(plane,circle,points,t('두 제곱수의 합',.8,27,MUTED),e(r'5=1^2+2^2',-2,35),run_time=.8);self.to(11)
  a=Axes(x_range=[0,4,1],y_range=[-1.3,3,1],x_length=2.7,y_length=2.3,tips=False,axis_config=dict(color=DIM,stroke_width=1)).move_to([4.6,-.5,0])
  self.show(a,a.plot(lambda x:x*x-4*x+3,x_range=[.15,3.85,.03],color=BLUE),*[Dot(a.c2p(k,0),color=GOLD,radius=.06) for k in (1,3)],t('정수해',.8,27,MUTED,x=4.6),e(r'x^2-4x+3=0',-2,32,x=4.6,width=4),run_time=.9)
 def s02(self):
  self.show(e(r'd(6)=4\quad\longrightarrow\quad\frac1N\sum_{n=1}^N d(n)',2.15,36,GOLD));self.to(19)
  old=None
  for n,target in [(12,21),(24,23),(60,25),(120,27)]:
   a,l=axes(n,0,18,center=(0,-.6),w=12.5,h=3.0,step=n/6)
   bars=VGroup(*[Line(a.c2p(k,0),a.c2p(k,DIV[k]),color=BLUE,stroke_width=5 if n<30 else 2) for k in range(1,n+1)])
   mean=float(DIV[1:n+1].mean());obj=VGroup(a,l,bars,DashedLine(a.c2p(0,mean),a.c2p(n,mean),color=GOLD),t(f'N = {n}   ·   평균 {mean:.3f}',1.15,26,GOLD))
   if old:self.play(ReplacementTransform(old,obj),run_time=.65)
   else:self.show(obj,run_time=.7)
   old=obj;self.to(target)
  self.play(old.animate.scale(.56).move_to([-3.8,-.35,0]),run_time=.7)
  a=Axes(x_range=[-4,4,1],y_range=[-4,4,1],x_length=3.3,y_length=3.3,tips=False,axis_config=dict(color=DIM,stroke_width=1)).move_to([3.2,-.2,0])
  dots=VGroup(*[Dot(a.c2p(x,y),radius=.05,color=TEAL) for x in range(-3,4) for y in range(-3,4) if x*x+y*y<=10])
  self.show(a,dots,t('정수해의 존재 → 개수와 분포',-2.25,28,TEAL,x=2.8,width=7),run_time=.8)
 def s03(self):
  question=t('무한히 많다는 사실만으로 분포를 알 수 있을까?',2.5,28,MUTED);self.show(question);self.to(41);self.play(FadeOut(question),run_time=.3)
  old=None
  for n,target in [(16,45),(64,48),(256,51),(1024,55)]:
   obj=distribution(n,powers=True)
   if old:self.play(ReplacementTransform(old,obj),run_time=.75)
   else:self.show(obj,run_time=.8)
   old=obj;self.to(target)
 def s04(self):
  self.show(e(r'n\mapsto\frac1n',2.3,43,BLUE,x=-3),e(r'2^k\mapsto\frac1{2^k}',2.3,43,GOLD,x=3));self.to(58)
  old=None
  for n,target in [(5,60),(10,62),(30,64),(100,67)]:
   obj=bar_sums(n)
   if old:self.play(ReplacementTransform(old,obj),run_time=.65)
   else:self.show(obj,run_time=.7)
   old=obj;self.to(target)
 def s05(self):
  x=np.unique(np.geomspace(1,1000000,1400).astype(int));u=np.log10(x)
  a,l=axes(6,0,16,center=(-1.8,.2),w=9.2,h=4.3,step=1,loglabels=True)
  h=poly(a,u,H[x],BLUE);g=poly(a,u,2*(1-2.**(-np.minimum(x,1000))),GOLD)
  initial=bar_sums(100);self.add(initial);self.play(ReplacementTransform(initial,VGroup(h,g)),Create(a),FadeIn(l),run_time=2)
  self.show(t('항의 개수 N · 로그 척도',-2.7,23,MUTED,x=-1.2),e(r'H_N\longrightarrow\infty',1.4,38,BLUE,x=5.1,width=4),e(r'\sum_{k=0}^{N-1}2^{-k}\longrightarrow2',-.1,34,GOLD,x=5.1,width=4.1),t('유한 부분합의 실제 값',-1.5,23,MUTED,x=5.1,width=4));self.to(73)
  self.show(t('극한 · 무한급수 · 함수',2.7,27,TEAL),t('해석학  Analysis',-2.35,28,TEAL,x=4.9,width=4.2))
 def s06(self):
  left=Circle(radius=2,color=BLUE,fill_color=BLUE,fill_opacity=.04).move_to([-2,.35,0]);right=Circle(radius=2,color=TEAL,fill_color=TEAL,fill_opacity=.04).move_to([2,.35,0])
  self.show(left,right,t('정수론',1.5,34,BLUE,x=-2.5),t('해석학',1.5,34,TEAL,x=2.5),e(r'1,2,3,4,\ldots',.3,36,BLUE,x=-2.5,width=4),t('극한 · 급수 · 함수',.3,28,TEAL,x=2.5,width=4.5),e('+',.3,58,GOLD))
  self.show(t('해석적 정수론',-2.2,43,GOLD),run_time=1.2)
 def s07(self):
  old=None
  for n,target in [(100,92),(500,96),(1000,100)]:
   obj=distribution(n,powers=False)
   if old:self.play(ReplacementTransform(old,obj),run_time=.8)
   else:self.show(obj,run_time=1)
   old=obj
   if n==500:self.show(t('무한히 존재한다  ≠  얼마나 자주 등장하는가',2.8,25,GOLD))
   self.to(target)
 def s08(self):
  self.show(t('Euler · 1737',2.6,24,MUTED))
  terms=VGroup(*[e(str(k),size=36,color=RED) for k in (2,3,5,7,11,13,17)]).arrange(RIGHT,buff=.95).move_to([0,1.5,0]);self.show(terms)
  reciprocal=VGroup(*[e(rf'\frac1{{{k}}}',size=36,color=RED) for k in (2,3,5,7,11,13,17)]).arrange(RIGHT,buff=.85).move_to([0,1.5,0]);self.play(Transform(terms,reciprocal),run_time=.8);self.to(103)
  xs=2**np.arange(4,15);a,l=axes(14,0,12,center=(-2,-.2),w=8.6,h=3.5,xmin=4,step=2,loglabels=True,base=2)
  powers=np.array([sum(2.**(-k) for k in range(int(np.log2(q))+1)) for q in xs]);curves=VGroup(poly(a,np.log2(xs),H[xs],BLUE),poly(a,np.log2(xs),PRIME_SUM[xs],RED),poly(a,np.log2(xs),powers,GOLD))
  self.show(a,l,curves,e(r'\sum_{p\;\mathrm{prime}}\frac1p=\infty',.1,40,RED,x=4.6,width=4.6),t('자연수의 역수 합',-1,22,BLUE,x=4.7,width=4.4),t('소수의 역수 합',-1.55,22,RED,x=4.7,width=4.4),t('2의 거듭제곱의 역수 합',-2.1,22,GOLD,x=4.7,width=4.4),t('같은 범위 x까지 합산 · x축 로그 척도',-2.65,22,MUTED,x=-1.7,width=10),run_time=1.3)
 def s09(self):
  nums=VGroup(*[VGroup(Dot([0,0,0],radius=.06,color=RED if k in (2,3,5,7,11) else BLUE),e(str(k),size=27).shift(DOWN*.45)) for k in range(1,12)]).arrange(RIGHT,buff=.65).move_to([0,1.65,0]);self.show(nums)
  box=RoundedRectangle(width=4,height=1.4,corner_radius=.13,color=TEAL,fill_color=TEAL,fill_opacity=.06).move_to([0,-.55,0]);f=e('F(s)',-.55,60,TEAL)
  connections=VGroup(*[Line(q.get_bottom(),box.get_top(),color=MUTED,stroke_width=1,stroke_opacity=.35) for q in nums]);self.show(connections,box);self.play(TransformFromCopy(nums,f),run_time=1.2)
  self.show(t('정수의 정보를 함수로',-2.2,36,INK));self.camera.frame.save_state();self.play(self.camera.frame.animate.scale(.96).shift(DOWN*.15),run_time=1.5);self.play(Restore(self.camera.frame),run_time=1)

for i in range(9):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
