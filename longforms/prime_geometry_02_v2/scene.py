"""Gaussian integers and norms: 128 seconds at the supplied narration boundaries."""
import json,os
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
from longforms.prime_geometry_00.scene import Intro
from longforms.prime_geometry_01_v2.scene import plane,points,norm,term
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_02_v2_assets'/os.environ.get('PRIME_ASSET','default');ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts');config.frame_width=16;config.frame_height=9;config.background_color=BG
O=np.array([-3.6,.35,0]);S=.53

def pos(z,o=O,s=S):return np.array(o)+s*np.array([complex(z).real,complex(z).imag,0])
def vec(z,color=GOLD,o=O,s=S):return Arrow(o,pos(z,o,s),buff=0,color=color,stroke_width=3)
def pair():return VGroup(plane(*O[:2],S),vec(2+1j,BLUE),vec(2-1j,MINT),Dot(pos(2+1j),color=BLUE,radius=.065),Dot(pos(2-1j),color=MINT,radius=.065),eq('2+i',-1.95,1.2,32,color=BLUE,width=2),eq('2-i',-1.95,-.5,32,color=MINT,width=2))
def small(p,x,y):
 s=.18;g=VGroup()
 for a in range(-4,5):
  for b in range(-4,5):g.add(Dot([x+a*s,y+b*s,0],radius=.014,color='#475569'))
 g.add(Line([x-.85,y,0],[x+.85,y,0],color='#475569',stroke_width=1),Line([x,y-.85,0],[x,y+.85,0],color='#475569',stroke_width=1),Circle(radius=s*np.sqrt(p),color=MINT if points(p) else RED,stroke_width=2).move_to([x,y,0]))
 g.add(*[Dot([x+a*s,y+b*s,0],radius=.035,color=MINT) for a,b in points(p)],eq(rf'p={p}',x,y-1.1,27,color=MINT if points(p) else RED,width=3))
 return g
