"""192-second Chapter 5: from signed coordinate products to function geometry."""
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

# MiKTeX may finish DVI generation but fail while writing its external log.
# Accept only a completed, error-free DVI transcript; genuine TeX failures raise.
from manim.utils import tex_file_writing as _tex
_original_compile_tex=_tex.compile_tex
def _verified_compile_tex(tex_file,tex_compiler,output_format):
 try:return _original_compile_tex(tex_file,tex_compiler,output_format)
 except ValueError:
  result=tex_file.with_suffix(output_format);log=tex_file.with_suffix('.log')
  transcript=log.read_text(errors='replace') if log.exists() else ''
  if result.exists() and result.stat().st_size>100 and 'Output written on' in transcript and not any(l.startswith('!') for l in transcript.splitlines()):
   return result
  raise
_tex.compile_tex=_verified_compile_tex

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
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('함수를 벡터로 바라보기',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 5',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(191.999999,self.offset+self.time)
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




X=np.arange(1.,7.);Y=np.array([-1.,1.,-1.,1.,-1.,1.]);HAT=np.array([3.,4.,3.,4.,3.,4.]);R=X-HAT
def row(vals,y=0,col=BLUE):
 g=VGroup()
 for i,v in enumerate(vals):
  c=(BLUE if i%2==0 else GREEN) if col is None else col;x=(i-2.5)*1.8
  g.add(RoundedRectangle(width=1.6,height=.7,corner_radius=.08,color=c,stroke_width=1.5,fill_color=c,fill_opacity=.1).move_to([x,y,0]),(txt(str(v),x=x,y=y,size=30,color=c,width=1.4) if any('\uac00'<=ch<='\ud7a3' for ch in str(v)) else eq(str(v),x=x,y=y,size=32,color=c,width=1.4)))
 return g
def dice(y=0):
 g=VGroup()
 pos=[(-.2,.2),(.2,-.2),(.2,.2),(-.2,-.2),(0,0),(-.2,0),(.2,0)]
 idx=[[4],[0,1],[0,1,4],[0,1,2,3],[0,1,2,3,4],[0,1,2,3,5,6]]
 for i in range(6):
  x=(i-2.5)*1.8
  g.add(Square(.7,color=INK,stroke_width=1.5).move_to([x,y,0]))
  g.add(*[Dot([x+pos[j][0],y+pos[j][1],0],radius=.045,color=INK) for j in idx[i]])
 return g
def bars(vals,y=0,scale=.35,labels=True):
 g=VGroup(Line([-5.7,y,0],[5.7,y,0],color=MUTED,stroke_width=1))
 for i,v in enumerate(vals):
  x=(i-2.5)*1.8;c=BLUE if v>=0 else RED;h=max(.008,abs(v)*scale)
  g.add(Rectangle(width=1.4,height=h,color=c,fill_color=c,fill_opacity=.27).move_to([x,y+v*scale/2,0]))
  if labels:g.add(eq(f'{v:g}',x=x,y=y+v*scale+(.22 if v>=0 else -.22),size=25,color=c))
 return g
def weighted(t=.5):
 probs=np.array([(1-t)/3,t/3]*3);g=VGroup(Line([-6,0,0],[6,0,0],color=MUTED,stroke_width=1));left=-6
 for i,(v,p) in enumerate(zip(X*Y,probs)):
  w=12*p;c=BLUE if v>0 else RED
  g.add(Rectangle(width=w,height=abs(v)*.38,color=c,fill_color=c,fill_opacity=.3).move_to([left+w/2,v*.19,0]),eq(f'{v:+g}',x=left+w/2,y=v*.38+(.22 if v>0 else -.22),size=23,color=c,width=max(.2,w-.1)))
  left+=w
 return g
def projection(generic=False):
 o=np.array([-3.,-1.,0]);h=np.array([1.,-1.,0]);x=np.array([1.,2.,0])
 plane=Polygon([-5,-.7,0],[-1,.65,0],[5,-.8,0],[1,-2.15,0],color=BLUE,fill_color=BLUE,fill_opacity=.13)
 return VGroup(plane,Arrow(o,x,buff=0,color=PURPLE),Arrow(o,h,buff=0,color=GREEN),Arrow(h,x,buff=0,color=RED),eq('X',x=1.35,y=2.2,size=31,color=PURPLE),eq(r'\widehat X',x=1.4,y=-1.35,size=29,color=GREEN),eq(r'R=X-\widehat X',x=3.2,y=.6,size=29,color=RED),txt('홀짝 정보로 표현 가능한 부분공간 V',y=2.9,size=27,color=MUTED))
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  t=ValueTracker(.5);g=weighted();self.show(g,eq(r'\sum_i u_iv_i',y=2.9,size=41))
  lab=row(['1']*6,y=-2.85,col=GOLD).scale(.7)
  self.show(lab,duration=.4);self.to(5)
  self.play(Transform(lab,row([r'\Delta x']*6,y=-2.85,col=GOLD).scale(.7)),run_time=.8)
  self.to(9);self.play(FadeOut(lab),run_time=.3)
  g.add_updater(lambda m:m.become(weighted(t.get_value())))
  self.play(t.animate.set_value(.8),run_time=1.5);g.clear_updaters()
  self.show(eq(r'\text{width}=p_i,\quad\sum_i p_i=1',y=-2.55,size=32,color=GOLD),duration=.4)
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  self.show(dice(y=2.5),row([1,2,3,4,5,6],y=.8),eq('X',x=-6.2,y=.8,size=35,color=BLUE));self.to(18)
  self.show(row([-1,1,-1,1,-1,1],y=-.7,col=GREEN),eq('Y',x=-6.2,y=-.7,size=35,color=GREEN),eq(r'X=(1,2,3,4,5,6),\quad Y=(-1,1,-1,1,-1,1)',y=-2.25,size=33),txt('각 좌표는 같은 주사위 결과에 대응',y=-2.95,size=24,color=MUTED))
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  t=ValueTracker(.5);g=weighted();v=DecimalNumber(.5,num_decimal_places=3,font_size=35,color=PURPLE).move_to([4.8,2.9,0])
  self.show(g,eq(r'\mathbb E[XY]=\sum_{i=1}^6X_iY_ip_i=',x=-1.4,y=2.9,size=36),v,txt('높이: XᵢYᵢ   ·   폭: pᵢ   ·   전체 폭 = 1',y=-2.8,size=28,color=GOLD))
  g.add_updater(lambda m:m.become(weighted(t.get_value())));v.add_updater(lambda m:m.set_value(7*t.get_value()-3))
  self.play(t.animate.set_value(.24),run_time=2);self.to(33)
  self.show(VGroup(Line([-6,-2.5,0],[6,-2.5,0],color=GOLD),Line([-6,-2.4,0],[-6,-2.5,0],color=GOLD),Line([6,-2.4,0],[6,-2.5,0],color=GOLD)),duration=.4);self.to(37)
  self.play(t.animate.set_value(.85),run_time=2.5);self.play(t.animate.set_value(.5),run_time=1.5)
  g.clear_updaters();v.clear_updaters()
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  self.show(eq(r'P=\operatorname{diag}(p_1,\ldots,p_6)',y=2.5,size=40),eq(r'X^{\mathsf T}PY=\sum_iX_iY_ip_i',y=1.2,size=42),eq(r'\langle X,Y\rangle=\mathbb E[XY]',y=-.2,size=46,color=GOLD))
  self.to(47);self.show(txt('확률이 가중치가 되는 내적',y=-1.4,size=30,color=MUTED));self.to(55)
  self.clear_body(.4);self.show(eq(r'L^2(\Omega,\mathcal F,\mathbb P)',y=2,size=46,color=GREEN),eq(r'\langle X,Y\rangle=\int_\Omega XY\,d\mathbb P',y=.3,size=43),txt('제곱적분 가능  ·  거의 확실하게 같으면 같은 원소',y=-1.3,size=28),txt('힐베르트 공간',y=-2.5,size=36,color=GOLD))
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  g=bars(X,y=-.5,scale=.4)
  self.show(g,eq(r'\mathbb E[X]=3.5',y=2.9,size=38,color=GOLD))
  self.play(Transform(g,bars(X-3.5,y=.2,scale=.7)),run_time=2)
  self.show(eq(r'X_c=X-\mathbb E[X],\quad\operatorname{Var}(X)=\langle X_c,X_c\rangle=\frac{35}{12}',y=-2.35,size=35))
  self.to(67);self.clear_body(.4)
  self.show(bars((X-3.5)**2,y=-.8,scale=.4),eq(r'\sigma_X=\sqrt{\operatorname{Var}(X)}=\|X_c\|',y=2.9,size=42),eq(r'\sigma_X=\sqrt{35/12}\approx1.708',y=-2.2,size=38,color=GOLD))
  self.to(72);self.clear_body(.4)
  theta=np.arccos(np.sqrt(3/35));o=np.array([-4.,-.9,0]);u=o+RIGHT*(3*np.sqrt(35/12));v=o+np.array([3*np.cos(theta),3*np.sin(theta),0])
  self.show(Arrow(o,u,buff=0,color=BLUE),Arrow(o,v,buff=0,color=GREEN),Arc(radius=1.05,start_angle=0,angle=theta,arc_center=o,color=GOLD),eq('X_c',x=1.6,y=-.85,size=30,color=BLUE),eq('Y_c',x=-3,y=2.2,size=30,color=GREEN),eq(r'72.98^\circ',x=-2.2,y=.05,size=29,color=GOLD),eq(r'\operatorname{Cov}(X,Y)=\langle X_c,Y_c\rangle',y=-1.9,size=35),eq(r'\rho_{XY}=\frac{\langle X_c,Y_c\rangle}{\|X_c\|\|Y_c\|}=\cos\theta\quad(\sigma_X,\sigma_Y>0)',y=-2.65,size=34))
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  d=dice(y=2.5);r=row([1,2,3,4,5,6],y=1)
  self.show(d,r);self.to(89);self.show(txt('正確'.replace('正確','정확')+'한 값 대신 어떤 정보를 관측할까요?',y=-.5,size=32));self.to(92)
  self.play(Transform(r,row(['홀','짝','홀','짝','홀','짝'],y=1,col=None)),run_time=1.2)
  self.show(RoundedRectangle(width=5,height=1.3,corner_radius=.15,color=BLUE).move_to([-3,-1.8,0]),RoundedRectangle(width=5,height=1.3,corner_radius=.15,color=GREEN).move_to([3,-1.8,0]),txt('홀수: 1, 3, 5',x=-3,y=-1.8,size=32,color=BLUE),txt('짝수: 2, 4, 6',x=3,y=-1.8,size=32,color=GREEN))
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  self.show(row([1,2,3,4,5,6],y=2.35),row(['홀','짝','홀','짝','홀','짝'],y=.95,col=None))
  self.to(105);self.show(row(['a','b','a','b','a','b'],y=-.5,col=None),duration=.5)
  self.to(109);self.show(eq(r'V=\{(a,b,a,b,a,b):a,b\in\mathbb R\}',y=-2,size=39),txt('동일한 관측 결과에는 동일한 추정값',y=-2.9,size=26,color=MUTED),duration=.5)
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  z=ValueTracker(0)
  def grouped():
   out=VGroup()
   for vals,c,center,mean in [([1,3,5],BLUE,-3.5,3),([2,4,6],GREEN,3.5,4)]:
    for j,v in enumerate(vals):
     h=((1-z.get_value())*v+z.get_value()*mean)*.5;x=center+(j-1)*1.45
     out.add(Rectangle(width=1.1,height=h,color=c,fill_color=c,fill_opacity=.25).move_to([x,-1+h/2,0]))
    out.add(DashedLine([center-2.1,-1+mean*.5,0],[center+2.1,-1+mean*.5,0],color=GOLD),eq(str(mean),x=center,y=-1.55,size=34,color=GOLD))
   return out
  g=grouped();self.show(g,txt('공정한 주사위: 각 결과의 확률 1/6',y=2.9,size=29,color=MUTED),eq(r'\frac{1+3+5}{3}=3\qquad\frac{2+4+6}{3}=4',y=-2.65,size=35));self.to(117)
  g.add_updater(lambda m:m.become(grouped()));self.play(z.animate.set_value(1),run_time=2);g.clear_updaters();self.to(120)
  self.clear_body(.4);self.show(row([3,4,3,4,3,4],y=.8,col=None),eq(r'\widehat X=(3,4,3,4,3,4)',y=-1,size=43,color=GREEN),txt('그룹별 평균을 각 결과의 좌표로 배치',y=2.6,size=30))
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  g=bars(X,y=-.7,scale=.4);self.show(g,eq(r'R=X-\widehat X',y=2.8,size=42))
  self.play(Transform(g,bars(R,y=.5,scale=.6)),run_time=1.8)
  self.show(eq(r'R=(-2,-2,0,0,2,2)',y=-1.5,size=39,color=GOLD));self.to(132)
  self.show(eq(r'\text{odd: }-2+0+2=0\qquad\text{even: }-2+0+2=0',y=-2.6,size=34))
class Shot10(ChapterScene):
 shot=9
 def s10(self):
  a=ValueTracker(-4);b=ValueTracker(-4)
  def products():
   return bars(R*np.array([a.get_value(),b.get_value()]*3),y=.5,scale=.16,labels=False)
  g=products();self.show(g,eq(r'R=(-2,-2,0,0,2,2),\quad G=(a,b,a,b,a,b)',y=2.9,size=31))
  av=DecimalNumber(-4,num_decimal_places=1,font_size=28,color=BLUE).move_to([-2,2.1,0]);bv=DecimalNumber(-4,num_decimal_places=1,font_size=28,color=GREEN).move_to([2,2.1,0])
  self.add(av,bv,eq('a=',x=-2.8,y=2.1,size=27,color=BLUE),eq('b=',x=1.2,y=2.1,size=27,color=GREEN))
  av.add_updater(lambda m:m.set_value(a.get_value()));bv.add_updater(lambda m:m.set_value(b.get_value()))
  self.to(143);self.show(eq(r'\langle R,G\rangle=\frac16[(-2a+0+2a)+(-2b+0+2b)]=0',y=-1.8,size=36),txt('a, b를 어떻게 선택해도 내적은 0',y=-2.8,size=27,color=GREEN))
  g.add_updater(lambda m:m.become(products()));self.play(a.animate.set_value(3),b.animate.set_value(3),run_time=3)
  self.play(a.animate.set_value(-2),b.animate.set_value(4),run_time=2);g.clear_updaters();av.clear_updaters();bv.clear_updaters()
  self.to(151);self.clear_body(.4);self.show(projection(),eq(r'R\perp V,\quad \langle R,G\rangle=0\ \ \forall G\in V',y=-2.85,size=37))
class Shot11(ChapterScene):
 shot=10
 def s11(self):
  self.show(projection(),eq(r'X=\widehat X+R,\quad\widehat X\in V,\quad R\perp V',y=-2.8,size=37))
class Shot12(ChapterScene):
 shot=11
 def s12(self):
  a=ValueTracker(2);b=ValueTracker(5);g=projection()
  self.show(g,duration=.4)
  def candidate():
   # A schematic embedding preserves perpendicular residual and in-plane displacement.
   pp=np.array([1+(a.get_value()-3)*.75,-1+(b.get_value()-4)*.3,0]);xx=np.array([1.,2.,0])
   return VGroup(Dot(pp,color=GOLD),DashedLine(pp,xx,color=GOLD),eq('G',x=pp[0]-.25,y=pp[1]-.35,size=27,color=GOLD))
  c=candidate();self.add(c);c.add_updater(lambda m:m.become(candidate()))
  self.play(a.animate.set_value(4),b.animate.set_value(2.4),run_time=2)
  self.to(170);self.clear_body(.4);c.clear_updaters()
  def strips():
   extra=((a.get_value()-3)**2+(b.get_value()-4)**2)/2;scale=1.7
   return VGroup(Rectangle(width=(8/3)*scale,height=.8,color=GREEN,fill_color=GREEN,fill_opacity=.6).move_to([-3,.6,0]),Rectangle(width=max(.01,extra*scale),height=.8,color=GOLD,fill_color=GOLD,fill_opacity=.6).move_to([-3+(8/3)*scale/2+extra*scale/2,.6,0]))
  rr=strips();value=DecimalNumber(8/3+((4-3)**2+(2.4-4)**2)/2,num_decimal_places=4,font_size=36,color=GOLD).move_to([0,-.5,0])
  self.show(rr,value,eq(r'\mathbb E[(X-G)^2]=\underbrace{\frac83}_{\text{minimum}}+\underbrace{\frac{(a-3)^2+(b-4)^2}{2}}_{\text{extra error}}',y=2.5,size=37),eq(r'\|X-G\|^2=\|X-\widehat X\|^2+\|\widehat X-G\|^2',y=-2,size=36))
  rr.add_updater(lambda m:m.become(strips()));value.add_updater(lambda m:m.set_value(8/3+((a.get_value()-3)**2+(b.get_value()-4)**2)/2))
  self.play(a.animate.set_value(3),b.animate.set_value(4),run_time=3)
  rr.clear_updaters();value.clear_updaters()
  self.show(txt('주어진 정보만으로 얻는 최소 평균제곱오차',y=-2.85,size=27,color=GREEN),duration=.4)
class Shot13(ChapterScene):
 shot=12
 def s13(self):
  self.show(eq(r'\mathbb E[X\mid Y]=P_VX=\widehat X',y=2,size=47,color=GREEN),row([3,4,3,4,3,4],y=.35,col=None),txt('조건부 기댓값',y=-1.3,size=40,color=GOLD),txt('V = 홀짝 정보로 표현 가능한 모든 L² 확률변수',y=-2.5,size=26,color=MUTED))
  self.to(182);self.clear_body(.4)
  self.show(txt('함수의 주파수 성분',x=-3.7,y=2.8,size=29),txt('확률변수의 정보 성분',x=3.7,y=2.8,size=29))
  for x,c in [(-3.7,PURPLE),(3.7,BLUE)]:
   ar=Axes(x_range=[0,TAU,PI],y_range=[-1.5,1.5,1],x_length=5.5,y_length=1.6,tips=False,axis_config={'include_ticks':False,'color':MUTED,'stroke_width':1}).move_to([x,1.4,0])
   if x<0:self.show(ar,ar.plot(lambda z:(3*np.sin(z)+2*np.sin(2*z)+np.sin(3*z))/5,color=c),duration=.3)
   else:self.show(row([1,2,3,4,5,6],y=0).scale(.48).move_to([x,1.4,0]),duration=.3)
  self.show(eq(r'f\mapsto P_Wf',x=-3.7,y=-.1,size=40,color=PURPLE),eq(r'X\mapsto\mathbb E[X\mid Y]',x=3.7,y=-.1,size=40,color=GREEN),eq(r'\text{Orthogonal Projection}',y=-1.6,size=44),txt('주어진 부분공간에 속하는 성분을 추출',y=-2.7,size=29,color=GOLD))
