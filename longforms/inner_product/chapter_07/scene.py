"""159-second Chapter 7: from signed coordinate products to function geometry."""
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
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('함수를 벡터로 바라보기',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 7',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(158.999999,self.offset+self.time)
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






PLUS=np.array([1,1],complex)/np.sqrt(2);MINUS=np.array([1,-1],complex)/np.sqrt(2)
def probbar(p,y=0,x=0,w=12,h=.75):
 p=float(np.clip(p,0,1));g=VGroup()
 for cx,ww,c in [(x-w/2+w*p/2,w*p,BLUE),(x+w*p/2,w*(1-p),GREEN)]:
  if ww>.00001:g.add(Rectangle(width=ww,height=h,color=c,stroke_width=1,fill_color=c,fill_opacity=.65).move_to([cx,y,0]))
 return g
def plane(x=0,y=.3,size=4):
 a=Axes(x_range=[-1.4,1.4,1],y_range=[-1.4,1.4,1],x_length=size,y_length=size,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([x,y,0]);return a
def carrow(a,z,c=BLUE):
 return Arrow(a.c2p(0,0),a.c2p(float(np.real(z)),float(np.imag(z))),buff=0,color=c,stroke_width=3)
def signed_terms():
 return VGroup(Line([-5,.3,0],[5,.3,0],color=MUTED,stroke_width=1),Rectangle(width=2,height=1.3,color=BLUE,fill_color=BLUE,fill_opacity=.3).move_to([-2,.95,0]),Rectangle(width=2,height=1.3,color=RED,fill_color=RED,fill_opacity=.3).move_to([2,-.35,0]),eq(r'+\tfrac12',x=-2,y=.95,size=42,color=BLUE),eq(r'-\tfrac12',x=2,y=-.35,size=42,color=RED))
def real_state_plot(x=0,y=.3):
 o=np.array([x,y,0]);vec=lambda v:o+np.array([v[0].real,v[1].real,0])*2.3
 g=VGroup(Line(o+LEFT*2.6,o+RIGHT*2.6,color=MUTED,stroke_width=1),Line(o+DOWN*2.6,o+UP*2.6,color=MUTED,stroke_width=1),Arrow(o,vec(PLUS),buff=0,color=PURPLE),Arrow(o,vec(MINUS),buff=0,color=GOLD),eq('|+\\rangle',x=x+1.8,y=y+1.8,size=31,color=PURPLE),eq('|-\\rangle',x=x+1.8,y=y-1.8,size=31,color=GOLD))
 return o,vec,g
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  self.show(eq(r'|\psi\rangle=\begin{pmatrix}\alpha\\\beta\end{pmatrix}\in\mathbb C^2',y=1.3,size=48),eq(r'\langle\psi|\psi\rangle=1',y=-.6,size=43,color=GOLD));self.to(6);self.clear_body(.4)
  o=np.array([-4,-.7,0]);basis=VGroup(Arrow(o,o+RIGHT*2.2,buff=0,color=BLUE),Arrow(o,o+UP*2.2,buff=0,color=GREEN),eq('|0\\rangle',x=-1.4,y=-.8,size=32,color=BLUE),eq('|1\\rangle',x=-4,y=2,size=32,color=GREEN))
  self.show(basis,eq(r'\mathcal B=\{|0\rangle,|1\rangle\}',x=3.4,y=1.6,size=39),txt('두 기저 벡터로 이루어진 정규직교기저',y=-2.45,size=29,color=MUTED));self.to(10)
  self.show(eq(r'|\psi\rangle=\alpha|0\rangle+\beta|1\rangle',x=3.4,y=.15,size=42,width=7),eq(r'\alpha,\beta\in\mathbb C',x=3.4,y=-1.2,size=36,color=PURPLE))
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  self.show(eq(r'\langle0|\psi\rangle=\alpha\underbrace{\langle0|0\rangle}_{1}+\beta\underbrace{\langle0|1\rangle}_{0}=\alpha',y=1.6,size=43,color=BLUE),eq(r'\langle1|\psi\rangle=\alpha\underbrace{\langle1|0\rangle}_{0}+\beta\underbrace{\langle1|1\rangle}_{1}=\beta',y=-.2,size=43,color=GREEN))
  self.to(21);self.show(eq(r'c_k=\langle e_k,f\rangle\quad\longleftrightarrow\quad c_k=\langle k|\psi\rangle',y=-2.2,size=39),txt('정규직교기저와 내적하여 해당 좌표 추출',y=2.9,size=29,color=MUTED))
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  t=ValueTracker(0)
  def areas():
   g=VGroup();left=-3.25
   for A,c,startx in [(9,BLUE,-2.8),(4,GREEN,2.8)]:
    z=t.get_value();w=(1-z)*np.sqrt(A)+z*A/2;h=A/w;cx=(1-z)*startx+z*(left+A/4);left+=A/2
    g.add(Rectangle(width=w,height=h,color=c,fill_color=c,fill_opacity=.3).move_to([cx,.5,0]))
   return g
  rr=areas();self.show(rr,eq('9',x=-2.8,y=.5,size=46,color=BLUE),eq('4',x=2.8,y=.5,size=43,color=GREEN),eq(r'\|v\|^2=3^2+2^2=13',y=2.9,size=40))
  self.to(32)
  labels=[m for m in self.mobjects if m not in [self.header,self.panel,self.cap,rr]][:2]
  self.play(*[FadeOut(m) for m in labels],run_time=.3)
  rr.add_updater(lambda m:m.become(areas()));self.play(t.animate.set_value(1),run_time=3);rr.clear_updaters()
  self.show(eq(r'\langle\psi|\psi\rangle=|\alpha|^2+|\beta|^2',y=-2.2,size=43),txt('직교 성분의 제곱을 더하면 전체 크기의 제곱',y=-2.85,size=25,color=MUTED))
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  s=ValueTracker(1)
  def shape():
   z=s.get_value();w0=3*z*z;w1=9*z*z
   return VGroup(Rectangle(width=w0,height=1,color=BLUE,fill_color=BLUE,fill_opacity=.4).move_to([-6+w0/2,.5,0]),Rectangle(width=w1,height=1,color=GREEN,fill_color=GREEN,fill_opacity=.4).move_to([-6+w0+w1/2,.5,0]))
  g=shape();val=DecimalNumber(4,num_decimal_places=2,font_size=40,color=GOLD).move_to([0,-1.15,0])
  top=eq(r'v=|0\rangle+\sqrt3|1\rangle,\quad\|v\|^2=4',y=2.7,size=38)
  self.show(g,val,top,txt('전체 넓이',y=-.4,size=27,color=MUTED))
  g.add_updater(lambda m:m.become(shape()));val.add_updater(lambda m:m.set_value(4*s.get_value()**2))
  self.play(s.animate.set_value(.5),Transform(top,eq(r'|\psi\rangle=\frac{v}{2}=\frac12|0\rangle+\frac{\sqrt3}{2}|1\rangle,\quad\|\psi\|^2=1',y=2.7,size=36)),run_time=3);g.clear_updaters();val.clear_updaters();self.to(43)
  self.clear_body(.3);self.show(probbar(.25,y=.7),eq(r'\tfrac14',x=-4.5,y=.7,size=37),eq(r'\tfrac34',x=1.5,y=.7,size=37),eq(r'|\psi\rangle=\tfrac12|0\rangle+\tfrac{\sqrt3}{2}|1\rangle',y=2.4,size=41),eq(r'|\alpha|^2+|\beta|^2=\tfrac14+\tfrac34=1',y=-1.4,size=41))
  self.to(47);self.show(txt('각 영역은 음이 아니며 전체 합은 1',y=-2.65,size=29,color=GOLD))
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  self.show(probbar(.25,y=1.2),eq(r'|\alpha|^2',x=-4.5,y=1.2,size=36),eq(r'|\beta|^2',x=1.5,y=1.2,size=36),txt('수학: 직교 성분의 크기 제곱',y=2.7,size=30));self.to(57)
  self.show(probbar(.25,y=-.65),txt('25% · 결과 0',x=-4.5,y=-.65,size=26,width=2.8),txt('75% · 결과 1',x=1.5,y=-.65,size=29),txt('물리: 각 측정 결과의 확률로 해석',y=.25,size=28,color=GOLD))
  self.to(63);self.show(eq(r'c_k=\langle k|\psi\rangle,\qquad p_k=|c_k|^2',y=-2,size=39),txt('보른 규칙  ·  cₖ는 확률 진폭',y=-2.8,size=27,color=GOLD))
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  ph=ValueTracker(0);a=plane(x=-3.7,y=.6,size=3);b=plane(x=3.7,y=.6,size=3)
  ar=carrow(a,1/np.sqrt(2),BLUE);br=carrow(b,1/np.sqrt(2),GREEN)
  self.show(a,b,ar,br,eq(r'\alpha=\tfrac1{\sqrt2}',x=-3.7,y=2.7,size=36,color=BLUE),eq(r'\beta=\tfrac{e^{i\phi}}{\sqrt2}',x=3.7,y=2.7,size=36,color=GREEN),probbar(.5,y=-1.6),txt('기존 기저의 확률: 50% / 50%',y=-2.5,size=28))
  br.add_updater(lambda m:m.become(carrow(b,np.exp(1j*ph.get_value())/np.sqrt(2),GREEN)))
  self.play(ph.animate.set_value(TAU),run_time=5);br.clear_updaters();self.to(75)
  self.show(txt('기존 확률에는 보이지 않는 상대 위상',y=-2.95,size=24,color=GOLD),duration=.4)
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  self.show(eq(r'|+\rangle=\frac{|0\rangle+|1\rangle}{\sqrt2}',x=-3.6,y=2.2,size=42,color=PURPLE),eq(r'|-\rangle=\frac{|0\rangle-|1\rangle}{\sqrt2}',x=3.6,y=2.2,size=42,color=GOLD))
  self.to(84);self.show(eq(r'\tfrac1{\sqrt2}(1,1)',x=-3.6,y=.7,size=39,color=PURPLE),eq(r'\tfrac1{\sqrt2}(1,-1)',x=3.6,y=.7,size=39,color=GOLD),txt('相対'.replace('相対','상대')+' 위상: 0',x=-3.6,y=-.25,size=27),txt('상대 위상: π',x=3.6,y=-.25,size=27))
  self.to(90);self.show(probbar(.5,y=-1.5),probbar(.5,y=-2.6),eq('|+\\rangle',x=-6.7,y=-1.5,size=28,color=PURPLE),eq('|-\\rangle',x=-6.7,y=-2.6,size=28,color=GOLD),txt('50%                 50%',y=-1.5,size=27),txt('50%                 50%',y=-2.6,size=27))
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  g=signed_terms();self.show(g,eq(r'\langle+|-\rangle=\tfrac12-\tfrac12=0',y=2.6,size=47,color=GOLD));self.to(104);self.clear_body(.4)
  o,v,g=real_state_plot(x=-2,y=.1)
  self.show(g,eq(r'\langle+|-\rangle=0',x=3.6,y=1.5,size=43),txt('同じ'.replace('同じ','같은')+' 확률 분포, 서로 직교하는 상태',y=-2.85,size=27,color=GOLD),txt('실수 계수 상태의 기하학적 표현',x=3.5,y=-.2,size=27,width=6,color=MUTED))
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  th=ValueTracker(0);o,v,g=real_state_plot(x=-3.5,y=.1)
  g[2].set_z_index(4);g[3].set_z_index(4);g[4].set_z_index(5);g[5].set_z_index(5)
  def basis():
   t=th.get_value();b0=np.array([np.cos(t),np.sin(t)]);b1=np.array([np.sin(t),-np.cos(t)])
   p0=o*.3+v(b0)*.7+np.array([-np.sin(t),np.cos(t),0])*.3
   p1=o*.3+v(b1)*.7-np.array([np.cos(t),np.sin(t),0])*.3
   return VGroup(Arrow(o,v(b0),buff=0,color=BLUE,stroke_width=2),Arrow(o,v(b1),buff=0,color=GREEN,stroke_width=2),eq('b_0',x=p0[0],y=p0[1],size=24,color=BLUE),eq('b_1',x=p1[0],y=p1[1],size=24,color=GREEN))
  def probs(state):
   b0=np.array([np.cos(th.get_value()),np.sin(th.get_value())]);return abs(np.vdot(b0,state))**2
  bs=basis();p=probbar(.5,x=3.4,y=1.1,w=5.5);m=probbar(.5,x=3.4,y=-.7,w=5.5)
  vp=DecimalNumber(50,num_decimal_places=1,font_size=30,color=BLUE).move_to([3.4,.35,0]);vm=DecimalNumber(50,num_decimal_places=1,font_size=30,color=GREEN).move_to([3.4,-1.45,0])
  self.show(g,bs,p,m,vp,vm,eq('|+\\rangle',x=.05,y=1.1,size=32,color=PURPLE),eq('|-\\rangle',x=.05,y=-.7,size=32,color=GOLD),txt('첫 번째 측정 결과의 확률 (%)',x=3.4,y=-2.25,size=24,width=6),txt('상태는 고정 · 측정 기저만 변경',y=2.9,size=29,color=GOLD))
  self.to(113)
  bs.add_updater(lambda obj:obj.become(basis()));p.add_updater(lambda obj:obj.become(probbar(probs(PLUS),x=3.4,y=1.1,w=5.5)));m.add_updater(lambda obj:obj.become(probbar(probs(MINUS),x=3.4,y=-.7,w=5.5)))
  vp.add_updater(lambda obj:obj.set_value(100*probs(PLUS)));vm.add_updater(lambda obj:obj.set_value(100*probs(MINUS)))
  self.play(th.animate.set_value(PI/4),run_time=8,rate_func=smooth)
  for obj in [bs,p,m,vp,vm]:obj.clear_updaters()
  self.to(123);self.show(eq(r'\mathcal B_X=\{|+\rangle,|-\rangle\}',y=-2.85,size=35),duration=.5)
class Shot10(ChapterScene):
 shot=9
 def s10(self):
  def chain(y,negative=False):
   o=np.array([-5.,y,0]);mid=o+RIGHT*3;end=mid+RIGHT*(-3 if negative else 3)
   return VGroup(Arrow(o,mid,buff=0,color=BLUE),Arrow(mid,end,buff=0,color=GREEN),eq(r'+\tfrac12',x=-3.5,y=y+.5,size=33,color=BLUE),eq(r'-\tfrac12' if negative else r'+\tfrac12',x=-3.5 if negative else -.5,y=y-.5,size=33,color=GREEN))
  self.show(chain(1.5),chain(-.6,True),eq(r'\langle+|+\rangle=\tfrac12+\tfrac12=1',x=4.3,y=1.5,size=33,width=5.8),eq(r'\langle+|-\rangle=\tfrac12-\tfrac12=0',x=4.3,y=-.6,size=33,width=5.8),txt('矢印'.replace('矢印','화살표')+'는 확률이 아니라 확률 진폭의 기여',y=-2.5,size=29,color=MUTED));self.to(135);self.clear_body(.4)
  self.show(eq(r'|a|^2+|b|^2=\tfrac12',x=-3.7,y=1.9,size=42,color=BLUE),eq(r'|a+b|^2=1\ \text{or}\ 0',x=3.7,y=1.9,size=42,color=PURPLE),txt('먼저 제곱하여 더하기',x=-3.7,y=.75,size=29),txt('진폭을 더한 뒤 제곱',x=3.7,y=.75,size=29),eq(r'a=\tfrac12,\quad b=\pm\tfrac12',y=-.3,size=37),eq(r'|a+b|^2=|a|^2+|b|^2+2\operatorname{Re}(\overline a b)',y=-1.65,size=40))
  self.to(143);self.show(txt('양자 간섭',y=-2.7,size=36,color=GOLD),duration=.4)
class Shot11(ChapterScene):
 shot=10
 def s11(self):
  self.show(eq(r'|\psi\rangle=\alpha|0\rangle+\beta|1\rangle',y=2.5,size=43),eq(r'c_k=\langle k|\psi\rangle,\qquad p_k=|c_k|^2',y=1,size=44,color=PURPLE),probbar(.25,y=-.5),eq('p_0',x=-4.5,y=-.5,size=35),eq('p_1',x=1.5,y=-.5,size=35),eq(r'\sum_kp_k=1',y=-2,size=38))
  self.to(150)
  self.clear_body(.4)
  self.show(probbar(.25,y=.6),eq('p_0',x=-4.5,y=.6,size=35),eq('p_1',x=1.5,y=.6,size=35),eq('a_0',x=-4.5,y=1.85,size=40,color=GOLD),eq('a_1',x=1.5,y=1.85,size=40,color=GOLD),eq(r'a_0p_0+a_1p_1=\sum_ka_kp_k',y=-1.1,size=46,color=PURPLE),txt('측정 결과에 물리적인 값을 대응시키면?',y=-2.5,size=31))