class Chapter(Intro):
 def construct(self):
  shot=DATA['scenes'][self.index-1];self.target_end=shot['end']-shot['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('02 · 가우스 정수와 노름',4.65,4.05,21,MINT,width=6.2),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(shot['title'],0,3.17,30),Line([-7.3,-3.28,0],[7.3,-3.28,0],color='#36465A',stroke_width=1))
  terms=[('가우스 정수','Gaussian Integers'),('연산에 대한 닫힘','Closure under Addition & Multiplication'),('수 체계에 따라 달라지는 인수분해','Factorization in Different Number Systems'),('켤레복소수','Complex Conjugates'),('복소수 곱셈 · 회전과 확대','Complex Multiplication'),('노름 · 거리의 제곱','Norm — Squared Distance'),('노름에서 격자점으로','From a Norm to Lattice Points'),('원 위의 격자점','Lattice Points on a Circle'),('가우스 정수에서도 소수인 3','3 Remains Prime in the Gaussian Integers'),('산술 · 대수 · 기하의 연결','Arithmetic, Algebra & Geometry'),('기하학적 관찰에서 나머지의 규칙으로','From Geometry to Remainders')]
  self.add(term(*terms[self.index-1]));self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps(dict(scene=self.index,frames_checked=self.audit_frames,caption_width=0,caption_height=0,duration=self.time,caption_mode='separate SRT; equation-led')),encoding='utf-8')
 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)
 def playpart(self):
  i=self.index
  if i==1:
   o=O;s=S
   real=VGroup(Line(pos(-5),pos(5),color=MUTED,stroke_width=1),*[Dot(pos(a),color=MUTED,radius=.035) for a in range(-5,6)],*[eq(str(a),*pos(a-.05-.55j)[:2],size=19,width=.4) for a in range(-4,5)])
   self.add(real);imag=Line(pos(-4j),pos(4j),color=BLUE,stroke_width=1.2);self.play(Create(imag),run_time=2)
   self.at(3);grid=plane(*o[:2],s);self.show(grid,txt('Re',-.6,.6,20,MUTED,width=.6),txt('Im',-3.3,2.65,20,MUTED,width=.6),rt=2)
   self.show(vec(2+1j),Dot(pos(2+1j),color=GOLD,radius=.065),eq('2+i',-1.9,1.3,32,color=GOLD,width=2),rt=1)
   self.show(eq(r'a,b\in\mathbb Z',3.5,1.4,39,width=6),eq(r'\mathbb Z[i]=\{a+bi:a,b\in\mathbb Z\}',3.5,.1,35,color=BLUE,width=6.4),rt=.9)
   self.at(12);self.show(txt('실수부와 허수부가 모두 정수',3.5,-1.4,27,INK,width=6),rt=.7)
  elif i==2:
   self.add(plane(*O[:2],S));z1=vec(2+1j,BLUE);z2=vec(1+1j,MINT);self.show(z1,z2,rt=.6)
   f=eq(r'(2+i)+(1+i)=3+2i',3.4,1.5,35,width=6.2);self.show(f,rt=.6)
   moved=z2.copy();self.add(moved);self.play(moved.animate.shift(S*np.array([2,1,0])),run_time=1)
   result=vec(3+2j);self.play(GrowArrow(result),run_time=.8);self.at(4)
   self.play(FadeOut(moved),FadeOut(result),Transform(f,eq(r'(2+i)(1+i)=1+3i',3.4,1.5,35,width=6.2)),run_time=.5)
   tr=ValueTracker(0);moving=always_redraw(lambda:vec((2+1j)*abs(1+1j)**tr.get_value()*np.exp(1j*np.angle(1+1j)*tr.get_value())))
   self.add(moving);self.play(tr.animate.set_value(1),run_time=2);moving.clear_updaters()
   self.show(txt('연산 결과도 정수 격자점',3.4,.1,28,MINT,width=6),eq(r'z_1+z_2,\ z_1z_2\in\mathbb Z[i]',3.4,-1.2,34,color=MINT,width=6),rt=.7)
  elif i==3:
   self.show(txt('정수',-3.6,2.5,29,MUTED,width=6),txt('가우스 정수',3.6,2.5,29,BLUE,width=6),eq('5',-3.6,1.6,52,color=GOLD),eq('5',3.6,1.6,52,color=GOLD),rt=.8)
   self.at(6)
   left=VGroup(Line([-3.6,1.2,0],[-5,.25,0],color=MUTED),Line([-3.6,1.2,0],[-2.2,.25,0],color=MUTED),eq('1',-5,-.2,41),eq('5',-2.2,-.2,41,color=GOLD),eq(r'5=1\times5',-3.6,-1.35,34,width=6),txt('단위를 제외한 비자명한 분해 불가',-3.6,-2,24,RED,width=6))
   self.show(left,rt=1.2);self.at(13)
   right=VGroup(Line([3.6,1.2,0],[2.1,.25,0],color=MUTED),Line([3.6,1.2,0],[5.1,.25,0],color=MUTED),eq('2+i',2.1,-.2,39,color=BLUE,width=2.5),eq('2-i',5.1,-.2,39,color=MINT,width=2.5),eq(r'(2+i)(2-i)=4-i^2=5',3.6,-1.35,32,color=GOLD,width=6.5),txt('새로운 비자명한 분해',3.6,-2,24,MINT,width=6))
   self.show(right,rt=1.3)
  elif i==4:
   g=pair();self.show(g,rt=.7);self.at(2)
   self.show(DashedLine(pos(2+1j),pos(2-1j),color=MUTED),eq(r'z=2+i,\quad\bar z=2-i',3.4,1.8,34,width=6.2),rt=.7)
   theta=np.arctan(.5)
   self.play(Create(Arc(radius=.7,start_angle=0,angle=theta,arc_center=O,color=BLUE)),Create(Arc(radius=.7,start_angle=-theta,angle=theta,arc_center=O,color=MINT)),run_time=.8)
   self.show(eq(r'|z|=|\bar z|=\sqrt5',3.4,.4,37,color=GOLD,width=6.2),eq(r'\arg z=\theta,\quad\arg\bar z=-\theta',3.4,-1,31,width=6.2),txt('実軸対称'.replace('実軸対称','실수축 대칭')+' · 같은 거리',3.4,-2.3,27,MUTED,width=6),rt=.8)
  elif i==5:
   self.add(pair());theta=np.arctan(.5);z=2+1j
   ghost=DashedLine(O,pos(z),color=BLUE,stroke_width=2);self.add(ghost)
   t=ValueTracker(0);rho=ValueTracker(np.sqrt(5));moving=always_redraw(lambda:vec(rho.get_value()*np.exp(1j*(theta+t.get_value()))))
   self.add(moving);formula=eq(r'2-i=\sqrt5e^{-i\theta}',3.4,2.1,36,color=MINT,width=6);self.show(formula,eq(r'\theta=\arctan(1/2)',3.4,1.15,30,width=6),rt=.8)
   self.at(2);self.play(t.animate.set_value(-theta),run_time=3,rate_func=smooth)
   self.show(eq(r'\theta+(-\theta)=0',3.4,.2,35,color=BLUE,width=6),rt=.5)
   self.play(rho.animate.set_value(5),run_time=2.5);moving.clear_updaters()
   self.at(9)
   self.show(Dot(pos(5),color=GOLD,radius=.08),eq('5',-.6,.8,35,color=GOLD,width=.8),eq(r'\sqrt5\times\sqrt5=5',3.4,-.8,36,color=GOLD,width=6),rt=.7)
   self.show(eq(r'(\sqrt5e^{i\theta})(\sqrt5e^{-i\theta})=5',y=-2.4,size=37,width=13),txt('회전은 상쇄 · 거리의 제곱이 실수축에 남는다',y=-2.95,size=25,color=MUTED,width=13),rt=.9)
  elif i==6:
   self.add(plane(*O[:2],S));a=3;b=2;z=a+b*1j
   triangle=VGroup(Line(O,pos(a),color=BLUE),Line(pos(a),pos(z),color=BLUE),vec(z),Square(side_length=.15,color=MUTED).move_to(pos(a)+[-.075,.075,0]),eq('a',-2.8,-.1,30,color=BLUE,width=1),eq('b',-1.7,.9,30,color=BLUE,width=1),eq('a+bi',-1.3,1.7,31,color=GOLD,width=2),eq('|z|',-3.3,1.1,30,color=GOLD,width=1))
   self.show(triangle,eq(r'z=a+bi',3.4,2.1,36,width=6),rt=.8)
   self.show(eq(r'z\bar z=(a+bi)(a-bi)',3.4,1.1,34,width=6.2),eq(r'N(z)=z\bar z=a^2+b^2',3.4,0,36,color=GOLD,width=6.2),rt=.9)
   self.at(5);self.show(eq(r'|z|=\sqrt{a^2+b^2}',3.4,-1.2,33,width=6),eq(r'N(z)=|z|^2\in\mathbb Z_{\ge0}',y=-2.35,size=36,color=GOLD,width=13),rt=.8)
   self.show(eq(r'N(1+i)=2,\quad N(2+i)=5,\quad N(3+2i)=13',y=-2.95,size=26,width=14),rt=.6)
  elif i==7:
   g=VGroup();selected=VGroup()
   for a in range(-3,4):
    for b in range(-3,4):
     n=a*a+b*b;v=np.array([-3.6+a*.6,.25+b*.6,0]);m=VGroup(Dot(v,radius=.18,color='#243246'),txt(str(n),*v[:2],size=17,color=MUTED,width=.35));g.add(m)
     if n==5:selected.add(VGroup(Dot(v,radius=.2,color=MINT),txt('5',*v[:2],size=19,color=BG,width=.35)))
   self.show(g,eq(r'N(z)=5',3.5,1.1,45,color=GOLD,width=6),txt('同じノルム'.replace('同じノルム','같은 노름')+' 5인 점들을 선택',3.5,-.3,27,MINT,width=6),rt=.8)
   self.at(2);self.show(selected,rt=.8)
  elif i==8:
   self.add(plane(*O[:2],S));o=O;ang=ValueTracker(np.angle(2+1j));rad=always_redraw(lambda:Line(o,pos(np.sqrt(5)*np.exp(1j*ang.get_value())),color=GOLD,stroke_width=3));self.add(rad)
   self.show(eq(r'N(a+bi)=5',3.5,2.1,37,color=GOLD,width=6),eq(r'a^2+b^2=5',3.5,1,40,width=6),eq(r'|a+bi|=\sqrt5',3.5,-.1,37,width=6),rt=.8)
   self.at(2);c=Circle(radius=S*np.sqrt(5),color=MINT).move_to(o)
   self.play(ang.animate.increment_value(TAU),Create(c),run_time=3,rate_func=linear);rad.clear_updaters()
   dots=VGroup(*[Dot(pos(a+1j*b),radius=.07,color=MINT) for a,b in points(5)]);self.show(dots,txt('8개의 정수 격자점',3.5,-1.35,29,MINT,width=6),rt=.8)
   self.at(8);self.show(vec(2+1j,BLUE),vec(2-1j,MINT),DashedLine(pos(2+1j),pos(2-1j),color=MUTED),rt=.7)
   self.show(eq(r'(2+i)(2-i)=5',y=-2.35,size=38,color=GOLD,width=13),eq(r'z\bar z=5\quad\text{for all 8 points}',y=-2.95,size=26,color=MUTED,width=13),rt=.8)
  elif i==9:
   old=norm(5,-3.6,s=S,labels=False);self.add(old);g=norm(3,-3.6,s=S,labels=False)
   self.morph(old,g,1.5);self.show(eq(r'a^2+b^2=3',3.4,1.8,40,color=RED,width=6),txt('원의 둘레 위 정수점: 0개',3.4,.6,28,RED,width=6),rt=.8)
   self.at(5);self.show(eq(r'N(3)=9=3\times3',3.4,-.6,32,width=6),txt('비자명한 분해에는 노름 3인 원소가 필요',3.4,-1.6,24,MUTED,width=6),txt('3은 가우스 정수에서도 소수',y=-2.8,size=30,color=RED,width=13),rt=.8)
  elif i==10:
   self.show(txt('산술적 문제',-4.8,2.3,29,BLUE,width=4),txt('대수적 문제',0,2.3,29,GOLD,width=4),txt('기하학적 문제',4.8,2.3,29,MINT,width=4),rt=.8)
   self.show(eq(r'p=(a+bi)(a-bi)',-4.8,1.1,31,width=4.5),txt('소수가 분해되는가?',-4.8,-.1,26,INK,width=4.5),rt=.9)
   self.show(eq(r'p=a^2+b^2',0,1.1,37,width=4.2),txt('두 제곱수의 합인가?',0,-.1,26,INK,width=4.5),rt=.9)
   self.show(small(5,4.8,.6),txt('원 위에 격자점이 있는가?',4.8,-1,24,INK,width=4.5),rt=.9)
   self.show(Arrow([-2.5,.7,0],[-1.9,.7,0],buff=0,color=GOLD),Arrow([2.0,.7,0],[2.7,.7,0],buff=0,color=GOLD),rt=.6)
   self.at(8);self.show(eq(r'5=(2+i)(2-i)\quad\longleftrightarrow\quad5=2^2+1^2',y=-2.25,size=35,width=13),txt('같은 문제를 서로 다른 언어로 표현한다',y=-2.95,size=25,color=MUTED,width=13),rt=.8)
  elif i==11:
   g=VGroup(*[small(p,x,y) for p,x,y in [(3,-4.8,1.5),(5,0,1.5),(7,4.8,1.5),(11,-4.8,-.8),(13,0,-.8),(17,4.8,-.8)]])
   self.show(g,rt=1);q=txt('모든 소수의 원을 직접 그려야 할까?',y=-2.8,size=29,color=GOLD,width=13);self.show(q,rt=.7)
   self.at(6)
   primes=[3,5,7,11,13,17,19,23,29];line=VGroup(Line([-6.4,1.8,0],[6.4,1.8,0],color=MUTED))
   for k,p in enumerate(primes):
    x=-6.4+k*1.6;col=MINT if p%4==1 else RED;line.add(Dot([x,1.8,0],color=col,radius=.05),eq(str(p),x,2.2,27,width=1));target=np.array([-3.3,-.8,0]) if p%4==1 else np.array([3.3,-.8,0]);line.add(CubicBezier([x,1.6,0],[x,.8,0],[target[0],.1,0],target,color=col,stroke_width=1.2))
   line.add(eq('4k+1',-3.3,-1.3,42,color=MINT,width=5),eq('4k+3',3.3,-1.3,42,color=RED,width=5),txt('홀수 소수를 나눈 나머지의 규칙',y=-2.55,size=28,color=INK,width=13))
   self.cross(VGroup(g,q),line,1.2)
for _i in range(1,12):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
