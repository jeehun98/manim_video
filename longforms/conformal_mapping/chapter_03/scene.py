"""142-second Mobius transformation chapter; independently replaceable shots."""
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

class MobiusScene(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot];self.offset=self.row['start'];self.idx=-1;self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 3',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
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
  self.play(g.animate.shift(RIGHT*.6+UP*.25),FadeIn(eq(r'z+b',-4.5,2.7,35)),run_time=1.8)
  self.play(g.animate.rotate(PI/7).scale(1.15),FadeIn(eq(r'az',4.5,2.7,35)),run_time=1.7)
  self.to(5);self.play(Transform(g,grid()),run_time=1)
  points=[.55+.35j,-.7+.3j,1.35+.6j,-1.1-.65j]
  dots=VGroup(*[Dot(pp(z),radius=.06,color=BLUE) for z in points])
  self.play(FadeIn(dots),FadeIn(Circle(radius=.055,color=INK,fill_color=config.background_color,fill_opacity=1).move_to(pp(0))),run_time=1)
  self.play(FadeIn(eq(r'w=1/z',0,2.6,40,GOLD)),run_time=1)
  self.play(*[d.animate.move_to(pp(1/z)) for d,z in zip(dots,points)],run_time=2)
 def s2(self):
  r=ValueTracker(.6);theta=ValueTracker(40*DEGREES)
  self.add(axes(0,.15,2.2),DashedVMobject(Circle(radius=1.25,color=DIM).move_to([0,.15,0]),num_dashes=40))
  def moving():
   z=r.get_value()*np.exp(1j*theta.get_value());w=1/z
   return VGroup(Arrow(pp(0),pp(z),buff=0,color=BLUE),Arrow(pp(0),pp(w),buff=0,color=GOLD),eq('z',pp(z)[0]+.25,pp(z)[1]+.2,29,BLUE),eq(r'1/z',pp(w)[0]+.3,pp(w)[1]-.2,29,GOLD))
  v=always_redraw(moving);self.add(v)
  self.play(Write(eq(r'z=re^{i\theta}\quad\longmapsto\quad\frac1z=\frac1r e^{-i\theta}',0,2.85,35)),run_time=2)
  self.play(r.animate.set_value(1.8),run_time=3)
  self.play(theta.animate.set_value(120*DEGREES),run_time=3)
  self.play(FadeIn(txt('거리  r → 1/r',-3.8,-2.45,28,TEAL)),FadeIn(txt('편각  θ → −θ',3.8,-2.45,28,GOLD)),run_time=1)
  self.play(r.animate.set_value(.65),theta.animate.set_value(40*DEGREES),run_time=2);v.clear_updaters()
 def s3(self):
  self.add(line_circle(),txt('입력 평면',-3.8,-2.5,25),txt('출력 평면',3.8,-2.5,25))
  pairs=VGroup()
  for y in [0,1,-1,2,-2]:
   z=1+1j*y;p=Dot(lp(z),radius=.055,color=GOLD);q=Dot(rp(1/z),radius=.055,color=TEAL)
   pairs.add(p,q)
  self.play(Create(Line(lp(1-3.6j),lp(1+3.6j),color=BLUE,stroke_width=3)),FadeIn(eq('x=1',-2.9,2.8,30,BLUE)),run_time=2)
  self.to(4);self.play(LaggedStart(*[FadeIn(p) for p in pairs],lag_ratio=.14),run_time=3)
  y=ValueTracker(-3.5)
  moving=always_redraw(lambda:VGroup(Dot(lp(1+1j*y.get_value()),radius=.07,color=GOLD),Dot(rp(1/(1+1j*y.get_value())),radius=.07,color=GOLD)))
  self.add(moving)
  trace=TracedPath(lambda:rp(1/(1+1j*y.get_value())),stroke_color=TEAL,stroke_width=3)
  self.add(trace);self.play(y.animate.set_value(3.5),run_time=4)
  self.play(Create(image_circle()),run_time=1);moving.clear_updaters();trace.clear_updaters()
 def s4(self):
  self.add(axes(-5.4,.4,1.8,.65),Line([-4.75,-1.6,0],[-4.75,2.4,0],color=BLUE),eq('x=1',-4.75,2.7,28,BLUE))
  circ=Circle(radius=1.25,color=TEAL).move_to([-2.05,.4,0]);self.add(circ,Circle(radius=.055,color=TEAL).move_to([-3.3,.4,0]))
  self.add(Dot([-2.05,.4,0],radius=.05,color=GOLD),DashedLine([-2.05,.4,0],[-2.05,1.65,0],color=GOLD),eq(r'1/2',-1.6,1.1,27,GOLD))
  lines=[(r'w=1/z\quad\Longleftrightarrow\quad z=1/w',2.3),(r'x+iy=\frac{u-iv}{u^2+v^2}',1.2),(r'x=\frac{u}{u^2+v^2}=1',0),(r'u^2+v^2=u',-1),(r'(u-\frac12)^2+v^2=\frac14',-2.1)]
  for formula,y in lines:
   self.play(Write(eq(formula,3,y,34,GOLD if y==-2.1 else INK)),run_time=2)
   if y==2.3:self.to(5)
   if y==1.2:self.to(10)
 def s5(self):
  self.add(line_circle(),image_circle(),eq(r'|w|=\frac1{\sqrt{1+y^2}}\longrightarrow0',0,2.85,36),txt('입력축의 먼 구간을 압축 표시',-3.8,-2.6,21,DIM))
  q=ValueTracker(2)
  def points():
   y=q.get_value();a=.2+2.35*np.tanh(y/5)
   return VGroup(Dot([-3.6,a,0],radius=.06,color=GOLD),Dot([-3.6,.4-a,0],radius=.06,color=GOLD),Dot(rp(1/(1+1j*y)),radius=.065,color=GOLD),Dot(rp(1/(1-1j*y)),radius=.065,color=GOLD))
  dots=always_redraw(points);self.add(dots)
  self.play(q.animate.set_value(25),run_time=6)
  self.play(FadeIn(txt('원점은 포함되지 않는다',3.8,-1.9,28,GOLD)),run_time=1)
  self.play(Indicate(Circle(radius=.1,color=GOLD).move_to(rp(0))),run_time=1)
  self.wait(.5,frozen_frame=False)
  self.to(11);self.play(FadeIn(txt('직선의 조건 → 원의 조건',0,2,28,TEAL)),run_time=1);dots.clear_updaters()
 def s6(self):
  labels=['평행이동','역수','회전·확대','평행이동'];forms=[r'z+\frac dc',r'\frac1{z+d/c}',r'\frac{bc-ad}{c^2}\frac1{z+d/c}',r'\frac{az+b}{cz+d}']
  self.add(txt('기본 연산의 합성',0,2.8,29))
  for i,(label,formula) in enumerate(zip(labels,forms)):
   x=[-5.4,-1.8,1.8,5.4][i]
   self.play(FadeIn(txt(label,x,1.7,24,TEAL)),FadeIn(eq(formula,x,.6,26)),run_time=.8)
  self.play(Write(eq(r'\frac ac+\frac{bc-ad}{c^2}\frac1{z+d/c}',0,-.55,33)),run_time=1)
  self.play(Write(eq(r'w=\frac{az+b}{cz+d},\qquad ad-bc\ne0',0,-1.5,36,GOLD)),run_time=1.5)
  self.play(FadeIn(txt('일차분수변환 · Möbius transformation',0,-2.25,26)),run_time=1)
  self.add(txt('위 분해는 c ≠ 0 · c = 0이면 평행이동과 복소수 곱셈',0,-2.7,21,DIM))
 def s7(self):
  title=eq(r'w=\frac{z-i}{z+i}=1-\frac{2i}{z+i}',0,2.85,37);self.add(title)
  g=stage_grid(0);self.add(g)
  labels=[r'z',r'z+i',r'\frac1{z+i}',r'\frac{-2i}{z+i}',r'1-\frac{2i}{z+i}']
  label=eq(labels[0],0,-2.3,31);self.add(label)
  self.to(2)
  for k in range(1,5):
   target_label=eq(labels[k],0,-2.3,31)
   self.play(Transform(g,stage_grid(k)),ReplacementTransform(label,target_label),run_time=1.65)
   label=target_label
  self.add(txt('단계 사이 이동은 시각적 보간 · 최종 격자는 실제 함수의 상',0,-2.8,19,DIM))
 def s8(self):
  x=ValueTracker(1);y=ValueTracker(.65)
  self.add(distance_base(),eq(r'|w|=\frac{|z-i|}{|z+i|}',0,2.85,40))
  def diagram():
   g=distance_diagram(complex(x.get_value(),y.get_value()));g[5].set_y(-1.8);return g
  d=always_redraw(diagram)
  self.add(d)
  self.to(6);self.play(x.animate.set_value(-.85),y.animate.set_value(1.3),run_time=5)
  self.play(FadeIn(txt('분자: i까지의 거리',-3.5,-2.3,26,TEAL)),FadeIn(txt('분모: −i까지의 거리',3.5,-2.3,26,ORANGE)),run_time=1)
  self.to(15);self.play(x.animate.set_value(.7),y.animate.set_value(.4),run_time=3);d.clear_updaters()
 def s9(self):
  self.add(distance_base(),eq(r'|z-i|=|z+i|\quad\Longrightarrow\quad |w|=1',0,2.85,34))
  x=ValueTracker(-1.6)
  def diagram():
   g=distance_diagram(complex(x.get_value(),0));g[5].set_y(-1.8);return g
  g=always_redraw(diagram)
  self.add(g);self.play(x.animate.set_value(1.6),run_time=4)
  g.clear_updaters()
 def s10(self):
  self.add(upper_source(),disk_grid(),eq(r'|z-i|<|z+i|\quad\Longrightarrow\quad |w|<1',0,2.85,34))
  self.play(FadeIn(txt('상반평면',-3.7,-2.25,28)),FadeIn(txt('열린 단위원판',3.6,-2.25,28)),run_time=1)
  zs=[-1.3+.35j,-.65+.8j,.4+.5j,1.2+1.3j,0+1j]
  a=VGroup(*[Dot(up(z),radius=.055,color=GOLD) for z in zs]);b=VGroup(*[Dot(dp(cayley(z)),radius=.055,color=GOLD) for z in zs])
  self.play(FadeIn(a),run_time=2);self.play(TransformFromCopy(a,b),run_time=3)
  self.to(7)
  self.play(FadeIn(txt('실수축의 상에서는 w = 1이 제외된다',0,-2.8,23,GOLD)),run_time=1)
  self.play(Indicate(Circle(radius=.09,color=GOLD).move_to(dp(1))),run_time=1)
 def s11(self):
  self.add(upper_source(),disk_grid(),eq(r'w=\frac{z-i}{z+i}',-3.7,2.85,36),eq(r'z=i\frac{1+w}{1-w}',3.6,2.85,36,GOLD))
  zs=[-1+.6j,.2+1j,1+.45j]
  a=VGroup(*[Dot(up(z),radius=.065,color=GOLD) for z in zs]);b=VGroup(*[Dot(dp(cayley(z)),radius=.065,color=GOLD) for z in zs]);self.add(a,b)
  self.play(FadeIn(eq(r'\longrightarrow',0,.9,38,BLUE)),run_time=1)
  self.play(TransformFromCopy(b,a.copy()),FadeIn(eq(r'\longleftarrow',0,-.2,38,TEAL)),run_time=3)
  self.play(FadeIn(txt('국소적인 각도 보존 + 영역 전체의 일대일 대응',0,-2.4,28,TEAL)),run_time=1)
  self.to(11)
  keep=[m for m in self.mobjects if m.z_index<100]
  self.play(*[FadeOut(m) for m in keep],run_time=.5);self.play(FadeIn(grid()),run_time=1)

