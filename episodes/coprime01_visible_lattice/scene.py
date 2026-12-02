"""175-second native portrait short. Approved narration endpoints, 17 replaceable shots."""
import os,sys,json,math,textwrap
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
def lattice(n=10,filtered=(),visible=False,y=1.2,side=6.4,labels=False):
 step=side/n;origin=np.array([-side/2,y-side/2,0])
 g=VGroup();dots={}
 for a in range(1,n+1):
  for b in range(1,n+1):
   removed=any(a%p==b%p==0 for p in filtered)
   c=BLUE if visible and math.gcd(a,b)==1 else DIM if visible or removed else MUTED
   d=Dot(origin+np.array([a*step,b*step,0]),radius=min(.068,step*.19),color=c)
   if removed:d.set_opacity(.18)
   dots[a,b]=d;g.add(d)
 axes=VGroup(Line(origin,origin+[side+.3,0,0],color=MUTED,stroke_width=1.2),Line(origin,origin+[0,side+.3,0],color=MUTED,stroke_width=1.2))
 g.add(axes)
 if labels:
  for i in range(1,n+1):g.add(t(str(i),origin[1]-.3,18,MUTED,x=origin[0]+i*step),t(str(i),origin[1]+i*step,18,MUTED,x=origin[0]-.3))
 return g,dots,origin,step

def chart(kind='sin',y=1.4):
 a=Axes(x_range=[-3.3*PI,3.3*PI,PI],y_range=[-1.2,1.4,1],x_length=7.1,y_length=3.7,tips=False,axis_config=dict(color=MUTED,stroke_width=1.2)).move_to([0,y,0])
 f=np.sin if kind=='sin' else lambda x:np.sinc(x/PI)
 c=a.plot(f,x_range=[-3.2*PI,3.2*PI,.035],color=BLUE,stroke_width=3)
 marks=VGroup(*[VGroup(Dot(a.c2p(k*PI,0),radius=.06,color=GOLD),e('0' if k==0 else ('-' if k<0 else '')+(str(abs(k)) if abs(k)>1 else '')+r'\pi',size=22,color=GOLD).move_to(a.c2p(k*PI,0)+DOWN*.35)) for k in range(-3,4) if kind=='sin' or k])
 return a,c,marks
