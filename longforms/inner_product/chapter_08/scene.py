"""215-second Chapter 8: from signed coordinate products to function geometry."""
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
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('함수를 벡터로 바라보기',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 8',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(214.999999,self.offset+self.time)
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







SIG=.6
def rho(x,mu=1):return np.exp(-(np.asarray(x)-mu)**2/(2*SIG**2))/(np.sqrt(TAU)*SIG)
def psi(x,mu=1):return np.sqrt(rho(x,mu))*np.exp(2j*np.asarray(x))
def expectation_rects(p=.75,a0=2,a1=6,x=0,y=-.7,w=12,scale=.35):
 g=VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1));left=x-w/2
 for prob,a,c in [(p,a0,BLUE),(1-p,a1,GREEN)]:
  ww=w*prob;col=c if a>=0 else RED;h=max(.005,abs(a)*scale)
  if ww>.00001:g.add(Rectangle(width=ww,height=h,color=col,fill_color=col,fill_opacity=.3).move_to([left+ww/2,y+a*scale/2,0]))
  left+=ww
 return g
def probbar(p=.75,y=0,w=12):
 return VGroup(Rectangle(width=w*p,height=.75,color=BLUE,fill_color=BLUE,fill_opacity=.6).move_to([-w/2+w*p/2,y,0]),Rectangle(width=w*(1-p),height=.75,color=GREEN,fill_color=GREEN,fill_opacity=.6).move_to([w*p/2,y,0]))
