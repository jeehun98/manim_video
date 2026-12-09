"""Exact 60s conformal-mapping introduction; independently replaceable shots."""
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
A,B=np.pi/6,np.pi/3

def txt(s,x=0,y=0,size=28,color=INK):return text(s,x,y,size,color)
def eq(s,x=0,y=0,size=38,color=INK):return MathTex(s,font_size=size,color=color).move_to([x,y,0])
def pt(z,t=1,x=0,y=.15,scale=4.0):
 w=(1-t)*z+t*np.sin(z)
 # A common translation and isotropic scale for both source and image.
 return np.array([x+scale*(w.real-.95),y+scale*(w.imag-.52),0])
def curve(zs,t=1,x=0,y=.15,scale=4,color=INK,width=2):
 return VMobject(color=color,stroke_width=width).set_points_as_corners([pt(z,t,x,y,scale) for z in zs])
def edges(t=1,x=0,scale=4):
 return VGroup(curve(np.linspace(A,B,50)+0j,t,x,scale=scale,color=BLUE,width=4),curve(np.linspace(A,B,50)+1j,t,x,scale=scale,color=RED,width=4),curve(A+1j*np.linspace(0,1,70),t,x,scale=scale,color=DIM),curve(B+1j*np.linspace(0,1,70),t,x,scale=scale,color=DIM))
def region(t=1,x=0,scale=4):
 zs=np.r_[np.linspace(A,B,40)+0j,B+1j*np.linspace(0,1,60),np.linspace(B,A,40)+1j,A+1j*np.linspace(1,0,60)]
 return Polygon(*[pt(z,t,x,scale=scale) for z in zs],stroke_width=0,fill_color='#B7B9BC',fill_opacity=.07)
def mesh(t=1,x=0,scale=4,heat=True):
 g=VGroup()
 if heat:
  for k in range(72):
   lo,hi=k/72,(k+1)/72
   zs=np.r_[np.linspace(A,B,13)+lo*1j,np.linspace(B,A,13)+hi*1j]
   col=interpolate_color(ManimColor(BLUE),ManimColor(RED),(lo+hi)/2)
   g.add(Polygon(*[pt(z,t,x,scale=scale) for z in zs],fill_color=col,fill_opacity=.87,stroke_color=col,stroke_width=.45))
 for yy in np.linspace(0,1,9):g.add(curve(np.linspace(A,B,70)+1j*yy,t,x,scale=scale,color='#D5D9DF',width=1.1))
 for xx in np.linspace(A,B,7):g.add(curve(xx+1j*np.linspace(0,1,80),t,x,scale=scale,color='#B4C1D2',width=.9))
 return g

def background():
 return VGroup(*[Line([x,-2.8,0],[x,3.05,0],color='#252B32',stroke_width=.6) for x in np.arange(-7,7.1,.7)],*[Line([-7,y,0],[7,y,0],color='#252B32',stroke_width=.6) for y in np.arange(-2.8,3.1,.7)])
def walls(x=0,scale=4):
 g=VGroup()
 for xx in [A,B]:
  for yy in np.linspace(.12,.88,6):
   z=xx+1j*yy;p=pt(z,x=x,scale=scale);d=np.cos(z);v=np.array([d.real,d.imag,0]);v=v/np.linalg.norm(v)*.12
   g.add(Line(p-v,p+v,color=DIM,stroke_width=1.5))
 return g

def boundary_labels(x=0,scale=4):
 e=edges(x=x,scale=scale)
 low=pt((A+B)/2,x=x,scale=scale); high=pt((A+B)/2+1j,x=x,scale=scale)
 return VGroup(txt('0°C',low[0],low[1]-.33,26,BLUE),txt('100°C',high[0],high[1]+.35,26,RED),txt('단열',x-2.1,.15,25,DIM),txt('단열',x+2.35,.1,25,DIM))

