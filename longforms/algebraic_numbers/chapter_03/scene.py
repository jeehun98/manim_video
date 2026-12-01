"""Fermat, norm and ideals: fifteen replaceable vertical scenes."""
import json
from pathlib import Path
import sys
import numpy as np
from manim import *
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from chapter_01.scene import AlgebraScene, label, math, panel, divider, BG, INK, MUTED, BLUE, PURPLE, GOLD, MINT
TIMING=json.loads((ROOT/'timing.json').read_text(encoding='utf-8'))
RED='#F87171'; QBLUE='#38BDF8'; PINK='#E879F9'; DIM='#475569'
S=r'\sqrt{-5}'; R=r'\mathbb Z[\sqrt{-5}]'; P=r'\mathfrak p'; Q=r'\mathfrak q'; T=r'\mathfrak r'

def eq(s,y=0,c=INK,x=0,w=7.1,size=49): return math(s,x=x,y=y,width=w,size=size,color=c)
def txt(s,y=0,c=INK,x=0,size=28,w=7.1): return label(s,x,y,size,c,w)
def box(s,x,y,w=3.2,c=MINT,h=1.15):
 return VGroup(panel(x,y,w,h,c,BG),eq(s,y,c,x,w-.25,43))
def lattice(kind='all',x=0,y=.8,scale=.62,n=5,rows=2,cell=False):
 # Euclidean embedding a+b*sqrt(-5): equal physical units on both axes.
 def pt(a,b): return np.array([x+a*scale,y+b*np.sqrt(5)*scale,0])
 g=VGroup(Line(pt(-n-.35,0),pt(n+.35,0),color=DIM,stroke_width=1.2),Line(pt(0,-rows-.3),pt(0,rows+.3),color=DIM,stroke_width=1.2))
 test={'all':lambda a,b:True,'p':lambda a,b:(a-b)%2==0,'q':lambda a,b:(a-b)%3==0,'r':lambda a,b:(a+b)%3==0,'2':lambda a,b:a%2==0 and b%2==0}[kind]
 color={'all':DIM,'p':MINT,'q':QBLUE,'r':PINK,'2':GOLD}[kind]
 for b in range(-rows,rows+1):
  for a in range(-n,n+1):
   chosen=test(a,b)
   g.add(Dot(pt(a,b),radius=.068 if chosen else .038,color=color if chosen else DIM))
 if cell:
  points= [(0,0),(1,0),(1,1),(0,1)] if kind=='all' else [(0,0),(2,0),(3,1),(1,1)] if kind=='p' else [(0,0),(2,0),(2,2),(0,2)]
  g.add(Polygon(*(pt(a,b) for a,b in points),color=BLUE if kind=='all' else color,fill_opacity=.17,stroke_width=2.5))
 return g,pt

def roots(y=1.5,r=2.35,progress=5):
 g=VGroup(Line([-r-.6,y,0],[r+.6,y,0],color=DIM,stroke_width=1.3),Line([0,y-r-.5,0],[0,y+r+.5,0],color=DIM,stroke_width=1.3),Circle(radius=r,color=MUTED,stroke_width=1.5).move_to([0,y,0]))
 colors=[BLUE,MINT,GOLD,PURPLE,PINK]; pts=[]
 for k in range(progress):
  a=2*PI*k/5; p=np.array([r*np.cos(a),y+r*np.sin(a),0]);pts.append(p)
  g.add(Line([0,y,0],p,color=colors[k],stroke_width=1.5),Dot(p,color=colors[k],radius=.09),eq('1' if k==0 else r'\zeta' if k==1 else rf'\zeta^{k}',p[1]+.29*np.sin(a),colors[k],p[0]+.36*np.cos(a),.7,34))
 if progress==5:g.add(Polygon(*pts,color=PURPLE,stroke_width=2,fill_opacity=.06))
 return g

