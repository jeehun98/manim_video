"""Revised chapter 1: 107 seconds, equation-led continuous visual narrative."""
import json,os
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED,torus
from longforms.prime_geometry_00.scene import Intro,mesh
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_01_v2_assets'/os.environ.get('PRIME_ASSET','default')
ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts');config.frame_width=16;config.frame_height=9;config.background_color=BG

def plane(x=0,y=.35,s=.43,dy=1,n=5,ideal=False,principal=False):
 g=VGroup();o=np.array([x,y,0]);ny=min(n,int(2.15/(s*dy)))
 for a in range(-n,n+1):
  for b in range(-ny,ny+1):
   yes=(a%2==0 and b%2==0) if principal else (a-b)%2==0
   g.add(Dot(o+[a*s,b*s*dy,0],radius=.04 if ideal and yes else .025,color=GOLD if ideal and yes else '#475569'))
 g.add(Line(o+[-n*s-.15,0,0],o+[n*s+.15,0,0],color='#64748B',stroke_width=1),Line(o+[0,-2.18,0],o+[0,2.18,0],color='#64748B',stroke_width=1))
 return g

def points(p,d=1):return [(a,b) for a in range(-6,7) for b in range(-6,7) if a*a+d*b*b==p]
def norm(p=5,x=-3.5,y=.35,s=.46,d=1,physical=False,labels=True):
 sy=np.sqrt(d) if physical else 1;o=np.array([x,y,0]);g=plane(x,y,s,sy)
 pts=points(p,d);g.add(Ellipse(width=2*s*np.sqrt(p),height=2*s*sy*np.sqrt(p/d),color=MINT if pts else RED,stroke_width=2.5).move_to(o))
 for a,b in pts:g.add(Dot(o+[a*s,b*s*sy,0],radius=.065,color=MINT))
 if labels:g.add(eq(rf'a^2+{d if d!=1 else ""}b^2={p}',x,-2.45,33,width=6),txt(f'{len(pts)}개의 격자점 · '+('분해 가능' if pts else '분해되지 않음'),x,-2.9,24,MINT if pts else RED,width=6))
 return g

def expanded():
 o=np.array([-5.9,.5,0]);s=.75;g=VGroup()
 for a in range(11):
  for b in range(-2,3):g.add(Dot(o+[a*s,b*s,0],radius=.03,color=BLUE if b else '#64748B'))
 g.add(Line(o+[-.2,0,0],o+[7.7,0,0],color=MUTED,stroke_width=1.4),Line(o+[0,-2,0],o+[0,2,0],color=MUTED,stroke_width=1.4),Dot(o+[5*s,0,0],color=GOLD,radius=.09),eq('5',-2.15,1,34,color=GOLD),txt('Re',2.1,.7,20,MUTED,width=.5),txt('Im',-5.6,2.6,20,MUTED,width=.5))
 return g

def pair_vectors():
 o=np.array([-5.9,.5,0]);s=.75
 return VGroup(Arrow(o,o+[2*s,s,0],buff=0,color=MINT),Arrow(o,o+[2*s,-s,0],buff=0,color=PURPLE),eq('2+i',-4.3,1.65,32,color=MINT,width=2),eq('2-i',-4.3,-.7,32,color=PURPLE,width=2))

def ideal(x=-3.5,y=.25,s=.43,basis=0):
 o=np.array([x,y,0]);u=np.array([2*s,0,0]);v=np.array([(1+2*basis)*s,np.sqrt(5)*s,0])
 return VGroup(plane(x,y,s,np.sqrt(5),n=6,ideal=True),Polygon(o,o+u,o+u+v,o+v,color=PURPLE,fill_color=PURPLE,fill_opacity=.12),Arrow(o,o+u,buff=0,color=BLUE),Arrow(o,o+v,buff=0,color=GOLD))

def curve(a,b,c,x):
 mat=np.array([[a,b/2],[b/2,c]]);w,v=np.linalg.eigh(mat);root=v@np.diag(np.sqrt(7/w))@v.T;o=np.array([x,.4,0]);s=.49
 g=plane(x,.4,s,n=4);g.add(ParametricFunction(lambda t:o+np.r_[s*(root@np.array([np.cos(t),np.sin(t)])),0],t_range=[0,TAU],color=RED if a==1 else MINT))
 for m in range(-4,5):
  for n in range(-4,5):
   if a*m*m+b*m*n+c*n*n==7:g.add(Dot(o+[m*s,n*s,0],radius=.06,color=MINT))
 return g

def term(ko,en):return VGroup(txt(ko,y=-3.6,size=28,color=MINT),txt(en,y=-4.1,size=17,color=MUTED))

