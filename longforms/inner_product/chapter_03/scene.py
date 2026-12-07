"""167-second Chapter 3: from signed coordinate products to function geometry."""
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
class ChapterScene(Scene):
 shot=0
 def __init__(self,**kwargs):super().__init__(camera_class=ChapterCamera,**kwargs)
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.records=[];self.body_bounds=[];self.key=None
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('함수를 벡터로 바라보기',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 3',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(166.999999,self.offset+self.time)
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


F=lambda x:3*np.sin(x)+2*np.sin(2*x)+np.sin(3*x)
def axis(x=0,y=0,w=12,h=2,yr=(-1.2,1.2)):
 return Axes(x_range=[0,TAU,PI/2],y_range=[*yr,1],x_length=w,y_length=h,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([x,y,0])
def curve(a,fn,col=PURPLE):
 return a.plot(fn,x_range=[0,TAU,.015],color=col,stroke_width=3)
def fill(a,fn):
 xs=np.linspace(0,TAU,721);cuts=[0]
 vals=fn(xs)
 for i in range(1,len(xs)):
  if vals[i]*vals[i-1]<0:cuts.append(float(xs[i-1]-vals[i-1]*(xs[i]-xs[i-1])/(vals[i]-vals[i-1])))
 cuts.append(TAU);g=VGroup()
 for l,r in zip(cuts,cuts[1:]):
  c=BLUE if fn((l+r)/2)>=0 else RED
  g.add(Polygon(a.c2p(l,0),*[a.c2p(x,fn(x)) for x in np.linspace(l,r,80)],a.c2p(r,0),stroke_width=0,fill_color=c,fill_opacity=.3))
 return g
def plot(fn,y=0,h=2,w=12,yr=(-1.2,1.2),col=PURPLE,x=0,area=False):
 a=axis(x,y,w,h,yr);g=VGroup(a)
 if area:g.add(fill(a,fn))
 g.add(curve(a,fn,col))
 return g
def energy(vals,labels,y=0,w=12):
 g=VGroup();left=-w/2;cols=[BLUE,GREEN,GOLD,PURPLE]
 for i,(v,l) in enumerate(zip(vals,labels)):
  ww=w*v/sum(vals);cx=left+ww/2
  g.add(Rectangle(width=ww,height=.85,color=cols[i%4],fill_color=cols[i%4],fill_opacity=.65).move_to([cx,y,0]),eq(l,x=cx,y=y,size=29,width=max(.3,ww-.1)))
  left+=ww
 return g
def plane():
 o=np.array([-2.5,-1.5,0]);p=lambda x,y:o+np.array([x,y,0])
 return p,VGroup(Line(p(-.5,0),p(4.2,0),color=MUTED),Line(p(0,-.5),p(0,3),color=MUTED),Arrow(p(0,0),p(3,2),buff=0,color=PURPLE),Line(p(0,0),p(3,0),color=BLUE,stroke_width=5),Line(p(3,0),p(3,2),color=GREEN,stroke_width=5),DashedLine(p(0,2),p(3,2),color=MUTED),eq('3',x=-1,y=-1.9,color=BLUE,size=30),eq('2',x=.85,y=-.5,color=GREEN,size=30))
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  phi=ValueTracker(0)
  a=axis(y=1.55,h=1.55);b=axis(y=-.8,h=1.7,yr=(-.7,1.1))
  inputs=VGroup(curve(a,np.sin,BLUE),curve(a,np.cos,GREEN))
  prod=VGroup(fill(b,lambda x:np.sin(x)*np.cos(x)),curve(b,lambda x:np.sin(x)*np.cos(x)))
  self.show(a,b,inputs,prod,eq(r'\sin x',x=-5,y=2.65,size=30,color=BLUE),eq(r'\cos(x-\phi)',x=4,y=2.65,size=30,color=GREEN),eq(r'\int_0^{2\pi}\sin x\cos x\,dx=0',y=-2.45,size=36))
  self.to(6);self.clear_body(.4)
  self.add(a,b,inputs,prod);self.show(txt('位相를 이동하면 두 함수가 일치합니다'.replace('位相','위상'),y=2.9,size=27),duration=.4)
  inputs.add_updater(lambda m:m.become(VGroup(curve(a,np.sin,BLUE),curve(a,lambda x:np.cos(x-phi.get_value()),GREEN))))
  prod.add_updater(lambda m:m.become(VGroup(fill(b,lambda x:np.sin(x)*np.cos(x-phi.get_value())),curve(b,lambda x:np.sin(x)*np.cos(x-phi.get_value())))))
  self.play(phi.animate.set_value(PI/2),run_time=3,rate_func=smooth);inputs.clear_updaters();prod.clear_updaters()
  self.show(eq(r'\sin x\cdot\sin x=\sin^2x\ge0',y=-1.95,size=38,color=GREEN))
  self.to(15);self.show(eq(r'\int_0^{2\pi}\sin^2x\,dx=\pi',y=-2.55,size=34,color=GOLD))
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  rows=VGroup()
  for k,c,amp,y in [(1,BLUE,3,2.4),(2,GREEN,2,1.1),(3,GOLD,1,-.2)]:
   rows.add(plot(lambda x,k=k,amp=amp:amp*np.sin(k*x),y=y,h=1,w=9,yr=(-3.5,3.5),col=c,x=-1.4),eq(fr'{amp}\sin {k}x',x=5,y=y,size=31,color=c))
  self.show(rows);self.to(25)
  total=plot(F,y=-1.9,h=1.5,yr=(-5,5));self.play(LaggedStart(*[Create(g) for g in total],lag_ratio=.2),run_time=2)
  self.show(eq(r'f(x)=3\sin x+2\sin2x+\sin3x',y=-2.95,size=34,color=PURPLE));self.to(33)
  self.play(FadeOut(rows),total.animate.move_to([0,.4,0]).scale(1.5),run_time=1)
  self.show(txt('복합 파형에서 각 성분을 읽어 내려면?',y=2.65,size=33),eq(r'3\quad 2\quad 1\quad ?',y=-1.8,size=45,color=GOLD))
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  self.show(plot(F,y=1.8,h=1.7,yr=(-5,5)),eq('f(x)',x=-6.7,y=2.65,size=30,color=PURPLE),plot(lambda x:np.sin(2*x),y=-.3,h=1.5,col=GREEN),eq(r'\times\ \sin2x',x=-5,y=.65,size=30,color=GREEN))
  self.to(44)
  self.show(eq(r'\langle \sin2x,f\rangle=3\langle\sin2x,\sin x\rangle+2\langle\sin2x,\sin2x\rangle+\langle\sin2x,\sin3x\rangle',y=-2.25,size=34,width=14))
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  groups=[]
  for k,amp,y,c in [(1,3,2.15,BLUE),(2,2,.25,GREEN),(3,1,-1.65,GOLD)]:
   fn=lambda x,k=k,amp=amp:amp*np.sin(k*x)*np.sin(2*x)
   g=VGroup(plot(fn,y=y,h=1.4,yr=(-3.2,3.2),area=True,col=c),eq(fr'{amp}\sin{k}x\sin2x',x=-5,y=y+.8,size=24,color=c),eq(r'2\pi' if k==2 else '0',x=6.5,y=y,size=32,color=c))
   groups.append(g)
  self.show(*groups);self.to(58);self.play(Indicate(groups[1],color=GREEN),run_time=1)
  self.to(64);self.play(FadeOut(groups[0]),FadeOut(groups[2]),groups[1].animate.move_to([0,.8,0]),run_time=1.2)
  self.show(eq(r'\langle\sin2x,f\rangle=0+2\pi+0=2\pi',y=-1.7,size=42,color=GREEN))
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  self.show(plot(lambda x:2*np.sin(2*x)**2,y=1.65,h=1.4,yr=(0,2.2),area=True,col=GREEN),eq(r'2\pi',x=6.6,y=1.65,color=GREEN,size=34),plot(lambda x:np.sin(2*x)**2,y=-.2,h=1.4,yr=(0,2.2),area=True,col=BLUE),eq(r'\pi',x=6.6,y=-.2,color=BLUE,size=34),eq(r'a_2=\frac{\langle\sin2x,f\rangle}{\langle\sin2x,\sin2x\rangle}=\frac{2\pi}{\pi}=2',y=-2.25,size=41))
  self.to(75);self.clear_body(.5)
  g=VGroup()
  for k,a,c,x in [(1,3,BLUE,-4),(2,2,GREEN,0),(3,1,GOLD,4)]:
   g.add(Rectangle(width=2,height=a,color=c,fill_color=c,fill_opacity=.3).move_to([x,-1+a/2,0]),eq(str(a),x=x,y=-.6+a,size=40,color=c),eq(fr'\sin{k}x',x=x,y=-1.6,size=30,color=c))
  self.show(g,eq(r'a_k=\frac{\langle\sin kx,f\rangle}{\pi}',y=-2.25,size=37))
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  p,g=plane();self.show(g,eq(r'v=3e_1+2e_2',x=3.4,y=2.2,size=40,color=PURPLE),eq(r'\langle e_1,v\rangle=3',x=3.4,y=.8,size=38,color=BLUE))
  self.to(87);self.show(eq(r'\langle e_i,e_j\rangle=\delta_{ij}',x=3.4,y=-.6,size=35),eq(r'c_k=\langle e_k,v\rangle',x=3.4,y=-1.8,size=35))
  self.to(94);self.clear_body(.5)
  self.show(txt('함수 공간에서의 직교분해',y=2.8,size=33),eq(r'e_k(x)=\frac{\sin kx}{\sqrt{\pi}},\quad \|e_k\|=1',y=1.6,size=39),eq(r'f=\sum_{k=1}^{3}c_ke_k,\quad c_k=\langle e_k,f\rangle',y=.1,size=40),eq(r'(c_1,c_2,c_3)=(3\sqrt{\pi},2\sqrt{\pi},\sqrt{\pi})',y=-1.35,size=36,color=GOLD),txt('사인 함수의 크기를 1로 정규화',y=-2.6,size=26,color=MUTED))
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  p,g=plane();self.show(g);self.to(104)
  self.show(eq(r'v=3e_1+2e_2',x=3.5,y=2.2,size=38,color=PURPLE));self.to(109)
  A=np.array([-2.,-.2,0]);B=A+np.array([1.95,0,0]);C=B+np.array([0,1.3,0]);out=np.array([-1.3,1.95,0])
  tri=Polygon(A,B,C,color=INK,fill_opacity=0)
  sq1=Polygon(A,B,B+DOWN*1.95,A+DOWN*1.95,color=BLUE,fill_color=BLUE,fill_opacity=.25)
  sq2=Polygon(B,C,C+RIGHT*1.3,B+RIGHT*1.3,color=GREEN,fill_color=GREEN,fill_opacity=.25)
  sq3=Polygon(A,C,C+out,A+out,color=PURPLE,fill_color=PURPLE,fill_opacity=.25)
  self.play(FadeOut(g),Create(tri),DrawBorderThenFill(sq1),DrawBorderThenFill(sq2),run_time=1)
  self.play(DrawBorderThenFill(sq3),run_time=1)
  self.show(eq('9',x=-1.025,y=-1.175,size=40,color=BLUE),eq('4',x=.6,y=.45,size=36,color=GREEN),eq('13',x=-1.675,y=1.425,size=42,color=PURPLE),eq(r'\|v\|^2=3^2+2^2=13',x=4.4,y=.5,size=36,width=5.4),txt('피타고라스 정리',x=4.4,y=-1,size=28))
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  t=ValueTracker(0)
  def shapes():
   z=t.get_value();w1=3*(1-z)+4.5*z;w2=2*(1-z)+2*z;h1=9/w1;h2=4/w2
   x1=-2*(1-z)-z; x2=2.5*(1-z)+2.25*z
   return VGroup(Rectangle(width=w1,height=h1,color=BLUE,fill_color=BLUE,fill_opacity=.3).move_to([x1,.6,0]),Rectangle(width=w2,height=h2,color=GREEN,fill_color=GREEN,fill_opacity=.3).move_to([x2,.6,0]),eq('9',x=x1,y=.6,size=44,color=BLUE),eq('4',x=x2,y=.6,size=42,color=GREEN))
  g=shapes();self.add(g);g.add_updater(lambda m:m.become(shapes()))
  self.play(t.animate.set_value(1),run_time=4,rate_func=smooth);g.clear_updaters()
  self.show(eq(r'\|v\|^2=9+4=13',y=-1.4,size=42));self.to(122)
  self.show(energy([9,4],['9/13','4/13'],y=-2.45),txt('전체 크기에 대한 각 성분의 기여',y=2.65,size=29))
  self.to(130);self.clear_body(.4);self.show(energy([9,4,1],['9','4','1'],y=.6),eq(r'3^2+2^2+1^2=14',y=-1.1,size=44))
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  self.show(energy([9,4,1],['3^2','2^2','1^2'],y=1.65),eq(r'\|v\|^2=\sum_{k=1}^{n}|c_k|^2',y=-.1,size=46),txt('정규직교기저에서의 크기 분해',y=2.85,size=29));self.to(139);self.clear_body(.5)
  self.show(plot(F,y=1.8,h=1.5,yr=(-5,5)),eq(r'f(x)',x=6.6,y=2.5,size=28,color=PURPLE),plot(lambda x:F(x)**2,y=-.2,h=1.5,yr=(0,22),area=True),eq(r'|f(x)|^2',x=6.5,y=.7,size=27,color=PURPLE),eq(r'\int_0^{2\pi}|f(x)|^2dx=14\pi',y=-2.2,size=39));self.to(144);self.clear_body(.4)
  self.show(energy([9,4,1],[r'9\pi',r'4\pi',r'\pi'],y=1.1),eq(r'\text{example: }e_k=\sin(kx)/\sqrt{\pi},\quad k=1,2,3',y=2.65,size=31),eq(r'\|f\|^2=\sum_{k=1}^{\infty}|\langle \varphi_k,f\rangle|^2',y=-.6,size=43),txt('일반식: 완전한 정규직교기저 φₖ에서 성립',y=-1.7,size=27,color=MUTED))
  self.to(149);self.show(txt('파르세발 등식',y=-2.65,size=34,color=GOLD))
class Shot10(ChapterScene):
 shot=9
 def s10(self):
  self.show(plot(F,y=2,h=1.5,yr=(-5,5)),eq(r'f=3\sin x+2\sin2x+\sin3x',y=.8,size=35,color=PURPLE))
  comps=VGroup()
  for k,a,c,x in [(1,3,BLUE,-4.7),(2,2,GREEN,0),(3,1,GOLD,4.7)]:
   comps.add(plot(lambda z,k=k,a=a:a*np.sin(k*z),x=x,y=-.5,w=3.5,h=1.2,yr=(-3.5,3.5),col=c),eq(str(a),x=x,y=-1.55,size=31,color=c))
  self.play(TransformFromCopy(self.mobjects[3],comps),run_time=1.7)
  self.show(energy([9,4,1],[r'9\pi',r'4\pi',r'\pi'],y=-2.5))
class Shot11(ChapterScene):
 shot=10
 def s11(self):
  a=axis(y=.4,h=3.3,yr=(-1.5,1.5));target=VGroup(Line(a.c2p(0,1),a.c2p(PI,1),color=GOLD,stroke_opacity=.65),Line(a.c2p(PI,-1),a.c2p(TAU,-1),color=GOLD,stroke_opacity=.65))
  self.show(a,target,txt('無限'.replace('無限','무한')+' 성분이 필요한 함수',y=2.8,size=32),eq(r'S_N(x)=\frac4\pi\sum_{k=0}^{N-1}\frac{\sin((2k+1)x)}{2k+1}',y=-1.95,size=37))
  fn=lambda n:lambda x:4/PI*sum(np.sin((2*k+1)*x)/(2*k+1) for k in range(n))
  line=curve(a,fn(1),BLUE);label=eq('N=1',x=5,y=2.3,size=29,color=BLUE);self.add(line,label)
  for n in [3,7,15,40]:
   self.play(Transform(line,curve(a,fn(n),BLUE)),Transform(label,eq(f'N={n}',x=5,y=2.3,size=29,color=BLUE)),run_time=.8)
  self.show(txt('유한 부분합 · 불연속점 근처의 진동',y=-2.95,size=23,color=MUTED),duration=.3)
