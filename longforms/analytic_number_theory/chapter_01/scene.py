"""Analytic number theory, Chapter 1. 78s, 16:9, native landscape layout."""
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
PURPLE="#B29AD9"
DIV=[sum(n%d==0 for d in range(1,n+1)) for n in range(1,13)]
PRIME=[int(n>1 and all(n%d for d in range(2,int(n**.5)+1))) for n in range(1,13)]

class IntroScene(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 1',4.12,16,MUTED)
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
  line=Line([-6.6,-1.35,0],[6.6,-1.35,0],color=MUTED,stroke_width=1.2)
  xs=np.linspace(-6.1,6.1,12)
  nums=VGroup(*[e(str(n),-1.85,28,BLUE,x=x) for n,x in enumerate(xs,1)])
  dots=VGroup(*[Dot([x,-1.35,0],radius=.055,color=BLUE) for x in xs])
  self.show(line,nums,dots,t('자연수와 그에 대응하는 정보',2.5,29,MUTED),run_time=1)
  self.to(5)
  blocks=VGroup(*[RoundedRectangle(width=.48,height=.34,corner_radius=.03,stroke_width=0,fill_color=GOLD,fill_opacity=.82).move_to([x,-1.08+j*.40,0]) for x,v in zip(xs,DIV) for j in range(v)])
  self.play(LaggedStart(*[FadeIn(m,shift=UP*.12) for m in blocks],lag_ratio=.025),run_time=2)
  self.show(t('각 정수의 양의 약수 개수',-2.55,26,GOLD),e('d(n)',1.9,37,GOLD))
 def s02(self):
  old=None
  for n,end in [(1,10.4),(2,11.8),(4,13.4),(12,16)]:
   ds=[d for d in range(1,n+1) if n%d==0];xs=np.linspace(-min(5,(len(ds)-1)*.8),min(5,(len(ds)-1)*.8),len(ds))
   center=np.array([0,1.65,0]);obj=VGroup(Circle(radius=.57,color=BLUE,fill_color=BLUE,fill_opacity=.08).move_to(center),e(str(n),1.65,44,BLUE))
   for d,x in zip(ds,xs):obj.add(Line(center+DOWN*.57,[x,-.15,0],color=GOLD,stroke_opacity=.45),RoundedRectangle(width=1.15,height=.85,corner_radius=.08,color=GOLD,stroke_width=1.5).move_to([x,-.6,0]),e(str(d),-.6,34,GOLD,x=x))
   obj.add(t(f'약수의 개수 : {len(ds)}',-1.65,30,GOLD),e(f'd({n})={len(ds)}',-2.45,32))
   if old:self.play(ReplacementTransform(old,obj),run_time=.4)
   else:self.show(obj,run_time=.5)
   old=obj;self.to(end)
  self.play(FadeOut(old),run_time=.35)
  mapping=coefficient_row(DIV,y=.7,base=-.85,labels=True)
  self.show(mapping,t('자연수',-1.45,27,BLUE,x=-5.4),t('산술적 정보',2.35,28,GOLD,x=-4.9),e(r'n\longmapsto a(n)',-2.3,44,TEAL),run_time=.7)
 def s03(self):
  xs=np.linspace(-5.8,5.8,5)
  nums=VGroup(*[e(str(DIV[i]),1.6,42,GOLD,x=x) for i,x in enumerate(xs)])
  ns=VGroup(*[e(str(i+1),.35,38,BLUE,x=x) for i,x in enumerate(xs)])
  self.show(t('정수에 대응하는 산술적 정보',2.65,27,MUTED),nums,ns)
  self.to(24)
  self.play(*[m.animate.move_to([x,-.85,0]) for m,x in zip(ns,xs)],run_time=.8)
  den=VGroup(*[e(rf'{i+1}^{{s}}',-.85,38,BLUE,x=x).set_color_by_tex('s',PURPLE) for i,x in enumerate(xs)])
  self.play(ReplacementTransform(ns,den),run_time=.7)
  self.show(t('분모 : 정수의 s제곱',-2.05,26,BLUE),run_time=.5)
  self.to(28)
  bars=VGroup(*[Line([x-.48,-.2,0],[x+.48,-.2,0],color=INK,stroke_width=1.4) for x in xs])
  self.play(*[m.animate.move_to([x,.45,0]) for m,x in zip(nums,xs)],Create(bars),run_time=.9)
  self.show(t('분자 : 산술함수 값',1.65,28,GOLD),run_time=.5)
  self.to(32)
  plus=VGroup(*[e('+',-.2,32,MUTED,x=(xs[i]+xs[i+1])/2) for i in range(4)],e(r'\cdots',-.2,32,MUTED,x=6.8))
  self.show(plus,run_time=.6)
  self.play(FadeOut(*[m for m in self.mobjects if m not in [self.header,self.title,self.panel,self.caption]]),run_time=.4)
  self.show(e(r'F(s)=\sum_{n=1}^{\infty}\frac{a(n)}{n^s}',.2,61,TEAL),t('각 항을 더해 하나의 함수로',-1.6,30,MUTED),run_time=.7)
 def s04(self):
  top=bars_chart(DIV,base=.7,height=1.45,maxval=6,color=GOLD,labels=True)
  self.show(top,t('원래 산술 정보  a(n)=d(n)',2.65,26,GOLD),t('기여도  a(n)/nˢ',.05,26,TEAL),run_time=.6)
  s=ValueTracker(1.1)
  base=-2.02;height=1.5;xs=np.linspace(-5.9,5.9,12)
  weighted=VGroup(*[Rectangle(width=.48,height=max(.001,v/(n**s.get_value())*height),stroke_width=0,fill_color=TEAL,fill_opacity=.9).move_to([x,base+v/n**s.get_value()*height/2,0]) for n,(x,v) in enumerate(zip(xs,DIV),1)])
  def update(m):
   for n,(bar,v) in enumerate(zip(m,DIV),1):
    h=max(.0001,v/n**s.get_value()*height);bar.stretch_to_fit_height(h).move_to([xs[n-1],base+h/2,0])
  weighted.add_updater(update)
  value=DecimalNumber(1.1,num_decimal_places=2,font_size=32,color=PURPLE).move_to([5.65,.04,0]);value.add_updater(lambda m:m.set_value(s.get_value()))
  self.show(weighted,Line([-6.45,base,0],[6.45,base,0],color=MUTED,stroke_width=1),*[e(str(n),base-.26,19,BLUE,x=x) for n,x in enumerate(xs,1)],e('s=',.05,32,PURPLE,x=4.6),value,t('첫 12항 · 위 세로축 0–6 / 아래 세로축 0–1',-2.72,21,MUTED),run_time=.5)
  self.play(s.animate.set_value(4),run_time=5.6,rate_func=linear)
  weighted.clear_updaters();value.clear_updaters()
  self.show(t('n = 1인 항은 1로 유지',-.15,22,INK,x=-3.8,width=5),run_time=.4)
 def s05(self):
  formula=e(r'F(s)=\sum_{n=1}^{\infty}\frac{a(n)}{n^s}',.45,67,TEAL)
  box=SurroundingRectangle(formula,buff=.55,color=TEAL,stroke_width=1.3)
  self.show(formula,box,t('디리클레 급수',-1.45,35,TEAL),t('Dirichlet Series',-2.15,23,MUTED),run_time=.8)
  self.show(t('수렴 영역은 계수 a(n)에 따라 달라진다',2.4,25,MUTED),run_time=.5)
 def s06(self):
  top=bars_chart(DIV,base=.85,height=1.35,maxval=6,color=GOLD,labels=True)
  label=t('약수의 개수  d(n)',2.6,28,GOLD)
  row=term_row(DIV[:8],y=-1.2)
  formula=e(r'\sum_{n=1}^{\infty}\frac{d(n)}{n^s}',-2.5,31,TEAL,x=-3.3)
  note=t('Re(s) > 1',-2.5,22,MUTED,x=4.8)
  self.show(top,label,row,formula,note,t('분자의 정보만 교체',-.1,25,MUTED),run_time=.75)
  self.to(52)
  newtop=bars_chart(PRIME,base=.85,height=1.35,maxval=6,color=RED,labels=True)
  newlabel=t('소수이면 1, 나머지는 0',2.6,28,RED)
  self.play(ReplacementTransform(top,newtop),ReplacementTransform(label,newlabel),run_time=1)
  # Numerators change; denominator objects stay fixed in place.
  self.play(*[Transform(row.numerators[i],e(str(v),-.82,33,RED if v else MUTED,x=row.xs[i])) for i,v in enumerate(PRIME[:8])],Transform(formula,e(r'\sum_{p\,\mathrm{prime}}\frac1{p^s}',-2.5,31,TEAL,x=-3.3)),run_time=1)
  self.show(t('분모의 구조 nˢ는 그대로',-2.5,22,BLUE,x=.5,width=5),run_time=.6)
 def s07(self):
  top=bars_chart([1]*12,base=1.15,height=.75,maxval=1,color=GOLD,labels=True)
  row=term_row([1]*5,y=-.65)
  self.show(top,t('모든 자연수에 동일한 계수 1',2.6,28,GOLD),row,run_time=.8)
  self.to(62)
  formula=e(r'\sum_{n=1}^{\infty}\frac1{n^s}',-2,45,TEAL)
  self.show(formula,e(r'\operatorname{Re}(s)>1',-2.75,24,MUTED),run_time=.8)
  self.to(65)
  self.play(Transform(formula,e(r'\zeta(s)=\sum_{n=1}^{\infty}\frac1{n^s}',-2,45,TEAL)),run_time=.6)
  self.show(t('리만 제타함수',.15,29,TEAL),run_time=.45)
 def s08(self):
  top=bars_chart([1]*12,base=1.3,height=.6,maxval=1,color=TEAL,labels=False)
  bottom=bars_chart(DIV,base=-1.9,height=1.65,maxval=6,color=GOLD,labels=True)
  self.show(top,bottom,t('제타함수의 계수',2.45,28,TEAL),t('약수의 개수',.15,28,GOLD),t('어떤 연산으로 연결될까?',-2.7,25,MUTED),run_time=.8)
  self.to(71)
  question=e('?',.65,45,PURPLE,x=6.3);self.show(question)
  self.to(75)
  self.clear()
  formula=e(r'\zeta(s)\times\zeta(s)',.5,65,TEAL)
  self.show(formula,run_time=.45)
  self.play(TransformMatchingTex(formula,e(r'\zeta(s)^2',.5,79,TEAL)),run_time=.8)
  self.show(t('제타함수를 제곱한다',-1.3,30,MUTED),e(r'\operatorname{Re}(s)>1',-2.25,24,MUTED),run_time=.45)

def coefficient_row(values,y=.7,base=-.85,labels=True):
 xs=np.linspace(-6.05,6.05,len(values));g=VGroup()
 for i,(x,v) in enumerate(zip(xs,values),1):
  g.add(e(str(v),y,30,GOLD,x=x),Arrow([x,base+.2,0],[x,y-.35,0],buff=0,color=MUTED,stroke_width=1.2,max_tip_length_to_length_ratio=.12))
  if labels:g.add(e(str(i),base,26,BLUE,x=x))
 return g

def bars_chart(values,base,height,maxval,color,labels):
 xs=np.linspace(-5.9,5.9,len(values));g=VGroup(Line([-6.45,base,0],[6.45,base,0],color=MUTED,stroke_width=1))
 for n,(x,v) in enumerate(zip(xs,values),1):
  h=max(.001,v/maxval*height)
  g.add(Rectangle(width=.48,height=h,stroke_width=0,fill_color=color,fill_opacity=.85).move_to([x,base+h/2,0]),e(str(v),base+h+.22,23,color,x=x))
  if labels:g.add(e(str(n),base-.28,21,BLUE,x=x))
 return g

def term_row(values,y):
 xs=np.linspace(-6.05,6.05,len(values));g=VGroup();numerators=VGroup()
 for i,(x,v) in enumerate(zip(xs,values),1):
  num=e(str(v),y+.38,33,GOLD,x=x);numerators.add(num)
  g.add(num,Line([x-.43,y,0],[x+.43,y,0],color=INK,stroke_width=1.3),e(rf'{i}^{{s}}',y-.43,30,BLUE,x=x))
  if i<len(values):g.add(e('+',y,23,MUTED,x=(x+xs[i])/2))
 g.numerators=numerators;g.xs=xs
 return g

for i in range(8):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
