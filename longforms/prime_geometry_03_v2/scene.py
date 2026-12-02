"""Arithmetic rules for splitting primes, at 26 supplied sentence boundaries."""
import json,os
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
from longforms.prime_geometry_00.scene import Intro
from longforms.prime_geometry_01_v2.scene import plane,norm,term
from longforms.prime_geometry_02_v2.scene import small
from longforms.prime_geometry_03.scene import Space,legendre,residues
HERE=Path(__file__).resolve().parent;DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_03_v2_assets'/os.environ.get('PRIME_ASSET','default');ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts');config.frame_width=16;config.frame_height=9;config.background_color=BG
COLORS=[MUTED,BLUE,GOLD,PURPLE]
def node(s,x,y,color=BLUE,r=.27):return VGroup(Circle(radius=r,color=color,fill_color=color,fill_opacity=.12,stroke_width=1.5).move_to([x,y,0]),txt(str(s),x,y,28,color,width=.6))
def graph(p,x,y=.45,r=1.2,target=None):
 space=Space(p,x,y,r,True);paths=VGroup()
 for n in range(1,p):
  k=n*n%p
  if k!=n:paths.add(CubicBezier(space.location(n),.55*space.location(n)+.45*np.array([x,y,0]),.55*space.location(k)+.45*np.array([x,y,0]),space.location(k),color=GOLD if k==target else '#475569',stroke_width=1.7 if k==target else .8))
  else:paths.add(Circle(radius=.1,color=BLUE,stroke_width=.8).move_to(space.location(n)))
 g=VGroup(paths,space)
 if target is not None:g.add(Circle(radius=.16,color=MINT if target%p in residues(p) else RED,stroke_width=2.4).move_to(space.location(target)))
 return g

def stretched(t):
 x=-3.5;y=.2;s=.4;g=VGroup();ny=int(2/(s*t))
 for a in range(-6,7):
  for b in range(-ny,ny+1):g.add(Dot([x+a*s,y+b*s*t,0],radius=.028,color='#64748B'))
 o=np.array([x,y,0]);g.add(Line(o+[-2.65,0,0],o+[2.65,0,0],color='#475569',stroke_width=1),Line(o+[0,-2.1,0],o+[0,2.1,0],color='#475569',stroke_width=1),Polygon(o,o+[s,0,0],o+[s,s*t,0],o+[0,s*t,0],color=GOLD,fill_color=GOLD,fill_opacity=.12),Arrow(o,o+[s,0,0],buff=0,color=BLUE),Arrow(o,o+[0,s*t,0],buff=0,color=GOLD))
 return g
