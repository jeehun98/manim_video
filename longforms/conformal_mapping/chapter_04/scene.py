"""145-second complex sine chapter; independently replaceable shots."""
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

class SineScene(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot];self.offset=self.row['start'];self.idx=-1;self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 4',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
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
  g=grid();self.add(g)
  formula=eq(r'w=\frac{z-i}{z+i}',0,2.8,35);self.play(FadeIn(formula),run_time=1)
  self.to(4);new=eq(r'w=\sin z',0,2.8,42,GOLD)
  self.play(ReplacementTransform(formula,new),run_time=1)
  self.play(FadeOut(g),FadeIn(family()),run_time=2)
 def s2(self):
  g=path(np.linspace(-TAU,TAU,220)+1j*np.sin(np.linspace(-TAU,TAU,220)),scale=.75,color=BLUE,width=2.5)
  self.add(g,Line([-5,.9,0],[5,.9,0],color=DIM),Line([-5,-.6,0],[5,-.6,0],color=DIM))
  self.play(FadeIn(eq(r'-1\le\sin x\le1',0,2.6,36,BLUE)),run_time=1)
  value=ValueTracker(0)
  number=always_redraw(lambda:Dot([1.8+1.5*np.cosh(value.get_value()),-1.2,0],radius=.07,color=GOLD))
  self.add(Line([-4,-1.2,0],[4.8,-1.2,0],color=DIM),number)
  self.play(value.animate.set_value(1),run_time=3)
  self.play(FadeIn(eq(r'\sin(\frac\pi2+i)=\cosh1\approx1.543',0,-2.3,35,GOLD)),run_time=1);number.clear_updaters()
 def s3(self):
  a=eq(r'\sin z=\frac{e^{iz}-e^{-iz}}{2i}',0,2.5,39)
  self.play(Write(a),run_time=1.5)
  b=eq(r'\sin(x+iy)=\frac{e^{ix-y}-e^{-ix+y}}{2i}',0,1.1,36)
  self.play(Write(b),run_time=1.5)
  c=eq(r'\sin x\frac{e^y+e^{-y}}2+i\cos x\frac{e^y-e^{-y}}2',0,-.2,36)
  self.play(Write(c),run_time=2)
  final=eq(r'\sin(x+iy)=\sin x\cosh y+i\cos x\sinh y',0,-.2,37,GOLD)
  self.play(ReplacementTransform(c,final),run_time=1.5)
  self.play(FadeIn(eq(r'u=\sin x\cosh y',-3.6,-1.8,35,BLUE)),FadeIn(eq(r'v=\cos x\sinh y',3.6,-1.8,35,TEAL)),run_time=1)
 def s4(self):
  self.add(panels(),coordinate_formula())
  y=ValueTracker(.65);x=ValueTracker(-PI)
  def display():
   xx,yy=x.get_value(),y.get_value()
   return VGroup(Line(lpoint(-PI+1j*yy),lpoint(PI+1j*yy),color=BLUE,stroke_width=3),ellipse(yy,3.6,1.1),Dot(lpoint(xx+1j*yy),color=GOLD),Dot(opoint(np.sin(xx+1j*yy)),color=GOLD))
  g=always_redraw(display);self.add(g)
  self.play(FadeIn(txt('y = y₀ ≠ 0',-3.6,2.1,27,BLUE)),run_time=1)
  self.to(3);self.play(x.animate.set_value(PI),run_time=7,rate_func=linear)
  divided=eq(r'\frac{u}{\cosh y_0}=\sin x,\qquad\frac{v}{\sinh y_0}=\cos x',0,-1.85,34)
  self.play(Write(divided),run_time=2);self.to(15)
  result=eq(r'\frac{u^2}{\cosh^2 y_0}+\frac{v^2}{\sinh^2 y_0}=1',0,-1.85,38,BLUE)
  self.play(ReplacementTransform(divided,result),FadeIn(eq(r'\sin^2x+\cos^2x=1',0,-2.6,30)),run_time=2)
  self.to(21)
  others=VGroup(*[ellipse(yy,3.6,1.1).set_stroke(opacity=.3) for yy in [.25,.45,.9,1.1]])
  self.play(FadeIn(others),y.animate.set_value(1.1),run_time=3)
  self.add(txt('y = 0: 선분 [−1, 1]\ny₀와 −y₀는 같은 타원',0,2.1,20,DIM));g.clear_updaters()
 def s5(self):
  self.add(panels(),coordinate_formula())
  self.add(eq(r'\sin x_0\cos x_0\ne0',3.6,2.1,25,DIM))
  x=ValueTracker(.6);y=ValueTracker(-1.3)
  def display():
   xx,yy=x.get_value(),y.get_value()
   return VGroup(Line(lpoint(xx-1.3j),lpoint(xx+1.3j),color=TEAL,stroke_width=3),hyperbola(xx,3.6,1.1),DashedVMobject(hyperbola(-xx,3.6,1.1),num_dashes=35).set_stroke(opacity=.3),Dot(lpoint(xx+1j*yy),color=GOLD),Dot(opoint(np.sin(xx+1j*yy)),color=GOLD))
  g=always_redraw(display);self.add(g)
  self.play(FadeIn(txt('x = x₀',-3.6,2,27,TEAL)),run_time=1)
  self.to(3);self.play(y.animate.set_value(1.3),run_time=6,rate_func=linear)
  divided=eq(r'\frac{u}{\sin x_0}=\cosh y,\qquad\frac{v}{\cos x_0}=\sinh y',0,-1.85,34)
  self.play(Write(divided),run_time=2);self.to(14)
  self.play(FadeIn(eq(r'\cosh^2y-\sinh^2y=1',0,-2.55,30)),run_time=2)
  self.to(21)
  result=eq(r'\frac{u^2}{\sin^2x_0}-\frac{v^2}{\cos^2x_0}=1',0,-1.85,38,TEAL)
  self.play(ReplacementTransform(divided,result),x.animate.set_value(1.05),run_time=2)
  self.add(txt('실선: 한 수직선의 상 · 점선: 방정식의 반대 가지',0,-2.9,19,DIM));g.clear_updaters()
 def s6(self):
  self.add(family(x=-2.8,scale=1.2).set_stroke(opacity=.25),foci(-2.8,1.2))
  y=ValueTracker(.4);x=ValueTracker(.35)
  def active():
   xx,yy=x.get_value(),y.get_value();w=np.sin(xx+1j*yy);p=pp(w,x=-2.8,scale=1.2)
   return VGroup(ellipse(yy,-2.8,1.2),hyperbola(xx,-2.8,1.2),hyperbola(-xx,-2.8,1.2),Dot(p,color=GOLD),DashedLine(pp(-1,x=-2.8,scale=1.2),p,color=GOLD),DashedLine(pp(1,x=-2.8,scale=1.2),p,color=GOLD))
  g=always_redraw(active);self.add(g)
  self.to(5)
  self.play(FadeIn(txt('타원의 초점',3.6,2.5,27,BLUE)),FadeIn(eq(r'c^2=\cosh^2y-\sinh^2y=1',3.6,1.65,31,BLUE)),run_time=2)
  self.play(FadeIn(txt('쌍곡선의 초점',3.6,.6,27,TEAL)),FadeIn(eq(r'c^2=\sin^2x+\cos^2x=1',3.6,-.2,31,TEAL)),y.animate.set_value(.95),x.animate.set_value(1.05),run_time=5)
  self.to(14);self.play(FadeIn(eq(r'F_1=-1,\qquad F_2=1',3.6,-1.5,33,GOLD)),run_time=2)
  self.to(18);self.play(FadeIn(txt('공초점 타원과 쌍곡선',0,-2.65,30)),run_time=1);g.clear_updaters()
 def s7(self):
  t=ValueTracker(0)
  def mapped():
   a=t.get_value();fn=lambda z:(1-a)*z+a*np.sin(z);g=VGroup()
   for yy in np.linspace(-1.1,1.1,9):g.add(path(np.linspace(-1.35,1.35,100)+1j*yy,fn,x=-2.7,scale=1.25,color=BLUE))
   for xx in np.linspace(-1.35,1.35,11):g.add(path(xx+1j*np.linspace(-1.1,1.1,100),fn,x=-2.7,scale=1.25,color=TEAL))
   for z in [-.81+.55j,0+.55j,.81+.55j,-.54-.55j,.54-.55j]:
    d=(1-a)+a*np.cos(z);p=pp(fn(z),x=-2.7,scale=1.25);u=np.array([d.real,d.imag,0]);u=u/np.linalg.norm(u)*.13;v=np.array([-u[1],u[0],0]);g.add(Dot(p,radius=.035,color=GOLD),VMobject(color=GOLD,stroke_width=1.5).set_points_as_corners([p+u,p+u+v,p+v]))
   return g
  moving=always_redraw(mapped);self.add(moving)
  self.play(t.animate.set_value(1),run_time=6)
  z=.81+.55j;d=np.cos(z);p=np.array([3.6,.3,0]);u=np.array([d.real,d.imag,0]);u/=np.linalg.norm(u);v=np.array([-u[1],u[0],0])
  inset=VGroup(Circle(radius=1.6,color=DIM).move_to(p),Line(p-1.2*u,p+1.2*u,color=BLUE),Line(p-1.2*v,p+1.2*v,color=TEAL),VMobject(color=GOLD,stroke_width=2).set_points_as_corners([p+.25*u,p+.25*(u+v),p+.25*v]))
  source_point=pp(np.sin(z),x=-2.7,scale=1.25)
  self.play(Create(inset),Create(Circle(radius=.15,color=GOLD).move_to(source_point)),Create(DashedLine(source_point,[2,.3,0],color=DIM,stroke_width=1)),FadeIn(txt('90°',4.6,1.65,31,GOLD)),run_time=2)
  self.play(FadeIn(eq(r'\cos z\ \perp\ i\cos z',3.6,-1.8,31)),run_time=1)
  self.play(FadeIn(txt('곡선으로 이루어진 직교 좌표계',0,-2.6,28)),run_time=1);moving.clear_updaters()
 def s8(self):
  # The wider strip is only a guide; the selected rectangle is R from the introduction.
  guide=VGroup()
  for xx in [.35,.6,.85,1.1,1.35]:guide.add(shared.curve(xx+1j*np.linspace(-.1,1.15,60),0,x=-2.5,scale=4,color='#36404B',width=1))
  for yy in [0,.25,.5,.75,1,1.15]:guide.add(shared.curve(np.linspace(.35,1.35,60)+1j*yy,0,x=-2.5,scale=4,color='#36404B',width=1))
  self.add(guide)
  rect=shared.region(0,x=-2.5,scale=4).set_fill(GOLD,opacity=.12)
  edges=shared.edges(0,x=-2.5,scale=4).set_color(GOLD)
  self.play(FadeIn(rect),Create(edges),run_time=3)
  self.play(FadeIn(eq(r'R=\{x+iy:\ \pi/6<x<\pi/3,\ 0<y<1\}',0,-2.65,34,GOLD)),run_time=2)
  self.to(8)
  self.play(FadeIn(eq(r"f'(z)=\cos z\ne0",3.6,1.7,35)),FadeIn(txt('영역 안에서 일대일 대응',3.6,.4,27,TEAL)),run_time=2)
  self.play(FadeIn(eq(r'\operatorname{Re}(\cos z)=\cos x\cosh y>0',3.2,-.8,29)),run_time=2)
  self.to(13);self.play(FadeIn(txt('겹침 없이 · 각도 보존',3.6,-1.7,28,GOLD)),run_time=1)
 def s9(self):
  t=ValueTracker(0)
  def domain():
   a=t.get_value();g=VGroup(shared.region(a),shared.edges(a))
   for yy in np.linspace(0,1,6):g.add(shared.curve(np.linspace(shared.A,shared.B,70)+1j*yy,a,color=BLUE,width=1))
   for xx in np.linspace(shared.A,shared.B,6):g.add(shared.curve(xx+1j*np.linspace(0,1,70),a,color=TEAL,width=1))
   for xx in [shared.A,shared.B]:
    for yy in np.linspace(.15,.85,5):
     z=xx+1j*yy;p=shared.pt(z,a);d=(1-a)+a*np.cos(z);v=np.array([d.real,d.imag,0]);v=v/np.linalg.norm(v)*.11;g.add(Line(p-v,p+v,color=DIM,stroke_width=1.5))
   lo=shared.pt((shared.A+shared.B)/2,a);hi=shared.pt((shared.A+shared.B)/2+1j,a)
   g.add(txt('0°C',lo[0],lo[1]-.35,26,BLUE),txt('100°C',hi[0],hi[1]+.35,26,RED),eq('?',-.1,.2,39,DIM))
   return g
  moving=always_redraw(domain);self.add(shared.background(),moving)
  self.play(t.animate.set_value(1),run_time=8,rate_func=smooth)
  self.play(FadeIn(eq(r'\Omega=\sin(R)',3.8,1.5,35,GOLD)),FadeIn(txt('단열',-2.6,0,25,DIM)),run_time=1)
  self.play(FadeIn(txt('아직 구하지 않은 내부 온도 분포',3.8,-1.5,25)),run_time=1);moving.clear_updaters()

