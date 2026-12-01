"""98-second prologue: preserve objects and animate the mathematical constructions."""
import json, os, textwrap
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,grid,circle,torus,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_00_assets'/os.environ.get('PRIME_ASSET','default')
ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts')
config.frame_width=16;config.frame_height=9;config.background_color=BG
def pos(a,b,x=-3.4,y=.3,s=.44,dy=np.sqrt(5)):
 return np.array([x+a*s,y+b*s*dy,0])
def lattice(x=-3.4,y=.3,s=.44,ideal=False):
 return grid(x,y,s,2,ideal,dy=np.sqrt(5))
def ideal_cell(x=-3.4,y=.3,s=.44):
 a=pos(0,0,x,y,s);b=pos(2,0,x,y,s);c=pos(1,1,x,y,s)
 return VGroup(Polygon(a,b,b+c-a,c,color=MINT,fill_color=MINT,fill_opacity=.1),Arrow(a,b,buff=0,color=GOLD),Arrow(a,c,buff=0,color=PURPLE))
def initial_line():
 return VGroup(Line([-6.5,.4,0],[6.5,.4,0],color='#475569'),*[Dot([(n-10)*.65,.4,0],radius=.045,color=BLUE if n in [2,3,5,7,11,13,17,19] else '#475569') for n in range(1,20)],*[txt(str(n),(n-10)*.65,-.12,20,MUTED) for n in range(1,20)])
def pair():return VGroup(circle(11,-3.7,scale=.38),circle(13,3.7,scale=.38))
def gaussian():
 o=np.array([-3.5,.4,0]);s=.45
 return VGroup(grid(-3.5,.4,s,5),Circle(radius=np.sqrt(13)*s,color=MUTED).move_to(o),Arrow(o,o+[2*s,3*s,0],buff=0,color=MINT),Arrow(o,o+[2*s,-3*s,0],buff=0,color=PURPLE),eq('2+3i',-1.65,2,31,color=MINT),eq('2-3i',-1.65,-1.3,31,color=PURPLE),eq(r'13=(2+3i)(2-3i)',3.3,.5,41),eq(r'\mathbb Z\longrightarrow\mathbb Z[i]',3.3,-1.2,34),txt('가우스 정수',3.3,-2,24,MUTED))
def residue(p,x):
 g=VGroup(Circle(radius=1.45,color='#475569').move_to([x,.5,0]),txt(f'mod {p}',x,.5,29))
 for r in range(p):
  a=PI/2-TAU*r/p;q=np.array([x+1.45*np.cos(a),.5+1.45*np.sin(a),0])
  g.add(Dot(q,radius=.06,color=MINT if r in {n*n%p for n in range(p)} else '#475569'),txt(str(r),x+1.78*np.cos(a),.5+1.78*np.sin(a),17,GOLD if r==p-1 else MUTED))
  if r==p-1:g.add(Circle(radius=.16,color=GOLD,stroke_width=2).move_to(q))
 g.add(eq(rf'x^2\equiv-1\pmod{{{p}}}',x,-1.9,32),txt('해가 존재한다' if p==13 else '해가 존재하지 않는다',x,-2.6,24,MINT if p==13 else RED))
 return g
def coordinate(d=5,stretch=1):
 # Same coefficient coordinates, now mapped by (x,y) -> (x,sqrt(d)y).
 sx=.35;sy=sx*stretch;o=np.array([-3.3,.4,0]);g=VGroup()
 for a in range(-6,7):
  for b in range(-2,3):g.add(Dot(o+[a*sx,b*sy,0],radius=.027,color='#475569'))
 g.add(Line(o+[-2.4,0,0],o+[2.4,0,0],color='#475569'),Line(o+[0,-2,0],o+[0,2,0],color='#475569'))
 g.add(ParametricFunction(lambda t:o+np.array([sx*np.sqrt(29)*np.cos(t),sy*np.sqrt(29/d)*np.sin(t),0]),t_range=[0,TAU],color=PURPLE))
 for a in range(-6,7):
  for b in range(-3,4):
   if a*a+d*b*b==29:g.add(Dot(o+[a*sx,b*sy,0],radius=.07,color=MINT))
 g.add(Arrow(o,o+[3*sx,2*sy,0],buff=0,color=GOLD),eq(r'x^2+5y^2=29' if stretch==1 else r'|x+y\sqrt{-5}|^2=29',3.3,.9,40),txt('정수 계수 좌표' if stretch==1 else '복소평면 · 세로 단위가 √5',3.3,-.2,25,width=6),eq(r'R=\mathbb Z[\sqrt{-5}]',3.3,-1.4,35))
 return g
