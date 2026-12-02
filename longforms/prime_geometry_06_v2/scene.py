"""Equivalence, discriminants, reduction and ideal classes. Chapter 7, 226 seconds."""

import json,os

from pathlib import Path

import numpy as np

from manim import *

from longforms.prime_geometry_00_01.scene import txt,eq,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED

from longforms.prime_geometry_00.scene import Intro

from longforms.prime_geometry_01_v2.scene import term

from longforms.prime_geometry_05_v2.scene import lattice,domain,loc,S

HERE=Path(__file__).resolve().parent;DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

ASSET=HERE.parents[1]/'media'/'prime_geometry_06_v2_assets'/os.environ.get('PRIME_ASSET','default');ASSET.mkdir(parents=True,exist_ok=True)

config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts');config.frame_width=16;config.frame_height=9;config.background_color=BG



def gauss(x=-3.6,y=.35,s=.53):return lattice(1,1j,x,y,s,w=2.8,h=2.05)

def cell(k,x=-3.6,y=.35,s=.53):return domain(1,k+1j,x,y,s,GOLD)

def form(k):return r'x^2+y^2' if k==0 else r'x^2+2xy+2y^2' if k==1 else r'x^2+4xy+5y^2'

def qlevel(a,b,c,n,x,col):

 y=.25;s=.68;G=np.array([[a,b/2],[b/2,c]]);w,v=np.linalg.eigh(G);T=v@np.diag(np.sqrt(n/w))@v.T

 g=gauss(x,y,s)

 g.add(ParametricFunction(lambda t:np.array([x,y,0])+np.r_[s*T@np.array([np.cos(t),np.sin(t)]),0],t_range=[0,TAU],color=col,stroke_width=2.6))

 for u in range(-5,6):

  for z in range(-5,6):

   if a*u*u+b*u*z+c*z*z==n:g.add(Dot([x+s*u,y+s*z,0],radius=.075,color=col))

 return g



def idealpatch(alpha=1,x=3.6,y=.25,s=.19):

 return VGroup(*[Dot(loc(alpha*(2*a+(1+S)*b),x,y,s),radius=.052,color=MINT) for a in range(-1,2) for b in range(-1,2)],domain(alpha*2,alpha*(1+S),x,y,s,MINT))



def tile(a,b,s=.48,x=0,y=0):

 o=loc(2*a+(1+S)*b,x,y,s);u=np.array([2*s,0,0]);v=np.array([s,np.sqrt(5)*s,0])

 return VGroup(Polygon(o,o+u,o+u+v,o+v,color=PURPLE,stroke_width=1,fill_color=PURPLE,fill_opacity=.035),Dot(o+.35*u+.45*v,radius=.046,color=GOLD))



