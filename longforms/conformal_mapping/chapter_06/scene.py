"""128-second temperature solution chapter; independently replaceable shots."""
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


A,B=shared.A,shared.B
P=shared.pt

def thermal(t=1,x=0,scale=4,iso=True,flow=True):
 g=VGroup()
 for j in range(56):
  lo,hi=j/56,(j+1)/56;mid=(lo+hi)/2
  col=interpolate_color(ManimColor(BLUE),ManimColor('#E8E5DC'),2*mid) if mid<.5 else interpolate_color(ManimColor('#E8E5DC'),ManimColor(RED),2*mid-1)
  zs=np.r_[np.linspace(A,B,18)+1j*lo,np.linspace(B,A,18)+1j*hi]
  g.add(Polygon(*[P(z,t,x,scale=scale) for z in zs],fill_color=col,fill_opacity=1,stroke_color=col,stroke_width=.5))
 if iso:
  for yy in [.2,.4,.6,.8]:g.add(shared.curve(np.linspace(A,B,75)+1j*yy,t,x,scale=scale,color=INK,width=2))
 if flow:
  for xx in np.linspace(A+.08,B-.08,3):
   g.add(DashedVMobject(shared.curve(xx+1j*np.linspace(.05,.95,80),t,x,scale=scale,color='#303943',width=1.5),num_dashes=19))
   for yy in [.25,.5,.75]:
    z=xx+1j*yy;der=(1-t)+t*np.cos(z);v=-1j*der/abs(der);p=P(z,t,x,scale=scale)
    g.add(Arrow(p-np.array([v.real,v.imag,0])*.12,p+np.array([v.real,v.imag,0])*.18,buff=0,color='#263544',stroke_width=2,max_tip_length_to_length_ratio=.45))
 g.add(shared.edges(t,x,scale))
 return g

def temperatures(t=1,x=0,scale=4):
 g=VGroup()
 for yy,label,c in [(0,'0°C',BLUE),(1,'100°C',RED)]:
  q=P((A+B)/2+1j*yy,t,x,scale=scale)
  g.add(txt(label,q[0],q[1]+(-.33 if yy==0 else .35+.4*t),25,c))
 return g

def insulation(t=1,x=0,scale=4):
 g=VGroup()
 for xx in [A,B]:
  for yy in np.linspace(.12,.88,6):
   z=xx+1j*yy;der=(1-t)+t*np.cos(z);v=np.array([der.real,der.imag,0]);v=v/np.linalg.norm(v)*.12;p=P(z,t,x,scale=scale)
   g.add(Line(p-v,p+v,color=DIM,stroke_width=1.5))
 return g
