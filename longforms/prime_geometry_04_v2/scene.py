"""Failure of unique factorization: prove irreducibility before concluding."""
import json,os
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
from longforms.prime_geometry_00.scene import Intro
from longforms.prime_geometry_01_v2.scene import plane,norm,term
HERE=Path(__file__).resolve().parent;DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_04_v2_assets'/os.environ.get('PRIME_ASSET','default');ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts');config.frame_width=16;config.frame_height=9;config.background_color=BG
ELEMENTS=['2','3',r'1+\sqrt{-5}',r'1-\sqrt{-5}'];NORMS=[4,9,6,6];XS=[-5.4,-1.8,1.8,5.4]
def box(s,x,y,col=BLUE,w=2.9,size=36):return VGroup(RoundedRectangle(width=w,height=.72,corner_radius=.09,color=col,stroke_width=1.7,fill_color=col,fill_opacity=.08).move_to([x,y,0]),eq(s,x,y,size,color=col,width=w-.25))
def stop(x,y,color=RED):return VGroup(Line([x,y+.25,0],[x,y,0],color=color,stroke_width=2.5),Line([x-.22,y,0],[x+.22,y,0],color=color,stroke_width=2.5))
class FactorizationTree(VGroup):
 def __init__(self,questions=False,stops=False,norms=False):
  super().__init__();self.cards=VGroup();self.add(box('6',0,2.2,GOLD,1.5,49),Line([0,1.83,0],[0,1.4,0],color=MUTED),Line([-5.4,1.4,0],[5.4,1.4,0],color=MUTED,stroke_width=1.2))
  for j,(s,x) in enumerate(zip(ELEMENTS,XS)):
   c=BLUE if j<2 else MINT;self.cards.add(box(s,x,.55,c,size=33));self.add(Line([x,1.4,0],[x,.92,0],color=MUTED,stroke_width=1.2))
   if norms:self.add(eq(rf'N={NORMS[j]}',x,-.35,30,color=GOLD,width=3))
   if stops:self.add(stop(x,-1.2))
   if questions:
    self.add(DashedLine([x,.15,0],[x,-.35,0],color=MUTED),DashedLine([x,-.35,0],[x-.45,-.9,0],color=MUTED),DashedLine([x,-.35,0],[x+.45,-.9,0],color=MUTED),txt('?',x-.45,-1.2,34,GOLD,width=.5),txt('?',x+.45,-1.2,34,GOLD,width=.5))
  self.add(txt('첫 번째 분해',-3.6,1.75,22,BLUE,width=3),txt('두 번째 분해',3.6,1.75,22,MINT,width=3),self.cards)
def physical(x=-3.5,y=.3,s=.42,d=5):return plane(x,y,s,np.sqrt(d),n=6)
def at(a,b,x=-3.5,y=.3,s=.42):return np.array([x+s*a,y+s*np.sqrt(5)*b,0])
def conjugates():
 o=at(0,0);return VGroup(physical(),Arrow(o,at(1,1),buff=0,color=BLUE),Arrow(o,at(1,-1),buff=0,color=MINT),Dot(at(1,1),color=BLUE,radius=.065),Dot(at(1,-1),color=MINT,radius=.065),eq(r'1+\sqrt{-5}',-2,1.65,31,color=BLUE,width=3.5),eq(r'1-\sqrt{-5}',-2,-1.1,31,color=MINT,width=3.5))
def normrow():
 g=VGroup()
 for s,n,x in zip(ELEMENTS,NORMS,XS):g.add(box(s,x,1.6,BLUE if x<0 else MINT,size=31),Arrow([x,1.12,0],[x,.35,0],buff=0,color=GOLD),eq(str(n),x,-.1,45,color=GOLD,width=2))
 return g