def failure():
 return VGroup(lattice().set_opacity(.25),eq(r'R=\mathbb Z[\sqrt{-5}]',y=2.3,size=32),eq('6',y=1.25,size=65,color=GOLD),Line([0,.7,0],[-3.3,-.1,0],color=MUTED),Line([0,.7,0],[3.3,-.1,0],color=MUTED),eq(r'2\cdot3',-3.3,-.65,49,color=BLUE),eq(r'(1+\sqrt{-5})(1-\sqrt{-5})',3.3,-.65,38,color=PURPLE),txt('서로 다른 두 기약인수분해',y=-2,size=28,color=RED))
def qcompare():
 return VGroup(lattice(-3.6,.5,.36),ideal_cell(3.6,.5,.36),lattice(3.6,.5,.36,True),eq(r'Q_1=x^2+5y^2',-3.6,-1.9,34),eq(r'Q_2=2x^2+2xy+3y^2',3.6,-1.9,34))
def formcurve(a,b,c,x):
 mat=np.array([[a,b/2],[b/2,c]])
 w,v=np.linalg.eigh(mat);root=v@np.diag(np.sqrt(7/w))@v.T
 g=grid(x,.4,.47,4)
 g.add(ParametricFunction(lambda t:np.array([x,.4,0])+np.r_[.47*(root@np.array([np.cos(t),np.sin(t)])),0],t_range=[0,TAU],color=RED if a==1 else MINT))
 for m in range(-4,5):
  for n in range(-4,5):
   if a*m*m+b*m*n+c*n*n==7:g.add(Dot([x+m*.47,.4+n*.47,0],color=MINT,radius=.07))
 g.add(eq(r'x^2+5y^2=7' if a==1 else r'2x^2+2xy+3y^2=7',x,-2.2,33),txt('표현 불가능' if a==1 else '표현 가능',x,-2.85,23,RED if a==1 else MINT))
 return g
def tiling():
 g=VGroup()
 for m in range(-3,4):
  for n in range(-2,3):
   p=np.array([m*1.35+n*.5,n*.72+.2,0])
   g.add(Polygon(p,p+[1.35,0,0],p+[1.85,.72,0],p+[.5,.72,0],color='#475569',stroke_width=.8),Dot(p+[.55,.3,0],radius=.04,color=GOLD))
 return g
def mesh_point(u,v,stage):
 theta=TAU*u
 plane=np.array([4*(u-.5)+.8*(v-.5),0,3.2*(v-.5)])
 cylinder=np.array([.7*np.cos(theta),.7*np.sin(theta),3.2*(v-.5)])
 if stage<=1:q=(1-stage)*plane+stage*cylinder
 else:
  t=stage-1
  # Bend a cylinder's axis into a circle; boundaries v=0 and v=1 meet at t=1.
  radius=1.6;phi=TAU*t*(v-.5)
  q=np.array([-t*radius*np.cos(phi)+.7*np.cos(theta)*np.cos(phi),.7*np.sin(theta),(1-t)*3.2*(v-.5)+t*radius*np.sin(phi)-.7*np.cos(theta)*np.sin(phi)])
 return np.array([q[0]+.3*q[1],.45*q[2]+.85*q[1]+.4,0])
def mesh(stage):
 g=VGroup()
 for v in np.linspace(0,1,13):
  g.add(VMobject(color=BLUE if v in [0,1] else MINT,stroke_width=2.6 if v in [0,1] else .85).set_points_as_corners([mesh_point(u,v,stage) for u in np.linspace(0,1,65)]))
 for u in np.linspace(0,1,19):
  g.add(VMobject(color=PURPLE if u in [0,1] else MINT,stroke_width=2.6 if u in [0,1] else .85).set_points_as_corners([mesh_point(u,v,stage) for v in np.linspace(0,1,65)]))
 return g