class TemperatureScene(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot];self.offset=self.row['start'];self.idx=-1;self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 6',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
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
  self.add(thermal(0,x=-3.4,iso=False,flow=False),temperatures(0,x=-3.4),insulation(0,x=-3.4),txt('양쪽 경계 단열',-3.8,-2.65,24,DIM))
  self.add(eq(r'0<y<1',-3.8,2.7,29),eq(r'\frac\pi6<x<\frac\pi3',2.5,2.7,29,DIM))
  self.to(8)
  self.play(Write(eq(r'S(x,y)=100y',2.5,1.6,43,GOLD)),run_time=1)
  self.add(Line([.5,-1.6,0],[4.7,-1.6,0],color=DIM),Line([.5,-1.6,0],[.5,.9,0],color=DIM))
  self.play(Create(Line([.5,-1.6,0],[4.4,.8,0],color=GOLD,stroke_width=3)),run_time=1.5)
  self.add(txt('온도 T',3,-2.1,23),txt('높이 y',.1,1.1,23),txt('0',.4,-1.9,18),txt('100',4.4,-1.9,18))
 def s2(self):
  for x,title in [(-3.6,'가로 방향'),(3.6,'세로 방향')]:
   self.add(txt(title,x,2.6,29),Line([x-2.3,.2,0],[x+2.3,.2,0],color=DIM),Line([x-2.3,.2,0],[x-2.3,2,0],color=DIM))
  self.play(Create(Line([-5.9,1.1,0],[-1.3,1.1,0],color=BLUE,stroke_width=3)),Create(Line([1.3,.2,0],[5.9,1.9,0],color=RED,stroke_width=3)),run_time=2)
  self.add(eq(r'S_x=0,\quad S_{xx}=0',-3.6,-.7,35,BLUE),eq(r'S_y=100,\quad S_{yy}=0',3.6,-.7,35,RED))
  self.to(8);self.play(Write(eq(r'\Delta S=0+0=0',0,-1.8,43,GOLD)),run_time=1)
  self.add(eq(r'S(x,0)=0,\ S(x,1)=100,\ S_x=0\ \text{on sides}',0,-2.7,28,DIM))
 def s3(self):
  self.add(thermal(0,iso=False,flow=False),temperatures(0),eq(r'S(x,y)=C\quad\Longleftrightarrow\quad y=\frac C{100}',4.0,.2,34,GOLD))
  for yy in [.2,.4,.6,.8]:
   line=shared.curve(np.linspace(A,B,60)+1j*yy,t=0,color=INK,width=2.7)
   dots=VGroup(*[Dot(P(xx+1j*yy,t=0),radius=.035,color=INK) for xx in np.linspace(A,B,5)])
   pos=P(B+1j*yy,t=0)
   self.play(Create(line),FadeIn(dots),FadeIn(txt(f'{int(yy*100)}°C',pos[0]+.55,pos[1],23)),run_time=.65)
  self.to(5);self.play(FadeIn(txt('등온선',3.4,1.5,35)),run_time=.8)
  self.add(txt('같은 높이 = 같은 온도',3.4,-1.3,26,DIM))
 def s4(self):
  self.add(thermal(0,x=-3.2,flow=False),temperatures(0,x=-3.2))
  self.add(txt('온도 증가 방향',3.3,2.5,26,GOLD),txt('열유속 q',3.3,-.9,26,BLUE))
  c=np.array([3.3,.8,0]);up=Arrow(c,c+UP*1.3,buff=0,color=GOLD);down=Arrow(c,c+DOWN*1.3,buff=0,color=BLUE);horizontal=Line(c+LEFT*1.4,c+RIGHT*1.4,color=INK)
  self.play(GrowArrow(up),GrowArrow(down),Create(horizontal),run_time=1)
  self.add(RightAngle(horizontal,down,length=.2,color=TEAL),eq(r'\nabla S=\binom{0}{100}',3.3,-1.7,34,GOLD),eq(r'\mathbf q_R=-k\nabla S=\binom{0}{-100k}',0,-2.65,32))
  self.to(6);self.play(FadeIn(thermal(0,x=-3.2)),run_time=1.2)
 def s5(self):
  t=ValueTracker(0)
  g=always_redraw(lambda:VGroup(thermal(t.get_value(),x=-2),temperatures(t.get_value(),x=-2)))
  self.add(g,eq(r'F_t(z)=(1-t)z+t\sin z',3.2,2.5,30,DIM),eq(r'U(f(z))=S(z)',3.2,1.6,38,GOLD))
  z=(A+B)/2+.5j
  point=always_redraw(lambda:VGroup(Dot(P(z,t.get_value(),x=-2),color=GOLD,radius=.065),txt('50°C',*(P(z,t.get_value(),x=-2)[:2]+[.55,.15]),size=23,color='#775015')))
  self.add(point,txt('각 점의 온도값을 유지',3.2,.5,27))
  self.play(t.animate.set_value(1),run_time=8,rate_func=smooth)
  self.to(9);self.play(FadeIn(txt('수평선 → 타원호 → 등온선',3.2,-.7,25)),FadeIn(txt('수직선 → 쌍곡선호 → 열 흐름선',3.2,-1.5,25)),run_time=1)
  self.to(14);self.add(txt('기하학적 곡선에 물리적 의미를 부여한다',2.5,-2.6,25,TEAL));g.clear_updaters();point.clear_updaters()
 def s6(self):
  self.add(thermal(x=-2.7),temperatures(x=-2.7),insulation(x=-2.7))
  z=(A+B)/2+.57j;d=np.cos(z);p=P(z,x=-2.7)
  a=Line(p,p+np.array([d.real,d.imag,0])*.7,color=GOLD);b=Line(p,p+np.array([d.imag,-d.real,0])*.7,color=GOLD)
  self.play(Create(RightAngle(a,b,length=.17,color=GOLD)),run_time=1)
  self.add(txt('등온선 ⟂ 열 흐름선',3.3,2,30))
  self.to(7)
  c=np.array([3.1,.3,0]);v=np.array([.65,-.76,0]);n=np.array([.76,.65,0]);wall=Line(c-v*1.5,c+v*1.5,color=DIM,stroke_width=3);q=Arrow(c,c+v*1.3,buff=0,color=BLUE);normal=Arrow(c,c+n*1.1,buff=0,color='#A688C9')
  self.play(Create(wall),GrowArrow(q),GrowArrow(normal),run_time=1)
  self.add(RightAngle(q,normal,length=.2,color=GOLD),eq(r'\mathbf q\cdot\mathbf n=0',3.3,-1.3,38,GOLD),txt('경계를 따라 흐르는 열',3.3,-2.2,26),txt('법선 n',4.7,1.3,21,'#A688C9'))
 def s7(self):
  self.add(thermal(x=-2.8),temperatures(x=-2.8),eq(r'|\mathbf q_\Omega|=\frac{100k}{|\cos z|}',3.2,2.3,39,GOLD))
  y=ValueTracker(.2);x=PI/4
  def probe():
   z=x+1j*y.get_value();p=P(z,x=-2.8);d=np.cos(z);v=-1j*d/abs(d);length=.6/abs(d)
   return VGroup(Circle(radius=.14,color=GOLD).move_to(p),Arrow(p,p+length*np.array([v.real,v.imag,0]),buff=0,color='#263544',stroke_width=3,max_tip_length_to_length_ratio=.25))
  g=always_redraw(probe);self.add(g)
  numbers=VGroup(txt('원래 높이 y',2.5,.8,23),txt('국소 확대율 λ',2.5,-.1,23),txt('열유속 크기 / k',2.5,-1,23))
  self.add(numbers)
  vals=always_redraw(lambda:VGroup(DecimalNumber(y.get_value(),num_decimal_places=2,font_size=30).move_to([5.1,.8,0]),DecimalNumber(abs(np.cos(x+1j*y.get_value())),num_decimal_places=3,font_size=30).move_to([5.1,-.1,0]),DecimalNumber(100/abs(np.cos(x+1j*y.get_value())),num_decimal_places=2,font_size=30,color=GOLD).move_to([5.1,-1,0])))
  self.add(vals);self.to(5);self.play(y.animate.set_value(.8),run_time=6,rate_func=linear)
  self.to(12);self.add(txt('크기는 변한다 · 방정식과 경계조건은 유지된다',1,-2.7,27,TEAL));g.clear_updaters();vals.clear_updaters()
 def s8(self):
  self.add(thermal(0,x=-3.8,scale=3.4),thermal(x=3.7,scale=3.4),temperatures(0,x=-3.8,scale=3.4),temperatures(x=3.7,scale=3.4))
  w=.9+.4j;z=np.arcsin(w)
  self.add(Dot(P(z,x=3.7,scale=3.4),color=GOLD,radius=.07),eq(r'w_*=0.9+0.4i',3.7,2.6,31,GOLD))
  self.to(4);self.play(GrowArrow(Arrow([1.5,.9,0],[-1.9,.9,0],color=GOLD)),FadeIn(eq(r'z_*=\arcsin w_*',0,1.7,30)),run_time=1)
  self.play(FadeIn(Dot(P(z,t=0,x=-3.8,scale=3.4),color=GOLD,radius=.07)),run_time=.5)
  self.add(eq(r'z_*\approx0.870528+0.586502i',0,-2.15,32),txt('이 영역에 대응하는 역함수 가지',0,2.65,21,DIM))
  self.to(11);self.play(Write(eq(r'U(w_*)=100\,\operatorname{Im}z_*\approx58.65^\circ\mathrm C',0,-2.85,36,GOLD)),run_time=1)
 def s9(self):
  self.add(VGroup(thermal(0,x=-3.6,scale=3.6),thermal(x=3.6,scale=3.6),temperatures(0,x=-3.6,scale=3.6),temperatures(x=3.6,scale=3.6)).shift(UP*.35))
  self.add(Arrow([-1.8,.5,0],[1.4,.5,0],color=DIM),eq(r'w=\sin z',0,1.4,30,BLUE),eq(r'S(z)=100\,\operatorname{Im}z',-3.6,-2.2,32),eq(r'\Delta U=0',3.6,-2.2,32,TEAL))
  f=eq(r'U(w)=100\,\operatorname{Im}(\arcsin w)',0,-2.85,37,GOLD)
  self.play(Write(f),run_time=2)

class Shot01(TemperatureScene):shot=0
class Shot02(TemperatureScene):shot=1
class Shot03(TemperatureScene):shot=2
class Shot04(TemperatureScene):shot=3
class Shot05(TemperatureScene):shot=4
class Shot06(TemperatureScene):shot=5
class Shot07(TemperatureScene):shot=6
class Shot08(TemperatureScene):shot=7
class Shot09(TemperatureScene):shot=8