class Shot01(MobiusScene):shot=0
class Shot02(MobiusScene):shot=1
class Shot03(MobiusScene):shot=2
class Shot04(MobiusScene):shot=3
class Shot05(MobiusScene):shot=4
class Shot06(MobiusScene):shot=5
class Shot07(MobiusScene):shot=6
class Shot08(MobiusScene):shot=7
class Shot09(MobiusScene):shot=8
class Shot10(MobiusScene):shot=9
class Shot11(MobiusScene):shot=10

def axes(x=0,y=.2,extent=2,scale=1):
 return VGroup(Line([x-scale*extent,y,0],[x+scale*extent,y,0],color='#505862',stroke_width=1),Line([x,max(-2.7,y-scale*extent),0],[x,min(2.7,y+scale*extent),0],color='#505862',stroke_width=1))
def lp(z):return pp(z,x=-4.3,y=.2,scale=.7)
def rp(w):return pp(w,x=2.5,y=.2,scale=3.2)
def line_circle():return VGroup(axes(-4.3,.2,3.6,.7),axes(2.5,.2,1.1,3.2),Circle(radius=.06,color=TEAL,fill_color=config.background_color,fill_opacity=1).move_to(rp(0)),eq(r'\longrightarrow',0,.2,35))
def image_circle():
 # Parametrize the full limiting circle, with a visible hole at zero.
 return VGroup(path(.5+.5*np.exp(1j*np.linspace(-PI+.045,PI-.045,180)),x=2.5,y=.2,scale=3.2,color=TEAL,width=2.4),Circle(radius=.065,color=TEAL,fill_color=config.background_color,fill_opacity=1).move_to(rp(0)))
