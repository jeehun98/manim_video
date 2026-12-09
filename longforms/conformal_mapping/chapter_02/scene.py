"""128-second complex derivative chapter; independently replaceable shots."""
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

class DerivativeScene(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot];self.offset=self.row['start'];self.idx=-1;self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 2',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
  self.cap=VGroup().set_z_index(100);self.cap.add_updater(self.caption);self.add(self.cap);self.caption(self.cap)
 def caption(self,m,dt=0):
  now=self.offset+self.time
  idx=next((i for i,r in enumerate(DATA['sentences']) if r['start']<=now+1e-6<r['end']),len(DATA['sentences'])-1)
  if idx==self.idx:return
  self.idx=idx;r=DATA['sentences'][idx];lines=[];line=''
  for w in r['caption'].split():
   if len(line)+len(w)+1>49:lines.append(line);line=w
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
  axes=axis_panel(0,0,scale=1,extent=2.5)
  z=.95+.67j;a=ValueTracker(1);phi=ValueTracker(0)
  def vector():return Arrow(ORIGIN,pp(z*a.get_value()*np.exp(1j*phi.get_value()),y=0,scale=1.6),buff=0,color=GOLD)
  ray=always_redraw(vector);original=Arrow(ORIGIN,[1.55,1.1,0],buff=0,color=BLUE)
  self.add(axes,original);self.play(FadeIn(eq('z',1.8,1,30,BLUE)),run_time=1);self.to(3)
  formula=eq(r'z=re^{i\theta},\quad a=se^{i\phi}',0,2.85,34)
  self.play(Write(formula),run_time=2);self.add(ray);self.play(a.animate.set_value(1.5),run_time=3);self.play(phi.animate.set_value(PI/6),run_time=3)
  self.to(11)
  self.play(FadeOut(axes),FadeOut(original),FadeOut(ray),run_time=.5)
  rays=VGroup()
  for theta in np.arange(0,TAU,TAU/6):
   v=np.exp(1j*theta)*.9;rays.add(Arrow(pp(0,x=-3.1),pp(v,x=-3.1),buff=0,color=BLUE,stroke_width=2))
  circ=Circle(radius=1.125,color=TEAL).move_to([-3.1,.15,0]);rays.add(circ)
  self.play(FadeIn(rays),run_time=.5)
  target=rays.copy().scale(1.5,about_point=[-3.1,.15,0]).rotate(PI/6,about_point=[-3.1,.15,0]).set_color(GOLD)
  self.play(Transform(rays,target),run_time=2)
  self.play(FadeIn(eq(r'az=(sr)e^{i(\theta+\phi)}',3.3,.8,35)),run_time=.5)
  self.play(FadeIn(txt('균일한 확대·축소 + 회전',2.9,-.4,27,TEAL)),run_time=.5);ray.clear_updaters()
 def s2(self):
  self.add(pair_axes(),eq(r'f(z)=z^2,\quad z_0=1+i',0,2.85,33))
  self.play(FadeIn(txt('입력 복소평면',-3.8,-2.5,25)),FadeIn(txt('출력 복소평면',3.6,-2.5,25)),run_time=1)
  self.to(5)
  h=.5+.25j;v=displacements(h)
  self.play(FadeIn(v[0]),run_time=1);self.play(FadeIn(v[1]),run_time=1.5)
  self.play(FadeIn(eq(r'h=\Delta z',-3.3,2.2,28,BLUE)),FadeIn(eq(r'\Delta w=f(z_0+h)-f(z_0)',3.4,2.6,27,TEAL)),run_time=1)
 def s3(self):
  size=ValueTracker(1);self.add(pair_axes())
  v=always_redraw(lambda:displacements((.5+.25j)*size.get_value()));self.add(v)
  formula=eq(r'\frac{\Delta w}{h}=\frac{f(z_0+h)-f(z_0)}{h}',0,-1.95,33)
  self.play(Write(formula),run_time=2);self.play(size.animate.set_value(.045),run_time=3)
  limit=eq(r"f'(z_0)=\lim_{h\to0}\frac{f(z_0+h)-f(z_0)}{h}",0,-1.95,36)
  self.play(ReplacementTransform(formula,limit),run_time=1.5);v.clear_updaters()
 def s4(self):
  self.add(axis_panel(-4.5,-.7,scale=.9),axis_panel(2.5,-1.2,scale=.9,extent=3.1))
  self.add(txt('입력점의 접근 방향',-3.7,2.7,26),txt('차분몫의 복소평면',3.7,2.7,26))
  r=ValueTracker(.8);z0=1+1j;d=2*z0
  points=VGroup()
  for k in range(8):
   angle=k*TAU/8;col=[BLUE,GOLD,TEAL,'#AC90D0'][k%4]
   self.add(DashedLine(pp(z0,x=-4.5,y=-.7,scale=.9),pp(z0+1.1*np.exp(1j*angle),x=-4.5,y=-.7,scale=.9),color=DIM,stroke_width=1))
   def dotpair(angle=angle,col=col):
    h=r.get_value()*np.exp(1j*angle)
    return VGroup(Dot(pp(z0+h,x=-4.5,y=-.7,scale=.9),radius=.055,color=col),Dot(pp(d+h,x=2.5,y=-1.2,scale=.9),radius=.055,color=col))
   points.add(always_redraw(dotpair))
  self.add(points,Dot(pp(z0,x=-4.5,y=-.7,scale=.9),color=GOLD),Dot(pp(d,x=2.5,y=-1.2,scale=.9),color=GOLD))
  self.play(FadeIn(eq(r'Q(h)=2z_0+h',0,-2.25,34)),run_time=1.5)
  self.to(6);self.play(r.animate.set_value(.025),run_time=4)
  self.play(FadeIn(eq(r"f'(z_0)=2+2i",3.8,1.6,30,'#AC90D0')),run_time=.8)
  for m in points:m.clear_updaters()
 def s5(self):
  self.add(eq(r'f(z)=u(x,y)+iv(x,y)',0,2.7,36))
  axes=axis_panel(-4.3,.2,scale=1,extent=1.3);p=np.array([-4.3,.2,0])
  self.add(axes,Dot(p,color=GOLD))
  self.play(GrowArrow(Arrow(p,p+RIGHT*1.4,buff=0,color=BLUE)),GrowArrow(Arrow(p,p+UP*1.4,buff=0,color=TEAL)),run_time=1)
  real=eq(r"f'(z)=u_x+iv_x",2.3,1.4,36,BLUE);imag=eq(r"f'(z)=v_y-iu_y",2.3,.2,36,TEAL)
  self.play(Write(real),run_time=2);self.play(Write(imag),run_time=2)
  equality=eq(r'u_x+iv_x=v_y-iu_y',2,-1,34)
  self.play(Write(equality),run_time=2)
  result=eq(r'u_x=v_y,\qquad u_y=-v_x',0,-2,38,GOLD)
  self.play(FadeIn(result),run_time=2)
  self.play(FadeIn(txt('복소미분 가능 ⇒ 코시–리만 방정식',0,-2.65,24,DIM)),run_time=.5)
  self.to(10)
  self.play(FadeIn(txt('역방향에는 실미분 가능성 등의 조건이 필요',0,2,22,DIM)),run_time=.8)
 def s6(self):
  fraction=eq(r"\frac{f(z_0+h)-f(z_0)}{h}\approx f'(z_0)",0,2.5,37)
  self.play(Write(fraction),run_time=2)
  product=eq(r"\Delta w=f(z_0+h)-f(z_0)\approx f'(z_0)h",0,2.5,38)
  self.play(ReplacementTransform(fraction,product),run_time=2)
  rays=radial_pair();self.play(FadeIn(rays),run_time=2)
  self.play(FadeIn(txt('입력 변화량 h',-3.6,-2,26,BLUE)),FadeIn(txt('출력 변화량의 선형 근사',3.6,-2,26,TEAL)),run_time=1)
  self.to(11)
  self.play(FadeIn(eq(r"f'(1+i)=2+2i",0,-2.65,32,'#AC90D0')),run_time=1)
  self.play(Indicate(product,color=GOLD),run_time=1)
 def s7(self):
  r=ValueTracker(.6);z0=1+1j;d=2*z0
  def local():
   radius=r.get_value();fn=lambda h:(2*z0*radius*h+(radius*h)**2)/radius
   g=VGroup(axis_panel(-3.5,.15,extent=1.7,scale=.75),axis_panel(3.5,.15,extent=2.3,scale=.75))
   hs=.55*np.exp(1j*np.linspace(0,TAU,120))
   g.add(path(hs,x=-3.5,scale=.75,color=BLUE,width=2),path(hs,fn,x=3.5,scale=.75,color=TEAL,width=2.5),DashedVMobject(path(hs,lambda h:d*h,x=3.5,scale=.75,color=DIM,width=2),num_dashes=45))
   for theta in [0,PI/3]:
    h=.55*np.exp(1j*theta)
    g.add(Arrow(pp(0,x=-3.5,scale=.75),pp(h,x=-3.5,scale=.75),buff=0,color=BLUE,stroke_width=2))
    g.add(path(np.linspace(0,1,60)*h,fn,x=3.5,scale=.75,color=TEAL,width=2.5))
    g.add(DashedLine(pp(0,x=3.5,scale=.75),pp(d*h,x=3.5,scale=.75),color=GOLD,stroke_width=1.5))
   g.add(Arc(radius=.25,angle=PI/3,color=GOLD).shift(pp(0,x=-3.5,scale=.75)),Arc(radius=.55,start_angle=PI/4,angle=PI/3,color=GOLD).shift(pp(0,x=3.5,scale=.75)))
   return g
  g=always_redraw(local);self.add(g,eq(r"|f'(z_0)|=2\sqrt2,\quad\arg f'(z_0)=45^\circ",0,2.8,32))
  self.add(txt('실제 변환: 실선 · 선형 근사와 접선: 점선',0,-2.5,24,DIM))
  self.play(r.animate.set_value(.02),run_time=6)
  self.play(FadeIn(txt('60° → 60°',0,1.8,31,GOLD)),run_time=1)
  self.play(FadeIn(eq(r"f'(z_0)\ne0",0,-1.9,34,'#AC90D0')),run_time=1)
  self.to(12);g.clear_updaters()
 def s8(self):
  t=ValueTracker(0)
  def curved():
   v=t.get_value();fn=lambda z:(1-v)*z+v*z*z
   g=VGroup()
   for xx in np.linspace(.35,1.55,9):g.add(path(xx+1j*np.linspace(.12,.9,70),fn,x=-2,y=-1.4,scale=1.4,color=BLUE))
   for yy in np.linspace(.12,.9,8):g.add(path(np.linspace(.35,1.55,70)+1j*yy,fn,x=-2,y=-1.4,scale=1.4,color=TEAL))
   for z in [.5+.25j,1+.5j,1.4+.75j]:
    der=(1-v)+2*v*z;g.add(glyph(fn,z,r=.065,x=-2,y=-1.4,scale=1.4,exact=False,derivative=der))
   return g
  moving=always_redraw(curved);self.add(moving)
  self.to(4);self.play(t.animate.set_value(1),run_time=5)
  self.play(FadeIn(eq(r"f'(z)=2z",4,1.5,36,'#AC90D0')),FadeIn(txt('위치에 따라 확대율과 회전각이 달라진다',0,-2.6,26)),run_time=1);moving.clear_updaters()
 def s9(self):
  left=VGroup(axis_panel(-3.5,.2,extent=1.7),Arrow([-3.5,.2,0],[-2.1,.2,0],buff=0,color=BLUE),Arrow([-3.5,.2,0],[-2.5,1.2,0],buff=0,color=BLUE),Arc(radius=.5,angle=PI/4,color=GOLD).shift([-3.5,.2,0]))
  right=VGroup(axis_panel(3.5,.2,extent=1.7),Arrow([3.5,.2,0],[4.9,.2,0],buff=0,color=TEAL),Arrow([3.5,.2,0],[3.5,1.6,0],buff=0,color=TEAL),Square(side_length=.3,color=GOLD).move_to([3.65,.35,0]))
  self.add(left,eq(r'z^2',0,1,38));self.play(FadeIn(right),run_time=1)
  self.play(FadeIn(txt('45° → 90°',0,2.6,32,ORANGE)),FadeIn(eq(r"f'(0)=0",0,-2.1,36,ORANGE)),run_time=1)
 def s10(self):
  t=ValueTracker(0)
  # Symmetric disks have exactly the same image under z^2, beyond a first-order approximation.
  def overlap():
   v=t.get_value();g=VGroup()
   for center,col in [(1,BLUE),(-1,GOLD)]:
    zs=center+.24*np.exp(1j*np.linspace(0,TAU,110));fn=lambda z:(1-v)*z+v*z*z
    g.add(path(zs,x=-3.5,scale=1.4,color=col,width=2.5))
    image=path(zs,fn,x=3.2,scale=1.4,color=col,width=2.5)
    if center<0:image=DashedVMobject(image,num_dashes=35)
    else:image.set_fill(col,opacity=.06)
    g.add(image)
    der=(1-v)+2*v*center
    for direction in [.12,.12j]:
     g.add(path(np.array([center,center+direction]),x=-3.5,scale=1.4,color=col,width=2))
     g.add(path(np.array([fn(center),fn(center)+der*direction]),x=3.2,scale=1.4,color=col,width=2))
    g.add(Dot(pp(center,x=-3.5,scale=1.4),radius=.055,color=col),Dot(pp(fn(center),x=3.2,scale=1.4),radius=.055,color=col))
   return g
  self.add(axis_panel(-3.5,.15,extent=2),axis_panel(3.2,.15,extent=2),eq(r'z^2',0,1.2,36),eq(r'-1',-4.9,-.5,28,GOLD),eq(r'1',-2.1,-.5,28,BLUE))
  moving=always_redraw(overlap);self.add(moving)
  self.play(FadeIn(txt('각 점의 각도 보존 ≠ 영역 전체의 일대일 대응',0,2.6,27)),run_time=1)
  self.add(eq(r"f'(1)=2,\quad f'(-1)=-2",0,1.8,30,'#AC90D0'))
  self.to(7);self.add(txt('중간 이동은 겹침을 보여 주는 보간',0,-2.8,21,DIM));self.play(t.animate.set_value(1),run_time=5)
  self.play(FadeIn(eq(r'f(1)=f(-1)=1',0,-2.3,38,GOLD)),FadeIn(txt('서로 다른 두 영역의 상이 겹친다',3.2,-1.4,24,TEAL)),run_time=1)
  self.to(15);moving.clear_updaters()
 def s11(self):
  # Truncated illustration of 0<|z|<1, Re z>0. Both excluded cuts remain visible.
  a=np.linspace(-PI/2+.025,PI/2-.025,100);r=.95
  left=path(r*np.exp(1j*a),x=-3.5,scale=1.85,color=BLUE,width=2.5)
  right=path(r*r*np.exp(2j*a),x=3.5,scale=1.85,color=TEAL,width=2.5)
  self.add(axis_panel(-3.5,.15,extent=1.2,scale=1.85),axis_panel(3.5,.15,extent=1.2,scale=1.85),left,right)
  self.add(DashedLine([-3.5,-1.65,0],[-3.5,1.95,0],color=BLUE),DashedLine([1.83,.15,0],[3.5,.15,0],color=DIM),Circle(radius=.065,color=INK).move_to([3.5,.15,0]))
  self.play(FadeIn(eq(r'z^2\;\longrightarrow',0,.8,30)),FadeIn(eq(r'\longleftarrow\;\sqrt w',0,-.1,30)),run_time=1)
  self.play(FadeIn(eq(r'\operatorname{Re}z>0',-3.5,2.65,31)),FadeIn(eq(r'\mathbb C\setminus(-\infty,0]',3.5,2.65,31)),run_time=1)
  self.play(FadeIn(txt('영역의 일대일 대응을 확인',0,-2.45,28,GOLD)),run_time=1)
  self.add(txt('전체 영역 중 일부를 표시',0,-2.85,20,DIM))
  self.to(6)
  keep=[m for m in self.mobjects if m.z_index<100]
  self.play(*[FadeOut(m) for m in keep],run_time=.5)
  self.play(FadeIn(grid()),run_time=1)