class CoprimeScene(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
  self.header=t('NUMBER THEORY  /  COPRIME LATTICE',7.15,17,MUTED)
  self.title=t(self.info['title'],5.9,35)
  self.panel=Rectangle(width=8.3,height=2.3,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([-.15,-6,0]).set_z_index(30)
  self.caption=VGroup().set_z_index(40)
  self.caption.add_updater(self.caption_update)
  self.add(self.header,self.title,self.panel,self.caption)
 def caption_update(self,mob,dt=0):
  now=self.offset+self.time;idx=bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1
  if idx==self.cap_index:return
  self.cap_index=idx;s=DATA['sentences'][idx]['text'];lines=[];line=''
  for w in s.split():
   if line and len(line)+len(w)+1>25:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  lines.append(line);cap=t('\n'.join(lines),-6,29,x=-.2,width=7.05)
  assert cap.height<2.05,(idx,cap.height)
  mob.become(cap).set_z_index(40)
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
  for m in self.mobjects:
   if m in [self.caption,self.panel] or not m.width or not m.height:continue
   assert m.get_left()[0]>=-4.35 and m.get_right()[0]<=4.35,(self.shot,'horizontal',m)
   assert m.get_bottom()[1]>=-4.65 and m.get_top()[1]<=7.6,(self.shot,'vertical',m)
  out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def s01(self):
  g,d,o,h=lattice(labels=True);self.show(g,run_time=1.3)
  p=d[6,4];self.show(DashedLine(o+[6*h,0,0],p.get_center(),color=GOLD),DashedLine(o+[0,4*h,0],p.get_center(),color=GOLD),run_time=.6)
  self.play(p.animate.set_color(GOLD).scale(1.7),run_time=.4);self.show(e('(6,4)',3.9,34,GOLD,x=1.1));self.to(4)
  self.show(e(r'1\le a,b\le N',-2.7,38),e(r'P_N=\frac{\#\{(a,b):\gcd(a,b)=1\}}{N^2}',-3.8,38));self.to(8)
 def s02(self):
  g,d,o,h=lattice();self.add(g)
  guides=VGroup(*[DashedLine(o+[a*h,0,0],o+[a*h,6.4,0],color=RED,stroke_opacity=.3,stroke_width=1) for a in range(2,11,2)],*[DashedLine(o+[0,b*h,0],o+[6.4,b*h,0],color=RED,stroke_opacity=.3,stroke_width=1) for b in range(2,11,2)])
  self.show(guides);self.play(*[m.animate.set_color(RED) for (a,b),m in d.items() if a%2==b%2==0],run_time=1);self.to(13)
  block=VGroup(*[d[a,b].copy() for a in (3,4) for b in (3,4)])
  self.play(FadeOut(g),FadeOut(guides),block.animate.scale(3).move_to([0,1.6,0]),run_time=.7)
  self.show(SurroundingRectangle(block,buff=.5,color=GOLD),t('제거 1개   /   유지 3개',-1,32));self.to(16)
  self.show(e(r'1-\frac12\cdot\frac12=\frac34',-2.6,57,GOLD),t('75%',-3.8,40,GOLD))
 def s03(self):
  g,d,o,h=lattice(6,(2,),y=1.2,labels=True);self.add(g)
  rings=VGroup(*[Circle(radius=.16,color=GOLD).move_to(d[a,b]) for a,b in [(3,3),(3,6),(6,3),(6,6)]])
  self.show(rings);self.to(24)
  border=Rectangle(width=6.5,height=6.5,color=GOLD,stroke_width=1.3).move_to([.5*h,1.2+.5*h,0])
  count=t('36 → 27개',-2.8,39,BLUE);self.show(border,count);self.to(30)
  for pair in [(3,3),(3,6),(6,3)]:self.play(Indicate(d[pair],color=GOLD,scale_factor=1.8),run_time=.5)
  self.show(Cross(d[6,6],stroke_color=RED,stroke_width=2),e(r'\frac3{27}=\frac19',-3.9,45,GOLD));self.to(33)
  self.play(*[d[p].animate.set_color(RED).set_opacity(.18) for p in [(3,3),(3,6),(6,3)]],Transform(count,t('27 → 24개',-2.8,39,BLUE)),run_time=.8)
 def s04(self):
  g,d,o,h=lattice(18,(2,3),side=6.4);self.show(g)
  borders=VGroup(*[Rectangle(width=6*h,height=6*h,color=GOLD,stroke_width=1).move_to(o+[(a+3.5)*h,(b+3.5)*h,0]) for a in (0,6,12) for b in (0,6,12)])
  self.show(borders,run_time=1);self.show(t('6 × 6 주기 블록',-2.7,30,GOLD));self.to(41)
  self.show(e(r'\frac34\times\frac89=\frac23',-3.9,55,GOLD))
 def s05(self):
  current=None
  for n in (17,35,71):
   g,d,o,h=lattice(n,(2,3),side=5.8,y=1.5)
   k=n//6*6;rem=(n-k)*h
   bands=VGroup(Rectangle(width=rem,height=5.8,stroke_width=0,fill_color=RED,fill_opacity=.12).move_to(o+[k*h+rem/2,2.9,0]),Rectangle(width=k*h,height=rem,stroke_width=0,fill_color=RED,fill_opacity=.12).move_to(o+[k*h/2,k*h+rem/2,0]))
   obj=VGroup(g,bands,t(f'N = {n}  ·  경계 비중 감소',-2.1,29))
   if current:self.play(ReplacementTransform(current,obj),run_time=.6)
   else:self.show(obj)
   current=obj
  self.to(48);self.play(current.animate.set_opacity(.3),run_time=.4)
  self.show(e(r'\sum_{p>M}\frac1{p^2}\le\sum_{n>M}\frac1{n^2}\longrightarrow0',-3.5,36,GOLD),t('큰 소수의 추가 제거 비율도 0으로',-1.15,29,GOLD))
 def s06(self):
  g,d,o,h=lattice(20,(),side=5.7,y=2);self.add(g);product=1;label=t('',-1.8)
  self.add(label)
  for p in (2,3,5,7,11,13):
   product*=1-1/p**2
   self.play(*[m.animate.set_color(DIM).set_opacity(.25) for (a,b),m in d.items() if a%p==b%p==0],Transform(label,t(f'소수 {p}까지  ·  {100*product:.3f}%',-1.8,30,BLUE)),run_time=.6)
  self.show(e(r'P=\left(1-\frac1{2^2}\right)\left(1-\frac1{3^2}\right)\cdots',-2.55,34),e(r'\boxed{P=\prod_p(1-p^{-2})}',-3.95,42,GOLD))
 def s07(self):
  f=e(r'P=\prod_p(1-p^{-2})',3.9,45);self.show(f)
  inv=e(r'\frac1P=\prod_p\frac1{1-p^{-2}}',2.2,48,GOLD);self.play(TransformFromCopy(f,inv),run_time=1)
  self.show(e(r'\frac1{1-r}=1+r+r^2+\cdots',.5,39,MUTED));self.to(65)
  for p,y,c in [(2,-1,BLUE),(3,-2.35,GREEN),(5,-3.7,GOLD)]:self.show(e(rf'\left(1+\frac1{{{p}^2}}+\frac1{{{p}^4}}+\cdots\right)',y,42,c),run_time=.6)
 def s08(self):
  cells=[];lanes=VGroup()
  for row,(p,c) in enumerate([(2,BLUE),(3,GREEN),(5,GOLD)]):
   y=3.6-row*1.4;lanes.add(t(str(p),y,30,c,x=-3.2));items=[]
   for j in range(4):
    val='1' if j==0 else rf'\frac1{{{p}^{{{2*j}}}}}'
    item=e(val,y,34,c,x=-1.8+j*1.65,width=1.1);items.append(item);lanes.add(RoundedRectangle(width=1.35,height=1,corner_radius=.1,color=DIM,fill_color=DIM,fill_opacity=.2).move_to(item),item)
   cells.append(items)
  self.show(lanes)
  boxes=VGroup(*[SurroundingRectangle(cells[i][j],color=c,buff=.12) for i,j,c in [(0,2,BLUE),(1,1,GREEN),(2,1,GOLD)]])
  self.show(boxes,e(r'60=2^2\cdot3\cdot5',-.6,49,GOLD));self.to(73)
  result=e(r'\frac1{4^2}\cdot\frac1{3^2}\cdot\frac1{5^2}=\frac1{60^2}',-2.2,49,GOLD)
  self.play(TransformFromCopy(VGroup(cells[0][2],cells[1][1],cells[2][1]),result),run_time=1.4);self.to(76)
  self.show(e(r'6=2\cdot3\quad12=2^2\cdot3\quad30=2\cdot3\cdot5',-3.5,32));self.to(79);self.clear()
  self.show(e(r'\frac1P=\sum_{n=1}^{\infty}\frac1{n^2}',2,65,GOLD),e(r'=1+\frac1{2^2}+\frac1{3^2}+\frac1{4^2}+\cdots',-.2,42),t('이제 구할 것은 무한급수의 값',-2.3,30))
 def s09(self):
  a=Axes(x_range=[-3,3,1],y_range=[-4.5,5,2],x_length=6.7,y_length=4,tips=False,axis_config=dict(color=MUTED,stroke_width=1.2)).move_to([0,1.5,0])
  c=a.plot(lambda x:x*x-4,x_range=[-2.9,2.9,.03],color=BLUE);self.show(a);self.to(85);self.play(Create(c),run_time=1.3)
  roots=VGroup(*[VGroup(Dot(a.c2p(x,0),color=GOLD),e(str(x),size=29,color=GOLD).move_to(a.c2p(x,0)+DOWN*.4)) for x in (-2,2)])
  self.show(roots,e(r'f(x)=x^2-4',-1.8,47));self.to(90)
  self.show(e(r'f(x)=(x-2)(x+2)',-3.2,52,GOLD),run_time=1.2)
 def s10(self):
  a,c,marks=chart();self.show(a,c,marks,run_time=1)
  self.show(e(r'\sin x=0\iff x=n\pi',-1.5,44,GOLD));self.to(99)
  b,sinc,marks2=chart('sinc');origin=Dot(b.c2p(0,1),color=GREEN)
  self.play(ReplacementTransform(c,sinc),ReplacementTransform(marks,marks2),run_time=.8)
  self.show(origin,e(r'g(x)=\frac{\sin x}{x},\quad g(0)=1',-2.7,42,GREEN))
  self.show(e(r'\left(1-\frac{x}{n\pi}\right)\left(1+\frac{x}{n\pi}\right)=1-\frac{x^2}{n^2\pi^2}',-4,34,GOLD))
 def s11(self):
  self.show(e(r'\frac{\sin x}{x}=\prod_{n=1}^{\infty}\left(1-\frac{x^2}{n^2\pi^2}\right)',4.2,43,GOLD))
  a=Axes(x_range=[-2.3*PI,2.3*PI,PI],y_range=[-.6,1.6,.5],x_length=7,y_length=3.5,tips=False,axis_config=dict(color=MUTED,stroke_width=1.2)).move_to([0,1.4,0])
  c=a.plot(lambda x:np.sinc(x/PI),x_range=[-2.2*PI,2.2*PI,.03],color=BLUE)
  self.add(a,c);old=None;label=None
  for n in (1,2,5,20,100):
   def f(x):return float(np.prod(1-x*x/(np.arange(1,n+1)**2*PI**2)))
   # Clip the plotted interval, rather than drawing artificial clamped plateaus.
   xs=np.arange(-2.2*PI,2.2*PI,.025);segments=VGroup();run=[]
   for x in xs:
    y=f(x)
    if -.6<=y<=1.6:run.append(a.c2p(x,y))
    else:
     if len(run)>1:segments.add(VMobject(color=GOLD,stroke_width=2).set_points_as_corners(run))
     run=[]
   if len(run)>1:segments.add(VMobject(color=GOLD,stroke_width=2).set_points_as_corners(run))
   newlabel=t(f'유한곱  {n}항',-1.35,30,GOLD)
   if old:self.play(ReplacementTransform(old,segments),ReplacementTransform(label,newlabel),run_time=.55)
   else:self.show(segments,newlabel,run_time=.4)
   old,label=segments,newlabel
  self.show(t('원래 함수  /  유한곱 근사',-2.6,26,MUTED),t('수렴의 시각화 · 공식의 증명은 아님',-3.7,24,MUTED),run_time=.4)
 def s12(self):
  self.show(t('무한곱 표현',4.6,26,GOLD),e(r'\frac{\sin x}{x}=\prod_{n=1}^{\infty}\left(1-\frac{x^2}{n^2\pi^2}\right)',3.2,43))
  self.show(t('테일러 급수 표현',1.5,26,GREEN),e(r'\sin x=x-\frac{x^3}{3!}+\frac{x^5}{5!}-\cdots',.15,43,GREEN));self.to(113)
  self.show(e(r'\frac{\sin x}{x}=1-\frac{x^2}{3!}+\frac{x^4}{5!}-\cdots',-1.7,43,GREEN));self.to(115)
  self.show(e(r'\boxed{[x^2]\,\frac{\sin x}{x}=-\frac16}',-3.5,51,GREEN))
 def s13(self):
  self.show(e(r'\text{Taylor:}\quad -\frac16',4.5,48,GREEN));self.to(121)
  rows=[]
  for n,y in [(1,2.8),(2,1.4),(3,0)]:
   row=VGroup(e('1',size=43),e(rf'-\frac{{x^2}}{{{str(n*n) if n>1 else ""}\pi^2}}',size=43)).arrange(RIGHT,buff=.35).move_to([0,y,0]);rows.append(row);self.show(row,run_time=.25)
  for i in range(3):
   highlights=VGroup(*[SurroundingRectangle(row[1 if i==j else 0],color=GOLD,buff=.13) for j,row in enumerate(rows)])
   self.show(highlights,run_time=.25);self.show(e(rf'-\frac{{x^2}}{{{str((i+1)**2) if i else ""}\pi^2}}',-1.5,42,GOLD,x=(i-1)*2.3,width=2.1),run_time=.3);self.play(FadeOut(highlights),run_time=.2)
  self.to(128)
  self.show(e(r'-\frac{x^2}{\pi^2}\left(1+\frac14+\frac19+\cdots\right)',-3.3,45,GOLD),t('두 개를 고르면 x⁴', -4.25,22,MUTED))
 def s14(self):
  f=e(r'-\frac16=-\frac1{\pi^2}\left(1+\frac14+\frac19+\cdots\right)',2.8,46);self.show(f)
  g=e(r'\frac{\pi^2}{6}=1+\frac14+\frac19+\cdots',.2,52,GOLD);self.play(TransformFromCopy(f,g),run_time=1.2);self.to(134)
  self.show(e(r'\boxed{\sum_{n=1}^{\infty}\frac1{n^2}=\frac{\pi^2}{6}}',-2.6,64,GOLD),t('바젤 문제',-4,25,MUTED))
 def s15(self):
  self.show(e(r'P=\left(\sum_{n=1}^{\infty}\frac1{n^2}\right)^{-1}',4,50))
  self.show(e(r'=\left(\frac{\pi^2}{6}\right)^{-1}',2,53));self.show(e(r'\boxed{P=\frac6{\pi^2}}',-.2,76,GOLD),t('60.792710…%',-2.4,49,GOLD));self.to(143);self.clear()
  self.show(e(r'60=2^2\cdot3\cdot5',3.7,43,BLUE),t('정수의 소인수분해',4.7,25,BLUE),e(r'\sin x\;\longleftrightarrow\;\{n\pi\}',1.8,44,GREEN),t('사인 함수의 영점',.7,25,GREEN),e(r'\Downarrow\quad\sum_{n=1}^{\infty}\frac1{n^2}',-1.1,54,GOLD),e(r'P=\frac6{\pi^2}',-3.3,64,GOLD))
 def s16(self):
  g,d,o,h=lattice(10,side=6.4,labels=False);self.show(g);self.to(154)
  ray=DashedLine(o,d[6,9].get_center(),color=GOLD);self.show(ray,Dot(o,color=INK),e('(0,0)',size=23).move_to(o+[-.2,-.35,0]))
  for pair,c in [((2,3),BLUE),((4,6),RED),((6,9),RED)]:
   self.play(d[pair].animate.set_color(c).scale(1.7),run_time=.4)
   pos=d[pair].get_center()+[.65,.12,0];self.show(e(str(pair),size=28,color=c).move_to(pos),run_time=.25)
  self.show(Line(o,d[2,3].get_center(),color=BLUE,stroke_width=5),e(r'(6,9)=3(2,3)',-2.8,45,GOLD));self.to(161)
  self.show(e(r'\gcd(2,3)=1',-4,46,BLUE));self.play(Indicate(d[2,3],color=BLUE,scale_factor=1.5),run_time=.6)
 def s17(self):
  current=None
  for n,target in [(10,168),(30,171),(60,175)]:
   g,d,o,h=lattice(n,visible=True,side=6.3,y=1.8)
   ratio=sum(math.gcd(a,b)==1 for a in range(1,n+1) for b in range(1,n+1))/n**2
   rays=VGroup(*[Line(o,d[p].get_center(),color=GOLD,stroke_width=.6,stroke_opacity=.35) for p in [(1,1),(2,3),(3,2),(1,5)]])
   obj=VGroup(g,rays,Dot(o,color=INK,radius=.06),t(f'{n} × {n}  ·  보이는 점',-2.1,28,MUTED),t(f'{ratio*100:.3f}%',-3.15,38,BLUE,x=-1.9),t('극한 60.793%',-3.15,31,GOLD,x=1.65,width=3.3))
   if current:self.play(ReplacementTransform(current,obj),run_time=.8)
   else:self.show(obj,run_time=.8)
   current=obj
   if n==10:self.show(e(r'\lim_{N\to\infty}\frac{V(N)}{N^2}=\frac6{\pi^2}',-3.95,42,GOLD))
   self.to(target)
for i in range(17):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(CoprimeScene,),{'shot':i,'__module__':__name__})
