"""Final chapter: quotient points, continuous 3D gluing, and complex structures."""

import json,os

from pathlib import Path

import numpy as np

from manim import *

from longforms.prime_geometry_00_01.scene import txt,eq,torus,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED

from longforms.prime_geometry_00.scene import Intro,initial_line

from longforms.prime_geometry_01_v2.scene import term

from longforms.prime_geometry_05_v2.scene import lattice,domain,loc,S

HERE=Path(__file__).resolve().parent;DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

ASSET=HERE.parents[1]/'media'/'prime_geometry_07_v2_assets'/os.environ.get('PRIME_ASSET','default');ASSET.mkdir(parents=True,exist_ok=True)

config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts');config.frame_width=16;config.frame_height=9;config.background_color=BG

U=np.array([1.1,0,0]);V=np.array([.45,.75,0]);ORIGIN=-(U+V)/2+np.array([-3,.3,0])



def xy(s,t):return ORIGIN+s*U+t*V



def cell(a=0,b=0,col='#475569',opacity=.045):

 o=xy(a,b)

 return Polygon(o,o+U,o+U+V,o+V,color=col,stroke_width=1,fill_color=col,fill_opacity=opacity)



def tiles(n=2):return VGroup(*[cell(a,b) for a in range(-n,n+1) for b in range(-n,n+1)])



def points(s=.3,t=.4,n=2,col=GOLD):return VGroup(*[Dot(xy(a+s,b+t),radius=.05,color=col) for a in range(-n,n+1) for b in range(-n,n+1)])



def edges(o=np.array([-4.8,-1.35,0]),u=np.array([2.7,0,0]),v=np.array([1.1,3,0])):

 return VGroup(Polygon(o,o+u,o+u+v,o+v,stroke_width=0,fill_color=PURPLE,fill_opacity=.1),Line(o,o+u,color=GOLD,stroke_width=3),Line(o+v,o+u+v,color=GOLD,stroke_width=3),Line(o,o+v,color=PURPLE,stroke_width=3),Line(o+u,o+u+v,color=PURPLE,stroke_width=3))



def mini_torus(x=0,y=.2,s=1,col=MINT):return torus(x,y,s).set_color(col)



# Both deformation stages use exactly the same (s,t) material coordinates.

# The plane's vertical sides (purple) meet first; its horizontal sides (gold) meet second.

RMIN=.62;AXIS=8.4



def roll(s,t,p):

 if p<1e-7:return np.array([TAU*RMIN*(s-.5)+1.2*(t-.5),AXIS*(t-.5),0.])

 a=TAU*p*(s-.5);r=RMIN/p

 return np.array([r*np.sin(a)+1.2*(1-p)*(t-.5),AXIS*(t-.5),r*(np.sinc(p)-np.cos(a))])



def bend(s,t,p):

 a=TAU*(s-.5)

 if p<1e-7:q=np.array([RMIN*np.sin(a),AXIS*(t-.5),-RMIN*np.cos(a)])

 else:

  f=TAU*p*(t-.5);r=AXIS/(TAU*p)

  q=np.array([RMIN*np.sin(a),(r+RMIN*np.cos(a))*np.sin(f),r*(np.sinc(p)-np.cos(f))-RMIN*np.cos(a)*np.cos(f)])

 # Turn the completed ring into a familiar horizontal orientation without changing the gluing.

 a=p*PI/2;c=np.cos(a);ss=np.sin(a)

 return np.array([c*q[0]+ss*q[2],q[1],-ss*q[0]+c*q[2]])



def project(q,turn=0,x=-1.8,y=.25,scale=.7):

 c=np.cos(turn);s=np.sin(turn);X=c*q[0]-s*q[1];Y=s*q[0]+c*q[1];Z=q[2]

 return np.array([x+scale*(.8384436*X+.5449884*Y),y+scale*(-.2997436*X+.4611440*Y-.8351647*Z),0])



