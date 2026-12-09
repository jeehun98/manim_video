"""98-second geometry chapter; independently replaceable shots."""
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

class GeometryScene(Scene):
 shot=0
 def setup(self):
  self.row=DATA['scenes'][self.shot];self.offset=self.row['start'];self.idx=-1;self.audit=[]
  self.add(txt('CONFORMAL MAPPING  /  CHAPTER 1',0,4.12,16,DIM),txt(self.row['title'],0,3.55,29))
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
  # Match the pale orthogonal grid left by the introduction.
  bg=VGroup(*[Line([x,-2.8,0],[x,3.05,0],color='#252B32',stroke_width=.6) for x in np.arange(-7,7.1,.7)],*[Line([-7,y,0],[7,y,0],color='#252B32',stroke_width=.6) for y in np.arange(-2.8,3.1,.7)])
  self.add(bg);g=grid();self.play(FadeOut(bg),FadeIn(g),run_time=1.5);self.to(4)
  zs=[-1-.7j,-.7+.7j,0j,.7-.7j,1+.7j];dots=VGroup(*[Dot(pp(z),radius=.06,color=GOLD) for z in zs])
  arrows=VGroup(*[Arrow(pp(z),pp(z+.45+.2j),buff=.08,color=GOLD,stroke_width=1.4) for z in zs])
  self.play(FadeIn(dots),run_time=1);self.play(Create(arrows),FadeIn(eq(r'(x,y)\longmapsto F(x,y)',0,-2.5,34)),run_time=1.5)
  self.play(Transform(g,grid(affine(shift=.45+.2j))),dots.animate.shift(pp(.45+.2j)-pp(0j)),run_time=2.5)
  self.play(FadeOut(arrows),run_time=.5)
 def s2(self):
  shift=ValueTracker(.45);rot=ValueTracker(0)
  moving=always_redraw(lambda:body(affine(theta=rot.get_value(),shift=shift.get_value()+.2j)))
  self.add(grid().set_stroke(opacity=.18),moving)
  self.play(shift.animate.set_value(.8),run_time=1.8);self.play(rot.animate.set_value(PI/6),run_time=2.2)
  self.play(FadeIn(txt('거리  2 → 2',-3.8,-2.25,27,TEAL)),FadeIn(txt('각도  45° → 45°',3.4,-2.25,27,TEAL)),run_time=1)
  measure=always_redraw(lambda:VGroup(path(np.array([-1-.8j,1-.8j]),affine(theta=rot.get_value(),shift=shift.get_value()+.2j),color=INK,width=2)))
  self.add(measure);self.to(8)
  self.play(FadeIn(txt('등거리 변환 · Isometry',0,2.8,31)),run_time=1)
  self.play(rot.animate.set_value(0),shift.animate.set_value(0),run_time=1.5)
  moving.clear_updaters();measure.clear_updaters()
 def s3(self):
  s=ValueTracker(1)
  moving=always_redraw(lambda:body(affine(s.get_value(),s.get_value())))
  self.add(body().set_stroke(opacity=.15),moving)
  self.play(FadeIn(Dot(pp(0j),radius=.06,color=GOLD)),run_time=.5);self.to(2)
  self.play(s.animate.set_value(1.5),run_time=2)
  self.play(FadeIn(eq(r'\frac{2}{1}=\frac{3}{1.5}=2',-3.8,-2.65,31)),FadeIn(txt('45° → 45°',3.7,-2.65,28,TEAL)),run_time=1)
  self.to(8);self.play(FadeIn(txt('닮음 변환 · Similarity',0,2.95,29)),run_time=.8)
  self.play(FadeIn(eq(r'F(x,y)=(1.5x,1.5y)',0,-1.85,29)),run_time=.8);moving.clear_updaters()
 def s4(self):
  sx,sy=ValueTracker(1.5),ValueTracker(1.5)
  moving=always_redraw(lambda:body(affine(sx.get_value(),sy.get_value())))
  self.add(body().set_stroke(opacity=.2),moving)
  self.play(sx.animate.set_value(2),sy.animate.set_value(1),run_time=3)
  self.play(FadeIn(txt('정사각형 → 직사각형',-3.8,2.8,26)),FadeIn(txt('원 → 타원',3.8,2.8,26)),run_time=1)
  self.to(6)
  # Repeat just the two directions against their faint original references.
  angle=ValueTracker(45)
  arc=always_redraw(lambda:Arc(radius=.5,start_angle=0,angle=np.arctan2(sy.get_value(),sx.get_value()),color=GOLD).shift(pp(0j)))
  self.add(arc)
  self.play(FadeIn(eq(r'(1,0)\to(2,0)',-4.5,.7,28,BLUE)),FadeIn(eq(r'(1,1)\to(2,1)',-4.5,-.1,28,GOLD)),run_time=1)
  self.play(FadeIn(txt('45° → 26.57°',4.6,.4,31,ORANGE)),run_time=1)
  self.play(FadeIn(eq(r'\theta=\tan^{-1}(1/2)',4.6,-.5,28,ORANGE)),run_time=1)
  self.play(FadeIn(txt('가로 ×2 · 세로 ×1',0,-2.5,28)),run_time=1)
  self.to(13);moving.clear_updaters();arc.clear_updaters()
 def s5(self):
  v=ValueTracker(2);g=always_redraw(lambda:body(affine(v.get_value(),1)))
  self.add(g);q=txt('각도 보존?',4.5,.4,36,GOLD)
  self.play(FadeIn(q),run_time=1);self.to(2)
  self.play(v.animate.set_value(1),run_time=2)
  self.play(FadeOut(q),FadeIn(txt('전체 형태는 달라도, 각 점의 각도는 그대로',0,-2.5,27,TEAL)),run_time=1);g.clear_updaters()
 def s6(self):
  self.add(grid());t=ValueTracker(0);pts=[-.9-.65j,0j,.9+.65j]
  local=VGroup(*[glyph(center=z,r=.23) for z in pts]);self.play(FadeIn(local),run_time=2)
  self.to(4)
  def linear():
   g=VGroup()
   for z in pts:
    d=np.exp(.4*t.get_value()*z)
    g.add(glyph(lambda w,z=z,d=d:z+d*(w-z),center=z,r=.23))
   return g
  self.remove(local);local=always_redraw(linear);self.add(local)
  self.play(t.animate.set_value(1),run_time=5)
  self.play(FadeIn(txt('같은 지점에서는 모든 방향의 확대율이 동일',0,-2.2,27,TEAL)),FadeIn(txt('국소 선형변환 · 개념도',0,-2.7,22,DIM)),run_time=1);local.clear_updaters()
 def s7(self):
  t=ValueTracker(0)
  g=always_redraw(lambda:conformal(t.get_value()))
  self.add(grid(scale=1.35,domain=1.2).set_stroke(opacity=.2),g)
  self.play(t.animate.set_value(1),run_time=7,rate_func=smooth)
  line=path(1.2+1j*np.linspace(-1.2,1.2,100),lambda z:fm(z),scale=1.35,color=BLUE,width=3)
  self.play(Create(line),run_time=1)
  self.play(FadeIn(txt('국소 확대율',-4.5,1.8,26,DIM)),FadeIn(txt('0.70배',-4.5,.8,30,TEAL)),FadeIn(txt('1.00배',-4.5,0,30,TEAL)),FadeIn(txt('1.43배',-4.5,-.8,30,TEAL)),run_time=1)
  self.to(11);g.clear_updaters()
 def s8(self):
  eps=ValueTracker(1);z0=.5+.7j
  def zoom():
   e=eps.get_value();fn=lambda h:(fm(z0+e*h)-fm(z0))/e
   g=VGroup()
   for k in [-.8,-.4,0,.4,.8]:
    hs=np.linspace(-.9,.9,90)
    g.add(path(hs+1j*k,x=-3.5,scale=1.6,color='#454E59'),path(k+1j*hs,x=-3.5,scale=1.6,color='#454E59'))
    g.add(path(hs+1j*k,fn,x=3.5,scale=1.6,color='#454E59'),path(k+1j*hs,fn,x=3.5,scale=1.6,color='#454E59'))
   circle=.65*np.exp(1j*np.linspace(0,TAU,100))
   g.add(path(circle,x=-3.5,scale=1.6,color=TEAL,width=2.3),path(circle,fn,x=3.5,scale=1.6,color=TEAL,width=2.3))
   for hs,col in [(np.linspace(-.9,.9,90)+0j,BLUE),(np.linspace(-.65,.65,90)*(1+1j),GOLD)]:
    g.add(path(hs,x=-3.5,scale=1.6,color=col,width=3),path(hs,fn,x=3.5,scale=1.6,color=col,width=3))
   g.add(Dot(pp(0,x=-3.5),radius=.05,color=INK),Dot(pp(0,x=3.5),radius=.05,color=INK))
   return g
  moving=always_redraw(zoom);self.add(moving,eq(r'\longrightarrow',0,.1,40))
  self.add(txt('변환 전',-3.5,-2.1,26),txt('변환 후',3.5,-2.1,26))
  self.play(eps.animate.set_value(.025),run_time=8,rate_func=smooth)
  self.play(FadeIn(txt('45° → 45°',0,2.8,30,TEAL)),FadeIn(txt('관찰 범위 축소 · 화면 크기 유지',0,-2.7,24,DIM)),run_time=1)
  self.to(11);moving.clear_updaters()
 def s9(self):
  g=conformal();self.add(g)
  rights=VGroup()
  for z in [-.9-.65j,0j,.9+.65j]:
   d=np.exp(.4*z);p=pp(fm(z),scale=1.35);u=np.array([d.real,d.imag,0]);u=u/np.linalg.norm(u)*.14;v=np.array([-u[1],u[0],0])
   rights.add(VMobject(color=GOLD,stroke_width=2).set_points_as_corners([p+u,p+u+v,p+v]))
  self.play(Create(rights),FadeIn(txt('등각사상 · Conformal Mapping',0,-2.6,31)),run_time=1)
 def s10(self):
  left=glyph(center=0,r=.8,x=-3.5,scale=1.5)
  d=1.4*np.exp(.5j);right=glyph(lambda z:d*z,center=0,r=.8,x=3.5,scale=1.5)
  extras=VGroup(eq(r'\longrightarrow',0,.3,42),txt('?',0,1.3,36,GOLD),txt('원래의 국소 공간',-3.5,-2.2,26),txt('회전과 균일한 확대',3.5,-2.2,26))
  self.add(left,right,extras)
  self.to(3)
  self.play(*[FadeOut(m) for m in [left,right,extras]],run_time=.5)
  axes=VGroup(Line([-2.8,0,0],[2.8,0,0],color=DIM),Line([0,-2.4,0],[0,2.6,0],color=DIM),txt('Re',3,0,23,DIM),txt('Im',0,2.85,23,DIM))
  self.play(FadeIn(axes),GrowArrow(Arrow(ORIGIN,[1.55,1.1,0],buff=0,color=BLUE)),run_time=1)

class Shot01(GeometryScene):shot=0
class Shot02(GeometryScene):shot=1
class Shot03(GeometryScene):shot=2
class Shot04(GeometryScene):shot=3
class Shot05(GeometryScene):shot=4
class Shot06(GeometryScene):shot=5
class Shot07(GeometryScene):shot=6
class Shot08(GeometryScene):shot=7
class Shot09(GeometryScene):shot=8
class Shot10(GeometryScene):shot=9