def factor_tree(done=False):
 g=VGroup(eq('6',4,size=72),Line([0,3.5,0],[-2,2.5,0],color=DIM),Line([0,3.5,0],[2,2.5,0],color=DIM),box(r'2\quad3',-1.95,1.7,3.2,BLUE),box(r'(1+'+S+r')\ (1-'+S+')',1.7,1.7,3.65,PURPLE))
 for x in [-2.65,-1.25,.75,2.65]:g.add(txt('기약' if done else '?',.1,MINT if done else GOLD,x,size=26))
 g.add(eq(r'6=2\cdot3=(1+'+S+r')(1-'+S+')',-2,size=42),txt('단위인자 ±1을 곱해도 서로 같아지지 않는다' if done else '각 인수는 더 분해될 수 있을까?',-3.3,RED if done else MUTED,size=25))
 return g

class FermatScene(AlgebraScene):
 timing=TIMING
 def accents(self,time):return []
 def shots_1(self):
  yield 0,dict(year=txt('1847',3.8,MINT,size=68))
  yield 2,dict(year='keep',name=txt('Gabriel Lamé',2.65,MUTED),eq=eq(r'a^n+b^n=c^n',.65,size=68),condition=eq(r'n>2,\quad a,b,c\in\mathbb Z_{>0}',-.75,size=40),note=txt('증명 시도',-2.5,GOLD,size=33))
  yield 5,dict(top=eq('x^3+y^3',4,size=64),middle=eq(r'(x+y)(x^2-xy+y^2)',2.2,GOLD),bottom=eq(r'(x+y)(x+\omega y)(x+\omega^2y)',-.1,PURPLE,size=43),omega=eq(r'\omega=e^{2\pi i/3}',-1.8,MUTED,size=40),note=txt('복소수를 더하면 일차식까지 분해된다',-3.4,MINT,size=27))
 def shots_2(self):
  yield 12,dict(title=eq(r'z^5=1,\quad\zeta=e^{2\pi i/5}',4.8,size=43),roots=roots(progress=1))
  for k in range(2,6):yield 11+k,dict(title='keep',roots=roots(progress=k))
  yield 17,dict(title=eq('x^5+y^5',4.8,size=56),roots=roots(y=2.4,r=1.5),factors=VGroup(eq(r'(x+y)(x+\zeta y)',-.1,MINT,size=42),eq(r'(x+\zeta^2y)(x+\zeta^3y)',-1.1,PURPLE,size=42),eq(r'(x+\zeta^4y)',-2.1,PINK,size=42)))
  yield 21,dict(title='keep',roots='keep',factors='keep',product=eq(r'x^5+y^5=\prod_{k=0}^{4}(x+\zeta^ky)',-3.65,GOLD,size=39))
  yield 24,dict(product=eq(r'\prod_{k=0}^{4}(x+\zeta^ky)=z^5',2.8,size=55),simple=eq(r'A_1A_2A_3A_4A_5=z^5',.1,MINT,size=55),question=txt('곱의 조건에서 각 인수의 조건으로?',-2.2,GOLD,size=29))
 def shots_3(self):
  yield 28,dict(product=eq(r'8\times27=216=6^3',4.3,size=54),left=box('8=2^3',-1.95,1.4,c=BLUE),right=box('27=3^3',1.95,1.4,c=MINT),condition=eq(r'\gcd(8,27)=1',-1.1,GOLD),note=txt('서로소인 양의 정수',-2.6,MUTED))
  yield 35,dict(product=eq(r'216=2^3\times3^3',4.3,size=54),left=box(r'2\ 2\ 2',-1.95,2.1,c=BLUE),right=box(r'3\ 3\ 3',1.95,2.1,c=MINT),groups=VGroup(*(box(r'2\cdot3',x,-.2,2,GOLD) for x in [-2.3,0,2.3])),result=eq(r'6\times6\times6=6^3',-2.4,MINT),note=txt('각 소인수의 지수가 3의 배수',-3.6,MUTED,size=25))
 def shots_4(self):
  yield 41,dict(product=eq(r'\prod_{k=0}^{4}(x+\zeta^ky)=z^5',4.1,size=48),steps=VGroup(eq(r'x+y\ \stackrel{?}{\sim}\ u_0^5',1.8),eq(r'x+\zeta y\ \stackrel{?}{\sim}\ u_1^5',.2),eq(r'x+\zeta^2y\ \stackrel{?}{\sim}\ u_2^5',-1.4)),note=txt('서로소 · 유일 인수분해 · 단위인자 분석 필요',-3.6,GOLD,size=25))
  yield 47,dict(top=box(r'x^n+y^n=z^n',0,4,6.8,BLUE),middle=box(r'\prod(x+\zeta^k y)',0,2,6.8,PURPLE),assumption=box(r'\text{Unique Factorization?}',0,-.2,6.8,RED,1.5),note=txt('새로운 수의 세계에서도 성립할까?',-2.5,RED))
 def shots_5(self):
  yield 53,dict(ring=eq(R,3.1,PURPLE,size=65),note=txt('별도의 이차 정수환 예시로 전환',.3,MUTED,size=29))
  g,pt=lattice(y=.65)
  g.add(Dot(pt(2,0),color=BLUE,radius=.1),Dot(pt(3,0),color=BLUE,radius=.1),Dot(pt(1,1),color=PURPLE,radius=.1),Dot(pt(1,-1),color=PURPLE,radius=.1),eq('2',.15,BLUE,1.24,.5,30),eq('3',.15,BLUE,1.86,.5,30),eq('1+'+S,2.55,PURPLE,1.4,2.3,33),eq('1-'+S,-1.25,PURPLE,1.4,2.3,33))
  yield 55,dict(ring=eq(R,4.8,PURPLE,size=44),grid=g,one=eq(r'6=2\times3',-3,BLUE),two=eq(r'6=(1+'+S+r')(1-'+S+')',-4.05,PURPLE,size=42))
  yield 64,dict(tree=factor_tree())
 def shots_6(self):
  o=np.array([-1.8,.6,0]);z=np.array([1,2.6,0]);zb=np.array([1,-1.4,0])
  geom=VGroup(Line([-3.2,.6,0],[3.2,.6,0],color=DIM),Line([-1.8,-2,0],[-1.8,3.3,0],color=DIM),Arrow(o,z,buff=0,color=PURPLE),Arrow(o,zb,buff=0,color=PURPLE),DashedLine(z,zb,color=DIM),eq('z',2.8,PURPLE,1.35,.6,38),eq(r'\bar z',-1.5,PURPLE,1.4,.7,38))
  yield 68,dict(g=geom,top=eq('z=a+b'+S,4.5,PURPLE,size=45),norm=eq(r'z\bar z=(a+b'+S+r')(a-b'+S+')',-3,size=40),result=eq(r'=a^2+5b^2',-4.1,GOLD))
  triangle=VGroup(Line(o,z,color=GOLD,stroke_width=4),Line(o,[1,.6,0],color=BLUE),Line([1,.6,0],z,color=PURPLE),eq('a',.25,BLUE,-.4,1,34),eq(r'\sqrt5\,b',1.6,PURPLE,1.7,1.7,34),eq('|z|',2.1,GOLD,-1,1.2,40))
  yield 74,dict(g=triangle,top=eq(r'N(z)=z\bar z=|z|^2',4.4,GOLD,size=51),result=eq(r'N(a+b'+S+r')=a^2+5b^2',-2.6,GOLD,size=45),note=txt('노름 · 원점에서 거리의 제곱',-3.8,MUTED,size=28))
  yield 78,dict(topleft=box(r'z,\ w',-1.95,3.1,c=PURPLE),topright=box('zw',1.95,3.1,c=PURPLE),bottomleft=box('N(z),N(w)',-1.95,.7,c=BLUE),bottomright=box('N(zw)',1.95,.7,c=BLUE),arrows=VGroup(Arrow([-1.95,2.4,0],[-1.95,1.4,0],buff=0,color=GOLD),Arrow([1.95,2.4,0],[1.95,1.4,0],buff=0,color=GOLD)),result=eq(r'N(zw)=N(z)N(w)',-1.8,GOLD),note=txt('복소수의 곱셈 → 정수의 곱셈',-3.5,MUTED,size=27))
 def shots_7(self):
  g,pt=lattice(y=.6,scale=.62)
  g.add(Circle(radius=np.sqrt(2)*.62,color=GOLD).move_to(pt(0,0)))
  yield 85,dict(top=eq(r'N(2)=4=2\times2',4.6,size=50),grid=g,condition=eq(r'a^2+5b^2=2',-2.8,GOLD),note=txt('원 위에 격자점이 없다',-3.65,RED),unit=txt('단위인자 ±1 제외: 비단위 인수의 노름 ≥ 2',-4.35,MUTED,size=22))
  h,pt=lattice(y=.6,scale=.62);h.add(Circle(radius=np.sqrt(3)*.62,color=RED).move_to(pt(0,0)))
  yield 92,dict(top=eq(r'a^2+5b^2\ne2,3',4.6,RED,size=48),grid=h,table=VGroup(eq(r'N(2)=4,\quad N(3)=9',-2.7,size=36),eq(r'N(1\pm'+S+r')=6',-3.45,size=36)),note=txt('필요한 노름 2, 3이 모두 불가능',-4.25,RED,size=25))
  yield 97,dict(tree=factor_tree(True))
 def shots_8(self):
  yield 100,dict(top=eq('N(2)=4',4.3,size=55),element=box(r'2\ \to\ ?\ \cdot\ ?',0,1.6,6.8,RED),norm=box(r'4=2\times2',0,-.4,6.8,GOLD),note=txt('수로 표현할 수 없는 인수가 있다면?',-2.7,MINT))
  def axis(y,step,c):
   v=VGroup(Line([-3.4,y,0],[3.4,y,0],color=DIM))
   for k in range(-12,13):
    v.add(Dot([k*.26,y,0],radius=.075 if k%step==0 else .026,color=c if k%step==0 else DIM))
   return v
  yield 105,dict(a=axis(3.4,6,BLUE),al=eq(r'6\mathbb Z',4.3,BLUE),b=axis(.9,10,PURPLE),bl=eq(r'10\mathbb Z',1.8,PURPLE),cal=eq(r'2\cdot6-10=2',-.5,GOLD),c=axis(-2.3,2,MINT),result=eq(r'6\mathbb Z+10\mathbb Z=2\mathbb Z',-3.7,MINT,size=43))
 def shots_9(self):
  yield 111,dict(top=eq(r'6\mathbb Z+10\mathbb Z',3.6,size=48),bottom=eq(r'2R+(1+'+S+')R',1.1,MINT,size=52),ring=eq('R='+R,-1.1,MUTED,size=43),note=txt('배수의 계수는 R의 원소',-3,MUTED,size=26))
  g,pt=lattice('p',y=.8,cell=True)
  g.add(Arrow(pt(0,0),pt(2,0),buff=0,color=GOLD),Arrow(pt(2,0),pt(3,1),buff=0,color=PURPLE),eq('2',.35,GOLD,.62,.7,32),eq('1+'+S,2.65,PURPLE,2,2,31))
  yield 115,dict(top=eq(r'I=2R+(1+'+S+')R',4.8,MINT,size=44),grid=g,comb=eq(r'2m+n(1+'+S+r'),\quad m,n\in\mathbb Z',-2.8,size=39),note=txt('a와 b의 홀짝이 같은 격자점',-3.7,MINT,size=27),condition=eq(r'a\equiv b\pmod2',-4.35,MUTED,size=34))
  for t,a,b in [(117,-1,1),(119,2,-1)]:
   g,pt=lattice('p',y=.8,cell=True)
   g.add(Arrow(pt(0,0),pt(2*a,0),buff=0,color=GOLD),Arrow(pt(2*a,0),pt(2*a+b,b),buff=0,color=PURPLE),Dot(pt(2*a+b,b),color=INK,radius=.11))
   yield t,dict(top='keep',grid=g,comb=eq(rf'2({a})+({b})(1+'+S+')',-2.8,size=43),note='keep',condition='keep')
 def shots_10(self):
  a,_=lattice('all',x=-1.9,y=2,scale=.30,n=4,cell=True)
  b,_=lattice('p',x=1.9,y=2,scale=.30,n=4,cell=True)
  yield 121,dict(grids=VGroup(a,b),labels=VGroup(txt('R',4.2,BLUE,-1.9),txt('I',4.2,MINT,1.9)),areas=VGroup(eq(r'A=\sqrt5',-.2,BLUE,-1.9,3.1,38),eq(r'A_I=2\sqrt5',-.2,MINT,1.9,3.1,38)),ratio=eq(r'[R:I]=A_I/A=2',-1.7,GOLD,size=45),hyp=eq(r'I=\alpha R\ \Longrightarrow\ N(\alpha)=2',-3,size=41),note=txt('그러나 노름이 2인 원소는 없다',-4.15,RED,size=27))
  g,_=lattice('p',y=1,cell=True)
  yield 128,dict(grid=g,top=eq(r'I=2R+(1+'+S+')R',4.8,size=43),symbol=eq(P+r'=(2,1+'+S+')',-2.6,MINT,size=51),note=txt('이데알 · 배수들의 합으로 생성한 집합',-3.8,MINT,size=27))
 def shots_11(self):
  yield 132,dict(top=eq(P+r'\times'+P,4.3,MINT,size=57),header=eq(r'2\qquad\qquad1+'+S,2.8,size=41),rows=VGroup(box('4',-1.8,1.2,3.2,MINT),box('2+2'+S,1.8,1.2,3.2,MINT),box('2+2'+S,-1.8,-.3,3.2,MINT),box('-4+2'+S,1.8,-.3,3.2,MINT)),result=eq(P+r'^2=(4,2+2'+S+',-4+2'+S+')',-2.4,MINT,size=39),note=txt('생성원들의 곱으로 새 이데알을 생성',-3.8,MUTED,size=27))
  a,_=lattice('p',x=-1.9,y=-1.3,scale=.29,n=4,rows=2)
  b,_=lattice('2',x=1.9,y=-1.3,scale=.29,n=4,rows=2,cell=True)
  yield 138,dict(top=eq(P+r'^2=(4,2+2'+S+',-4+2'+S+')',4.5,size=37),proof=eq(r'(2+2'+S+r')-(-4+2'+S+r')-4=2',3,GOLD,size=38),incl=eq(r'2\in'+P+r'^2,\qquad'+P+r'^2\subseteq2R',1.65,size=39),grids=VGroup(a,b),labels=VGroup(eq(P,.7,MINT,-1.9,1,39),eq(P+'^2',.7,GOLD,1.9,1.2,39)),result=eq(P+r'^2=2R=(2)',-3.8,GOLD,size=51))
 def shots_12(self):
  yield 144,dict(left=txt('원소',4,MUTED,-1.9),right=txt('이데알',4,MUTED,1.9),a=box('2',-1.9,2.7,3.1,BLUE),b=box('(2)',1.9,2.7,3.1,MINT),aa=box(r'?\ \cdot\ ?',-1.9,.4,3.1,RED),bb=box(P+P,1.9,.4,3.1,MINT),result=eq(P+r'^2=(2)',-1.8,MINT,size=63),norm=eq(r'N('+P+r')=[R:'+P+']=2',-3.2,GOLD,size=42),note=txt('노름 2인 수는 없지만, 노름 2인 이데알은 있다',-4.3,MINT,size=24))
 def shots_13(self):
  grids=VGroup()
  for kind,x,c,s in [('p',-2.45,MINT,P),('q',0,QBLUE,Q),('r',2.45,PINK,T)]:
   g,_=lattice(kind,x=x,y=3.1,scale=.22,n=4,rows=2);grids.add(g,eq(s,4.6,c,x,1,36))
  yield 149,dict(grids=grids,defs=eq(P+r'=(2,1+'+S+r'),\quad '+Q+r'=(3,1+'+S+')',.9,size=32),defr=eq(T+r'=(3,1-'+S+')',.1,PINK,size=34),a=eq('(2)='+P+r'^2,\qquad(3)='+Q+T,-1.2,MINT,size=42),b=eq('(1+'+S+')='+P+Q,-2.3,QBLUE,size=43),c=eq('(1-'+S+')='+P+T,-3.4,PINK,size=43))
  yield 153,dict(a=eq(r'(2)(3)=('+P+P+r')('+Q+T+')',3.9,size=45),b=eq(r'(1+'+S+r')(1-'+S+r')=('+P+Q+r')('+P+T+')',2.2,size=40),blocks=VGroup(*(box(s,x,-.2,1.35,c) for s,x,c in [(P,-2.4,MINT),(P,-.8,MINT),(Q,.8,QBLUE),(T,2.4,PINK)])),result=eq('(6)='+P+'^2'+Q+T,-2.3,GOLD,size=63),note=txt('0이 아닌 이데알은 소이데알로 유일하게 분해',-3.8,MINT,size=25))
 def shots_14(self):
  yield 156,dict(name=txt('Ernst Eduard Kummer',4.6,PURPLE,size=33),eq=eq(r'x^p+y^p=z^p',3.1,size=54),product=eq(r'\prod_{k=0}^{p-1}(x+\zeta_p^ky)=z^p',1.4,size=45),ideal=txt('Ideal Numbers · 이상수',-.6,MINT,size=35),regular=box(r'p=3,5,7,11,13,\ldots',0,-2.4,6.8,MINT),note=txt('정규소수 지수에 대한 증명',-3.8,MUTED,size=27))
  yield 166,dict(k=txt('Kummer',4,PURPLE,size=48),kn=txt('Ideal Numbers · 이상수',2.9,MUTED),arrow=Arrow([0,2,0],[0,.3,0],color=GOLD,buff=0),d=txt('Dedekind',-.7,MINT,size=48),dn=txt('Ideal Theory · 이데알 이론',-1.9,MUTED),note=txt('서로 구별되는 역사적 개념',-3.7,MUTED,size=25))
 def shots_15(self):
  yield 170,dict(eq=eq(r'x^n+y^n=z^n',3.5,size=62),note=txt('당시에는 전체 정리가 해결되지 않았다',1.2,MUTED,size=29))
  yield 173,dict(eq=eq(r'x^n+y^n=z^n',4.5,size=51),root=txt('정수 방정식',3.1,INK,size=32),geometry=roots(y=.3,r=1).scale(.8).shift(LEFT*2.45),grid=lattice('all',x=0,y=.3,scale=.2,n=4,rows=2)[0],ideal=lattice('p',x=2.45,y=.3,scale=.2,n=4,rows=2)[0],labels=VGroup(txt('원분체',-1.4,PURPLE,-2.45,size=25),txt('산술 구조',-1.4,BLUE,0,size=25),txt('이데알',-1.4,MINT,2.45,size=25)))
  yield 176,dict(eq='keep',root='keep',geometry='keep',grid='keep',ideal='keep',labels='keep',conclusion=txt('대수적 정수론',-3.5,MINT,size=42))

for i in range(1,16):
 globals()[f'Algebra{i:02d}']=type(f'Algebra{i:02d}',(FermatScene,),dict(index=i,__module__=__name__))