class MultiplicativeNormDiagram(VGroup):
 def __init__(self):
  super().__init__()
  self.add(box(r'\alpha,\beta',-4,1.65,BLUE,3.4,36),box(r'\alpha\beta',0,1.65,MINT,2.8,36),box(r'N(\alpha),N(\beta)',-4,-.55,GOLD,3.4,31),box(r'N(\alpha\beta)',0,-.55,GOLD,2.8,31),Arrow([-2.15,1.65,0],[-1.55,1.65,0],buff=0,color=MUTED),Arrow([-2.15,-.55,0],[-1.55,-.55,0],buff=0,color=MUTED),Arrow([-4,1.15,0],[-4,-.05,0],buff=0,color=GOLD),Arrow([0,1.15,0],[0,-.05,0],buff=0,color=GOLD),eq('N',-4.5,.55,30,color=GOLD,width=.7),eq('N',-.5,.55,30,color=GOLD,width=.7))
def normfactor(s,n,pair):
 return VGroup(box(s,0,2,BLUE,4,36),Arrow([0,1.5,0],[0,.85,0],buff=0,color=GOLD),eq(str(n),y=.45,size=49,color=GOLD),Line([0,.02,0],[-2,-.9,0],color=MUTED),Line([0,.02,0],[2,-.9,0],color=MUTED),box(str(pair[0]),-2,-1.2,RED,2.2,42),box(str(pair[1]),2,-1.2,RED,2.2,42),txt('필요한 인수의 노름',y=-2.15,size=25,color=MUTED),eq(r'N(\alpha)>1,\quad N(\beta)>1',y=-2.8,size=31,width=13))