def wax(y=0,h=1.6,yr=(-1,1)):
 return Axes(x_range=[-4.5,4.5,1],y_range=[*yr,1],x_length=12,y_length=h,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([0,y,0])
def wave(a,fn,c=BLUE):
 return a.plot(fn,x_range=[-4.5,4.5,.025],color=c,stroke_width=2.6)
def density_area(a,mu=1,signed=False):
 g=VGroup();fn=lambda x:x*rho(x,mu) if signed else rho(x,mu)
 edges=[-4.5,0,4.5] if signed else [-4.5,4.5]
 for l,r in zip(edges,edges[1:]):
  c=RED if signed and r<=0 else GREEN if signed else BLUE
  g.add(Polygon(a.c2p(l,0),*[a.c2p(x,fn(x)) for x in np.linspace(l,r,180)],a.c2p(r,0),stroke_width=0,fill_color=c,fill_opacity=.25))
 return g
def metric_picture(m=3,x=-3.4,y=.5):
 a=Axes(x_range=[-2,2,1],y_range=[-2,2,1],x_length=4.2,y_length=4.2,tips=False,axis_config={'include_ticks':False,'color':MUTED,'stroke_width':1}).move_to([x,y,0])
 ell=ParametricFunction(lambda t:a.c2p(np.cos(t)/np.sqrt(m),np.sin(t)),t_range=[0,TAU,.025],color=BLUE,stroke_width=3)
 return VGroup(a,ell)
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  self.show(probbar(y=1.7),txt('측정값 2',x=-1.5,y=1.7,size=31),txt('측정값 6',x=4.5,y=1.7,size=29,width=2.8),eq(r'p_0=\tfrac34,\quad p_1=\tfrac14',y=.3,size=42));self.to(4)
  self.show(eq(r'|\psi\rangle=\tfrac{\sqrt3}{2}|0\rangle+\tfrac i2|1\rangle',y=-1.35,size=42));self.to(12)
  dots=VGroup()
  vals=[2,6,2,2,2,2,6,2,6,2,2,2]
  for i,v in enumerate(vals):
   x=(i%6-2.5)*1.7;y=.7-(i//6)*1.15;c=BLUE if v==2 else GREEN
   dots.add(Circle(radius=.35,color=c,fill_color=c,fill_opacity=.2).move_to([x,y,0]),eq(str(v),x=x,y=y,size=29,color=c))
  self.clear_body(.3);self.show(dots,txt('독립 준비한 동일 상태의 측정 결과 예시',y=2.8,size=28,color=MUTED));self.to(18)
  self.show(eq(r'\mathbb E[A]=2\cdot\tfrac34+6\cdot\tfrac14=3',y=-2.1,size=43,color=PURPLE),txt('실제 결과는 2 또는 6 · 기댓값은 3',y=-2.85,size=25,color=MUTED))
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  rr=expectation_rects();self.show(rr,eq(r'2\times\tfrac34=1.5',x=-1.5,y=-.35,size=33,color=BLUE),eq(r'6\times\tfrac14=1.5',x=4.5,y=.7,size=32,color=GREEN,width=3),txt('폭 = 측정 확률  ·  높이 = 측정값',y=2.8,size=29,color=GOLD));self.to(27)
  self.show(eq(r'\tfrac34',x=-1.5,y=-1.25,size=31,color=GOLD),eq(r'\tfrac14',x=4.5,y=-1.25,size=31,color=GOLD));self.to(32)
  self.show(eq(r'\mathbb E[A]=1.5+1.5=3',y=-2.35,size=44,color=PURPLE))
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  self.show(eq(r'\widehat A=\begin{pmatrix}2&0\\0&6\end{pmatrix}',y=1.4,size=51,color=GOLD),txt('관측 가능한 물리량을 표현하는 자기수반 연산자',y=-.2,size=30));self.to(42)
  self.show(eq(r'\widehat A|0\rangle=2|0\rangle,\qquad\widehat A|1\rangle=6|1\rangle',y=-1.8,size=40));self.to(48)
  self.clear_body(.3)
  left=VGroup(Arrow([-5,-.7,0],[-4.5,-.7,0],buff=0,color=BLUE),Arrow([-5,-.7,0],[-5,-.2,0],buff=0,color=GREEN))
  right=VGroup(Arrow([1,-.7,0],[1.5,-.7,0],buff=0,color=BLUE),Arrow([1,-.7,0],[1,-.2,0],buff=0,color=GREEN))
  self.show(left,right,eq(r'\widehat A',x=-1.8,y=.8,size=47,color=GOLD))
  self.play(Transform(right,VGroup(Arrow([1,-.7,0],[1.5,-.7,0],buff=0,color=BLUE).scale(2,about_point=[1,-.7,0]),Arrow([1,-.7,0],[1,-.2,0],buff=0,color=GREEN).scale(6,about_point=[1,-.7,0]))),run_time=1.5)
  self.show(eq('2|0\\rangle',x=3.6,y=-.7,size=33,color=BLUE),eq('6|1\\rangle',x=1.4,y=2.7,size=33,color=GREEN),txt('方向'.replace('方向','방향')+'을 유지하고 고유값을 곱함',y=-2.3,size=29,color=MUTED))
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  self.show(eq(r'|\psi\rangle=\alpha|0\rangle+\beta|1\rangle',y=2.4,size=44,color=PURPLE));self.to(58)
  self.show(eq(r'\widehat A|\psi\rangle=\alpha\widehat A|0\rangle+\beta\widehat A|1\rangle',y=.9,size=43),eq(r'=2\alpha|0\rangle+6\beta|1\rangle',y=-.5,size=46,color=GOLD));self.to(65)
  self.show(eq(r'\langle\psi|\widehat A|\psi\rangle=(\overline\alpha\langle0|+\overline\beta\langle1|)(2\alpha|0\rangle+6\beta|1\rangle)',y=-2.2,size=34))
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  cells=VGroup()
  formulas=[r'2|\alpha|^2\langle0|0\rangle',r'6\overline\alpha\beta\langle0|1\rangle',r'2\overline\beta\alpha\langle1|0\rangle',r'6|\beta|^2\langle1|1\rangle']
  for i,f in enumerate(formulas):
   x=(-1 if i%2==0 else 1)*3.3;y=1.7-(i//2)*2
   c=GREEN if i in [0,3] else RED
   cells.add(RoundedRectangle(width=5.8,height=1.4,corner_radius=.1,color=c,fill_color=c,fill_opacity=.08).move_to([x,y,0]),eq(f,x=x,y=y,size=33,color=c,width=5.6))
  self.show(cells,txt('ブラ'.replace('ブラ','브라')+'와 켓의 네 가지 성분',y=3,size=26,color=MUTED))
  self.to(75)
  self.show(eq(r'\langle i|j\rangle=\delta_{ij}',y=-1.65,size=39),txt('푸리에 성분 추출과 같은 직교성',y=-2.6,size=28,color=MUTED));self.to(81)
  self.clear_body(.4);self.show(eq(r'\langle\psi|\widehat A|\psi\rangle=2|\alpha|^2+6|\beta|^2',y=.8,size=51,color=GOLD),txt('대각 성분만 남습니다',y=-1,size=34))
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  p=ValueTracker(.75);g=expectation_rects();v=DecimalNumber(3,num_decimal_places=2,font_size=41,color=PURPLE).move_to([0,-1.9,0])
  self.show(g,eq(r'|\alpha|^2=p_0,\quad|\beta|^2=p_1',y=2.8,size=40),eq(r'\langle\psi|\widehat A|\psi\rangle=2p_0+6p_1',y=-1.2,size=38),v);self.to(94)
  g.add_updater(lambda m:m.become(expectation_rects(p.get_value())));v.add_updater(lambda m:m.set_value(2*p.get_value()+6*(1-p.get_value())))
  self.play(p.animate.set_value(.05),run_time=2);self.play(p.animate.set_value(.85),run_time=2)
  self.to(99);self.play(p.animate.set_value(.75),run_time=1);g.clear_updaters();v.clear_updaters()
  self.show(txt('같은 확률 폭 · 같은 측정값 높이 · 같은 넓이 합',y=-2.85,size=26,color=GOLD));self.to(105)
  self.clear_body(.4);self.show(eq(r'\boxed{\langle A\rangle_\psi=\langle\psi|\widehat A|\psi\rangle=\sum_ka_kp_k}',y=.7,size=47),txt('정규화된 상태와 관측량 사이의 관계',y=-1.2,size=32))
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  self.show(eq(r'|\psi\rangle=\tfrac{\sqrt3}{2}|0\rangle+\tfrac i2|1\rangle',y=2.8,size=39),Line([0,-2.6,0],[0,1.9,0],color=MUTED,stroke_width=1),txt('기댓값의 수학적 계산',x=-3.8,y=1.4,size=31,color=PURPLE),eq(r'\widehat A|\psi\rangle=\sqrt3|0\rangle+3i|1\rangle',x=-3.8,y=.2,size=34,width=6.8),eq(r'\langle\psi|\widehat A|\psi\rangle=3',x=-3.8,y=-1.3,size=35,width=6.8),txt('실제 사영측정의 결과',x=3.8,y=1.4,size=31,color=GOLD),eq(r'2:\ |0\rangle\quad(75\%)',x=3.8,y=.1,size=35),eq(r'6:\ |1\rangle\quad(25\%)',x=3.8,y=-1.3,size=35))
  self.to(118);self.show(txt('A|ψ⟩ 자체를 측정 후 상태로 해석하지 않습니다',y=-2.8,size=27,color=GOLD))
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  self.show(eq(r'\langle\psi|\widehat A|\psi\rangle=\sum_i\overline{\psi_i}(\widehat A\psi)_i',y=1.8,size=47),eq(r'(\psi_1,\psi_2,\ldots,\psi_n)\longrightarrow\psi(x)',y=-.1,size=42,color=BLUE))
  self.to(130);self.clear_body(.4)
  a=wax(y=.4,h=2.6);re=wave(a,lambda x:psi(x).real,BLUE);im=wave(a,lambda x:psi(x).imag,GREEN)
  self.show(a,re,im,eq(r'\langle\psi|\widehat A|\psi\rangle=\int_{-\infty}^{\infty}\overline{\psi(x)}(\widehat A\psi)(x)\,dx',y=2.7,size=38),txt('파동함수의 실수부',x=-3,y=-1.5,size=27,color=BLUE),txt('파동함수의 허수부',x=3,y=-1.5,size=27,color=GREEN),eq(r'\psi\in D(\widehat A)',y=-2.5,size=31,color=MUTED))
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  a=wax(y=1.6,h=1.3);b=wax(y=-.4,h=1.3,yr=(-1.5,1.5))
  self.show(a,b,wave(a,lambda x:psi(x).real),wave(a,lambda x:psi(x).imag,GREEN),wave(b,lambda x:(x*psi(x)).real),wave(b,lambda x:(x*psi(x)).imag,GREEN),eq(r'\psi(x)',x=-5.2,y=2.6,size=30,color=BLUE),eq(r'(\widehat x\psi)(x)=x\psi(x)',x=-3.6,y=.65,size=30,color=GOLD),txt('청색: 실수부 · 녹색: 허수부',y=-1.6,size=25,color=MUTED));self.to(146)
  self.clear_body(.4);mu=ValueTracker(1);a=wax(y=1.5,h=1.4,yr=(0,.8));b=wax(y=-.4,h=1.5,yr=(-1,1))
  def density():return VGroup(density_area(a,mu.get_value()),wave(a,lambda x:rho(x,mu.get_value())),density_area(b,mu.get_value(),True),wave(b,lambda x:x*rho(x,mu.get_value()),GREEN))
  g=density();value=DecimalNumber(1,num_decimal_places=2,font_size=35,color=PURPLE).move_to([5.5,2.75,0])
  self.show(a,b,g,value,eq(r'\langle x\rangle=',x=3.9,y=2.75,size=33,color=PURPLE),eq(r'\rho(x)=|\psi(x)|^2',x=-3.3,y=2.7,size=31,color=BLUE),eq(r'\langle x\rangle=\int_{-\infty}^{\infty}x|\psi(x)|^2dx=\int x\rho(x)\,dx',y=-2.2,size=37))
  self.to(153);g.add_updater(lambda m:m.become(density()));value.add_updater(lambda m:m.set_value(mu.get_value()))
  self.play(mu.animate.set_value(-1),run_time=3);g.clear_updaters();value.clear_updaters()
class Shot10(ChapterScene):
 shot=9
 def s10(self):
  weight=ValueTracker(3);g=metric_picture();self.show(g,txt('공간의 기하학',x=-3.4,y=2.8,size=31,color=BLUE),txt('물리량의 기댓값',x=3.5,y=2.8,size=31,color=PURPLE));self.to(162)
  mform=eq(r'\langle u,v\rangle_M=u^{\mathsf T}Mv',x=-3.5,y=-2,size=34,width=6.5)
  self.show(mform);self.to(166)
  g.add_updater(lambda m:m.become(metric_picture(weight.get_value())))
  self.play(weight.animate.set_value(.5),run_time=2);self.play(weight.animate.set_value(5.4),run_time=2);g.clear_updaters()
  self.play(Transform(mform,eq(r'v^{\mathsf T}Mv=1',x=-3.4,y=-2,size=34,color=BLUE)),run_time=.4);self.to(174)
  rr=expectation_rects(x=3.5,y=-.4,w=5.5,scale=.3)
  self.show(rr,eq(r'\psi^\dagger A\psi',x=3.5,y=-1.5,size=39,color=PURPLE));self.to(182)
  self.clear_body(.4);self.show(eq(r'v^{\mathsf T}Mv\qquad\psi^\dagger A\psi',y=1.4,size=51),eq(r'Q_B(z)=z^\dagger Bz',y=-.1,size=49,color=GOLD),txt('이차형식',y=-1.6,size=39))
class Shot11(ChapterScene):
 shot=10
 def s11(self):
  self.show(txt('실수 공간의 길이 제곱',x=-3.7,y=2.6,size=33,color=BLUE),txt('물리량의 기댓값',x=3.7,y=2.6,size=33,color=PURPLE),eq(r'M^{\mathsf T}=M,\quad v^{\mathsf T}Mv>0\ (v\ne0)',x=-3.7,y=1.2,size=33,width=6.8),eq(r'A^\dagger=A,\quad\psi^\dagger A\psi\in\mathbb R',x=3.7,y=1.2,size=33,width=6.8),txt('대칭 양의 정부호',x=-3.7,y=-.1,size=28,color=BLUE),txt('자기수반',x=3.7,y=-.1,size=28,color=PURPLE),txt('복소 공간: 에르미트 양의 정부호',x=-3.7,y=-1.25,size=24,color=MUTED,width=6.8))
  self.to(189);self.clear_body(.4)
  a0=ValueTracker(2)
  rr=expectation_rects(a0=2,y=0,scale=.3)
  value=DecimalNumber(3,num_decimal_places=2,font_size=39,color=PURPLE).move_to([0,-2.1,0])
  eig=DecimalNumber(2,num_decimal_places=1,font_size=32,color=GOLD).move_to([-2,2.75,0])
  self.show(rr,value,eig,eq(r'A=\operatorname{diag}(',x=-4.6,y=2.75,size=33),eq(r',6)',x=-.8,y=2.75,size=33),txt('確率'.replace('確率','확률')+' 폭은 3/4, 1/4로 고정',y=-2.85,size=26,color=MUTED))
  rr.add_updater(lambda m:m.become(expectation_rects(a0=a0.get_value(),y=0,scale=.3)));value.add_updater(lambda m:m.set_value(.75*a0.get_value()+1.5));eig.add_updater(lambda m:m.set_value(a0.get_value()))
  self.play(a0.animate.set_value(-4),run_time=4)
  self.to(197);self.play(a0.animate.set_value(-2),run_time=1)
  rr.clear_updaters();value.clear_updaters();eig.clear_updaters()
  self.show(eq(r'\psi\ne0,\quad\psi^\dagger A\psi=0',x=3.4,y=2.7,size=33,width=6.5),duration=.4)
class Shot12(ChapterScene):
 shot=11
 def s12(self):
  g=metric_picture(x=-3.6,y=.7);rr=expectation_rects(x=3.6,y=-.2,w=5.5,scale=.3)
  self.show(g,rr,txt('길이를 정의하는 기준',x=-3.6,y=2.9,size=29,color=BLUE),txt('관측량의 평균을 계산',x=3.6,y=2.9,size=29,color=PURPLE),eq(r'v^{\mathsf T}Mv',x=-3.6,y=-1.7,size=43,color=BLUE),eq(r'\langle\psi|\widehat A|\psi\rangle',x=3.6,y=-1.7,size=43,color=PURPLE));self.to(207)
  self.show(eq(r'\boxed{z^\dagger Bz}',y=-2.65,size=41,color=GOLD))