def cayley(z):return (z-1j)/(z+1j)
def up(z):return pp(z,x=-3.7,y=.1,scale=1.3)
def dp(w):return pp(w,x=3.6,y=.1,scale=1.65)
def upper_source():
 g=VGroup(axes(-3.7,.1,1.7,1.3),Rectangle(width=4.42,height=2.1,stroke_width=0,fill_color=BLUE,fill_opacity=.07).move_to([-3.7,1.15,0]),Line(up(-1.7),up(1.7),color=GOLD,stroke_width=2))
 for x in [-1.5,-1,-.5,0,.5,1,1.5]:g.add(Line(up(x),up(x+1.6j),color='#31516C',stroke_width=1))
 for y in [.4,.8,1.2,1.6]:g.add(Line(up(-1.7+1j*y),up(1.7+1j*y),color='#31516C',stroke_width=1))
 return g

def disk_grid():
 g=VGroup(Circle(radius=1.65,color=TEAL,stroke_width=2,fill_color=BLUE,fill_opacity=.06).move_to([3.6,.1,0]))
 for yy in [.15,.35,.7,1.2,2.5,5]:g.add(path(np.linspace(-35,35,320)+1j*yy,cayley,x=3.6,y=.1,scale=1.65,color=BLUE,width=1.1))
 for xx in [-3,-1.5,-.7,0,.7,1.5,3]:g.add(path(xx+1j*np.geomspace(.005,60,240),cayley,x=3.6,y=.1,scale=1.65,color=TEAL,width=1))
 g.add(Circle(radius=.065,color=GOLD,fill_color=config.background_color,fill_opacity=1).move_to(dp(1)))
 return g