def ellipse(n,x=-3.6,y=.3,s=.7,color=RED):return Ellipse(width=2*s*np.sqrt(n),height=2*s*np.sqrt(n/5),color=color,stroke_width=2.5).move_to([x,y,0])
class Chapter(Intro):
 def construct(self):
  shot=DATA['scenes'][self.index-1];self.target_end=shot['end']-shot['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('04 · 수 체계의 확장과 유일분해의 실패',4.65,4.05,21,MINT,width=6.2),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(shot['title'],0,3.17,30),Line([-7.3,-3.28,0],[7.3,-3.28,0],color='#36465A',stroke_width=1))
  terms=[('산술적 성질은 그대로 유지될까?','Do Arithmetic Properties Persist?'),('소인수분해의 유일성','Unique Prime Factorization'),('서로 다른 두 인수분해의 발견','Two Factorizations of the Same Number'),('아직 끝나지 않은 검증','The Factors Still Need to Be Examined'),('복소수에서 음이 아닌 정수로','From Complex Numbers to Nonnegative Integers'),('노름의 곱셈성','Multiplicativity of the Norm'),('네 개의 문제를 두 개로','Reducing Four Questions to Two'),('타원과 부등식으로 정수해를 제한한다','Restricting Integer Solutions'),('분해 불가능성의 증명 완료','Indecomposability Established'),('유일분해의 실패','Failure of Unique Factorization'),('수 체계의 확장은 산술적 성질을 바꾼다','Extension Changes Arithmetic Structure'),('곱셈을 수행하는 대상의 변화','Changing the Objects We Multiply')]
  self.add(term(*terms[self.index-1]));self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps(dict(scene=self.index,frames_checked=self.audit_frames,caption_width=0,caption_height=0,duration=self.time,caption_mode='separate SRT; equation-led')),encoding='utf-8')
 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)
 def playpart(self):
  i=self.index
  if i==1:
   g=VGroup()
   for d,x in [(1,-5),(2,0),(5,5)]:
    s=.28;o=np.array([x,.6,0]);g.add(plane(x,.6,s,np.sqrt(d),n=6),Polygon(o,o+[s,0,0],o+[s,s*np.sqrt(d),0],o+[0,s*np.sqrt(d),0],color=GOLD,fill_color=GOLD,fill_opacity=.1),eq(r'\mathbb Z[i]' if d==1 else rf'\mathbb Z[\sqrt{{-{d}}}]',x,-1.95,31,width=4))
   self.show(g,rt=1);self.at(6);self.cross(g,VGroup(physical(),eq(r'R=\mathbb Z[\sqrt{-5}]',3.4,1.6,37,color=PURPLE,width=6),txt('유일분해도 유지될까?',3.4,.25,29,GOLD,width=6)),1);self.show(eq(r'N(a+b\sqrt{-5})=a^2+5b^2',y=-2.75,size=33,width=13),rt=.8)
  elif i==2:
   root=box('6',0,2,GOLD,1.7,51);self.show(root,rt=.7)
   self.play(Create(Line([0,1.6,0],[-2.8,.6,0],color=MUTED)),Create(Line([0,1.6,0],[2.8,.6,0],color=MUTED)),run_time=1)
   a=box('2',-2.8,.1,BLUE,2.2,46);b=box('3',2.8,.1,MINT,2.2,46);self.show(a,b,stop(-2.8,-.8,MUTED),stop(2.8,-.8,MUTED),rt=.8)
   self.at(5);self.play(Swap(a,b),run_time=1.2);self.show(eq(r'2\times3=3\times2',y=-1.6,size=45,width=13),rt=.7)
   self.at(10);self.show(txt('순서를 바꾸어도 같은 소수들',y=-2.65,size=29,color=MINT,width=13),rt=.7)
  elif i==3:
   g=conjugates();self.show(g,rt=1)
   f=eq(r'(1+\sqrt{-5})(1-\sqrt{-5})',3.4,2.05,35,width=6.5);self.show(f,eq(r'R=\mathbb Z[\sqrt{-5}]',y=-2.7,size=33,color=MUTED,width=13),rt=.8)
   self.at(10)
   expanded=eq(r'1-\sqrt{-5}+\sqrt{-5}-(\sqrt{-5})^2',3.4,.8,31,width=6.5);self.show(expanded,rt=1)
   self.show(eq(r'-\sqrt{-5}+\sqrt{-5}=0',3.4,-.35,31,color=MINT,width=6.5),rt=.9)
   self.at(17);self.show(eq(r'1-(-5)=6',3.4,-1.5,43,color=GOLD,width=6),rt=.8)
   self.at(20)
   self.morph(f,eq(r'6=2\times3',3.4,2.05,40,color=BLUE,width=6),.7)
   # Keep the conjugate product visible below the unchanged integer factorization.
   self.show(eq(r'= (1+\sqrt{-5})(1-\sqrt{-5})',3.4,1.5,31,color=MINT,width=6.5),rt=.6)
  elif i==4:
   self.show(FactorizationTree(questions=True),rt=1)
   self.show(txt('서로 다른 두 분해 ≠ 유일분해의 실패',y=-2.15,size=31,color=GOLD,width=13),rt=.8)
   self.at(6);self.show(eq(r'\text{Use }N(z)=z\bar z',y=-2.85,size=29,color=MINT,width=13),rt=.7)
  elif i==5:
   self.add(conjugates());self.show(eq(r'z=a+b\sqrt{-5}',3.4,2.1,36,width=6),eq(r'N(z)=z\bar z=a^2+5b^2',3.4,.8,36,color=GOLD,width=6.5),rt=1)
   self.show(eq(r'\operatorname{Re}z=a,\quad\operatorname{Im}z=b\sqrt5',3.4,-.5,30,width=6.5),txt('b는 √−5의 정수 계수',3.4,-1.65,26,MUTED,width=6),rt=.9)
   self.at(10)
   body=VGroup(*[m for m in self.mobjects if isinstance(m,VMobject) and id(m) not in self.fixed_ids]);mapping=normrow();self.cross(body,mapping,1)
   self.show(eq(r'N(2)=4,\quad N(3)=9',y=-1.5,size=36,color=GOLD,width=13),rt=.6)
   self.at(13);self.show(eq(r'N(1+\sqrt{-5})=N(1-\sqrt{-5})=6',y=-2.6,size=34,color=GOLD,width=13),rt=.8)
  elif i==6:
   diagram=MultiplicativeNormDiagram();self.show(diagram,rt=1)
   proof=VGroup(eq(r'N(\alpha\beta)=(\alpha\beta)\overline{\alpha\beta}',4.6,2,30,width=4.8),eq(r'=\alpha\beta\bar\alpha\bar\beta',4.6,.95,30,width=4.8),eq(r'=(\alpha\bar\alpha)(\beta\bar\beta)',4.6,-.1,30,width=4.8),eq(r'=N(\alpha)N(\beta)',4.6,-1.15,30,color=GOLD,width=4.8))
   self.at(4);self.play(LaggedStart(*[FadeIn(m) for m in proof],lag_ratio=.25),run_time=2.5)
   self.show(eq(r'N(\alpha\beta)=N(\alpha)N(\beta)',y=-2.55,size=40,color=GOLD,width=13),rt=.9)
  elif i==7:
   g=normfactor('2',4,(2,2));self.show(g,rt=.9)
   self.show(txt('0이 아닌 비단위원\n⇔ 노름 > 1',4.8,1.15,23,MUTED,width=3.4),eq(r'N(u)=1\iff u=\pm1',-4.8,1.15,27,width=3.4),rt=.7)
   self.at(7);g=self.cross(g,normfactor('3',9,(3,3)),.9);self.at(10);g2=normfactor(r'1\pm\sqrt{-5}',6,(2,3))
   self.cross(g,g2,.9)
  elif i==8:
   o=np.array([-3.6,.3,0]);s=.7
   geometry=VGroup(plane(-3.6,.3,s,n=4),ellipse(2,color=BLUE),ellipse(3,color=RED),txt('정수 계수 좌표 (a, b)',-3.6,2.7,23,MUTED,width=6))
   self.show(geometry,rt=1);panel=VGroup(eq(r'a^2+5b^2=2',3.4,1.8,39,color=BLUE,width=6),eq(r'a^2+5b^2=3',3.4,.6,39,color=RED,width=6));self.show(panel,rt=.8)
   self.at(5);rows=VGroup(DashedLine([-6.4,1,0],[-.8,1,0],color=GOLD),DashedLine([-6.4,-.4,0],[-.8,-.4,0],color=GOLD),txt('b = 1',-.95,1.35,23,GOLD,width=1.4),txt('b = −1',-.95,-.75,23,GOLD,width=1.4))
   self.show(rows,rt=.7);p1=VGroup(eq(r'|b|\ge1\Rightarrow5b^2\ge5',3.4,1.8,34,color=GOLD,width=6.5),eq(r'a^2+5b^2\ge5',3.4,.6,38,color=GOLD,width=6.5));self.cross(panel,p1,.7)
   self.at(8);threshold=VGroup(DashedVMobject(ellipse(5,color=MUTED)),Dot(o+[0,s,0],color=GOLD,radius=.055),Dot(o+[0,-s,0],color=GOLD,radius=.055));self.show(threshold,rt=.7)
   self.at(10);p2=VGroup(eq(r'N=2,3\Rightarrow b=0',3.4,1.8,38,color=MINT,width=6.5),txt('実数軸だけ'.replace('実数軸だけ','実수축의 정수점만 남는다').replace('実','실'),3.4,.6,27,MUTED,width=6));self.cross(p1,p2,.7)
   self.at(16)
   axis=VGroup(Line([-6.2,.3,0],[-1,.3,0],color=MUTED),*[Dot([-3.6+a,.3,0],radius=.055,color=MUTED) for a in range(-2,3)],*[eq(str(a),-3.6+a,-.2,25,width=.7) for a in range(-2,3)],*[eq(str(a*a),-3.6+a,-.95,24,color=MUTED,width=.7) for a in range(-2,3)])
   roots=VGroup()
   for n,col,y in [(2,BLUE,1.1),(3,RED,1.8)]:
    for sign in [-1,1]:
     x=-3.6+sign*np.sqrt(n);roots.add(Circle(radius=.075,color=col,stroke_width=2).move_to([x,.3,0]),DashedLine([x,.45,0],[x,y-.2,0],color=col,stroke_width=1),eq(rf'{"-" if sign<0 else ""}\sqrt{{{n}}}',x,y,25,color=col,width=1))
   self.cross(VGroup(geometry,rows,threshold),VGroup(axis,roots),1)
   p3=VGroup(eq(r'b=0\Rightarrow a^2=2\ \text{or}\ 3',3.4,1.8,36,width=6.5),txt('정수의 제곱은 0, 1, 4, …',3.4,.6,28,MUTED,width=6),txt('정수해가 존재하지 않는다',3.4,-.6,30,RED,width=6));self.cross(p2,p3,.8)
   self.show(eq(r'1<\sqrt2<\sqrt3<2',y=-2.55,size=40,color=RED,width=13),rt=.8)
  elif i==9:
   g=normrow();self.show(g,rt=.8)
   splits=VGroup()
   for x,n in zip(XS,NORMS):
    text=r'2\times2' if n==4 else r'3\times3' if n==9 else r'2\times3';splits.add(eq(text,x,-1.1,31,color=MUTED,width=2.8),Line([x-.75,-.85,0],[x+.75,-1.35,0],color=RED,stroke_width=3))
   self.show(splits,txt('필요한 노름 2·3인 원소가 없다',y=-1.9,size=28,color=RED,width=13),rt=.8)
   self.at(7);self.show(txt('기약원 · Irreducible Element',y=-2.4,size=30,color=MINT,width=13),txt('두 비단위원의 곱으로 분해할 수 없는, 0이 아닌 비단위원',y=-2.95,size=19,color=MUTED,width=14),rt=.7)
  elif i==10:
   self.show(FactorizationTree(stops=True,norms=True),rt=1)
   self.show(txt('첫 번째 인수의 노름: 4, 9',-3.6,-1.9,27,BLUE,width=6.2),txt('두 번째 인수의 노름: 6, 6',3.6,-1.9,27,MINT,width=6.2),rt=.8)
   self.at(6);self.show(txt('단위원을 곱해도 노름은 유지된다 → 서로 동반이 아니다',y=-2.8,size=25,color=RED,width=14),rt=.7)
  elif i==11:
   self.show(norm(5,-3.6,s=.4,labels=False),eq(r'\mathbb Z[i]',-3.6,2.65,32,color=BLUE,width=6),eq(r'5=(2+i)(2-i)',-3.6,-2.2,34,color=MINT,width=6),rt=.9)
   self.at(3);right=FactorizationTree(stops=True,norms=False);right.scale(.43).move_to([3.6,.5,0]);self.show(right,eq(r'R=\mathbb Z[\sqrt{-5}]',3.6,2.65,31,color=PURPLE,width=6),txt('유일분해 성질의 실패',3.6,-2.2,29,RED,width=6),rt=.9)
   self.show(txt('새로운 가능성과 기존 성질의 상실',y=-2.85,size=26,color=GOLD,width=13),rt=.7)
  elif i==12:
   tree=FactorizationTree(stops=True);self.add(tree);question=txt('유일성을 되찾을 다른 방법은?',y=-2.5,size=31,color=GOLD,width=13);self.show(question,rt=.8)
   self.at(5)
   left=physical(-3.6,.3,.36);right=physical(3.6,.3,.36);o=np.array([-3.6,.3,0]);dot=Dot(o+[.72,0,0],color=GOLD,radius=.08)
   new=VGroup(left,right,dot,eq('2',-2.88,.85,35,color=GOLD,width=1),eq(r'2\in R',-3.6,-2.25,35,width=6),txt('하나의 원소',-3.6,2.65,27,MUTED,width=6),txt('원소가 생성하는 집합',3.6,2.65,27,MINT,width=6))
   self.cross(VGroup(tree,question),new,1)
   selected=VGroup(*[Dot([3.6+.36*a,.3+.36*np.sqrt(5)*b,0],radius=.05,color=GOLD) for a in range(-6,7,2) for b in [-2,0,2]])
   self.play(LaggedStart(*[GrowFromCenter(m) for m in selected],lag_ratio=.04),run_time=1.2)
   o=np.array([3.6,.3,0]);u=np.array([.72,0,0]);v=np.array([0,.72*np.sqrt(5),0]);self.show(Polygon(o,o+u,o+u+v,o+v,color=GOLD,fill_color=GOLD,fill_opacity=.1),eq(r'2R=\{2r:r\in R\}',3.6,-2.25,34,color=GOLD,width=6.5),eq(r'\alpha\longmapsto\alpha R',y=-2.85,size=30,color=MINT,width=13),rt=.8)
for _i in range(1,13):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