class Shot01(SineScene):shot=0
class Shot02(SineScene):shot=1
class Shot03(SineScene):shot=2
class Shot04(SineScene):shot=3
class Shot05(SineScene):shot=4
class Shot06(SineScene):shot=5
class Shot07(SineScene):shot=6
class Shot08(SineScene):shot=7
class Shot09(SineScene):shot=8

def ellipse(y,x=0,scale=1.35):
 return path(np.linspace(-PI,PI,180)+1j*y,np.sin,x=x,scale=scale,color=BLUE,width=2.2)
def hyperbola(x0,x=0,scale=1.35):
 return path(x0+1j*np.linspace(-1.3,1.3,140),np.sin,x=x,scale=scale,color=TEAL,width=2.1)
def family(x=0,scale=1.35):
 return VGroup(*[ellipse(y,x,scale) for y in [.25,.5,.8,1.1]],*[hyperbola(xx,x,scale) for xx in [-1.25,-.95,-.6,-.3,.3,.6,.95,1.25]])
def foci(x=0,scale=1.35):
 return VGroup(Dot(pp(-1,x=x,scale=scale),color=GOLD),Dot(pp(1,x=x,scale=scale),color=GOLD),eq('-1',x-scale,-.3,26,GOLD),eq('1',x+scale,-.3,26,GOLD))
def lpoint(z):return pp(z,x=-3.6,scale=.65)
def opoint(w):return pp(w,x=3.6,scale=1.1)
def panels():
 return VGroup(Line([-5.9,.15,0],[-1.3,.15,0],color=DIM,stroke_width=1),Line([-3.6,-1.2,0],[-3.6,1.8,0],color=DIM,stroke_width=1),Line([1.1,.15,0],[6.1,.15,0],color=DIM,stroke_width=1),Line([3.6,-1.3,0],[3.6,2,0],color=DIM,stroke_width=1),eq(r'\longrightarrow',0,.15,33))
def coordinate_formula():return eq(r'u=\sin x\cosh y,\qquad v=\cos x\sinh y',0,2.85,34)