class Shot01(DerivativeScene):shot=0
class Shot02(DerivativeScene):shot=1
class Shot03(DerivativeScene):shot=2
class Shot04(DerivativeScene):shot=3
class Shot05(DerivativeScene):shot=4
class Shot06(DerivativeScene):shot=5
class Shot07(DerivativeScene):shot=6
class Shot08(DerivativeScene):shot=7
class Shot09(DerivativeScene):shot=8
class Shot10(DerivativeScene):shot=9
class Shot11(DerivativeScene):shot=10

def axis_panel(x,y,scale=1,extent=2):
 return VGroup(Line(pp(-extent,x,y,scale),pp(extent,x,y,scale),color='#555D67',stroke_width=1),Line([x,max(-1.6 if y<-1 else -2.7,y-scale*extent),0],[x,min(2.55,y+scale*extent),0],color='#555D67',stroke_width=1))
def pair_axes():
 return VGroup(axis_panel(-4.6,-.7,scale=.85,extent=2.4),axis_panel(3.2,-1.4,scale=.85,extent=2.4),eq(r'\longrightarrow',0,.2,35))
def displacements(h):
 z0=1+1j;w0=z0*z0
 g=VGroup()
 for x,y,a,b,col,label in [(-4.6,-.7,z0,z0+h,BLUE,r'z_0'),(3.2,-1.4,w0,(z0+h)**2,TEAL,r'f(z_0)')]:
  p=pp(a,x,y,.85);q=pp(b,x,y,.85)
  g.add(VGroup(Dot(p,radius=.06,color=GOLD),Dot(q,radius=.05,color=col),Arrow(p,q,buff=0,color=col,stroke_width=3,max_tip_length_to_length_ratio=.2),eq(label,p[0]-.3,p[1]-.35,27,GOLD)))
 return g

def radial_pair():
 g=VGroup();d=2+2j
 for theta in np.arange(0,TAU,TAU/6):
  h=.52*np.exp(1j*theta)
  g.add(Arrow(pp(0,x=-3.5,scale=1),pp(h,x=-3.5,scale=1),buff=0,color=BLUE,stroke_width=2),Arrow(pp(0,x=3.5,scale=1),pp(d*h,x=3.5,scale=1),buff=0,color=TEAL,stroke_width=2))
 g.add(Circle(radius=.52,color=BLUE).move_to([-3.5,.15,0]),Circle(radius=.52*abs(d),color=TEAL).move_to([3.5,.15,0]),eq(r"\times f'(z_0)",0,.5,31,'#AC90D0'))
 return g