class Chapter(Intro):
 def construct(self):
  shot=DATA['scenes'][self.index-1];self.target_end=shot['end']-shot['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('03 · 소수의 분해와 나머지의 규칙',4.65,4.05,21,MINT,width=6.2),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(shot['title'],0,3.17,30),Line([-7.3,-3.28,0],[7.3,-3.28,0],color='#36465A',stroke_width=1))
  terms=[('기하학적 탐색에서 산술적 판별로','From Geometric Search to Arithmetic'),('합동식과 나머지','Congruence & Remainders'),('제곱수의 나머지','Squares Modulo 4'),('필요조건을 얻는 과정','A Necessary Condition'),('나머지 연산을 통한 판별','Arithmetic Tests'),('노름 방정식을 나머지로 해석하기','The Norm Equation Modulo p'),('곱셈 역원을 이용한 변환','Using a Multiplicative Inverse'),('이차 잉여','Quadratic Residues'),('제곱 연산으로 도달 가능한 값','The Image of Squaring'),('홀수 소수의 분해 조건','A Criterion for Odd Primes'),('두 소수 사이의 이차 잉여 관계','Relations between Two Odd Primes'),('다른 수 체계를 조사할 도구','A Tool for Other Number Systems'),('기저의 변화와 새로운 격자','Changing a Lattice Basis')]
  self.add(term(*terms[self.index-1]));self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps(dict(scene=self.index,frames_checked=self.audit_frames,caption_width=0,caption_height=0,duration=self.time,caption_mode='separate SRT; equation-led')),encoding='utf-8')
 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)
 def playpart(self):
  i=self.index
  if i==1:
   g=VGroup(*[small(p,x,y) for p,x,y in [(3,-4.8,1.5),(5,0,1.5),(7,4.8,1.5),(11,-4.8,-.8),(13,0,-.8),(17,4.8,-.8)]])
   self.show(g,rt=1.2);self.at(7);self.show(txt('원을 직접 그리지 않고도 알아낼 수 있을까?',y=-2.8,size=30,color=GOLD,width=13),rt=1)
  elif i==2:
   g=VGroup(Line([-6.7,1.6,0],[6.7,1.6,0],color=MUTED,stroke_width=1));dots={}
   for n in range(16):
    x=-6.6+n*.88;dots[n]=Dot([x,1.6,0],radius=.05,color=COLORS[n%4]);g.add(dots[n],txt(str(n),x,2.05,23,COLORS[n%4],width=.6))
   self.show(g,rt=1)
   boxes=VGroup(*[RoundedRectangle(width=3.4,height=.85,corner_radius=.07,color='#475569',stroke_width=1).move_to([-5.28+j*3.52,1.75,0]) for j in range(4)])
   self.show(boxes,rt=.7);self.at(4)
   groups=VGroup()
   for r,x in enumerate([-4.8,-1.6,1.6,4.8]):
    groups.add(node(r,x,.1,COLORS[r]),eq(rf'{r},\ {r+4},\ {r+8},\ {r+12}',x,-.8,29,width=2.8))
   self.show(groups,eq(r'n=4k+r,\quad r\in\{0,1,2,3\}',y=-2.4,size=36,width=13),rt=1)
  elif i==3:
   top=VGroup(*[node(r,x,1.9,COLORS[r]) for r,x in enumerate([-5.4,-1.8,1.8,5.4])]);self.show(top,rt=.8)
   squares=VGroup(*[eq(str(r*r),x,.65,40,color=COLORS[r],width=1) for r,x in enumerate([-5.4,-1.8,1.8,5.4])]);self.show(squares,rt=.8)
   bottom=VGroup(node(0,-2,-1.15,MUTED,.35),node(1,2,-1.15,BLUE,.35));self.show(bottom,rt=.7)
   curves=VGroup()
   for r,x in enumerate([-5.4,-1.8,1.8,5.4]):
    dest=-2 if r%2==0 else 2;curves.add(CubicBezier([x,.2,0],[x,-.4,0],[dest,-.5,0],[dest,-.8,0],color=MUTED if r%2==0 else BLUE,stroke_width=2))
   self.play(Create(curves),run_time=1.3);self.show(eq(r'n^2\equiv0\ \text{or}\ 1\pmod4',y=-2.5,size=36,color=GOLD,width=13),rt=.7)
  elif i==4:
   table=VGroup()
   for a in [0,1]:
    for b in [0,1]:
     x=-4.5+1.8*b;y=1.2-1.5*a;col=MINT if a+b==1 else MUTED
     table.add(RoundedRectangle(width=1.5,height=1.2,corner_radius=.1,color=col,fill_color=col,fill_opacity=.08).move_to([x,y,0]),eq(rf'{a}+{b}={a+b}',x,y,31,color=col,width=1.3))
   self.show(table,eq(r'a^2,b^2\equiv0\ \text{or}\ 1\pmod4',3.1,1.8,32,width=6.3),rt=.9)
   self.show(eq(r'a^2+b^2\equiv0,1,2\pmod4',3.1,.55,35,width=6.3),eq(r'\not\equiv3\pmod4',3.1,-.55,35,color=RED,width=6.3),rt=.9)
   self.at(5);self.show(txt('p > 2인 소수는 홀수',-3.6,-1.7,26,MUTED,width=6),eq(r'p=a^2+b^2\ \Longrightarrow\ p\equiv1\pmod4',y=-2.55,size=36,color=MINT,width=13),txt('현재까지 얻은 것은 필요조건',3.1,-1.7,25,GOLD,width=6),rt=.8)
  elif i==5:
   left=VGroup();right=VGroup()
   for p,y,expression in [(5,1.5,'2^2+1^2'),(13,.1,'3^2+2^2'),(17,-1.3,'4^2+1^2')]:
    a=small(p,-5,y);a.scale(.5,about_point=[-5,y,0]);left.add(a,eq(rf'{p}={expression}',-2.8,y,32,color=MINT,width=3.7))
   for p,y in [(3,1.5),(7,.1),(11,-1.3)]:
    a=small(p,2,y);a.scale(.5,about_point=[2,y,0]);right.add(a,eq(rf'{p}\equiv3\pmod4',4.4,y,29,color=RED,width=4))
   self.show(left,eq('p=4k+1',-3.6,2.6,30,color=MINT,width=6),rt=1)
   self.at(7);self.show(right,eq('p=4k+3',3.6,2.6,30,color=RED,width=6),rt=1)
   self.at(13)
   old=VGroup(*[m for m in self.mobjects if isinstance(m,VMobject) and id(m) not in self.fixed_ids])
   new=VGroup(eq('p=10007',-3.6,1.7,46,color=GOLD,width=6),eq(r'|a|,|b|\le100',-3.6,.5,36,width=6),eq(r'201\times201=40401',-3.6,-.7,36,width=6),txt('직접 확인할 수많은 좌표 후보',-3.6,-1.65,25,MUTED,width=6),eq(r'10007=4\times2501+3',3.6,1.2,35,width=6.2),eq(r'10007\bmod4=3',3.6,0,39,color=RED,width=6.2),txt('정수해 불가능',3.6,-1.3,30,RED,width=6),txt('나머지 한 번으로 존재 불가능을 판별',y=-2.6,size=28,color=GOLD,width=13))
   self.cross(old,new,1)
  elif i==6:
   self.show(norm(5,-3.6,s=.44,labels=False),eq(r'p\bmod4',3.5,1.6,43,width=6),txt('소수를 4로 나눈 나머지',3.5,.65,25,MUTED,width=6),rt=.9)
   self.at(6);self.show(eq(r'\Downarrow',3.5,-.2,34,width=6),eq(r'(a^2+b^2)\bmod p',3.5,-1.2,38,color=GOLD,width=6),eq(r'a^2+b^2=p',y=-2.55,size=41,color=MINT,width=13),rt=.9)
  elif i==7:
   f=eq(r'a^2+b^2=p',-3.4,1.9,42,width=6);self.add(f)
   self.show(txt('p는 홀수 소수',3.5,2.2,25,MUTED,width=6),rt=.7)
   self.show(eq(r'a^2+b^2\equiv0\pmod p',-3.4,.65,36,width=6.5),rt=.8)
   self.at(5);self.show(eq(r'a^2\equiv-b^2\pmod p',-3.4,-.55,36,width=6.5),txt('b ≢ 0 (mod p)이므로 역원이 존재',3.5,1.1,25,MINT,width=6),eq(r'bb^{-1}\equiv1\pmod p',3.5,.05,32,width=6),rt=.8)
   self.show(eq(r'(ab^{-1})^2\equiv-1\pmod p',-3.4,-1.8,36,color=GOLD,width=6.5),eq(r'2\times7\equiv1\pmod{13}',3.5,-1.05,31,width=6),eq(r'(3\times7)^2\equiv8^2\equiv-1\pmod{13}',3.5,-2.05,29,width=6.5),rt=.8)
   self.show(eq(r'x=ab^{-1}\quad\Longrightarrow\quad x^2\equiv-1\pmod p',y=-2.85,size=29,color=MINT,width=13),rt=.7)
  elif i==8:
   g=graph(5,-3.5,.4,1.4);self.show(g,eq(r'x\longmapsto x^2\pmod5',3.4,1.8,36,width=6),rt=.8)
   self.show(txt('제곱 연산의 상: {0, 1, 4}',3.4,.5,29,INK,width=6),txt('이차 잉여: {1, 4}',3.4,-.65,31,MINT,width=6),txt('0을 제외한 제곱수의 나머지',3.4,-1.8,25,MUTED,width=6),rt=.9)
  elif i==9:
   left=graph(5,-3.6,.55,1.18,4);self.show(left,eq(r'-1\equiv4\pmod5',-3.6,-1.35,34,width=6),eq(r'2^2\equiv3^2\equiv-1\pmod5',-3.6,-2.3,31,color=MINT,width=6.3),rt=.9)
   self.at(7);right=graph(7,3.6,.55,1.18,6);self.show(right,eq(r'-1\equiv6\pmod7',3.6,-1.35,34,width=6),txt('제곱수의 나머지 {0,1,2,4}에 6은 없다',3.6,-2.3,25,RED,width=6.3),rt=.9)
  elif i==10:
   primes=[3,5,7,11,13,17,19,23,29];table=VGroup()
   for x,s in [(-6.2,'p'),(-4.9,'p mod 4'),(-3.1,'−1은 이차 잉여?'),(-.95,'격자점')]:table.add(txt(s,x,2.35,20,MUTED,width=2.1))
   for j,p in enumerate(primes):
    y=1.8-j*.4;ok=legendre(-1,p)==1;col=MINT if ok else RED
    table.add(eq(str(p),-6.2,y,24,color=col,width=1),eq(str(p%4),-4.9,y,24,color=col,width=1),txt('✓' if ok else '×',-3.1,y,25,col,width=1),eq('8' if ok else '0',-.95,y,24,color=col,width=1))
   self.show(table,eq(r'2=1^2+1^2',-3.6,-1.95,25,color=MUTED,width=6),txt('르장드르 기호: +1은 잉여, −1은 비잉여',3.6,2.65,20,MUTED,width=6.2),rt=1.2)
   self.show(eq(r'\left(\frac{-1}{p}\right)=(-1)^{(p-1)/2}',3.6,1.7,35,color=GOLD,width=6.2),txt('홀수 소수 p · −1의 이차 잉여 보충법칙',3.6,.65,23,MUTED,width=6.2),eq(r'p=4k+1\ \Rightarrow\ +1',3.6,-.35,31,color=MINT,width=6.2),eq(r'p=4k+3\ \Rightarrow\ -1',3.6,-1.3,31,color=RED,width=6.2),rt=.9)
   self.at(9);self.show(eq(r'p=a^2+b^2\iff p\equiv1\pmod4',y=-2.5,size=34,color=MINT,width=13),txt('페르마의 두 제곱수 정리 · 홀수 소수 p · 정리의 결과',y=-2.9,size=20,color=MUTED,width=13),rt=.8)
  elif i==11:
   left=graph(13,-3.6,.65,1.15,5);self.show(left,eq(r'x^2\equiv5\pmod{13}',-3.6,-1.25,34,width=6.5),eq(r'\left(\frac5{13}\right)=-1',-3.6,-2.0,30,color=RED,width=6),rt=1)
   self.at(6);right=graph(5,3.6,.65,1.15,3);self.show(right,eq(r'x^2\equiv13\equiv3\pmod5',3.6,-1.25,32,width=6.3),eq(r'\left(\frac{13}5\right)=\left(\frac35\right)=-1',3.6,-2.0,30,color=RED,width=6.3),rt=1.2)
   self.show(Arrow([-1.9,.65,0],[1.9,.65,0],buff=0,color=GOLD),rt=.8)
   self.at(13);name=txt('이차 상호법칙',y=2.6,size=30,color=GOLD,width=13);self.show(name,rt=.7)
   self.at(16);self.show(txt('서로 다른 홀수 소수 p, q',0,1.8,19,MUTED,width=3.7),eq(r'\left(\frac pq\right)\left(\frac qp\right)=(-1)^{(p-1)(q-1)/4}',y=-2.75,size=24,color=GOLD,width=13),rt=.8)
  elif i==12:
   g=VGroup()
   for d,x in [(1,-5),(2,0),(5,5)]:
    s=.3;o=np.array([x,.7,0]);g.add(plane(x,.7,s,n=6),Ellipse(width=2*np.sqrt(29)*s,height=2*np.sqrt(29/d)*s,color=BLUE).move_to(o),eq(rf'a^2+{d if d!=1 else ""}b^2=p',x,-1.5,30,width=4.6),eq(rf'x^2\equiv-{d}\pmod p',x,-2.35,29,color=GOLD,width=4.6))
   self.show(g,rt=1.1);self.show(txt('합동식은 분석 도구 · 일반적인 원소 분해의 충분조건은 아니다',y=-2.95,size=23,color=MUTED,width=14),rt=.8)
  elif i==13:
   t=ValueTracker(1);g=always_redraw(lambda:stretched(t.get_value()));self.add(g)
   self.show(eq(r'(1,i)',3.5,1.7,40,color=BLUE,width=6),eq(r'\mathbb Z[i]\longrightarrow\mathbb Z[\sqrt{-5}]',3.5,.3,35,width=6.4),txt('실제 복소평면의 허수 방향 기저',3.5,-1,26,MUTED,width=6),rt=.8)
   self.at(6);self.play(t.animate.set_value(np.sqrt(5)),run_time=2.5,rate_func=smooth);g.clear_updaters()
   self.show(eq(r'(1,i\sqrt5)=(1,\sqrt{-5})',3.5,-2.2,34,color=GOLD,width=6.4),rt=.6)
for _i in range(1,14):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