def surface(stage,p,turn=0,x=-1.8,y=.25,scale=.7):

 fn=roll if stage==0 else bend

 def pt(s,t):return project(fn(s,t,p),turn,x,y,scale)

 g=VGroup()

 # Faint depth-shaded surface patches plus visible material coordinate lines.

 faces=[]

 for a in range(16):

  for b in range(8):

   st=[(a/16,b/8),((a+1)/16,b/8),((a+1)/16,(b+1)/8),(a/16,(b+1)/8)]

   qq=[fn(s,t,p) for s,t in st];depth=sum(z[2] for z in qq)/4

   faces.append((depth,Polygon(*[project(z,turn,x,y,scale) for z in qq],stroke_width=0,fill_color=PURPLE,fill_opacity=.10)))

 for _,f in sorted(faces,key=lambda z:z[0]):g.add(f)

 for t in np.linspace(0,1,9):g.add(VMobject(color='#60758F',stroke_width=.8).set_points_as_corners([pt(s,t) for s in np.linspace(0,1,49)]))

 for s in np.linspace(0,1,17):g.add(VMobject(color='#60758F',stroke_width=.8).set_points_as_corners([pt(s,t) for t in np.linspace(0,1,49)]))

 for t in [0,1]:g.add(VMobject(color=GOLD,stroke_width=3).set_points_as_corners([pt(s,t) for s in np.linspace(0,1,65)]))

 for s in [0,1]:g.add(VMobject(color=PURPLE,stroke_width=3).set_points_as_corners([pt(s,t) for t in np.linspace(0,1,65)]))

 return g



def normalized(tau,x=-3.6,y=-.7,scale=1,col=MINT,grid=False):

 u=np.array([scale,0,0]);v=np.array([scale*tau.real,scale*tau.imag,0]);o=np.array([x,y,0]);g=VGroup()

 if grid:

  for a in np.linspace(0,1,6):g.add(Line(o+a*u,o+a*u+v,color=col,stroke_width=.7),Line(o+a*v,o+a*v+u,color=col,stroke_width=.7))

 g.add(Polygon(o,o+u,o+u+v,o+v,color=col,fill_color=col,fill_opacity=.1,stroke_width=1.5),Line(o,o+u,color=GOLD,stroke_width=3),Line(o,o+v,color=col,stroke_width=3),Dot(o+v,color=col,radius=.065))

 return g



def norm_picture(alpha):

 u=(2+1j)*alpha;v=(.4+3j)*alpha;x=-3.8;y=-.4;s=.57

 return VGroup(lattice(u,v,x,y,s,MUTED,w=2.8,h=2,axes=False),domain(u,v,x,y,s,MINT),Dot(loc(u,x,y,s),color=BLUE,radius=.06),Dot(loc(v,x,y,s),color=MINT,radius=.06))



