"""162-second Gaussian arithmetic chapter, with independent replaceable shots."""
import json,os,textwrap
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,grid,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
from longforms.prime_geometry_00.scene import Intro,residue
from longforms.prime_geometry_01.scene import Record,points
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_02_assets'/os.environ.get('PRIME_ASSET','default')
ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts')
config.frame_width=16;config.frame_height=9;config.background_color=BG
def point(z,o=(-3.3,.4),s=.43):return np.array([o[0]+s*z.real,o[1]+s*z.imag,0])
def vector(z,color=GOLD,o=(-3.3,.4),s=.43):return Arrow(point(0j,o,s),point(z,o,s),buff=0,color=color,stroke_width=3)
def standard():
 return VGroup(grid(-3.3,.4,.43,5),Circle(radius=np.sqrt(13)*.43,color=MUTED).move_to(point(0j)),vector(2+3j,PURPLE),Dot(point(2+3j),color=PURPLE,radius=.075),eq('2+3i',-1.6,2.05,32,color=PURPLE),txt('Re',-.75,.4,23,MUTED),txt('Im',-3.3,2.65,23,MUTED))
def wide(o=(-5.8,.3),s=.38):
 g=VGroup()
 for a in range(-1,17):
  for b in range(-5,6):g.add(Dot(point(complex(a,b),o,s),radius=.02,color='#475569'))
 g.add(Line(point(-1j*0-1,o,s),point(16,o,s),color='#475569'),Line(point(-5j,o,s),point(5j,o,s),color='#475569'))
 return g
def local():
 # Coordinates are translated so q=3+i is the centre of a unit Voronoi square.
 g=VGroup();q=np.array([-3.5,.3,0]);u=2.0
 for a in range(-1,2):
  for b in range(-1,2):
   z=q+[a*u,b*u,0];g.add(Dot(z,radius=.035,color=MUTED))
 g.add(Square(side_length=u,color=MINT,fill_color=MINT,fill_opacity=.08).move_to(q),Dot(q,color=MINT,radius=.075),txt('q = 3+i',-3.5,-1.15,25,MINT,width=3))
 return g
def quotient():return np.array([-3.5-.4*2.0,.3-.2*2.0,0])
def plus_one(n,x,unit=.27,y=.7):
 g=VGroup(*[Square(side_length=unit,fill_color=BLUE,fill_opacity=.75,stroke_color=BG,stroke_width=1).move_to([x+(a-(n-1)/2)*unit,y+(b-(n-1)/2)*unit,0]) for a in range(n) for b in range(n)])
 g.add(Square(side_length=unit,color=GOLD,fill_color=GOLD,fill_opacity=.9).move_to([x+(n+2)*unit/2,y-(n-1)*unit/2,0]))
 return g
def box(s,x,y,color=BLUE,width=2.3):
 return VGroup(RoundedRectangle(width=width,height=.8,corner_radius=.1,color=color,fill_color=color,fill_opacity=.12),eq(s,size=37,color=color,width=width-.3)).move_to([x,y,0])
def theorem():
 return VGroup(txt('페르마의 두 제곱수 정리',y=2.3,size=34),eq(r'p\equiv1\pmod4\quad\Longleftrightarrow\quad p=a^2+b^2',y=1.25,size=41,width=13,color=GOLD),txt('홀수 소수 p에 대하여',y=.45,size=24,color=MUTED),*[Record(p,x,-.8,True,unit=.11) for p,x in [(5,-5.1),(13,-1.7),(17,1.7),(29,5.1)]],txt('짝수 소수 2 = 1²+1²는 별도 · 4개의 격자점',y=-2.7,size=23,color=MUTED))