class Chapter(Intro):

 def construct(self):

  shot=DATA['scenes'][self.index-1];self.target_end=shot['end']-shot['start']

  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('06 · 동치 관계와 불변량',4.65,4.05,21,MINT,width=6.2),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(shot['title'],0,3.17,30),Line([-7.3,-3.28,0],[7.3,-3.28,0],color='#36465A',stroke_width=1))

  terms=[('하나의 격자, 서로 다른 기저','One Lattice, Different Bases'),('기저와 노름 형식','Bases and Norm Forms'),('동일한 점의 좌표변환','Coordinates Change; Lattice Points Stay Fixed'),('이차 형식의 동치','Equivalence of Binary Quadratic Forms'),('기본 영역의 넓이','Area of a Fundamental Domain'),('판별식과 불변량','Discriminants and Invariants'),('같은 판별식, 같은 구조일까?','Does the Same Discriminant Imply Equivalence?'),('불변량만으로는 충분하지 않다','An Invariant Need Not Be a Complete Invariant'),('원시 양의 정부호 이차 형식의 축소','Reduction of Primitive Positive Definite Forms'),('유한한 탐색 범위','A Finite Search Bound'),('두 개의 대표 형식','Two Reduced Representatives'),('이데알류와 유수','Ideal Classes and the Class Number'),('유수와 원소의 유일분해','Class Number and Unique Factorization'),('동치 관계를 통한 구조의 분류','Classifying Arithmetic Structures'),('하나의 기본 영역','A Single Fundamental Domain')]

  self.add(term(*terms[self.index-1]));self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())

  self.playpart();self.at(self.target_end)

  (ASSET/'audit.json').write_text(json.dumps(dict(scene=self.index,frames_checked=self.audit_frames,caption_width=0,caption_height=0,duration=self.time,caption_mode='separate SRT; equation-led')),encoding='utf-8')

 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)

 def body(self):return VGroup(*[m for m in self.mobjects if isinstance(m,VMobject) and id(m) not in self.fixed_ids])

 def playpart(self):

  i=self.index

  if i==1:

   self.add(lattice(),lattice(2,1+S,col=MINT,axes=False));c=domain(2,1+S);self.show(c,eq(r'I=(2,1+\sqrt{-5})',3.4,1.9,36,color=MINT,width=6.6),eq(r'Q_I=x^2\cdot2+2xy+3y^2',3.4,.65,34,width=6.6),rt=.8)

   self.at(7)

   f=eq(r'2x^2+2xy+3y^2',3.4,-.6,34,color=GOLD,width=6.5);self.show(f,rt=.6)

   for k,t in [(1,8.5),(2,10.5)]:

    self.at(t);self.play(Transform(c,domain(2,1+S+2*k)),Transform(f,eq(r'2x^2+6xy+7y^2' if k==1 else r'2x^2+10xy+15y^2',3.4,-.6,34,color=GOLD,width=6.5)),run_time=1)

   self.show(eq(r'(u,v)\longmapsto(u,v+ku),\quad k\in\mathbb Z',y=-2.65,size=31,width=13),rt=.5)

  elif i==2:

   self.add(gauss());self.show(cell(0),eq(r'\mathbb Z[i]',3.4,2,42,color=BLUE,width=6),eq(r'u=1,\quad v=i',3.4,.9,37,width=6),rt=.7)

   self.at(3);self.show(eq(r'z=xu+yv=x+yi',3.4,-.15,37,color=GOLD,width=6.5),rt=.8)

   self.show(eq(r'N(z)=x^2+y^2',3.4,-1.35,39,color=MINT,width=6.5),eq(r'Q_0(x,y)=x^2+y^2',y=-2.7,size=36,width=13),rt=.8)

  elif i==3:

   self.add(gauss());c=cell(0);point=Dot(loc(3+2j,s=.53,y=.35),radius=.085,color=PURPLE);self.show(c,point,eq(r'3+2i',-1.4,1.85,30,color=PURPLE,width=2),rt=.6)

   f=eq(r'3+2i=3(1)+2i',3.5,1.7,36,width=6.5);self.show(f,txt('고정된 격자점',3.5,2.6,24,MUTED,width=6.5),rt=.5)

   self.at(2);self.play(Transform(c,cell(1)),run_time=2)

   self.show(eq(r'u^{\prime}=1,\quad v^{\prime}=1+i',3.5,.45,34,color=GOLD,width=6.5),rt=.6)

   self.at(5);self.play(Transform(f,eq(r'3+2i=1(1)+2(1+i)',3.5,1.7,33,color=PURPLE,width=6.5)),run_time=.8)

   self.show(eq(r'(3,2)\longmapsto(1,2)',3.5,-.85,37,color=PURPLE,width=6.5),txt('점의 위치는 변하지 않는다',y=-2.55,size=28,color=MINT,width=13),rt=.7)

  elif i==4:

   self.show(eq(r'z=x+y(1+i)=(x+y)+yi',y=2.3,size=41,width=13),rt=.8)

   self.at(3);self.show(eq(r'N(z)=(x+y)^2+y^2',y=.95,size=43,color=GOLD,width=13),rt=.8)

   self.at(6);self.show(eq(r'=x^2+2xy+y^2+y^2',y=-.2,size=39,width=13),rt=.8)

   self.at(9);self.show(eq(r'Q_1(x,y)=x^2+2xy+2y^2',y=-1.5,size=43,color=MINT,width=13),rt=.8)

   self.at(12);new=VGroup(qlevel(1,0,1,5,-3.6,BLUE),qlevel(1,2,2,5,3.6,GOLD),eq(r'x^2+y^2=5',-3.6,-2.2,34,color=BLUE,width=6.5),eq(r'x^2+2xy+2y^2=5',3.6,-2.2,34,color=GOLD,width=6.5),txt('8개의 정수해',-3.6,2.65,24,BLUE,width=6),txt('동일한 8개의 원소',3.6,2.65,24,GOLD,width=6))

   self.cross(self.body(),new,.9);self.show(eq(r'(a,b)=(x+y,y)',y=-2.85,size=29,color=MINT,width=13),rt=.6)

   self.at(19);new=VGroup(eq(r'\binom{a}{b}=\begin{pmatrix}1&1\\0&1\end{pmatrix}\binom{x}{y}',-3.6,1.35,40,width=6.5),eq(r'M\in\mathrm{SL}_2(\mathbb Z),\quad\det M=1',3.6,1.35,34,color=GOLD,width=6.5),eq(r'\binom{x}{y}=\begin{pmatrix}1&-1\\0&1\end{pmatrix}\binom{a}{b}',-3.6,-.65,37,width=6.5),eq(r'Q_0\sim Q_1',3.6,-.65,49,color=MINT,width=6.5),txt('가역적인 정수 좌표변환',y=-2.55,size=28,color=MINT,width=13))

   self.cross(self.body(),new,.8)

  elif i==5:

   self.add(gauss());c=cell(0);self.show(c,eq(r'\mathcal A=1',3.5,1.5,55,color=GOLD,width=6.5),eq(r'\text{base}=1,\quad\text{height}=1',3.5,.05,34,width=6.5),rt=.7)

   self.at(5);self.play(Transform(c,cell(2)),run_time=2)

   self.show(DashedLine([-6.2,.88,0],[-.5,.88,0],color=MINT),eq(r'\mathcal A=1\times1=1',3.5,-1.35,38,color=MINT,width=6.5),eq(r'v\longmapsto v+ku,\quad k\in\mathbb Z',y=-2.65,size=32,width=13),rt=.8)

   self.at(9);self.play(Transform(c,cell(1)),run_time=1)

  elif i==6:

   self.show(eq(r'Q(x,y)=Ax^2+Bxy+Cy^2',y=2.45,size=38,width=13),rt=.7)

   self.show(domain(2,1+2j,x=-4,y=-.75,s=.75),eq(r'A=|u|^2,\quad B=2u\cdot v,\quad C=|v|^2',3,1.1,31,width=7.5),rt=.8)

   self.at(4);self.show(eq(r'\Delta=B^2-4AC',3,.0,43,color=GOLD,width=7.5),rt=.8)

   self.at(10);self.show(eq(r'=-4|u|^2|v|^2\sin^2\theta',3,-1.1,33,width=7.5),eq(r'\Delta=-4\mathcal A^2',y=-2.55,size=40,color=MINT,width=13),rt=.8)

   self.at(13);new=VGroup(eq(r'Q_0=x^2+y^2',-3.6,2,37,color=BLUE,width=6.5),eq(r'Q_1=x^2+2xy+2y^2',3.6,2,35,color=GOLD,width=6.5),eq(r'0^2-4(1)(1)',-3.6,.7,39,width=6.5),eq(r'2^2-4(1)(2)',3.6,.7,39,width=6.5),eq(r'-4',-3.6,-.65,54,color=MINT,width=6.5),eq(r'-4',3.6,-.65,54,color=MINT,width=6.5),eq(r'\Delta(Q_0)=\Delta(Q_1)',y=-2.55,size=39,color=MINT,width=13))

   self.cross(self.body(),new,.8)

   self.at(18);self.cross(self.body(),VGroup(eq(r'Q_k=x^2+2kxy+(k^2+1)y^2',y=1.7,size=42,width=13),eq(r'\Delta=(2k)^2-4(k^2+1)=-4',y=.1,size=44,color=GOLD,width=13),txt('불변량 · Invariant',y=-1.65,size=34,color=MINT,width=13)),.8)

  elif i==7:

   self.show(lattice(),domain(1,S,col=BLUE),lattice(2,1+S,3.6,.3,.4,MINT),domain(2,1+S,3.6,.3,.4),rt=.7)

   self.show(eq(r'R=\mathbb Z[\sqrt{-5}]',-3.6,2.65,29,color=BLUE,width=6.5),eq(r'I=(2,1+\sqrt{-5})',3.6,2.65,29,color=MINT,width=6.5),rt=.6)

   self.at(4);self.show(eq(r'Q_R=x^2+5y^2',-3.6,-2,34,color=BLUE,width=6.5),eq(r'Q_I=2x^2+2xy+3y^2',3.6,-2,32,color=MINT,width=6.5),rt=.7)

   self.show(eq(r'\Delta_R=\Delta_I=-20',y=-2.75,size=35,color=GOLD,width=13),rt=.8)

   self.at(10);self.cross(self.body(),VGroup(eq(r'Q_I(z)=\frac{N(z)}{N(I)},\quad N(I)=2',y=1.9,size=39,width=13),eq(r'\Delta_I=-4\left(\frac{\mathcal A_I}{N(I)}\right)^2=-20',y=.15,size=38,color=MINT,width=13),eq(r'\mathcal A_R=\sqrt5,\quad\mathcal A_I=2\sqrt5',y=-1.4,size=35,width=13),eq(r'Q_R\ \overset{?}{\sim}\ Q_I',y=-2.65,size=37,color=GOLD,width=13)),.8)

  elif i==8:

   self.show(qlevel(1,0,5,2,-3.6,RED),qlevel(2,2,3,2,3.6,MINT),eq(r'x^2+5y^2=2',-3.6,-2.2,35,color=RED,width=6.5),eq(r'2x^2+2xy+3y^2=2',3.6,-2.2,33,color=MINT,width=6.5),rt=.8)

   self.at(4);self.show(txt('정수해 0개',-3.6,2.65,27,RED,width=6),eq(r'(x,y)=(\pm1,0)',3.6,2.65,29,color=MINT,width=6),rt=.8)

   self.at(9);self.show(eq(r'Q_R\not\sim Q_I',y=-2.85,size=34,color=RED,width=13),rt=.6)

   self.at(14);self.cross(self.body(),VGroup(eq(r'Q_R\sim Q_I\ \Longrightarrow\ \Delta_R=\Delta_I',y=1.5,size=43,width=13),eq(r'\Delta_R=\Delta_I\ \not\Longrightarrow\ Q_R\sim Q_I',y=-.25,size=43,color=GOLD,width=13),txt('같은 판별식, 다른 산술적 구조',y=-2,size=32,color=MINT,width=13)),.8)

  elif i==9:

   self.add(lattice(s=.32),lattice(2,1+S,s=.32,col=MINT,axes=False));c=domain(2,5+S,s=.32);f=eq(r'2x^2+10xy+15y^2',3.4,1.5,37,color=GOLD,width=6.5);self.show(c,f,rt=.7)

   self.at(3);self.play(Transform(c,domain(2,3+S,s=.32)),Transform(f,eq(r'2x^2+6xy+7y^2',3.4,1.5,37,color=GOLD,width=6.5)),run_time=2)

   self.at(7);self.play(Transform(c,domain(2,1+S,s=.32)),Transform(f,eq(r'2x^2+2xy+3y^2',3.4,1.5,37,color=MINT,width=6.5)),run_time=2)

   self.at(10);self.show(eq(r'|B|\leq A\leq C',3.4,.05,44,color=MINT,width=6.5),rt=.8)

   self.at(13);self.show(eq(r'|u\cdot v|\leq\frac{|u|^2}{2},\quad |u|\leq|v|',3.4,-1.5,31,width=6.5),txt('원시 · 양의 정부호 · 정수 계수',y=-2.65,size=25,color=MUTED,width=13),rt=.8)

   # This example illustrates reduction; the general existence theorem is cited in brief.md.

  elif i==10:

   self.show(eq(r'20=4AC-B^2',y=2.35,size=42,width=13),eq(r'|B|\leq A\leq C',y=1.25,size=35,color=MINT,width=13),rt=.7)

   self.at(2);self.show(eq(r'20\geq4A^2-A^2=3A^2',y=.1,size=44,color=GOLD,width=13),rt=.8)

   self.at(5);self.show(eq(r'0<A\leq\sqrt{\frac{20}{3}}\approx2.582',y=-1.25,size=37,width=13),rt=.8)

   line=Line([-5.5,-2.35,0],[5.5,-2.35,0],color=MUTED);self.show(line,rt=.3)

   self.show(*[VGroup(Dot([-5.5+2.2*k,-2.35,0],radius=.075,color=MINT if k in (1,2) else MUTED),eq(str(k),-5.5+2.2*k,-2.85,25,color=MINT if k in (1,2) else MUTED,width=1)) for k in range(6)],rt=.5)

  elif i==11:

   self.show(eq(r'C=\frac{20+B^2}{4A},\quad B\equiv0\pmod2,\quad |B|\leq A',y=2.45,size=32,width=13),rt=.7)

   self.show(eq(r'A=1',-3.6,1.35,38,color=BLUE,width=6.5),eq(r'A=2',3.6,1.35,38,color=MINT,width=6.5),eq(r'B=0\quad\Rightarrow\quad C=5',-3.6,.2,34,width=6.5),eq(r'B=0\Rightarrow C=\frac52\notin\mathbb Z',3.6,.25,31,color=RED,width=6.5),rt=.7)

   self.at(3);self.show(eq(r'B=\pm2\Rightarrow C=3',3.6,-.85,33,color=MINT,width=6.5),eq(r'(1,0,5)',-3.6,-1.1,42,color=BLUE,width=6.5),rt=.6)

   self.at(7);self.cross(self.body(),VGroup(eq(r'(2,-2,3)\sim(2,2,3)',y=2.3,size=39,width=13),eq(r'Q_-(x+y,y)=Q_+(x,y),\quad\det\begin{pmatrix}1&1\\0&1\end{pmatrix}=1',y=1.05,size=31,width=13),eq(r'|B|=A\ \text{or}\ A=C\quad\Rightarrow\quad B\geq0',y=-.1,size=32,color=GOLD,width=13),eq(r'x^2+5y^2',-3.6,-1.45,39,color=BLUE,width=6.5),eq(r'2x^2+2xy+3y^2',3.6,-1.45,37,color=MINT,width=6.5),eq(r'h(-20)=2',y=-2.65,size=42,color=GOLD,width=13)),.8)

  elif i==12:

   self.show(lattice(1,S,-3.6,.25,.34,BLUE),domain(1,S,-3.6,.25,.34,BLUE),idealpatch(),eq(r'[R]',-3.6,-2.25,39,color=BLUE,width=6.5),eq(r'[I]',3.6,-2.25,39,color=MINT,width=6.5),rt=.8)

   self.at(3);alpha=ValueTracker(0);moving=always_redraw(lambda:idealpatch((1-alpha.get_value())+alpha.get_value()*(1+S)))

   # Nonzero alpha stays in C during interpolation; endpoints are the exact K-scalars 1 and 1+s.

   old=self.body();self.play(FadeOut(old),run_time=.3)

   self.add(lattice(1,S,-3.6,.25,.34,BLUE),domain(1,S,-3.6,.25,.34,BLUE),moving)

   self.show(eq(r'J=(1+\sqrt{-5})I',3.6,2.6,29,color=MINT,width=6.5),eq(r'[R]',-3.6,-2.25,39,color=BLUE,width=6.5),eq(r'[J]=[I]',3.6,-2.25,39,color=MINT,width=6.5),rt=.5)

   self.play(alpha.animate.set_value(1),run_time=3);moving.clear_updaters()

   self.at(8);self.show(eq(r'J=\alpha I,\quad\alpha\in K^\times,\quad K=\mathbb Q(\sqrt{-5})',y=-2.9,size=27,width=13),rt=.6)

   self.at(11);self.cross(self.body(),VGroup(eq(r'\mathrm{Cl}(R)=\{[R],[I]\}',y=1.45,size=47,color=MINT,width=13),eq(r'h_K=\#\mathrm{Cl}(R)=2',y=-.3,size=49,color=GOLD,width=13),txt('이데알류 전체의 개수',y=-1.9,size=30,color=MUTED,width=13)),.8)

  elif i==13:

   self.show(eq(r'h_K=1',-3.6,2.25,53,color=BLUE,width=6.5),eq(r'h_K=2',3.6,2.25,53,color=GOLD,width=6.5),rt=.7)

   self.show(eq(r'\mathrm{Cl}(\mathcal O_K)=\{[\mathcal O_K]\}',-3.6,.95,34,color=BLUE,width=6.5),eq(r'\mathrm{Cl}(R)=\{[R],[I]\}',3.6,.95,34,color=MINT,width=6.5),rt=.7)

   self.at(3);self.show(eq(r'\forall J\ne(0),\quad J=(\alpha)',-3.6,-.35,32,width=6.5),txt('원소의 유일분해 성립',-3.6,-1.65,28,BLUE,width=6.5),rt=.8)

   self.at(8);self.show(eq(r'I\ne(\alpha)\quad(\forall\alpha\in R)',3.6,-.35,32,color=MINT,width=6.5),txt('원소의 유일분해 실패',3.6,-1.65,28,RED,width=6.5),eq(r'R=\mathcal O_{\mathbb Q(\sqrt{-5})}',y=-2.8,size=29,color=MUTED,width=13),rt=.8)

  elif i==14:

   self.show(eq(r'6=2\cdot3=(1+\sqrt{-5})(1-\sqrt{-5})',y=2.25,size=36,width=13),rt=.8)

   self.show(eq(r'I=(2,1+\sqrt{-5})',-4.3,.95,32,color=MINT,width=4.8),eq(r'Q_I=2x^2+2xy+3y^2',0,.95,30,color=MINT,width=4.7),eq(r'\Delta=-20',4.7,.95,37,color=GOLD,width=3.7),rt=.8)

   self.show(Arrow([-2.7,.95,0],[-1.9,.95,0],buff=0,color=MUTED),Arrow([2.4,.95,0],[2.8,.95,0],buff=0,color=MUTED),rt=.4)

   self.at(6);self.show(eq(r'x^2+5y^2',-3.6,-.8,40,color=BLUE,width=6.5),eq(r'2x^2+2xy+3y^2',3.6,-.8,38,color=MINT,width=6.5),txt('주이데알류',-3.6,-1.65,26,BLUE,width=6),txt('비주이데알류',3.6,-1.65,26,MINT,width=6),rt=.8)

   self.at(9);self.show(eq(r'h_K=2',y=-2.7,size=43,color=GOLD,width=13),rt=.8)

  elif i==15:

   tiles=VGroup(*[tile(a,b,x=-.72,y=-.53) for a in range(-3,4) for b in range(-1,2)])

   self.show(tiles,eq(r'\Lambda=\mathbb Zu+\mathbb Zv',y=2.5,size=38,width=13),rt=.8)

   o=loc(0,x=-.72,y=-.53,s=.48);u=np.array([.96,0,0]);v=np.array([.48,np.sqrt(5)*.48,0])
   c=VGroup(Polygon(o,o+u,o+u+v,o+v,stroke_width=0,fill_color=PURPLE,fill_opacity=.16),Line(o,o+u,color=BLUE),Line(o+u,o+u+v,color=GOLD),Line(o+u+v,o+v,color=BLUE),Line(o+v,o,color=GOLD));point=Dot(loc(.7+.45*(1+S),x=-.72,y=-.53,s=.48),radius=.055,color=GOLD);self.show(c,point,rt=.7)

   self.at(4);self.play(tiles.animate.set_opacity(.25),run_time=1.3)

   self.at(6);self.play(FadeOut(tiles),run_time=1.4)

   self.play(VGroup(c,point).animate.scale(2.6).move_to([0,.3,0]),run_time=.8)

   self.show(eq(r'z\sim z+mu+nv,\quad m,n\in\mathbb Z',y=-1.8,size=38,color=GOLD,width=13),txt('반복 구조를 담는 하나의 영역',y=-2.75,size=28,color=MINT,width=13),rt=.8)



for _i in range(1,16):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),dict(index=_i,__module__=__name__))