def structure():
 return VGroup(lattice(-3.6,1.2,.2),lattice(3.6,1.2,.2,True),torus(-3.6,-.6,.58),torus(3.6,-.6,.58),eq(r'\tau_1=i\sqrt5',-3.6,-1.9,31),eq(r'\tau_2=\frac{1+i\sqrt5}{2}',3.6,-1.9,31),eq(r'j(\tau_1)\ne j(\tau_2)',y=-2.65,size=33,color=GOLD))
class Intro(MovingCameraScene):
 index=1
 def at(self,t):
  assert self.time<=t+1e-6,(self.index,self.time,t)
  if round((t-self.time)*60)>0:self.wait(round((t-self.time)*60)/60)
 def morph(self,old,new,seconds=.8):
  self.play(ReplacementTransform(old,new),run_time=seconds);return new
 def cross(self,old,new,seconds=.8):
  self.play(FadeOut(old),FadeIn(new),run_time=seconds);return new
 def note(self,s):return txt(s,0,2.55,25,MUTED)
 def construct(self):
  row=DATA['lines'][self.index-1];self.target_end=row['end']-row['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('00 · 산술에서 기하학으로',5,4.05,21,MINT,width=5.5),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(DATA['scenes'][self.index-1]['title'],0,3.17,30))
  cap=VGroup(*[txt(s,size=26,width=13.7) for s in textwrap.wrap(row['text'],width=62,break_long_words=False)]).arrange(DOWN,buff=.12).move_to([0,-3.77,0])
  assert cap.width<14 and cap.height<1.12
  self.add(RoundedRectangle(width=14.7,height=1.25,corner_radius=.1,stroke_width=0,fill_color='#080D14',fill_opacity=.95).move_to([0,-3.77,0]),cap)
  self.fixed_ids={id(m) for m in self.mobjects}
  self.audit_frames=0
  self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps({'scene':self.index,'frames_checked':self.audit_frames,'caption_width':cap.width,'caption_height':cap.height,'duration':self.time}),encoding='utf-8')
 def audit(self):
  self.audit_frames+=1
  for m in self.mobjects:
   if id(m) in self.fixed_ids or not m.has_points() and not len(m.submobjects):continue
   assert m.get_left()[0]>=-7.7 and m.get_right()[0]<=7.7,(self.index,'horizontal overflow',m.get_left(),m.get_right())
   assert m.get_bottom()[1]>-3.12 and m.get_top()[1]<2.95,(self.index,'body/caption clearance',m.get_bottom(),m.get_top())
 def playpart(self):
  i=self.index
  if i==1:
   g=initial_line();self.play(Create(g),run_time=1.5);a=eq(r'15=3\times5',-3,-1.4,46,color=MUTED);b=eq(r'13=1\times13',3,-1.4,46,color=BLUE)
   self.play(Write(a),Write(b),run_time=1.5);self.at(4);self.play(FadeOut(a),FadeOut(b),run_time=1)
  elif i==2:
   line=initial_line();self.add(line);g=grid(0,.4,.38,5)
   self.play(ReplacementTransform(line,g),run_time=1.5)
   c=Circle(radius=np.sqrt(11)*.38,color=RED).move_to([0,.4,0]);self.play(Create(c),run_time=1.5)
   self.at(4);self.play(c.animate.scale(np.sqrt(13/11)).set_color(MINT),run_time=1)
   dots=VGroup(*[Dot([a*.38,.4+b*.38,0],color=MINT,radius=.07) for a in range(-4,5) for b in range(-4,5) if a*a+b*b==13]);self.play(LaggedStart(*[GrowFromCenter(d) for d in dots],lag_ratio=.08),run_time=1)
   self.at(7);self.morph(VGroup(g,c,dots),pair(),1.4)
  elif i==3:
   g=pair();self.add(g);target=gaussian();self.morph(g,target[:2],1.5);self.play(Create(target[2]),Write(target[4]),run_time=1.2);self.play(Create(target[3]),Write(target[5]),run_time=1.2);self.play(Write(target[6:]),run_time=2)
  elif i==4:
   a=gaussian();self.add(a);r=VGroup(residue(13,-3.5),residue(11,3.5));self.cross(a,r,1.2)
   for p,x in [(13,-3.5),(11,3.5)]:
    arrows=VGroup()
    for n in range(1,p//2+1):
     a=PI/2-TAU*n/p;b=PI/2-TAU*(n*n%p)/p
     arrows.add(Line([x+1.45*np.cos(a),.5+1.45*np.sin(a),0],[x+1.45*np.cos(b),.5+1.45*np.sin(b),0],color=MINT,stroke_opacity=.3,stroke_width=1))
    self.play(LaggedStart(*[Create(l) for l in arrows],lag_ratio=.12),run_time=1.6)
   self.play(Indicate(r[0][-1],color=MINT),Indicate(r[1][-1],color=RED),run_time=1)
  elif i==5:
   g=grid(-3.3,.4,.35,6);self.add(g)
   d=ValueTracker(1);o=np.array([-3.3,.4,0]);curve=always_redraw(lambda:Ellipse(width=2*np.sqrt(29)*.35,height=2*np.sqrt(29/d.get_value())*.35,color=PURPLE).move_to(o))
   self.add(curve,DashedVMobject(Circle(radius=np.sqrt(29)*.35,color=MUTED).move_to(o)))
   f=eq(r'x^2+y^2=29',3.4,.7);self.add(f,self.note('격자는 고정 · 곡선의 계수만 변화'))
   self.play(d.animate.set_value(2),Transform(f,eq(r'x^2+2y^2=29',3.4,.7,color=GOLD)),run_time=1.5);self.play(d.animate.set_value(5),Transform(f,eq(r'x^2+5y^2=29',3.4,.7,color=GOLD)),run_time=1.5)
  elif i==6:
   g=coordinate();self.add(g,self.note('같은 산술적 관계 · 좌표의 해석을 바꾼다'));self.at(2)
   self.morph(g,coordinate(stretch=np.sqrt(5)),3)
  elif i==7:
   g=coordinate(stretch=np.sqrt(5));self.add(g);f=failure();self.cross(g,f[:2],.8)
   self.play(Write(f[2]),run_time=.6);self.play(Create(f[3]),Write(f[5]),run_time=1);self.play(Create(f[4]),Write(f[6]),run_time=1);self.play(Write(f[7]),run_time=.6)
   self.play(Indicate(f[5],color=GOLD),Indicate(f[6],color=PURPLE),run_time=.7)
  elif i==8:
   bg=lattice(-3.4,.3,.44);self.add(bg,eq(r'R=\mathbb Z[\sqrt{-5}]',3.3,1.8,34))
   origin=pos(0,0);u=Arrow(origin,pos(2,0),buff=0,color=GOLD);v=Arrow(origin,pos(1,1),buff=0,color=PURPLE)
   self.play(GrowArrow(u),Write(eq('2',-2.9,-.2,31,color=GOLD)),run_time=.8)
   row=VGroup(*[Dot(pos(2*m,0),radius=.065,color=GOLD) for m in range(-3,4)])
   self.play(LaggedStart(*[GrowFromCenter(d) for d in row],lag_ratio=.1),run_time=1.2)
   self.play(GrowArrow(v),Write(eq(r'1+\sqrt{-5}',-2.1,1.6,29,color=PURPLE)),run_time=.8)
   diagonal=VGroup(*[Dot(pos(n,n),color=PURPLE,radius=.06) for n in range(-2,3)]);self.play(LaggedStart(*[GrowFromCenter(d) for d in diagonal],lag_ratio=.15),run_time=.8)
   rows=VGroup()
   for n in [-2,-1,1,2]:
    new=VGroup(*[Dot(pos(2*m+n,n),radius=.055,color=MINT) for m in range(-3,4) if abs(2*m+n)<=6]);rows.add(new)
    self.play(TransformFromCopy(row,new),run_time=.5)
   self.play(row.animate.set_color(MINT),Create(ideal_cell()),Write(eq(r'2m+(1+\sqrt{-5})n',3.3,.4,34)),run_time=.8)
   self.play(Write(eq(r'I=2R+(1+\sqrt{-5})R',3.3,-.8,31)),Write(txt('두 생성 벡터의 정수배를 더한다',3.3,-1.7,23,width=6)),run_time=.8)
  elif i==9:
   g=qcompare();self.add(g)
   deriv=VGroup(eq(r'N(3+\sqrt{-5})=14',0,1.7,36),eq(r'Q_I(1,1)=\frac{14}{N(I)}=\frac{14}{2}=7',0,.2,42,color=GOLD,width=12),txt('거리의 제곱을 이데알의 노름 2로 정규화',0,-1.4,26))
   self.at(1);self.cross(g,deriv,1.2);self.at(3.5);self.cross(deriv,VGroup(formcurve(1,0,5,-3.6),formcurve(2,2,3,3.6)),1.2)
  elif i==10:
   a=lattice(-3.6,.4,.34);b=a.copy().set_color(MINT).move_to([3.6,.4,0]);self.add(a,b,self.note('크기와 방향이 달라도 같은 구조인가?'))
   self.play(b.animate.rotate(.55).scale(1.2),run_time=1);self.play(b.animate.rotate(-.55).scale(1/1.2).move_to(a),run_time=1.5)
   self.play(Write(eq(r'\Lambda\sim\alpha\Lambda\quad(\alpha\ne0)',3.2,.5,37,width=6.2)),run_time=.7)
   self.at(4);self.morph(VGroup(a,b),VGroup(lattice(-3.6,.4,.34),lattice(3.6,.4,.34,True)),.8)
  elif i==11:
   tiles=tiling();self.add(tiles,self.note('격자 벡터만큼 떨어진 점들을 같은 위치로 취급한다'))
   self.play(tiles.animate.scale(.9),run_time=1)
   formula=eq(r'z\sim z+m\omega_1+n\omega_2',y=-2.5,size=32);self.play(Write(formula),run_time=.6)
   plane=mesh(0);self.morph(tiles,plane,.8);self.play(FadeOut(formula),run_time=.3)
   def update(m,a,start,end):
    fresh=mesh(start+(end-start)*a)
    for dest,src in zip(m,fresh):dest.set_points(src.points)
   self.play(UpdateFromAlphaFunc(plane,lambda m,a:update(m,a,0,1)),run_time=1.7,rate_func=smooth)
   self.play(UpdateFromAlphaFunc(plane,lambda m,a:update(m,a,1,2)),run_time=1.7,rate_func=smooth)
   self.play(Write(eq(r'\mathbb C/\Lambda',y=-2.1,size=38)),Write(txt('경계의 식별을 보여주는 위상적 시각화',y=-2.8,size=21,color=MUTED)),run_time=.5)
  elif i==12:
   m=mesh(2);self.add(m);st=structure();self.cross(m,st[:4],1.4)
   self.play(Write(st[4:6]),run_time=1.5);self.play(Write(st[6]),run_time=1.2)
   self.play(Write(self.note('도넛이라는 위상은 같아도 복소구조는 다를 수 있다')),run_time=.8)
  elif i==13:
   g=structure();self.add(g)
   roadmap=VGroup(circle(13,-5,.7,.23),Ellipse(width=2.3,height=1.2,color=PURPLE).rotate(-.4).move_to([-.7,.7,0]),lattice(3.5,.7,.22,True),torus(0,-1.6,.6),Arrow([-3,.7,0],[-2,.7,0],color=MUTED),Arrow([1,.7,0],[2,.7,0],color=MUTED))
   self.cross(g,roadmap,1.5);self.at(3)
   title=VGroup(txt('소수에서 발견하는 기하학적 세계',y=.8,size=42),txt('Number Theory, Algebra and Geometry',y=-.2,size=24,color=MUTED))
   self.play(roadmap.animate.set_opacity(.15),FadeIn(title),run_time=1);self.at(7)
   self.cross(VGroup(roadmap,title),grid(0,.4,.43,5),2)

for _i in range(1,14):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Intro,),{'index':_i,'__module__':__name__})