def orbit_background():return VGroup(grid(-3.3,.4,.43,5),Circle(radius=np.sqrt(13)*.43,color=MUTED).move_to(point(0j)))
class Chapter(Intro):
 def construct(self):
  row=DATA['lines'][self.index-1];self.target_end=row['end']-row['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('02 · 가우스 정수와 소수의 분해',4.9,4.05,21,MINT,width=6),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(DATA['scenes'][self.index-1]['title'],0,3.17,30))
  cap=VGroup(*[txt(s,size=26,width=13.7) for s in textwrap.wrap(row['text'],width=62,break_long_words=False)]).arrange(DOWN,buff=.12).move_to([0,-3.77,0]);assert cap.width<14 and cap.height<1.12
  self.add(RoundedRectangle(width=14.7,height=1.25,corner_radius=.1,stroke_width=0,fill_color='#080D14',fill_opacity=.95).move_to([0,-3.77,0]),cap)
  self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps({'scene':self.index,'frames_checked':self.audit_frames,'caption_width':cap.width,'caption_height':cap.height,'duration':self.time}),encoding='utf-8')
 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)
 def multiply(self,z,w,o=(-3.3,.4),s=.43,duration=2.2):
  tracker=ValueTracker(0);rho=abs(w);angle=np.angle(w)
  arrow=always_redraw(lambda:vector(z*rho**tracker.get_value()*np.exp(1j*angle*tracker.get_value()),GOLD,o,s))
  self.add(arrow);self.play(tracker.animate.set_value(1),run_time=duration,rate_func=smooth);arrow.clear_updaters();return arrow
 def playpart(self):
  i=self.index
  if i==1:
   g=standard();self.add(g,eq('p=13',3.2,1.2,46),eq(r'r=\sqrt{13}',3.2,-.1,40))
   self.play(ShowPassingFlash(Circle(radius=np.sqrt(13)*.43,color=MINT).move_to(point(0j)),time_width=.4),run_time=1.4)
  elif i==2:
   g=standard();self.add(g);o=point(0j);a=point(2);z=point(2+3j)
   self.play(GrowArrow(Arrow(o,a,buff=0,color=BLUE)),Write(eq('2',-2.87,.05,28,color=BLUE)),run_time=.8)
   self.play(GrowArrow(Arrow(a,z,buff=0,color=PURPLE)),Write(eq('3i',-2.1,1,28,color=PURPLE)),run_time=.8)
   self.show(eq('z=2+3i',3.2,.5,48,color=GOLD),rt=.8)
  elif i==3:
   g=standard();self.add(g);w=wide();self.cross(g,w,.7)
   z=vector(2+3j,MINT,(-5.8,.3),.38);self.show(z,eq('2+3i',-4.35,1.9,27,color=MINT),rt=.5)
   conjugate=z.copy();self.add(conjugate);self.play(Transform(conjugate,vector(2-3j,PURPLE,(-5.8,.3),.38)),run_time=.8)
   self.show(eq('2-3i',-4.4,-1.4,27,color=PURPLE),rt=.4)
   self.multiply(2+3j,2-3j,(-5.8,.3),.38,2.1)
   self.show(eq(r'(2+3i)(2-3i)=4+9=13',3.6,.7,39,width=6),eq('13',-.85,-.2,30,color=GOLD),txt('각도는 상쇄 · 길이는 곱해진다',3.6,-.8,24,width=6),rt=.6)
  elif i==4:
   g=standard();self.add(g);self.play(Indicate(g[2],color=GOLD,scale_factor=1.03),run_time=.8)
   self.show(eq(r'|z|=\sqrt{13}',3.2,1.2,40),eq(r'N(z)=|z|^2=z\bar z=13',3.2,-.1,40,color=GOLD,width=6.8),txt('노름 = 원점에서의 거리의 제곱',3.2,-1.5,26,width=6.5),rt=1)
  elif i==5:
   g=grid(-3.3,.4,.43,5);self.add(g)
   self.play(*[d.animate.set_color(BLUE if abs(d.get_center()[1]-.4)<.01 else PURPLE) for d in g[:-2]],run_time=1.1)
   self.show(eq(r'\mathbb Z\subset\mathbb Z[i]',3.2,1.3,44),eq(r'\mathbb Z[i]=\{a+bi:a,b\in\mathbb Z\}',3.2,-.1,34,width=6.8),eq('1+i',-2.3,1.05,26,color=PURPLE),eq('-2-2i',-4.45,-.7,26,color=PURPLE),rt=1.1)
  elif i==6:
   g=orbit_background();self.add(g);self.show(vector(2+3j,MINT),vector(2-3j,PURPLE),rt=1)
   f1=eq('13=2^2+3^2',3.2,1.6,42);f2=eq('13=(2+3i)(2-3i)',3.2,.4,38,width=6.6);self.show(f1,f2,rt=1)
   self.at(3);self.play(Transform(f1,eq(r'p=a^2+b^2',3.2,1.6,42)),Transform(f2,eq(r'p=(a+bi)(a-bi)',3.2,.4,40,width=6.6)),run_time=1)
   self.show(txt('격자점의 존재 ↔ 가우스 정수의 인수분해',0,-2.45,29,width=13),rt=.8)
  elif i==7:
   line=NumberLine(x_range=[0,14,1],length=12,include_numbers=True,font_size=22).move_to([0,.5,0]);self.play(Create(line),run_time=.7)
   for a,b,col in [(0,4,BLUE),(4,8,BLUE),(8,12,BLUE),(12,13,GOLD)]:
    segment=Line(line.n2p(a)+UP*.45,line.n2p(b)+UP*.45,color=col,stroke_width=5);self.play(Create(segment),run_time=.4)
   self.show(eq(r'13=4\times3+1',y=-1.1,size=44),eq(r'0\le r<4',y=-2.2,size=37,color=GOLD),rt=.7)
  elif i==8:
   o=(-5,.3);s=.35;g=wide(o,s);self.add(g)
   self.show(vector(7+5j,MINT,o,s),vector(3+1j,BLUE,o,s),eq(r'z=7+5i,\quad w=3+i',3.5,1.8,35,width=6.5),rt=.8)
   self.multiply(7+5j,1/(3+1j),o,s,1.8)
   self.show(eq(r'\frac{7+5i}{3+i}=2.6+0.8i',3.5,.3,42,color=PURPLE,width=6.7),txt('실수부와 허수부가 정수가 아니다',3.5,-1.2,25,RED,width=6.7),rt=.8)
  elif i==9:
   g=local();self.add(g);actual=Dot(quotient(),radius=.075,color=PURPLE);self.show(actual,txt('정확한 몫 2.6+0.8i',-3.5,2.65,27,PURPLE,width=5),rt=.7)
   self.play(Create(Arrow(np.array([-3.5,.3,0]),quotient(),buff=0,color=GOLD)),run_time=.8)
   self.show(eq(r'\left|\frac zw-q\right|^2=0.2',3.3,1.2,40,width=6.6),eq(r'\le\left(\frac12\right)^2+\left(\frac12\right)^2=\frac12',3.3,-.3,39,color=GOLD,width=6.6),rt=.9)
   self.at(3.7);probe=Dot(np.array([-3.5,.3,0]),color=GOLD,radius=.06);self.show(probe,txt('노란 보조점: 일반적인 오차 범위',3.3,-1.6,23,MUTED,width=6.6),rt=.5)
   for delta in [(-.4,.4),(.5,.5)]:self.play(probe.animate.move_to(np.array([-3.5,.3,0])+np.array([delta[0]*2.0,delta[1]*2.0,0])),run_time=.7)
   self.show(Line([-3.5,.3,0],[-2.5,.3,0],color=BLUE),Line([-2.5,.3,0],[-2.5,1.3,0],color=BLUE),eq(r'd_{\max}=1/\sqrt2',3.3,-2.65,32,color=MINT,width=6),rt=.7)
  elif i==10:
   self.add(grid(-3.3,.4,.5,4));self.show(vector(3+1j,BLUE,(-3.3,.4),.5),Circle(radius=np.sqrt(10)*.5,color=BLUE).move_to(point(0j,(-3.3,.4),.5)),rt=.6)
   self.multiply(-.4-.2j,3+1j,(-3.3,.4),.5,1.4)
   self.show(vector(-1-1j,GOLD,(-3.3,.4),.5),Circle(radius=np.sqrt(2)*.5,color=GOLD).move_to(point(0j,(-3.3,.4),.5)),eq(r'r=z-qw=w\varepsilon=-1-i',3.3,1.5,36,width=6.6),eq(r'N(r)\le\frac12N(w)<N(w)',3.3,.1,38,color=GOLD,width=6.8),eq('2<10',3.3,-1.4,45,color=MINT),rt=.9)
  elif i==11:
   o=(-3.3,.3);s=.24;self.add(grid(-3.3,.3,.3,6));rings=VGroup(*[Circle(radius=np.sqrt(n)*s,color=c).move_to(point(0j,o,s)) for n,c in [(74,MUTED),(10,BLUE),(2,GOLD)]])
   self.play(Create(rings[0]),Create(vector(7+5j,MUTED,o,s)),run_time=1)
   self.play(Create(rings[1]),Create(vector(3+1j,BLUE,o,s)),run_time=.8)
   f=eq(r'7+5i=(3+i)(3+i)+(-1-i)',3.2,1.6,34,width=6.8);self.show(f,rt=.8)
   self.play(Create(rings[2]),Create(vector(-1-1j,GOLD,o,s)),run_time=.8)
   self.show(eq(r'3+i=(-1-i)(-2+i)+0',3.2,.2,34,width=6.8),eq(r'74>10>2>0',3.2,-1.1,39,color=GOLD),eq(r'\gcd(7+5i,3+i)\sim1+i',0,-2.55,35,width=13),rt=1)
  elif i==12:
   items=[('정사각형 격자',r'|z/w-q|^2\le1/2',MINT),('유클리드 나눗셈',r'N(r)<N(w)',BLUE),('유클리드 영역',r'\mathrm{Euclidean\ domain}',PURPLE),('유일 인수분해',r'\mathrm{UFD}',GOLD)]
   for k,(name,formula,col) in enumerate(items):
    x=(k-1.5)*3.6;g=VGroup(box(str(k+1),x,.9,col,width=1.1),txt(name,x,-.1,26,col,width=3.4),eq(formula,x,-1.1,30,width=3.35));self.show(g,rt=.7)
    if k:self.play(Create(Arrow([x-2.8,.9,0],[x-.8,.9,0],color=MUTED)),run_time=.25)
   self.show(txt('단위인자와 인수의 순서를 제외한 유일성',y=-2.5,size=27,color=MUTED),rt=.5)
  elif i==13:
   self.add(Record(13,-3.5,.6,True,.25),Record(11,3.5,.6,True,.25))
   self.show(txt('나머지 1: 존재성은 아직 남은 문제',-3.5,-1.5,26,GOLD,width=6.5),txt('나머지 3: 표현 불가능',3.5,-1.5,26,MINT,width=6.5),rt=.8)
  elif i==14:
   for n,x in [(1,-5.6),(2,-2.8),(3,0),(4,2.8),(5,5.6)]:
    self.show(plus_one(n,x,.23),eq(rf'{n}^2+1={n*n+1}',x,-1,30,width=2.6),rt=.35)
   self.show(eq('t^2+1',y=2.2,size=39,color=GOLD),rt=.4)
  elif i==15:
   self.add(plus_one(2,-3.5,.45),plus_one(5,3.1,.28));self.show(eq('2^2+1=5',-3.5,-.8,39),eq(r'5^2+1=26=13\cdot2',3.2,-.8,37,width=6),rt=.7)
   cells=VGroup(*[Square(side_length=.26,color=BLUE if j<13 else MINT,fill_color=BLUE if j<13 else MINT,fill_opacity=.7).move_to([-1.56+(j%13)*.26,-1.55-(j//13)*.4,0]) for j in range(26)])
   self.play(LaggedStart(*[GrowFromCenter(c) for c in cells],lag_ratio=.025),run_time=1)
   self.show(eq(r'2^2\equiv-1\pmod5',-3.5,-2.65,34,color=GOLD,width=6),eq(r'5^2\equiv-1\pmod{13}',3.5,-2.65,34,color=GOLD,width=6),rt=.7)
  elif i==16:
   f=eq(r'p=4k+1,\qquad(p-1)!\equiv-1\pmod p',y=2.1,size=36,width=13);self.show(f,txt('윌슨 정리',5.5,1.5,21,MUTED,width=2.5),rt=.7)
   top=VGroup(*[box(str(n),-5.25+(n-1)*.95,.8,BLUE,.8) for n in range(1,13)])
   for a in top:a.scale(.7)
   self.show(top,rt=.7)
   # The second half of 1,...,12 becomes -6,...,-1 modulo 13.
   self.play(*[Transform(top[n-1],box(str(n-13),-5.25+(n-1)*.95,.8,PURPLE,.8).scale(.7)) for n in range(7,13)],run_time=.8)
   self.show(eq(r'(p-1)!\equiv(-1)^{2k}((2k)!)^2\pmod p',y=-.5,size=38,width=13),rt=.8)
   self.show(eq(r't=(2k)!\quad\Longrightarrow\quad t^2\equiv-1\pmod p',y=-1.8,size=39,color=GOLD,width=13),txt('2k는 짝수이므로 음수 부호들이 상쇄된다',y=-2.65,size=23,color=MUTED),rt=.8)
  elif i==17:
   f=eq('t^2+1',3.2,1.4,48);self.add(grid(-3.3,.4,.4,5),f)
   self.play(Transform(f,eq('t^2-i^2',3.2,1.4,48)),run_time=.8);self.play(Transform(f,eq('(t+i)(t-i)',3.2,1.4,44)),run_time=.8)
   self.play(Create(vector(5+1j,MINT,(-3.3,.4),.4)),Create(vector(5-1j,PURPLE,(-3.3,.4),.4)),run_time=1)
   self.show(eq('26=(5+i)(5-i)',3.2,-.3,39,width=6.6),txt('t=5인 구체적인 예',3.2,-1.5,25,MUTED,width=6),rt=.7)
  elif i==18:
   self.add(eq(r'\frac{(5+i)(5-i)}{13}=2\in\mathbb Z[i]',y=2.1,size=40,width=13))
   self.show(eq(r'\frac{5\pm i}{13}=\frac5{13}\pm\frac1{13}i\notin\mathbb Z[i]',y=.9,size=40,color=RED,width=13),rt=.9)
   self.show(eq(r'p\mid(t+i)(t-i)',y=-.5,size=44,color=MINT),eq(r'p\nmid(t+i),\qquad p\nmid(t-i)',y=-1.7,size=42,color=RED,width=13),txt('허수부 ±1/p는 정수가 아니다 · p는 홀수 소수',y=-2.65,size=25,color=MUTED),rt=1)
  elif i==19:
   self.show(txt('만약 p가 가우스 정수에서도 기약원이라면',y=2.3,size=29,color=GOLD),rt=.7)
   a=VGroup(box(r'\alpha_1',-4,1,BLUE,1.2),box('p',-2.5,1,GOLD,1.2),box(r'\alpha_2',-1,1,BLUE,1.2));b=VGroup(box(r'\beta_1',2,1,PURPLE,1.2),box(r'\beta_2',3.5,1,PURPLE,1.2));self.show(a,b,rt=.7)
   combined=VGroup(*[m.copy() for m in [*a,*b]]).arrange(RIGHT,buff=.15).move_to([0,-.25,0]);self.play(TransformFromCopy(VGroup(a,b),combined),run_time=.8)
   self.show(eq(r'p\mid AB\Longrightarrow p\mid A\ \mathrm{or}\ p\mid B',y=-1.4,size=39,width=13),txt('유일 인수분해 영역에서는 기약원이 소원소다',y=-2.3,size=25,color=MUTED),rt=.8)
   self.at(5);self.show(txt('그러나 p는 t+i와 t−i 어느 쪽도 나누지 못한다 → 모순',y=-2.85,size=25,color=RED,width=14),rt=.6)
  elif i==20:
   p=box('p',0,1.7,BLUE);self.add(p);a=box(r'\alpha',-2.5,.1,MINT);b=box(r'\beta',2.5,.1,PURPLE)
   self.play(Create(Line([0,1.3,0],[-2.5,.5,0],color=GOLD)),Create(Line([0,1.3,0],[2.5,.5,0],color=GOLD)),FadeIn(a),FadeIn(b),run_time=1.2)
   self.show(eq(r'p=\alpha\beta,\qquad N(\alpha)>1,\ N(\beta)>1',y=-1.3,size=40,width=13),eq(r'u\in\{1,-1,i,-i\},\qquad N(u)=1',y=-2.55,size=32,color=MUTED,width=13),rt=.8)
  elif i==21:
   self.add(grid(-3.3,.4,.43,5),vector(2+1j,MINT),vector(1+1j,PURPLE));self.multiply(2+1j,1+1j,duration=1.6)
   self.show(eq(r'|\alpha\beta|=|\alpha||\beta|',3.3,1.1,37,width=6.6),eq(r'N(\alpha\beta)=N(\alpha)N(\beta)',3.3,-.3,38,color=GOLD,width=6.8),rt=.7)
  elif i==22:
   self.add(box('p^2',0,1.7,BLUE));self.play(Create(Line([0,1.3,0],[-2.5,.6,0],color=GOLD)),Create(Line([0,1.3,0],[2.5,.6,0],color=GOLD)),FadeIn(box(r'N(\alpha)',-2.5,.2,MINT)),FadeIn(box(r'N(\beta)',2.5,.2,PURPLE)),run_time=.8)
   self.show(eq(r'p^2=N(\alpha)N(\beta),\quad N(\alpha),N(\beta)\in\mathbb Z_{>1}',y=-.9,size=37,width=13),rt=.8)
   options=VGroup(eq(r'1\times p^2',-4,-1.8,34,color=RED),eq(r'p\times p',0,-1.8,38,color=MINT),eq(r'p^2\times1',4,-1.8,34,color=RED));self.show(options,rt=.7)
   self.show(eq(r'N(\alpha)=N(\beta)=p',y=-2.7,size=40,color=GOLD,width=13),rt=.8)
  elif i==23:
   self.add(orbit_background());self.play(Create(vector(2+3j,GOLD)),GrowFromCenter(Dot(point(2+3j),color=MINT,radius=.08)),run_time=.8)
   self.show(eq(r'\alpha=a+bi,\quad a,b\in\mathbb Z',3.2,1.6,35,width=6.7),eq(r'N(\alpha)=a^2+b^2=p',3.2,.2,41,color=GOLD,width=6.8),txt('원 위의 정수 격자점이 존재한다',3.2,-1.3,26,MINT,width=6.5),rt=1)
  elif i==24:
   self.add(orbit_background());z=2+3j;v=vector(z,MINT);dots=VGroup(Dot(point(z),radius=.07,color=MINT));self.add(v,dots)
   for k in range(1,4):
    self.play(Rotate(v,PI/2,about_point=point(0j)),run_time=.65);d=Dot(point(z*1j**k),radius=.07,color=MINT);self.add(d);dots.add(d)
   second=vector(z,PURPLE);self.add(second);self.play(Transform(second,vector(z.conjugate(),PURPLE)),run_time=.8)
   self.add(Dot(point(z.conjugate()),radius=.07,color=PURPLE))
   for k in range(1,4):
    self.play(Rotate(second,PI/2,about_point=point(0j)),run_time=.65);self.add(Dot(point(z.conjugate()*1j**k),radius=.07,color=PURPLE))
   self.show(eq(r'z,iz,-z,-iz',3.2,1.7,36,color=MINT,width=6),eq(r'\bar z,i\bar z,-\bar z,-i\bar z',3.2,.6,36,color=PURPLE,width=6),txt('4 + 4 = 8개의 서로 다른 점',3.2,-.7,29,GOLD,width=6.5),eq(r'p=z\bar z=w\bar w',3.2,-1.5,31,width=6.7),eq(r'w=uz\ \mathrm{or}\ u\bar z',3.2,-2.1,29,color=MUTED,width=6.7),eq(r'ab\ne0,\quad |a|\ne|b|\quad(p>2,\ p\mathrm{\ prime})',y=-2.65,size=30,width=13),rt=.8)
  elif i==25:
   self.play(FadeIn(theorem()),run_time=1.2)
  elif i==26:
   labels=['격자점의 문제','복소수 곱셈','가까운 몫 선택','유일 인수분해','소수의 분해','격자점의 존재']
   positions=[(-5,1.3),(0,1.3),(5,1.3),(5,-1.2),(0,-1.2),(-5,-1.2)]
   for k,(text,(x,y)) in enumerate(zip(labels,positions)):
    self.show(box(str(k+1),x,y,MINT if k in [0,5] else PURPLE,1),txt(text,x,y-.8,26,width=4.5),rt=.55)
    if k:
     previous=np.array([*positions[k-1],0]);current=np.array([x,y,0]);self.play(Create(Arrow(previous,current,buff=.65,color=GOLD,stroke_width=2)),run_time=.25)
   self.show(txt('기하학 → 대수학 → 정수론 → 기하학',y=-2.75,size=29,color=GOLD),rt=.6)
  elif i==27:
   r=residue(13,-3.3);self.add(r);angles={n:PI/2-TAU*n/13 for n in [5,12]}
   start=np.array([-3.3+1.45*np.cos(angles[5]),.5+1.45*np.sin(angles[5]),0]);end=np.array([-3.3+1.45*np.cos(angles[12]),.5+1.45*np.sin(angles[12]),0])
   self.play(Create(Arrow(start,end,buff=.1,color=GOLD)),run_time=1)
   self.show(eq(r'5^2\equiv12\equiv-1\pmod{13}',3.3,1,37,width=6.7),eq(r't^2\equiv-1\pmod p',3.3,-.5,42,color=GOLD,width=6.7),rt=1)
  elif i==28:
   f=eq(r't^2\equiv-1\pmod p',y=1.6,size=49,color=GOLD,width=13);self.add(f)
   for d in ['-2','-5','3','7','d']:
    self.play(Transform(f,eq(rf't^2\equiv {d}\pmod p',y=1.6,size=49,color=GOLD,width=13)),run_time=.4)
   self.show(txt('제곱수의 나머지에는 어떤 규칙이 존재할까?',y=-.1,size=32),eq(r'x^2\equiv d\pmod7',-3.3,-1.6,38,color=MUTED),eq(r'x^2\equiv d\pmod{13}',3.3,-1.6,38,color=MUTED),rt=.7)

for _i in range(1,29):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