def distance_base():
 return VGroup(axes(-3.7,.1,1.7,1.3),Circle(radius=1.65,color=BLUE).move_to([3.6,.1,0]),Dot(up(1j),color=TEAL),Dot(up(-1j),color=ORANGE),eq('i',-4.05,1.55,28,TEAL),eq('-i',-4.05,-1.4,28,ORANGE))
def distance_diagram(z):
 w=cayley(z)
 g=VGroup(Line(up(z),up(1j),color=TEAL,stroke_width=3),Line(up(z),up(-1j),color=ORANGE,stroke_width=3),Dot(up(z),color=GOLD),Dot(dp(w),color=GOLD),Line(dp(0),dp(w),color=GOLD,stroke_width=2))
 ratio=abs(z-1j)/abs(z+1j)
 g.add(txt(f'|w| = {ratio:.3f}',3.6,-1.5,27,GOLD),txt(f'|z − i| = {abs(z-1j):.3f}     |z + i| = {abs(z+1j):.3f}',0,-2.7,23,DIM))
 return g

def stage_grid(stage):
 functions=[lambda z:z,lambda z:z+1j,lambda z:1/(z+1j),lambda z:-2j/(z+1j),cayley]
 fn=functions[stage];scale=1.5;g=VGroup();xs=np.r_[np.linspace(-40,-4,70),np.linspace(-4,4,180),np.linspace(4,40,70)]
 for yy in [0,.2,.5,1,2,4]:g.add(clipped(xs+1j*yy,fn,scale=scale,color=GOLD if yy==0 else BLUE))
 for xx in [-3,-1.5,-.6,0,.6,1.5,3]:g.add(clipped(xx+1j*np.geomspace(.001,40,200),fn,scale=scale,color=TEAL))
 if stage>=2:
  center,radius,missing=[(-.5j,.5,0),(-1+0j,1,0),(0j,1,1)][stage-2]
  g.add(path(center+radius*np.exp(1j*np.linspace(0,TAU,200)),scale=scale,color=GOLD,width=2),Circle(radius=.055,color=GOLD,fill_color=config.background_color,fill_opacity=1).move_to(pp(missing,scale=scale)))
 return g

def clipped(zs,fn,scale=1.5,color=BLUE):
 pts=np.array([pp(fn(z),scale=scale) for z in zs]);inside=(np.abs(pts[:,0])<6)&(pts[:,1]>-2.1)&(pts[:,1]<2.5);g=VGroup();chunk=[]
 for p,ok in zip(pts,inside):
  if ok:chunk.append(p)
  elif chunk:
   if len(chunk)>1:g.add(VMobject(color=color,stroke_width=1.2).set_points_as_corners(chunk))
   chunk=[]
 if len(chunk)>1:g.add(VMobject(color=color,stroke_width=1.2).set_points_as_corners(chunk))
 return g