class Chapter(Intro):
 def construct(self):
  shot=DATA['scenes'][self.index-1];self.target_end=shot['end']-shot['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('01 · 수 체계의 확장과 산술적 구조',4.65,4.05,21,MINT,width=6.2),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(shot['title'],0,3.17,30),Line([-7.3,-3.28,0],[7.3,-3.28,0],color='#36465A',stroke_width=1))
  terms=[('소수와 소인수분해','Primes & Prime Factorization'),('수 체계의 확장','Extending the Number System'),('가우스 정수와 노름','Gaussian Integers & Norms'),('이차 잉여와 이차 상호법칙','Quadratic Residues & Quadratic Reciprocity'),('노름의 기하학','Geometry of the Norm'),('유일 인수분해의 실패','Failure of Unique Factorization'),('이데알 · 연산 대상의 확장','Ideals'),('이데알 격자와 이차 형식','Ideal Lattices & Quadratic Forms'),('동치 관계와 불변량','Equivalence & Invariants'),('복소 원환면','Complex Torus'),('대수적 정수론','Algebraic Number Theory')]
  self.add(term(*terms[self.index-1]));self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps(dict(scene=self.index,frames_checked=self.audit_frames,caption_width=0,caption_height=0,duration=self.time,caption_mode='separate SRT; equations and terminology on screen')),encoding='utf-8')
 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)
 def playpart(self):
  i=self.index
  if i==1:
   line=VGroup(Line([-6.5,1.7,0],[6.5,1.7,0],color=MUTED,stroke_width=1))
   dots={}
   for n in range(1,16):
    x=-6.5+.87*n;dots[n]=Dot([x,1.7,0],radius=.04,color=MUTED);line.add(dots[n],txt(str(n),x,2.1,20,MUTED,width=.5))
   self.play(Create(line),run_time=1.2);self.play(*[dots[n].animate.set_color(GOLD).scale(1.6) for n in [2,3,5,7,11,13]],run_time=1)
   self.at(4)
   tree=VGroup(eq('60',y=.7,size=48),Line([0,.35,0],[-2.6,-.5,0],color=MUTED),Line([0,.35,0],[2.6,-.5,0],color=MUTED),eq('12',-2.6,-.8,37),eq('5',2.6,-.8,37,color=GOLD))
   self.show(tree,rt=.65)
   leaves=VGroup(*[eq(str(n),x,-1.9,34,color=GOLD) for x,n in [(-4,2),(-2.6,2),(-1.2,3)]],*[Line([-2.6,-1.12,0],[x,-1.6,0],color=MUTED,stroke_width=1) for x in [-4,-2.6,-1.2]])
   self.show(leaves,rt=.65);self.show(eq(r'60=2^2\times3\times5',y=-2.65,size=35),txt('正の整数 2 以上'.replace('正の整数 2 以上','소수는 양의 정수 2 이상 · 1은 소수의 빈 곱'),5,.2,18,MUTED,width=3.2),rt=.6)
  elif i==2:
   full=expanded();base=VGroup(full[-6],full[-4],full[-3]);self.add(base)
   formula=eq(r'5=1\times5',4,.9,39,color=GOLD,width=5);self.show(formula,eq(r'\mathbb Z',4,2.1,35,color=MUTED),rt=.7)
   self.at(2);self.play(FadeIn(full),run_time=2);self.at(4)
   v=pair_vectors();self.show(v,rt=1.2);self.at(7)
   self.morph(formula,eq(r'5=(2+i)(2-i)',4,.9,37,color=MINT,width=5),1)
   self.show(eq(r'\mathbb Z\subset\mathbb Z[i]',4,-.4,34,width=5),txt('같은 수, 다른 산술적 구조',4,-1.5,26,INK,width=5),rt=.8)
  elif i==3:
   source=VGroup(expanded(),pair_vectors());self.add(source)
   g=norm(5);self.cross(source,g,2)
   self.show(eq(r'z=a+bi',3.5,2.2,36,color=BLUE,width=6),eq(r'(a+bi)(a-bi)',3.5,1.2,37,width=6),eq(r'\Downarrow',3.5,.4,30,width=6),eq(r'a^2+b^2=p',3.5,-.4,40,width=6),eq(r'r=\sqrt p',3.5,-1.6,38,color=GOLD,width=6),rt=1)
   self.at(4)
   # Draw a radius and sweep it around the circle without changing the lattice.
   o=np.array([-3.5,.35,0]);angle=ValueTracker(0);rad=always_redraw(lambda:Line(o,o+.46*np.sqrt(5)*np.array([np.cos(angle.get_value()),np.sin(angle.get_value()),0]),color=GOLD,stroke_width=2))
   self.add(rad);self.play(angle.animate.set_value(TAU),run_time=5,rate_func=linear);rad.clear_updaters();self.play(FadeOut(rad),run_time=.5)
   self.at(12);self.play(Indicate(g[-1],scale_factor=1,color=MINT),run_time=.8)
   self.at(15);other=norm(3);self.morph(g,other,1.2)
   self.show(txt('원이 지나는 정수점 ↔ 새로운 인수',3.5,-2.7,25,MINT,width=6),rt=.7)
  elif i==4:
   rings=[]
   for p,x in [(5,-3.6),(7,3.6)]:
    r=1.25;nodes={};g=VGroup(Circle(radius=r,color='#475569').move_to([x,.6,0]),txt(f'mod {p}',x,2.4,31))
    for n in range(p):
     a=PI/2-TAU*n/p;pt=np.array([x+r*np.cos(a),.6+r*np.sin(a),0]);nodes[n]=pt;g.add(Dot(pt,radius=.12,color='#334155'),txt(str(n),*pt[:2],20,width=.4))
    rings.append((p,g,nodes))
   self.show(*[g for p,g,n in rings],rt=1)
   for p,g,nodes in rings:
    paths=VGroup()
    for n in range(1,(p+1)//2):
     target=n*n%p
     if target!=n:paths.add(CurvedArrow(nodes[n],nodes[target],angle=.5,color=MINT,stroke_width=1.5,tip_length=.1))
    self.play(Create(paths),run_time=1)
    col=MINT if p==5 else RED;self.show(Circle(radius=.2,color=col).move_to(nodes[p-1]),txt('−1에 도달 가능' if p==5 else '−1에 도달 불가능',-3.6 if p==5 else 3.6,-1.2,27,col,width=6),rt=.5)
   self.show(eq(r'x^2\equiv-1\pmod p',y=-2.25,size=37),txt('직접 탐색에서 나머지의 규칙으로',y=-2.85,size=24,color=MUTED),rt=.7)
  elif i==5:
   # The left view uses physical imaginary distances; the right uses integer coefficients.
   self.add(norm(5,-3.6,s=.43,labels=False),norm(5,3.6,s=.43,labels=False));ring=eq(r'\mathbb Z[i]',y=2.6,size=31,color=BLUE)
   self.show(txt('실제 복소평면',-3.6,-2.35,26,MUTED,width=6),txt('정수 계수 좌표계',3.6,-2.35,26,MUTED,width=6),ring,rt=.6)
   self.at(2)
   old=[m for m in self.mobjects if isinstance(m,VGroup) and id(m) not in self.fixed_ids][:2]
   self.morph(VGroup(*old),VGroup(norm(5,-3.6,s=.43,d=5,physical=True,labels=False),norm(5,3.6,s=.43,d=5,physical=False,labels=False)),2.5)
   self.play(Transform(ring,eq(r'R=\mathbb Z[\sqrt{-5}]',y=2.6,size=31,color=PURPLE)),run_time=.4)
   self.show(eq(r'N(a+b\sqrt{-5})=a^2+5b^2',y=-2.85,size=31,width=13),rt=.7)
  elif i==6:
   self.show(eq('6',y=2.1,size=55,color=GOLD),rt=.7)
   branches=VGroup(Line([0,1.6,0],[-3.7,.7,0],color=MUTED),Line([0,1.6,0],[3.7,.7,0],color=MUTED))
   self.show(branches,rt=.7)
   left=eq(r'2\cdot3',-3.7,.2,50,color=BLUE,width=6);right=eq(r'(1+\sqrt{-5})(1-\sqrt{-5})',3.7,.2,35,color=GOLD,width=7)
   self.show(left,rt=.7);self.at(4);self.show(right,rt=.9)
   self.show(txt('どちらも'.replace('どちらも','어느 쪽도')+' 더 이상 비단위 원소의 곱으로 분해되지 않는다',y=-1.2,size=27,color=RED,width=13),eq(r'6=2\cdot3=(1+\sqrt{-5})(1-\sqrt{-5})',y=-2.3,size=34,width=13),eq(r'R=\mathbb Z[\sqrt{-5}]',y=-2.85,size=26,color=MUTED),rt=.8)
  elif i==7:
   g=plane(-3.6,.3,.43,np.sqrt(5));o=np.array([-3.6,.3,0]);p=Dot(o+[.86,0,0],radius=.09,color=GOLD)
   self.add(g);self.show(p,eq('2',-2.74,.85,36,color=GOLD),eq(r'R=\mathbb Z[\sqrt{-5}]',3.6,2,34,width=6),rt=.7)
   target=plane(3.6,.3,.43,np.sqrt(5),n=6,ideal=True,principal=True)
   self.at(2);self.play(FadeIn(target),run_time=1.5)
   self.show(eq(r'2\longrightarrow(2)=2R',3.6,-2.1,35,color=GOLD,width=6),eq(r'(2)=\{2r:r\in R\}',y=-2.85,size=31,width=13),txt('하나의 원소',-3.6,-2.1,26,MUTED,width=6),rt=.8)
  elif i==8:
   g=ideal();self.add(g);formula=eq(r'I=(2,1+\sqrt{-5})',3.6,2.1,34,color=GOLD,width=6);self.show(formula,rt=.7)
   self.show(eq(r'\frac{N(2x+(1+\sqrt{-5})y)}2',3.6,.8,36,width=6),eq(r'=2x^2+2xy+3y^2',3.6,-.5,35,color=MINT,width=6),txt('イデアルの指数 2 で正規化'.replace('イデアルの指数 2 で正規化','이데알의 지수 2로 정규화'),3.6,-1.6,25,MUTED,width=6),rt=.8)
   self.at(4.5)
   body=VGroup(*[m for m in self.mobjects if isinstance(m,VMobject) and id(m) not in self.fixed_ids])
   compare=VGroup(curve(1,0,5,-3.6),curve(2,2,3,3.6),eq(r'x^2+5y^2=7',-3.6,-1.95,33,color=RED,width=6),eq(r'2x^2+2xy+3y^2=7',3.6,-1.95,33,color=MINT,width=6),txt('정수해 없음',-3.6,-2.55,25,RED,width=6),txt('정수해 존재',3.6,-2.55,25,MINT,width=6))
   self.cross(body,compare,1.1);self.show(eq(r'2(1)^2+2(1)(1)+3(1)^2=7',y=-2.9,size=28,color=GOLD,width=13),rt=.7)
  elif i==9:
   base=ideal(x=-3.5,s=.42);self.add(base);f=eq(r'2x^2+2xy+3y^2',3.6,1.5,38,width=6);self.show(f,txt('동일한 격자 · 기저만 변경',3.6,.3,26,MUTED,width=6),eq(r'\Delta=b^2-4ac=-20',3.6,-1,33,color=GOLD,width=6),rt=.7)
   self.at(2);target=ideal(x=-3.5,s=.42,basis=1)
   self.play(Transform(base[1:],target[1:]),Transform(f,eq(r'2x^2+6xy+7y^2',3.6,1.5,38,width=6)),run_time=2)
   self.show(eq(r'(u,v)\longmapsto(u,u+v)',y=-2.1,size=34,width=13),eq(r'\det\begin{pmatrix}1&1\\0&1\end{pmatrix}=1',y=-2.8,size=20,color=MUTED,width=13),rt=.7)
  elif i==10:
   g=mesh(0);self.add(g);self.show(eq(r'\mathbb C/\Lambda',y=-2.45,size=39,color=PURPLE),rt=.4)
   self.play(Transform(g,mesh(1)),run_time=1.5);self.play(Transform(g,mesh(2)),run_time=1.8)
  elif i==11:
   left=VGroup(Line([-6.4,1.8,0],[-2.3,1.8,0],color=MUTED),*[Dot([-6.4+k*.5,1.8,0],color=GOLD if k==7 else MUTED,radius=.04) for k in range(9)],txt('정수',-4.4,2.4,27,MUTED,width=4))
   right=norm(5,4.4,1,.25,labels=False);right.scale(.65,about_point=[4.4,1,0])
   mid=ideal(-4.4,-.7,.2);mid.scale(.7,about_point=[-4.4,-.7,0])
   donut=torus(4.4,-1.3,.7)
   self.show(left,rt=.8);self.show(right,txt('수 체계',4.4,2.4,27,BLUE,width=4),rt=.8);self.show(mid,txt('이데알',-4.4,-2.55,27,GOLD,width=4),rt=.8);self.show(donut,txt('공간',4.4,-2.55,27,PURPLE,width=4),rt=.8)
   self.show(Arrow([-1.6,1.3,0],[1.6,1.3,0],buff=0,color=MUTED),Arrow([3.4,-.1,0],[-3.4,-.1,0],buff=0,color=MUTED),Arrow([-1.6,-1.5,0],[1.6,-1.5,0],buff=0,color=MUTED),rt=.8)
   self.at(7);self.show(txt('수 체계의 확장 → 산술적 성질의 변화 → 새로운 구조',y=-2.9,size=25,color=INK,width=14),rt=.8)
for _i in range(1,12):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
