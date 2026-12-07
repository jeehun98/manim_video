"""145-second Chapter 6: from signed coordinate products to function geometry."""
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
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('함수를 벡터로 바라보기',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 6',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(144.999999,self.offset+self.time)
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





def plane(x=0,y=.4,size=5,limit=5):
 a=Axes(x_range=[-limit,limit,1],y_range=[-limit,limit,1],x_length=size,y_length=size,tips=False,axis_config={'include_ticks':False,'color':MUTED,'stroke_width':1}).move_to([x,y,0])
 return a
def arrow(a,z,c=BLUE):
 return Arrow(a.c2p(0,0),a.c2p(float(np.real(z)),float(np.imag(z))),buff=0,color=c,stroke_width=3,max_tip_length_to_length_ratio=.15)
def phase(a,theta,radius=.65,c=GOLD):
 return Arc(radius=radius,start_angle=0,angle=theta if abs(theta)>.0001 else .0001,arc_center=a.c2p(0,0),color=c,stroke_width=2)
def ring(a,r,c=MUTED):
 return DashedVMobject(Circle(radius=np.linalg.norm(a.c2p(r,0)-a.c2p(0,0))).move_to(a.c2p(0,0)),num_dashes=45,color=c).set_stroke(opacity=.3,width=1)
def labels(a):
 o=a.c2p(0,0);return VGroup(eq(r'\mathrm{Re}',x=a.get_right()[0]+.25,y=o[1]-.2,size=22,color=MUTED),eq(r'\mathrm{Im}',x=o[0]+.3,y=a.get_top()[1]-.05,size=22,color=MUTED))
def signed_pair(positive=False):
 g=VGroup(Line([-5,0,0],[5,0,0],color=MUTED,stroke_width=1))
 for x,v,c in [(-2,1,BLUE),(2,1 if positive else -1,GREEN if positive else RED)]:
  g.add(Square(1.6,color=c,fill_color=c,fill_opacity=.25).move_to([x,.8*v,0]),eq('+1' if v>0 else '-1',x=x,y=.8*v,size=43,color=c))
 return g
def phasor_row(n,y,c):
 # Input x is horizontal; each complex plane has Re vertical and Im slanted.
 center=lambda x:np.array([-6+12*x/TAU,y,0])
 point=lambda x,t:center(x)+np.array([.22*np.sin(t),.48*np.cos(t),0])
 g=VGroup(Line([-6,y,0],[6,y,0],color=MUTED,stroke_width=1))
 for x in np.linspace(0,TAU,13):
  g.add(ParametricFunction(lambda t,x=x:point(x,t),t_range=[0,TAU,.12],color=MUTED,stroke_width=.6,stroke_opacity=.35),Line(center(x),point(x,n*x),color=c,stroke_width=1.6))
 g.add(ParametricFunction(lambda x:point(x,n*x),t_range=[0,TAU,.015],color=c,stroke_width=2.7))
 return g
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  self.show(eq(r'\langle u,v\rangle=\sum_{k=1}^{n}u_kv_k',y=1.2,size=48),eq(r'\mathbb R^n\longrightarrow\mathbb C^n',y=-.7,size=46,color=GOLD))
  self.to(8);self.clear_body(.4)
  aa=[plane(x=x,y=.25,size=3.2,limit=1.5) for x in [-3.5,3.5]]
  self.show(*aa,labels(aa[0]),labels(aa[1]),arrow(aa[0],1),arrow(aa[1],1j,GREEN),eq('1',x=-2.2,y=.55,size=30,color=BLUE),eq('i',x=3.8,y=1.5,size=30,color=GREEN),eq(r'v=\begin{pmatrix}1\\i\end{pmatrix}\in\mathbb C^2',y=2.8,size=40),txt('첫 번째 복소 좌표',x=-3.5,y=-1.9,size=27),txt('두 번째 복소 좌표',x=3.5,y=-1.9,size=27))
  self.to(14);self.clear_body(.4);g=signed_pair();self.show(g,eq(r'v^{\mathsf T}v=1^2+i^2=1-1=0',y=2.7,size=43,color=RED))
  self.to(21);self.show(eq(r'v\ne0,\qquad v^{\mathsf T}v=0',y=-2.15,size=42),txt('길이의 제곱으로 사용할 수 없습니다',y=-2.85,size=25,color=RED),duration=.4)
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  a=plane(x=-3,size=4.5);z=2*np.exp(1j*PI/3)
  self.show(a,labels(a),ring(a,2),arrow(a,z),phase(a,PI/3),eq(r'z=2e^{i\pi/3}=1+\sqrt3\,i',x=3.4,y=1.8,size=36,width=6),eq(r'|z|=2,\quad\arg z=60^\circ',x=3.4,y=.3,size=34,width=6))
  self.to(33);self.show(eq(r'(r_1e^{i\theta_1})(r_2e^{i\theta_2})=r_1r_2e^{i(\theta_1+\theta_2)}',y=-2.55,size=37))
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  a=plane(x=-2.8,size=4.6);t=ValueTracker(0);z=2*np.exp(1j*PI/3)
  moving=arrow(a,z,PURPLE)
  self.show(a,labels(a),ring(a,2),ring(a,4),arrow(a,z),moving,eq(r'z=2e^{i60^\circ}',x=3.5,y=2.2,size=40,color=BLUE))
  moving.add_updater(lambda m:m.become(arrow(a,(2+2*t.get_value())*np.exp(1j*(1+t.get_value())*PI/3),PURPLE)))
  self.play(t.animate.set_value(1),run_time=4,rate_func=smooth);moving.clear_updaters()
  self.show(phase(a,2*PI/3,.9),eq(r'z^2=4e^{i120^\circ}',x=3.5,y=.8,size=40,color=PURPLE),eq(r'z^2=r^2e^{2i\theta}',y=-2.2,size=42))
  self.to(45);self.show(txt('長さ'.replace('長さ','길이')+'에 필요한 것은 크기 정보',y=-2.8,size=27,color=GOLD),duration=.4)
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  a=plane(x=-2.8,size=4.6);theta=PI/3;z=2*np.exp(1j*theta);angle=ValueTracker(theta)
  reflected=arrow(a,z,GREEN)
  self.show(a,labels(a),arrow(a,z),reflected,eq(r'z=2e^{i60^\circ}',x=3.5,y=2.1,size=38,color=BLUE))
  reflected.add_updater(lambda m:m.become(arrow(a,2*np.exp(1j*angle.get_value()),GREEN)))
  self.play(angle.animate.set_value(-theta),run_time=2);reflected.clear_updaters()
  self.show(phase(a,theta),phase(a,-theta,.8,GREEN),eq(r'\overline z=2e^{-i60^\circ}',x=3.5,y=.8,size=38,color=GREEN))
  self.to(55)
  self.play(FadeOut(reflected),run_time=.3)
  r=ValueTracker(2);ang=ValueTracker(theta);result=arrow(a,z,PURPLE);self.add(result)
  result.add_updater(lambda m:m.become(arrow(a,r.get_value()*np.exp(1j*ang.get_value()),PURPLE)))
  self.play(r.animate.set_value(4),run_time=1.5)
  self.play(ang.animate.set_value(0),run_time=2);result.clear_updaters()
  self.show(eq(r'\overline z\,z=re^{-i\theta}\,re^{i\theta}=r^2=4',y=-2.4,size=39,color=GOLD),eq(r'+\theta-\theta=0',x=3.5,y=-.8,size=35))
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  self.show(eq(r'\langle u,v\rangle=\sum_{k=1}^{n}\overline{u_k}\,v_k',y=1.3,size=51,color=GOLD),txt('첫 번째 벡터의 좌표에 복소켤레',y=-.3,size=32,color=GREEN));self.to(68)
  self.show(eq(r'u=(u_1,\ldots,u_n)\ \longrightarrow\ \overline u=(\overline{u_1},\ldots,\overline{u_n})',y=-1.65,size=35));self.to(75);self.clear_body(.4)
  old=signed_pair();self.add(old);self.play(Transform(old,signed_pair(True)),run_time=1.5)
  self.show(eq(r'v=\begin{pmatrix}1\\i\end{pmatrix},\quad\langle v,v\rangle=\overline1\cdot1+\overline i\cdot i=1+(-i)i=2',y=2.65,size=37))
  self.to(81);self.show(eq(r'\|v\|^2=\sum_k|v_k|^2=2,\qquad\|v\|=\sqrt2',y=-2.4,size=40,color=GOLD),duration=.5)
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  a=plane(x=-3.6,size=3.8,limit=3.6);b=plane(x=3.6,size=3.8,limit=3.6)
  th=ValueTracker(PI/3);wh=2*PI/3
  inputs=VGroup(arrow(a,2*np.exp(1j*th.get_value()),BLUE),arrow(a,1.5*np.exp(1j*wh),GREEN));out=arrow(b,3*np.exp(1j*(wh-th.get_value())),PURPLE)
  pa=phase(a,PI/3);pb=phase(b,PI/3)
  top=eq(r'z=2e^{i60^\circ},\quad w=\tfrac32e^{i120^\circ}',y=2.9,size=35)
  formula=eq(r'\overline zw=3e^{i(120^\circ-60^\circ)}=3e^{i60^\circ}',y=-2.2,size=37,color=PURPLE)
  self.show(a,b,labels(a),labels(b),inputs,out,pa,pb,top,formula)
  self.to(91)
  # Rotate the reference z; all phase labels and arcs track its relative phase.
  self.play(Transform(top,eq(r'z=2e^{i\theta_z},\quad w=\tfrac32e^{i120^\circ}',y=2.9,size=35)),Transform(formula,eq(r'\overline zw=3e^{i(120^\circ-\theta_z)}',y=-2.2,size=37,color=PURPLE)),run_time=.4)
  pa.add_updater(lambda m:m.become(phase(a,th.get_value())))
  pb.add_updater(lambda m:m.become(phase(b,wh-th.get_value())))
  inputs.add_updater(lambda m:m.become(VGroup(arrow(a,2*np.exp(1j*th.get_value()),BLUE),arrow(a,1.5*np.exp(1j*wh),GREEN))))
  out.add_updater(lambda m:m.become(arrow(b,3*np.exp(1j*(wh-th.get_value())),PURPLE)))
  self.play(th.animate.set_value(PI),run_time=3);self.play(th.animate.set_value(PI/3),run_time=2)
  inputs.clear_updaters();out.clear_updaters();pa.clear_updaters();pb.clear_updaters()
  self.to(99);self.clear_body(.4)
  self.show(plane(size=3.6,limit=2.2),eq(r'c_k=\langle e_k,v\rangle=r_ke^{i\phi_k}',y=2.8,size=44),txt('複素'.replace('複素','복소')+' 계수 = 크기 + 위상',y=-2.35,size=32,color=PURPLE))
  ap=self.mobjects[3];self.show(arrow(ap,1.4*np.exp(1j*PI/3),PURPLE),phase(ap,PI/3),duration=.4)
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  a=plane(size=4.1,limit=3.5)
  z=3*np.exp(1j*PI/3);up=arrow(a,z,BLUE);down=arrow(a,np.conj(z),GREEN)
  self.show(a,labels(a),up,eq(r'\overline zw=3e^{i60^\circ}',x=-4.5,y=2.7,size=33,color=BLUE))
  self.play(TransformFromCopy(up,down),run_time=1)
  self.show(DashedLine(a.c2p(z.real,z.imag),a.c2p(z.real,-z.imag),color=GOLD),eq(r'\overline wz=3e^{-i60^\circ}',x=4.5,y=2.7,size=33,color=GREEN),eq(r'\langle u,v\rangle=\overline{\langle v,u\rangle}',y=-2.15,size=43,color=GOLD),txt('켤레대칭성',y=-2.85,size=25))
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  groups=VGroup(phasor_row(1,1.9,BLUE),phasor_row(2,.25,GREEN),phasor_row(1,-1.4,PURPLE))
  self.show(groups,eq(r'f(x)=e^{ix}',x=-4.5,y=2.8,size=27,color=BLUE),eq(r'g(x)=e^{2ix}',x=-4.5,y=1.1,size=27,color=GREEN),eq(r'\overline f(x)g(x)=e^{ix}',x=-4.5,y=-.65,size=27,color=PURPLE),txt('각 입력의 복소평면을 투영한 모식도',y=-2.7,size=25,color=MUTED))
  self.to(115);self.clear_body(.3)
  arrows=VGroup();point=np.array([-3.2,-.5,0]);scale=.6
  for k in range(12):
   delta=scale*np.exp(1j*TAU*(k+.5)/12);end=point+np.array([delta.real,delta.imag,0])
   arrows.add(Arrow(point,end,buff=0,color=PURPLE,stroke_width=2,max_tip_length_to_length_ratio=.25));point=end
  self.show(arrows,eq(r'\langle f,g\rangle=\int_0^{2\pi}\overline{f(x)}g(x)\,dx=\int_0^{2\pi}e^{ix}dx=0',y=-1.9,size=36),txt('복소수의 합은 벡터 합으로 상쇄',y=2.7,size=28,color=MUTED),duration=.5)
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  self.show(eq(r'u=\begin{pmatrix}u_1\\u_2\\u_3\end{pmatrix}',x=-4.5,y=1.1,size=43,color=BLUE),eq(r'\overline u=\begin{pmatrix}\overline{u_1}\\\overline{u_2}\\\overline{u_3}\end{pmatrix}',x=0,y=1.1,size=43,color=GREEN),eq(r'u^\dagger=(\overline{u_1}\ \overline{u_2}\ \overline{u_3})',x=4.6,y=1.1,size=35,color=GREEN,width=5),eq(r'\langle u,v\rangle=u^\dagger v=\sum_k\overline{u_k}v_k',y=-1.8,size=41))
  self.to(128);self.clear_body(.4)
  self.show(eq(r'v=\begin{pmatrix}v_1\\v_2\\v_3\end{pmatrix}\quad\longleftrightarrow\quad|v\rangle',x=-3.8,y=1.5,size=40,color=BLUE,width=6.5),eq(r'u^\dagger\quad\longleftrightarrow\quad\langle u|',x=3.8,y=1.5,size=42,color=GREEN,width=6.5),txt('켓  Ket',x=-3.8,y=-.2,size=31,color=BLUE),txt('브라  Bra',x=3.8,y=-.2,size=31,color=GREEN))
  self.to(133);self.show(txt('디랙 표기법',y=-1.5,size=36,color=GOLD),duration=.4)
  self.to(135);self.clear_body(.4)
  self.show(eq(r'\sum_k\overline{u_k}v_k=u^\dagger v=\langle u|v\rangle',y=.6,size=53),txt('표기는 달라도 동일한 복소 내적',y=-1,size=31,color=MUTED))
  self.to(141);self.clear_body(.3)
  self.show(eq(r'\begin{pmatrix}\alpha\\\beta\end{pmatrix}\longleftrightarrow|\psi\rangle=\alpha|0\rangle+\beta|1\rangle',y=.7,size=49),eq(r'|\alpha|^2+|\beta|^2=1',y=-1.2,size=38,color=GOLD),txt('정규화한 복소 벡터와 양자 상태',y=2.6,size=30),duration=.5)