class Chapter(Intro):

 def construct(self):

  shot=DATA['scenes'][self.index-1];self.target_end=shot['end']-shot['start']

  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('07 · 복소 원환면',4.65,4.05,21,MINT,width=6.2),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(shot['title'],0,3.17,30),Line([-7.3,-3.28,0],[7.3,-3.28,0],color='#36465A',stroke_width=1))

  terms=[('격자와 기본 영역','Lattices and Fundamental Domains'),('격자 평행이동','Translation by Lattice Vectors'),('점들의 동치류와 몫공간','Equivalence Classes and the Quotient Space'),('경계의 동일시','Identifying Opposite Edges'),('평면에서 원통으로','From a Plane to a Cylinder'),('복소 원환면','Complex Torus'),('같은 위상적 형태, 남아 있는 격자 정보','Same Topological Shape, Retained Lattice Information'),('격자의 정규화','Normalizing a Complex Lattice'),('같은 복소구조의 서로 다른 표현','Different Parameters for the Same Complex Structure'),('복소구조와 산술적 분류','Complex Structures and Arithmetic Classes'),('연산 대상의 확장','Expanding the Objects of Arithmetic'),('산술적 분류에서 공간의 분류로','From Arithmetic Classes to Complex Spaces'),('대수적 정수론','Algebraic Number Theory')]

  self.add(term(*terms[self.index-1]));self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())

  self.playpart();self.at(self.target_end)

  (ASSET/'audit.json').write_text(json.dumps(dict(scene=self.index,frames_checked=self.audit_frames,caption_width=0,caption_height=0,duration=self.time,caption_mode='separate SRT; equation-led')),encoding='utf-8')

 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)

 def body(self):return VGroup(*[m for m in self.mobjects if isinstance(m,VMobject) and id(m) not in self.fixed_ids])

 def playpart(self):

  i=self.index

  if i==1:

   first=VGroup(lattice(1,S,-3.6,.3,.35,BLUE),domain(1,S,-3.6,.3,.35,BLUE),lattice(2,1+S,3.6,.3,.35,MINT),domain(2,1+S,3.6,.3,.35,MINT),eq(r'[R]',-3.6,-2.3,34,color=BLUE,width=6),eq(r'[I]',3.6,-2.3,34,color=MINT,width=6));self.show(first,rt=.8)

   self.at(7);bg=tiles();c=cell(col=GOLD,opacity=.16);self.cross(first,VGroup(bg,c),1)

   self.show(eq(r'\Lambda=\mathbb Zu+\mathbb Zv',4,1.8,34,width=5.4),rt=.7)

   self.at(10);self.show(Arrow(xy(0,0),xy(1,0),buff=0,color=BLUE),Arrow(xy(0,0),xy(0,1),buff=0,color=MINT),eq(r'u,\ v',4,.5,43,color=MINT,width=5),rt=.8)

   self.at(14);self.show(eq(r'P=\{su+tv:0\leq s,t<1\}',4,-1,30,color=GOLD,width=5.4),rt=.8)

   self.at(17);field=tiles().set_stroke(PURPLE,opacity=.7).set_fill(PURPLE,opacity=.06);self.play(LaggedStart(*[TransformFromCopy(c,q) for q in field],lag_ratio=.025),run_time=1.2);self.show(txt('정수배: 격자 · 실수배: 영역 내부',y=-2.85,size=24,color=MUTED,width=13),rt=.6)

  elif i==2:

   self.add(tiles(),cell(col=PURPLE,opacity=.15));z=Dot(xy(.3,.4),color=GOLD,radius=.065);self.show(z,eq(r'z',4,1.8,48,color=GOLD,width=5),rt=.6)

   self.at(2);z1=z.copy();self.add(z1);self.play(z1.animate.move_to(xy(1.3,.4)),run_time=1.5);self.show(eq(r'z+u',4,.6,39,color=GOLD,width=5),rt=.5)

   self.at(5);z2=z.copy();self.add(z2);self.play(z2.animate.move_to(xy(1.3,1.4)),run_time=1.6);self.show(eq(r'z+u+v',4,-.6,37,color=GOLD,width=5),rt=.5)

   self.at(8);self.show(points(),eq(r'z+mu+nv',y=-2.8,size=36,color=GOLD,width=13),rt=1)

  elif i==3:

   bg=tiles();groups=VGroup(points(.3,.4,col=GOLD),points(.72,.65,col=BLUE),points(.55,.2,col=MINT));self.add(bg,groups)

   self.show(eq(r'z\sim w\iff z-w\in\Lambda',4,1.5,35,width=5.5),eq(r'[z]=z+\Lambda',4,.05,39,color=GOLD,width=5.5),rt=.7)

   self.at(2)

   targets=[xy(.3,.4),xy(.72,.65),xy(.55,.2)]

   self.play(*[dot.animate.move_to(targets[j]) for j,g in enumerate(groups) for dot in g],run_time=3)

   self.at(6);self.play(bg.animate.set_opacity(.08),run_time=1);central=cell(col=PURPLE,opacity=.18);self.show(central,rt=.5)

   self.play(FadeOut(bg),VGroup(central,groups).animate.scale(2.6,about_point=xy(.5,.5)),run_time=1)

   self.show(eq(r'\mathbb C/\Lambda=\{z+\Lambda:z\in\mathbb C\}',y=-2.25,size=35,color=MINT,width=13),txt('유계인 기본 영역에도 무한히 많은 점이 있다',y=-2.9,size=22,color=MUTED,width=13),rt=.7)

  elif i==4:

   self.add(edges());o=np.array([-4.8,-1.35,0]);u=np.array([2.7,0,0]);v=np.array([1.1,3,0]);t=ValueTracker(.22)

   pair=always_redraw(lambda:VGroup(Dot(o+t.get_value()*u,color=GOLD,radius=.075),Dot(o+v+t.get_value()*u,color=GOLD,radius=.075),DashedLine(o+t.get_value()*u,o+v+t.get_value()*u,color=GOLD,stroke_width=1)))

   self.add(pair);self.show(eq(r'su\sim su+v',3.6,1.65,42,color=GOLD,width=6.5),rt=.5);self.play(t.animate.set_value(.8),run_time=2)

   self.at(3);pair2=always_redraw(lambda:VGroup(Dot(o+t.get_value()*v,color=PURPLE,radius=.075),Dot(o+u+t.get_value()*v,color=PURPLE,radius=.075),DashedLine(o+t.get_value()*v,o+u+t.get_value()*v,color=PURPLE,stroke_width=1)));self.add(pair2)

   self.show(eq(r'tv\sim tv+u',3.6,.1,42,color=PURPLE,width=6.5),rt=.5);self.play(t.animate.set_value(.4),run_time=2)

   self.at(6);pair.clear_updaters();pair2.clear_updaters();self.show(*[Dot(q,color=INK,radius=.06) for q in [o,o+u,o+v,o+u+v]],eq(r'0\sim u\sim v\sim u+v',y=-2.65,size=35,width=13),rt=.7)

  elif i==5:

   p=ValueTracker(0);g=always_redraw(lambda:surface(0,p.get_value()));self.add(g)

   self.show(txt('첫 번째 경계 연결',4.5,1.4,28,PURPLE,width=4.5),eq(r's=0\sim s=1',4.5,.1,30,color=PURPLE,width=4.5),txt('위상적 접합 모형',4.5,-1.4,22,MUTED,width=4.5),rt=.4)

   self.play(p.animate.set_value(1),run_time=3);g.clear_updaters()

  elif i==6:

   p=ValueTracker(0);turn=ValueTracker(0);g=always_redraw(lambda:surface(1,p.get_value(),turn.get_value(),scale=.7+.55*p.get_value()));self.add(g)

   self.show(txt('두 번째 경계 연결',4.5,1.4,28,GOLD,width=4.5),eq(r't=0\sim t=1',4.5,.2,30,color=GOLD,width=4.5),rt=.5)

   self.play(p.animate.set_value(1),run_time=4.4)

   self.at(5);self.play(turn.animate.set_value(.18),run_time=1.5);g.clear_updaters()

   marker=ValueTracker(0)

   moving=always_redraw(lambda:VGroup(Dot(project(bend(marker.get_value(),0,1),.18,scale=1.25),radius=.055,color=GOLD),Dot(project(bend(0,marker.get_value(),1),.18,scale=1.25),radius=.055,color=PURPLE)))

   self.add(moving);self.play(marker.animate.set_value(1),run_time=1.5);moving.clear_updaters()

   self.at(9);self.show(eq(r'T_\Lambda=\mathbb C/\Lambda',4.5,-1.3,35,color=MINT,width=4.5),eq(r'z+u\sim z,\qquad z+v\sim z',y=-2.8,size=31,width=13),rt=.8)

  elif i==7:

   self.show(normalized(S,-4.7,.45,.65,BLUE),normalized((1+S)/2,2.5,.45,.9,MINT),eq(r'\Lambda_R=\langle1,\sqrt{-5}\rangle',-3.6,2.4,29,color=BLUE,width=6.5),eq(r'\Lambda_I=\langle2,1+\sqrt{-5}\rangle',3.6,2.4,29,color=MINT,width=6.5),rt=.7)

   self.at(2);self.show(mini_torus(-3.6,-.9,.95,BLUE),mini_torus(3.6,-.9,.95,MINT),rt=1.4)

   self.at(7);self.show(txt('동일한 위상적 형태',y=-2.7,size=29,color=GOLD,width=13),rt=.7)

  elif i==8:

   rho=ValueTracker(1);theta=ValueTracker(0);g=always_redraw(lambda:norm_picture(rho.get_value()*np.exp(1j*theta.get_value())));self.add(g)

   self.show(eq(r'u=2+i',3.4,2.2,38,color=BLUE,width=6.5),eq(r'v=0.4+3i',3.4,1.1,37,color=MINT,width=6.5),eq(r'|u|=\sqrt5,\quad\arg u\approx26.6^\circ',3.4,-.05,30,width=6.5),rt=.8)

   self.at(6);self.play(theta.animate.set_value(-np.angle(2+1j)),run_time=3)

   self.at(9);self.play(rho.animate.set_value(1/np.sqrt(5)),run_time=3)

   g.clear_updaters();self.at(13);self.cross(self.body(),VGroup(normalized((.4+3j)/(2+1j),-4.8,-1.1,1.7,MINT,True),eq(r'(u,v)\longmapsto\left(1,\frac vu\right)',3.5,1.7,39,width=6.5),eq(r'\tau=\frac vu,\quad\operatorname{Im}\tau>0',3.5,.1,37,color=MINT,width=6.5),eq(r'\Lambda_\tau=\mathbb Z+\tau\mathbb Z',3.5,-1.5,36,color=GOLD,width=6.5),eq(r'u^{-1}\Lambda=\Lambda_\tau',y=-2.8,size=33,width=13)),.8)

  elif i==9:

   self.show(normalized(S,-5,-1.3,1.25,BLUE),normalized((1+S)/2,.8,-1.3,1.7,MINT),eq(r'\tau_1=i\sqrt5',-3.6,2.5,34,color=BLUE,width=6.5),eq(r'\tau_2=\frac{1+i\sqrt5}{2}',3.6,2.45,33,color=MINT,width=6.5),rt=.7)

   self.at(3);self.cross(self.body(),VGroup(eq(r'(u,v)\mapsto(u,v+u)',-3.6,1.7,35,width=6.5),eq(r'(u,v)\mapsto(v,-u)',3.6,1.7,35,width=6.5),eq(r'\tau\longmapsto\tau+1',-3.6,.1,45,color=GOLD,width=6.5),eq(r'\tau\longmapsto-\frac1\tau',3.6,.1,43,color=PURPLE,width=6.5),eq(r'\tau^{\prime}=\frac{a\tau+b}{c\tau+d},\quad ad-bc=1',y=-1.6,size=30,color=MUTED,width=13),txt('기저를 바꾸어도 같은 복소 원환면',y=-2.8,size=27,color=MINT,width=13)),.8)

  elif i==10:

   a=normalized(S,-4.6,.6,.75,BLUE,True);b=normalized((1+S)/2,2.4,.6,1.25,MINT,True)

   self.show(a,b,mini_torus(-3.6,-1.3,.85,BLUE),mini_torus(3.6,-1.3,.85,MINT),eq(r'\tau_1=i\sqrt5',-3.6,2.55,30,color=BLUE,width=6.5),eq(r'\tau_2=\frac{1+i\sqrt5}{2}',3.6,2.5,29,color=MINT,width=6.5),rt=.8)

   self.at(3);self.show(Line([-3.6,.4,0],[-3.6,-.35,0],color=BLUE),Line([3.6,.4,0],[3.6,-.35,0],color=MINT),rt=.5)

   self.at(5);self.show(txt('위상적 구조: 동일',y=-2.75,size=27,color=GOLD,width=13),rt=.7)

   self.at(8);self.cross(self.body(),VGroup(normalized((1+S)/2,-5,-1.3,1.25,MINT,True),Circle(radius=.3,color=BLUE,fill_color=BLUE,fill_opacity=.18).move_to([-4.1,-.65,0]),mini_torus(2.8,.25,1.2,MINT),Dot([2.2,-.15,0],radius=.07,color=GOLD),Arrow([-2.7,-.3,0],[.1,-.1,0],buff=0,color=MUTED),eq(r'\pi:\mathbb C\longrightarrow\mathbb C/\Lambda',y=2.55,size=32,width=13),eq(r'z\mapsto z+\lambda,\quad\frac{d}{dz}(z+\lambda)=1',y=-2.3,size=31,color=BLUE,width=13)),.8)

   self.at(12);self.cross(self.body(),VGroup(eq(r'\mathbb C/\Lambda_R\not\cong_{\mathrm{hol}}\mathbb C/\Lambda_I',y=2,size=40,color=GOLD,width=13),mini_torus(-3.6,.4,.85,BLUE),mini_torus(3.6,.4,.85,MINT),eq(r'[R]\longmapsto\mathbb C/\Lambda_R',-3.6,-1.4,30,color=BLUE,width=6.5),eq(r'[I]\longmapsto\mathbb C/\Lambda_I',3.6,-1.4,30,color=MINT,width=6.5),eq(r'h_K=2,\quad K=\mathbb Q(\sqrt{-5})',y=-2.7,size=30,width=13),txt('이 정수환의 이데알에서 얻은 두 동형류',y=2.75,size=21,color=MUTED,width=13)),.8)

  elif i==11:

   line=initial_line();self.show(line,eq(r'\mathbb Z',y=-1.4,size=48,width=13),rt=.7)

   self.at(4);self.cross(self.body(),VGroup(lattice(1,1j,-3.6,.2,.4,BLUE),domain(1,1j,-3.6,.2,.4,BLUE),eq(r'5=(2+i)(2-i)',3.5,1.3,37,color=BLUE,width=6.5),eq(r'\mathbb Z\longrightarrow\mathbb Z[i]',3.5,-.3,35,width=6.5)),.7)

   self.at(7);self.cross(self.body(),VGroup(lattice(2,1+S,-3.6,.2,.35,MINT),domain(2,1+S,-3.6,.2,.35,MINT),eq(r'6=2\cdot3=(1+s)(1-s)',3.4,1.7,31,color=RED,width=6.5),eq(r'I^2=(2)',3.4,.2,44,color=MINT,width=6.5),eq(r'(6)=\mathfrak p^2\mathfrak q\mathfrak r',3.4,-1.3,39,color=GOLD,width=6.5),eq(r's=\sqrt{-5}',y=-2.7,size=31,color=MUTED,width=13)),.8)

  elif i==12:

   f=VGroup(eq(r'x^2+5y^2',-3.6,2.3,38,color=BLUE,width=6.5),eq(r'2x^2+2xy+3y^2',3.6,2.3,36,color=MINT,width=6.5),normalized(S,-4.6,.2,.75,BLUE),normalized((1+S)/2,2.5,.2,1.1,MINT));self.show(f,rt=.6)

   self.at(2);self.show(eq(r'h_K=2',y=-2.75,size=39,color=GOLD,width=13),rt=.6)

   self.at(4);self.show(mini_torus(-3.6,-1.2,.8,BLUE),mini_torus(3.6,-1.2,.8,MINT),rt=1)

  elif i==13:

   g=VGroup(lattice(1,1j,-4.6,1.2,.17,BLUE,w=1.35,h=.8),domain(2,1+S,-.6,.3,.3,MINT),mini_torus(4.4,1,.65,PURPLE),eq(r'\mathbb Z\to\mathbb Z[i]',-4.6,-.45,29,color=BLUE,width=4),eq(r'I,\quad[I]',0,-.9,34,color=MINT,width=4),eq(r'\mathbb C/\Lambda',4.4,-.45,32,color=PURPLE,width=4),Arrow([-2.8,.9,0],[-1.8,.9,0],buff=0,color=MUTED),Arrow([1.8,.9,0],[2.8,.9,0],buff=0,color=MUTED));self.show(g,rt=.8)

   self.at(6);self.play(g.animate.fade(.7).scale(.9),run_time=1.3)

   self.at(9);self.show(txt('대수적 정수론',y=-1.4,size=48,color=INK,width=13),txt('ALGEBRAIC NUMBER THEORY',y=-2.35,size=23,color=MUTED,width=13),rt=.8)

   g.remove(g[2]);angle=ValueTracker(0);spin=always_redraw(lambda:mini_torus(4.4,1,.65,PURPLE).rotate(angle.get_value(),about_point=[4.4,1,0]).set_stroke(opacity=.45).set_fill(opacity=0));self.add(spin);self.play(angle.animate.set_value(.18),run_time=2.5);spin.clear_updaters()



for _i in range(1,14):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),dict(index=_i,__module__=__name__))