class Intro(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot]
  self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 1',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
  words=self.row['text'].split();lines=[];line=''
  for w in words:
   if len(line)+len(w)+1>49:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  lines.append(line)
  cap=txt('\n'.join(lines),0,-3.65,26)
  assert cap.width<14.9 and cap.height<1.5,(cap.width,cap.height)
  self.audit.append(dict(sentence=self.shot+1,left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
  self.add(cap.set_z_index(100))
 def to(self,target):
  remaining=round((target-self.time)*30)
  assert remaining>=0,(self.shot,self.time,target)
  if remaining:self.wait(remaining/30)
 def construct(self):
  getattr(self,'s'+str(self.shot+1))()
  self.to(self.row['end']-self.row['start'])
  out=Path(os.getenv('CM_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.row['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
 def s1(self):
  g=background();r=region();e=edges();e.set_color(INK)
  self.play(FadeIn(g),run_time=.5)
  self.play(Create(e),run_time=1.7)
  self.play(FadeIn(r),FadeIn(eq(r'\Omega',0,.2,44)),run_time=.6)
 def s2(self):
  self.add(background(),region(),eq(r'\Omega',0,.2,44))
  neutral=edges().set_color(INK);self.add(neutral)
  e=edges();labs=boundary_labels()
  self.play(Create(e[0]),FadeIn(labs[0]),run_time=2)
  self.play(Create(e[1]),FadeIn(labs[1]),run_time=2)
  self.play(Create(walls()),neutral[2:].animate.set_color(DIM),run_time=2)
  self.play(FadeIn(labs[2:]),run_time=1)
 def s3(self):
  self.add(background(),region(),edges(),walls(),boundary_labels())
  clock=VGroup(Circle(radius=.22,color=DIM),Line(ORIGIN,UP*.16,color=DIM)).move_to([-3.2,1.5,0])
  self.play(FadeIn(clock),run_time=.4);self.play(Rotate(clock[1],-TAU,about_point=clock.get_center()),run_time=.9);self.play(FadeOut(clock),run_time=.3)
  dots=VGroup(*[Dot(pt(xx+1j*yy),radius=.045,color=DIM) for xx,yy in [(A+.1,.2),(A+.15,.4),(A+.25,.55),(A+.3,.75)]])
  self.play(LaggedStart(*[FadeIn(d) for d in dots],lag_ratio=.2),run_time=.8)
  p=dots[-1].get_center();self.play(Create(Circle(radius=.18,color=GOLD).move_to(p)),FadeIn(eq('T=?',2.8,1.25,36,GOLD)),run_time=.7)
 def s4(self):
  self.add(background(),region(x=-3.5,scale=3.5),edges(x=-3.5,scale=3.5),walls(x=-3.5,scale=3.5),txt('복잡한 경계',-3.5,-2.5,25,DIM))
  full=eq(r'\frac{\partial^2T}{\partial u^2}+\frac{\partial^2T}{\partial v^2}=0',3,1.7,36)
  self.play(Write(full),run_time=2)
  simple=eq(r'\Delta T=0',3,1.7,45)
  self.play(ReplacementTransform(full,simple),run_time=1)
  bc=VGroup(eq(r'T|_{\Gamma_0}=0',3,.55,32),eq(r'T|_{\Gamma_1}=100',3,-.3,32),eq(r'\left.\frac{\partial T}{\partial n}\right|_{\Gamma_{\rm side}}=0',3,-1.3,32))
  self.play(LaggedStart(*[FadeIn(m) for m in bc],lag_ratio=.3),run_time=2)
  t=ValueTracker(.15)
  def marker():
   z=A+1j*t.get_value();p=pt(z,x=-3.5,scale=3.5);d=np.cos(z);v=np.array([d.real,d.imag,0]);v/=np.linalg.norm(v)
   return VGroup(Dot(p,color=GOLD,radius=.05),Arrow(p,p-v*.65,buff=0,color=GOLD,stroke_width=2))
  m=always_redraw(marker);self.add(m);self.play(t.animate.set_value(.85),run_time=3);m.clear_updaters()
 def s5(self):
  self.add(background(),region(x=-3.7,scale=3.5),edges(x=-3.7,scale=3.5),eq('?',-3.7,0,46),txt('구하고자 하는 영역',-3.7,-2.5,25,DIM))
  rect=edges(0,x=3.7);self.play(Create(rect),run_time=1.5)
  heat=mesh(0,x=3.7);self.play(FadeIn(heat),run_time=2)
  self.play(Write(eq(r'T(x,y)=100y',3.7,2.8,35)),run_time=1)
  labels=VGroup(*[txt(f'{k}°C',5.3,pt((A+B)/2+1j*k/100,0,x=3.7)[1],23) for k in [0,25,50,75,100]])
  self.play(FadeIn(labels),FadeIn(txt('높이 1 · 양옆 단열',3.7,-2.5,24,DIM)),run_time=1)
  self.play(FadeIn(eq(r'\longrightarrow',0,.2,48,DIM)),run_time=.7)
 def s6(self):
  self.add(background())
  tracker=ValueTracker(0)
  target=edges().set_stroke(opacity=.25)
  self.add(target)
  moving=always_redraw(lambda:VGroup(mesh(tracker.get_value()),edges(tracker.get_value())))
  self.add(moving)
  markers=VGroup()
  for yy in [.2,.5,.8]:
   def make(yy=yy):
    p=pt(np.pi/4+1j*yy,tracker.get_value());return VGroup(Dot(p,radius=.065,color=INK),txt(f'{int(yy*100)}°C',p[0]+.52,p[1],24))
   markers.add(always_redraw(make))
  self.play(FadeIn(markers),run_time=1.5)
  self.to(3)
  self.play(tracker.animate.set_value(1),run_time=4,rate_func=smooth)
  moving.clear_updaters()
  for m in markers:m.clear_updaters()
  self.play(FadeOut(target),run_time=.5)
 def s7(self):
  self.add(background(),mesh(1,x=-3.6,scale=3.8),edges(x=-3.6,scale=3.8))
  z=np.pi/4+.5j;p=pt(z,x=-3.6,scale=3.8)
  self.play(Create(Circle(radius=.25,color=GOLD).move_to(p)),run_time=1.2)
  center=np.array([3.2,.4,0]);d=np.cos(z);v=np.array([d.real,d.imag,0]);v/=np.linalg.norm(v);u=np.array([-v[1],v[0],0])
  c=Circle(radius=1.7,color=DIM,stroke_width=1.3).move_to(center)
  self.play(Create(DashedLine(p,center+LEFT*1.7,color=DIM)),Create(c),run_time=1)
  lines=VGroup(Line(center-1.4*v,center+1.4*v,color=GOLD),Line(center-1.4*u,center+1.4*u,color=GOLD))
  self.play(Create(lines),run_time=1.1)
  angle=VMobject(color=GOLD,stroke_width=2).set_points_as_corners([center+.25*v,center+.25*(v+u),center+.25*u])
  self.play(Create(angle),FadeIn(txt('90°',4,1.3,30,GOLD)),run_time=.8)
  self.play(FadeIn(txt('국소적인 각도 보존',3.2,-1.7,26)),FadeIn(txt('등각사상',0,-2.55,29)),run_time=1)
 def s8(self):
  self.add(background())
  # Actual upper-half-plane samples under the Cayley transform.
  cayley=VGroup()
  for yy in [.12,.3,.6,1,2,4]:
   zs=np.linspace(-8,8,180)+1j*yy;ws=(zs-1j)/(zs+1j)
   cayley.add(VMobject(color=BLUE,stroke_width=1.1).set_points_as_corners([[1.35*w.real,.4+1.35*w.imag,0] for w in ws]))
  for xx in [-4,-2,-1,0,1,2,4]:
   zs=xx+1j*np.linspace(.01,12,180);ws=(zs-1j)/(zs+1j)
   cayley.add(VMobject(color=BLUE,stroke_width=1.1).set_points_as_corners([[1.35*w.real,.4+1.35*w.imag,0] for w in ws]))
  local=VGroup(Circle(radius=1.2,color=GOLD),Line(LEFT*1.2,RIGHT*1.2,color=BLUE),Line(DOWN*1.2,UP*1.2,color=BLUE)).move_to([-4.7,.4,0])
  self.play(FadeIn(local),FadeIn(txt('복소미분',-4.7,-1.55,25)),FadeIn(eq(r"f'(z)",-4.7,-2.15,31)),run_time=1)
  self.play(local.animate.rotate(.5).scale(.85),run_time=1.5)
  self.play(Create(cayley),FadeIn(txt('일차분수변환',0,-1.55,25)),FadeIn(eq(r'\frac{az+b}{cz+d}',0,-2.2,31)),run_time=2.5)
  trig=mesh(1,scale=2,heat=False).move_to([4.7,.4,0])
  self.play(Create(trig),FadeIn(txt('복소 삼각함수',4.7,-1.55,25)),FadeIn(eq(r'\sin z',4.7,-2.15,31)),run_time=2.5)
  title=txt('공간을 바꾸어 문제를 푸는 수학',0,2.75,35)
  self.play(FadeIn(title),run_time=1)
  self.to(11)
  removable=[m for m in self.mobjects if m.z_index<100]
  self.play(*[FadeOut(m) for m in removable],run_time=1)
  self.play(FadeIn(background()),run_time=1)

class Shot01(Intro):shot=0
class Shot02(Intro):shot=1
class Shot03(Intro):shot=2
class Shot04(Intro):shot=3
class Shot05(Intro):shot=4
class Shot06(Intro):shot=5
class Shot07(Intro):shot=6
class Shot08(Intro):shot=7

