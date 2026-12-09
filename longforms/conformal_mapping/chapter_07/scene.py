"""105-second Riemann mapping finale chapter; independently replaceable shots."""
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



from longforms.conformal_mapping.chapter_06.scene import thermal,temperatures
PARAMS=[(.37,2,BLUE),(.28,3,TEAL),(.19,5,'#A688C9')]

def gp(z,a,n,t=0):return z+(1-t)*a*z**n

def dp(z,a,n,t=0):return 1+(1-t)*a*n*z**(n-1)

def at(z,x=0,y=.1,scale=1.3):return np.array([x+scale*z.real,y+scale*z.imag,0])

def cc(zs,x=0,y=.1,scale=1.3,color=INK,width=2):
 return VMobject(color=color,stroke_width=width).set_points_as_corners([at(z,x,y,scale) for z in zs])

def domain(a,n,col,x=0,y=.1,scale=1.3,t=0,mesh=False,marks=False):
 theta=np.linspace(0,TAU,150);boundary=gp(np.exp(1j*theta),a,n,t)
 g=VGroup(Polygon(*[at(z,x,y,scale) for z in boundary],color=col,stroke_width=2,fill_color=col,fill_opacity=.07))
 if mesh:
  for k in np.linspace(-.8,.8,7):
   lim=np.sqrt(1-k*k)
   for zs in [np.linspace(-lim,lim,65)+1j*k,k+1j*np.linspace(-lim,lim,65)]:g.add(cc(gp(zs,a,n,t),x,y,scale,'#4C7287',.9))
 if marks:
  for z in [-.35+.28j,.23+.47j,.3-.4j]:
   p=at(gp(z,a,n,t),x,y,scale);d=dp(z,a,n,t);v=np.array([d.real,d.imag,0]);v/=np.linalg.norm(v);w=np.array([-v[1],v[0],0]);L=.14
   g.add(Line(p-L*v,p+L*v,color=GOLD,stroke_width=1.5),Line(p-L*w,p+L*w,color=GOLD,stroke_width=1.5),VMobject(color=GOLD,stroke_width=1).set_points_as_corners([p+.07*v,p+.07*(v+w),p+.07*w]))
 return g

def loop(a,n,s=0,x=0,y=.1,scale=1.3):
 theta=np.linspace(0,TAU,150)
 original=(.53+.075*np.cos(3*theta))*np.exp(1j*theta)+.06
 z=(1-s)*((1-.3*s)*original+.3*s*.43*np.exp(1j*(theta+.4*s)))
 return cc(gp(z,a,n),x,y,scale,GOLD,2.5)

