"""134-second Laplace invariance chapter; independently replaceable shots."""
import os,sys,json
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
tex=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if tex.exists():os.environ['PATH']=str(tex)+os.pathsep+os.environ.get('PATH','')
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('CM_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30
config.background_color='#101215'
INK='#E8E8E5';DIM='#7F8790';BLUE='#3478D5';RED='#E44D52';GOLD='#D7B75C'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
import manim.utils.tex_file_writing as tex_writer
_compile_tex=tex_writer.compile_tex
def compile_checked(tex_file,compiler,output_format):
    try:return _compile_tex(tex_file,compiler,output_format)
    except ValueError:
        produced=tex_file.with_suffix(output_format)
        log=tex_file.with_suffix('.log').read_text(encoding='utf-8',errors='replace')
        if produced.exists() and produced.stat().st_size>0 and 'Output written on' in log and not any(line.startswith('!') for line in log.splitlines()):return produced
        raise
tex_writer.compile_tex=compile_checked

TEAL='#22AAA4';ORANGE='#D68E2D'
def txt(s,x=0,y=0,size=28,color=INK):return text(s,x,y,size,color)
def eq(s,x=0,y=0,size=35,color=INK):return MathTex(s,font_size=size,color=color).move_to([x,y,0])
def pp(z,x=0,y=.15,scale=1.25):return np.array([x+scale*z.real,y+scale*z.imag,0])
def path(zs,fn=lambda z:z,x=0,y=.15,scale=1.25,color=DIM,width=1.2):
 return VMobject(color=color,stroke_width=width).set_points_as_corners([pp(fn(z),x,y,scale) for z in zs])
def grid(fn=lambda z:z,x=0,y=.15,scale=1.25,domain=1.4):
 g=VGroup()
 for k in np.linspace(-domain,domain,9):
  color='#767D86' if abs(k)<1e-6 else '#3D454F'
  g.add(path(k+1j*np.linspace(-domain,domain,70),fn,x,y,scale,color),path(np.linspace(-domain,domain,70)+1j*k,fn,x,y,scale,color))
 return g

def affine(sx=1,sy=1,theta=0,shift=0):return lambda z:(sx*z.real+1j*sy*z.imag)*np.exp(1j*theta)+shift

def glyph(fn=lambda z:z,center=0j,r=.5,x=0,y=.15,scale=1.25,exact=True,derivative=1):
 g=VGroup()
 points=center+r*np.exp(1j*np.linspace(0,TAU,90))
 g.add(path(points,fn,x,y,scale,TEAL,2.3))
 p=pp(fn(center),x,y,scale)
 for v,col in [(r,BLUE),(1j*r,GOLD)]:
  q=pp(fn(center)+derivative*v,x,y,scale) if not exact else pp(fn(center+v),x,y,scale)
  g.add(Arrow(p,q,buff=0,color=col,stroke_width=2.5,max_tip_length_to_length_ratio=.2))
 g.add(Dot(p,radius=.045,color=GOLD))
 return g

def body(fn=lambda z:z,angle=True):
 g=VGroup(grid(fn),path(.52*np.exp(1j*np.linspace(0,TAU,90)),fn,color=TEAL,width=2.5))
 g.add(path(np.array([-.5-.5j,.5-.5j,.5+.5j,-.5+.5j,-.5-.5j]),fn,color=BLUE,width=1.6))
 for v,c in [(1,BLUE),(1+1j,GOLD)]:g.add(Arrow(pp(fn(0j)),pp(fn(.83*v)),buff=0,color=c,stroke_width=3,max_tip_length_to_length_ratio=.16))
 g.add(Dot(pp(fn(0j)),radius=.045,color=INK))
 return g

def fm(z,t=1):
 a=.4*t
 return z if abs(a)<1e-8 else np.expm1(a*z)/a

def conformal(t=1,circles=True,x=0,scale=1.35):
 fn=lambda z:fm(z,t)
 g=grid(fn,x=x,scale=scale,domain=1.2)
 # All finite circle samples follow the same nonlinear map.
 if circles:
  for z in [-.9-.65j,0j,.9+.65j]:
   g.add(glyph(fn,z,r=.19,x=x,scale=scale,exact=False,derivative=np.exp(.4*t*z)))
 return g

from longforms.conformal_mapping import geometry as shared

class HarmonicScene(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot];self.offset=self.row['start'];self.idx=-1;self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 5',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
  self.cap=VGroup().set_z_index(100);self.cap.add_updater(self.caption);self.add(self.cap);self.caption(self.cap)
 def caption(self,m,dt=0):
  now=self.offset+self.time
  idx=next((i for i,r in enumerate(DATA['sentences']) if r['start']<=now+1e-6<r['end']),len(DATA['sentences'])-1)
  if idx==self.idx:return
  self.idx=idx;r=DATA['sentences'][idx];lines=[];line=''
  for w in r['caption'].split():
   if len(line)+len(w)+1>45:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  c=txt('\n'.join(lines+[line]),0,-3.65,26)
  assert c.width<14.9 and c.height<1.5
  m.become(c).set_z_index(100)
  self.audit.append(dict(sentence=idx+1,start=r['start'],end=r['end'],left=float(c.get_left()[0]),right=float(c.get_right()[0]),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  getattr(self,'s'+str(self.shot+1))();self.to(self.row['end']-self.row['start']);self.cap.clear_updaters()
  out=Path(os.getenv('CM_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.row['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
 def s1(self):
  g=VGroup(shared.region(),shared.mesh(heat=False),shared.edges(),shared.boundary_labels()).shift(LEFT*2)
  self.add(g)
  self.play(FadeIn(txt('열전도율 일정 · 내부 열원 없음',3.5,1.8,25)),run_time=1)
  self.to(5)
  self.play(Write(eq(r'\frac{\partial T}{\partial t}=0',3.5,.6,44,GOLD)),FadeIn(txt('정상상태',3.5,-.5,30)),run_time=2)
  self.add(txt('온도는 시간에 따라 변하지 않는다',3.5,-1.5,23,DIM))
 def s2(self):
  box=Square(2.5,color=GOLD,fill_color=GOLD,fill_opacity=.04)
  self.add(box,txt('작은 영역',0,.4,28),eq(r'\partial_tT=0',0,-.4,32,GOLD))
  arrows=VGroup()
  for k in [-.75,0,.75]:
   for sign in [-1,1]:
    arrows.add(Arrow([sign*3,k,0],[sign*1.3,k,0],buff=0,color=BLUE))
    arrows.add(Arrow([k,sign*1.3,0],[k,sign*2.5,0],buff=0,color=RED))
  self.play(LaggedStart(*[GrowArrow(a) for a in arrows],lag_ratio=.05),run_time=2)
  self.add(txt('유입',-3.7,0,25,BLUE),txt('유출',2.4,2,25,RED),txt('들어오는 열 = 빠져나가는 열',0,-2.3,27))
  self.to(8)
  self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not self.cap and m.get_top()[1]<3.2],run_time=.6)
  self.play(Write(eq(r'\Delta T=T_{xx}+T_{yy}=0',0,1.8,48,GOLD)),run_time=1.4)
  x=np.linspace(-1,1,80)
  self.add(path(x+1j*x*x,x=-3.6,y=-1,scale=1.1,color=BLUE,width=3),path(x-1j*x*x,x=3.6,y=0,scale=1.1,color=TEAL,width=3))
  self.add(eq(r'T_{xx}>0',-3.6,-1.8,33,BLUE),eq(r'T_{yy}<0',3.6,-1.8,33,TEAL))
  self.to(16);self.play(FadeIn(txt('조화함수: 라플라스 방정식을 만족하는 함수',0,-2.7,28)),run_time=1)
 def s3(self):
  self.add(txt('원래 공간',-3.7,2.6,27),txt('가로 방향만 2배 확대',3.7,2.6,27))
  left=grid(x=-3.7,scale=.9,domain=1.1);right=grid(x=3.7,scale=.9,domain=1.1)
  self.add(left,right,eq(r'S=x^2-y^2',-3.7,-1.5,34),eq(r'U=\frac{u^2}{4}-v^2',3.7,-1.5,34))
  self.to(5)
  self.play(right.animate.stretch(2,0),run_time=3)
  self.add(eq(r'u=2x,\ v=y',0,1.6,27,DIM),Arrow([-1.4,.2,0],[1.3,.2,0],color=DIM))
  self.add(eq(r'S_{xx}=2,\quad S_{yy}=-2',-3.7,-2.2,28),eq(r'U_{uu}=\tfrac12,\quad U_{vv}=-2',3.7,-2.2,28))
  self.to(15);self.play(FadeIn(eq(r'\Delta S=0',-3.7,-2.85,31,TEAL)),FadeIn(eq(r'\Delta U=-1.5\ne0',3.7,-2.85,31,ORANGE)),run_time=1)
  self.add(txt('두 방향의 상쇄를 보여 주는 수학 예제',0,1,20,DIM))
 def s4(self):
  self.add(eq(r'f(z)=u(x,y)+iv(x,y)',0,2.6,34),eq(r'S(x,y)=U(u(x,y),v(x,y))',0,1.7,36,GOLD))
  first=eq(r'S_x=U_u u_x+U_v v_x,\qquad S_y=U_u u_y+U_v v_y',0,.5,31)
  self.play(Write(first),run_time=2);self.to(7)
  self.play(FadeOut(first),run_time=.5)
  terms=[(r'\Delta_z S=(u_x^2+u_y^2)U_{uu}+(v_x^2+v_y^2)U_{vv}',BLUE),(r'+2(u_xv_x+u_yv_y)U_{uv}',TEAL),(r'+(\Delta_z u)U_u+(\Delta_z v)U_v',ORANGE)]
  for i,(f,c) in enumerate(terms):self.play(Write(eq(f,0,.4-i*1.05,35,c)),run_time=1.3)
  self.add(txt('U의 모든 편미분은 f(z)에서 평가',0,-2.7,20,DIM))
 def s5(self):
  self.add(eq(r'u_x=v_y=a,\qquad v_x=-u_y=b',0,2.7,36,GOLD))
  self.play(Write(eq(r'J=\begin{pmatrix}a&-b\\b&a\end{pmatrix}',-4,1,42)),run_time=2)
  self.to(7)
  for x in [-1,3.6]:
   p=np.array([x,.4,0]);v1=[1.2,0,0] if x<0 else [1.2,.7,0];v2=[0,1.2,0] if x<0 else [-.7,1.2,0];a=Arrow(p,p+np.array(v1),buff=0,color=BLUE);b=Arrow(p,p+np.array(v2),buff=0,color=TEAL)
   self.play(GrowArrow(a),GrowArrow(b),run_time=.8)
   self.add(RightAngle(a,b,length=.22,color=GOLD))
  self.add(Arrow([.8,1,0],[2,1,0],color=DIM),eq('J',1.4,1.5,25),txt('변환 전',-.5,-.1,18,DIM),txt('변환 후',4,-.1,18,DIM))
  self.add(eq(r'J^TJ=(a^2+b^2)I',0,-1.2,36),txt('동일한 확대율 · 직교성',0,-1.9,26))
  self.to(15)
  self.play(FadeIn(eq(r'A=B=a^2+b^2=|f\prime(z)|^2',-2.6,-2.65,32,BLUE)),FadeIn(eq(r'C=ab-ba=0',4.3,-2.65,32,TEAL)),run_time=1.3)
  self.add(eq(r'A=|\nabla u|^2,\ B=|\nabla v|^2,\ C=\nabla u\cdot\nabla v',0,-.4,26,DIM))
 def s6(self):
  self.add(eq(r'u_x=v_y,\qquad u_y=-v_x',0,2.5,38,GOLD))
  self.play(Write(eq(r'\Delta_z u=v_{yx}-v_{xy}=0',-3.6,.9,34,BLUE)),Write(eq(r'\Delta_z v=-u_{yx}+u_{xy}=0',3.6,.9,34,TEAL)),run_time=2)
  self.add(txt('정칙함수의 실수부와 허수부는 조화함수',0,-.4,30))
  self.play(Write(eq(r'(\Delta_z u)U_u+(\Delta_z v)U_v=0',0,-1.7,38,ORANGE)),run_time=2)
  self.add(txt('혼합 편미분의 순서를 바꿀 수 있다',0,-2.7,22,DIM))
 def s7(self):
  a=eq(r'\Delta_z S=|f\prime|^2U_{uu}+|f\prime|^2U_{vv}',0,2,40)
  self.add(a,eq(r'C=0,\qquad\Delta_z u=\Delta_z v=0',0,.8,32,DIM))
  self.play(Write(eq(r'\Delta_z S=|f\prime|^2(U_{uu}+U_{vv})',0,-.5,43,BLUE)),run_time=2)
  final=eq(r'\Delta_z(U\circ f)=|f\prime(z)|^2\,[(\Delta_w U)\circ f]',0,-2,40,GOLD)
  self.play(Write(final),run_time=2);self.add(SurroundingRectangle(final,color=GOLD,buff=.22))
 def s8(self):
  self.add(txt('동일한 배율이 두 항에 곱해진다',0,2.7,28),eq(r'\Delta_wU=2-2=0',-3.6,1.8,36))
  lam=ValueTracker(.5)
  def bars():
   k=lam.get_value()**2;g=VGroup()
   for x,scale in [(-3.6,1),(3.6,k)]:
    g.add(Line([x-1.7,0,0],[x+1.7,0,0],color=DIM))
    for dx,h,c in [(-.65,.5*scale,BLUE),(.65,-.5*scale,TEAL)]:g.add(Rectangle(width=.65,height=abs(h),color=c,fill_opacity=1).move_to([x+dx,h/2,0]))
   g.add(eq(r'\lambda^2=',2.9,1.8,36,GOLD),DecimalNumber(k,num_decimal_places=2,font_size=36,color=GOLD).move_to([4.35,1.8,0]),eq(r'\lambda^2(2-2)=0',3.6,-2.3,36,TEAL));return g
  g=always_redraw(bars);self.add(g,txt('합 = 0',-3.6,-2.3,29,TEAL));self.to(6)
  self.play(lam.animate.set_value(1.6),run_time=4,rate_func=linear);self.to(11)
  g.clear_updaters();self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not self.cap and m.get_top()[1]<3.2],run_time=.5)
  self.add(eq(r'|f\prime(z)|^2\cdot0=0',0,-2.3,43,GOLD))
  self.play(FadeIn(VGroup(shared.mesh(heat=False),shared.edges()).scale(.75).shift(UP*.3)),run_time=1)
  self.add(txt('위치마다 확대율이 달라도, 0은 보존된다',0,2.6,28))
 def s9(self):
  left=VGroup(shared.region(t=0,x=-3.8,scale=3.6),shared.mesh(t=0,x=-3.8,scale=3.6,heat=False),shared.edges(t=0,x=-3.8,scale=3.6))
  right=VGroup(shared.region(x=3.8,scale=3.6),shared.mesh(x=3.8,scale=3.6,heat=False),shared.edges(x=3.8,scale=3.6))
  self.add(left,right,eq(r'f(z)=\sin z',0,1.6,31,BLUE),DoubleArrow([-1.6,.5,0],[1.6,.5,0],color=DIM),eq(r'\Delta_zS=0',-3.8,-2.2,35,TEAL),eq(r'\Delta_wU=0',3.8,-2.2,35,TEAL))
  self.play(Write(eq(r'S=U\circ f\quad\Longleftrightarrow\quad U=S\circ f^{-1}',0,-2.85,30,GOLD)),run_time=2)
  self.add(txt('일대일 · f′ ≠ 0인 등각사상',0,2.7,24,DIM))

class Shot01(HarmonicScene):shot=0
class Shot02(HarmonicScene):shot=1
class Shot03(HarmonicScene):shot=2
class Shot04(HarmonicScene):shot=3
class Shot05(HarmonicScene):shot=4
class Shot06(HarmonicScene):shot=5
class Shot07(HarmonicScene):shot=6
class Shot08(HarmonicScene):shot=7
class Shot09(HarmonicScene):shot=8