class RiemannScene(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot];self.offset=self.row['start'];self.idx=-1;self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 7',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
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
  heat=VGroup(thermal(scale=3.6),temperatures(scale=3.6));outline=VGroup(shared.region(scale=3.6),shared.edges(scale=3.6))
  self.add(heat);self.to(1.5);self.play(ReplacementTransform(heat,outline),run_time=1.5);self.to(5)
  self.play(outline.animate.scale(.5).move_to([-4.6,.2,0]),run_time=1)
  self.add(eq(r'\Omega_1',-4.6,-1.6,30,BLUE))
  for i,(a,n,c) in enumerate(PARAMS):
   x=-1.6+i*3.3
   self.play(FadeIn(domain(a,n,c,x=x,scale=1.1)),FadeIn(eq(r'\Omega_'+str(i+2),x,-1.6,30,c)),run_time=.6)
  self.add(txt('복소평면 위의 서로 다른 영역',0,2.6,27,DIM))
 def s2(self):
  centers=[(-4.4,.3),(0,.3),(4.4,.3)];s=ValueTracker(0)
  for (a,n,c),(x,y) in zip(PARAMS,centers):self.add(domain(a,n,c,x,y,1.35),Dot(at(0,x,y,1.35),color=GOLD,radius=.04))
  g=always_redraw(lambda:VGroup(*[loop(a,n,s.get_value(),x,y,1.35) for (a,n,c),(x,y) in zip(PARAMS,centers)]));self.add(g)
  self.add(txt('닫힌 곡선은 수축 과정 내내 영역 안에 머문다',0,2.7,28))
  for k in [.25,.5,.75]:
   self.to(k*8)
   self.add(VGroup(*[DashedVMobject(loop(a,n,k,x,y,1.35),num_dashes=25).set_stroke(opacity=.2) for (a,n,c),(x,y) in zip(PARAMS,centers)]))
   self.play(s.animate.set_value(k),run_time=1)
  self.play(s.animate.set_value(1),run_time=2)
  self.to(11);self.play(FadeIn(txt('단일연결 영역',0,-2.1,36,GOLD)),run_time=1);g.clear_updaters()
 def s3(self):
  t=ValueTracker(0)
  positions=[-4.5,0,4.5]
  g=always_redraw(lambda:VGroup(*[domain(a,n,c,x=x,y=.3,scale=1.3,t=t.get_value(),mesh=True,marks=True) for (a,n,c),x in zip(PARAMS,positions)]))
  self.add(g,eq(r'\varnothing\ne\Omega\subsetneq\mathbb C,\qquad\Omega\text{ simply connected}',0,2.6,32,GOLD))
  self.play(t.animate.set_value(1),run_time=7,rate_func=smooth)
  self.add(eq(r'f:\Omega\overset{\mathrm{conformal}}{\longrightarrow}\mathbb D',0,-1.55,37),eq(r'\mathbb D=\{w\in\mathbb C:|w|<1\}',0,-2.35,32,DIM))
  self.to(8);self.play(FadeIn(txt('리만 사상 정리',0,1.9,34,GOLD)),run_time=1)
  self.to(11);self.play(t.animate.set_value(.5),run_time=2);self.play(t.animate.set_value(1),run_time=2)
  self.add(txt('일대일 대응 · 국소적인 각도 보존',0,-2.9,24,TEAL));g.clear_updaters()
 def s4(self):
  x1,x2=-3.5,3.5
  self.add(Circle(1.6,color=BLUE).move_to([x1,.3,0]),Annulus(inner_radius=.65,outer_radius=1.6,color=BLUE,fill_opacity=.06).move_to([x2,.3,0]),Circle(1.6,color=BLUE).move_to([x2,.3,0]),Circle(.65,color=ORANGE).move_to([x2,.3,0]),txt('구멍',x2,.3,23,ORANGE))
  shrink=ValueTracker(1);radius=ValueTracker(1.2)
  left=always_redraw(lambda:cc(shrink.get_value()*(.75+.1*np.cos(3*np.linspace(0,TAU,100)))*np.exp(1j*np.linspace(0,TAU,100)),x1,.3,1,GOLD,2.5))
  right=always_redraw(lambda:Circle(radius.get_value(),color=GOLD,stroke_width=2.5).move_to([x2,.3,0]));self.add(left,right)
  self.add(txt('단일연결 영역',x1,2.5,28),txt('구멍이 있는 영역',x2,2.5,28))
  self.play(shrink.animate.set_value(.005),radius.animate.set_value(.78),run_time=5)
  self.add(Dot([x1,.3,0],radius=.05,color=GOLD),txt('한 점으로 수축 가능',x1,-1.9,26,TEAL),txt('구멍을 감싸는 관계가 남는다',x2,-1.9,26,ORANGE))
  self.to(7);self.play(FadeIn(txt('단위원판과 일대일 등각사상을 가질 수 없다',0,-2.75,30)),run_time=1);left.clear_updaters();right.clear_updaters()
 def s5(self):
  self.add(domain(.37,2,BLUE,x=-3.6,scale=1.4),domain(0,2,GOLD,x=3.6,scale=1.4),Arrow([-1.4,.3,0],[1.8,.3,0],color=DIM),eq(r'f(z)',0,1.1,32))
  self.add(txt('존재를 보장',-3.6,2.6,30,GOLD),txt('실제 함수를 계산하는 문제',3.6,2.6,28))
  self.add(txt('항상 쉬운 계산을 뜻하지는 않는다',0,-1.9,29))
  self.to(7)
  arcs=VGroup();theta=np.linspace(0,TAU,241)
  # Same parameter intervals on the smooth image boundary and on the unit circle.
  for lo,hi,col in [(0,.6,RED),(.6,1.9,DIM),(1.9,2.9,BLUE),(2.9,3.5,RED),(3.5,4.9,DIM),(4.9,TAU,BLUE)]:
   zs=np.exp(1j*np.linspace(lo,hi,45));arcs.add(cc(gp(zs,.37,2),-3.6,.1,1.4,col,5),cc(zs,3.6,.1,1.4,col,5))
  self.play(FadeIn(arcs),run_time=1)
  self.add(txt('영역이 단순해져도 경계조건은 복잡할 수 있다',0,-2.75,28,ORANGE))
 def s6(self):
  disk=domain(0,2,GOLD,scale=1.3,mesh=True);self.add(disk,txt('공통적인 연구 공간',0,2.7,29,GOLD),eq(r'\mathbb D',0,.1,37,GOLD))
  for (a,n,c),(x,y) in zip(PARAMS,[(-4.2,1.25),(4.2,1.25),(-4.2,-1.5)]):
   scale=.9
   self.add(domain(a,n,c,x,y,scale))
   start=np.array([x,y,0]);direction=-start/np.linalg.norm(start)
   self.play(GrowArrow(Arrow(start+direction*1.45,direction*-1.5,buff=0,color=c,stroke_width=2)),run_time=.7)
  self.add(txt('영역의 차이와 공통된 수학적 구조를 살핀다',0,-2.9,27))
 def s7(self):
  unknown=VGroup(shared.region(),shared.edges(),temperatures(),eq('?',0,.2,55,DIM));self.add(unknown)
  self.to(4)
  left=VGroup(shared.region(t=0,x=-3.5,scale=3.6),shared.mesh(t=0,x=-3.5,scale=3.6,heat=False),shared.edges(t=0,x=-3.5,scale=3.6))
  right=VGroup(shared.region(x=3.5,scale=3.6),shared.mesh(x=3.5,scale=3.6,heat=False),shared.edges(x=3.5,scale=3.6))
  self.play(FadeOut(unknown),FadeIn(left),FadeIn(right),run_time=1)
  back=Arrow([1.3,.5,0],[-1.5,.5,0],color=DIM);inverse_label=eq(r'z=\arcsin w',0,1.3,29);self.add(back,inverse_label)
  self.play(FadeIn(eq(r'\Delta_z(U\circ f)=|f\prime|^2[(\Delta_wU)\circ f]',0,-2.65,33,BLUE)),run_time=1)
  self.to(9)
  warmleft=thermal(0,x=-3.5,scale=3.6);self.play(ReplacementTransform(left,warmleft),run_time=1)
  self.add(eq(r'S(x,y)=100y',-3.5,-2.05,30,GOLD))
  self.to(13)
  self.play(ReplacementTransform(back,Arrow([-1.5,.5,0],[1.3,.5,0],color=GOLD)),ReplacementTransform(inverse_label,eq(r'w=\sin z',0,1.3,29,BLUE)),ReplacementTransform(right,thermal(x=3.5,scale=3.6)),run_time=2)
  self.add(eq(r'U(w)=100\operatorname{Im}(\arcsin w)',3.5,-2.05,30,GOLD))
 def s8(self):
  g=VGroup(thermal(scale=4.2),temperatures(scale=4.2));self.add(g)
  self.play(g.animate.shift(LEFT*2.8),run_time=1.2)
  self.play(FadeIn(txt('공간을 바꾸어',3.4,.8,36)),FadeIn(txt('문제를 해결한다',3.4,-.1,36,GOLD)),run_time=1.2)
  self.add(txt('공간을 바꾸어 문제를 푸는 수학',0,-2.75,30))

class Shot01(RiemannScene):shot=0
class Shot02(RiemannScene):shot=1
class Shot03(RiemannScene):shot=2
class Shot04(RiemannScene):shot=3
class Shot05(RiemannScene):shot=4
class Shot06(RiemannScene):shot=5
class Shot07(RiemannScene):shot=6
class Shot08(RiemannScene):shot=7
