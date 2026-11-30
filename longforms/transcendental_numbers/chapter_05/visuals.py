"""Powers reduce to a finite basis, or remain linearly independent over Q."""
import importlib.util,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('transcendental_shared',R.parent/'chapter_01'/'visuals.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
tx,eq,box,slots,axes=shared.tx,shared.eq,shared.box,shared.slots,shared.axes
BG,INK,MUTED=shared.BG,shared.INK,shared.MUTED
MINT,BLUE,GOLD,PURPLE,ORANGE=shared.MINT,shared.BLUE,shared.GOLD,shared.PURPLE,shared.ORANGE
T=json.loads((R/'timing.json').read_text(encoding='utf-8'))
config.tex_dir='media/transcendental_numbers_chapter_05_223s/tex'

def node(s,x,y,w=1.8,col=PURPLE):return VGroup(box(x,y,w,.7,col),eq(s,x,y,34,col,w=w-.15))
def row(symbol,n=6,y=1.4,width=13):return slots(symbol,n=n,y=y,width=width)
def reductions(n=6,symbol=r'\alpha',cubic=False,y_top=1.5,y_bottom=-.7):
 g=VGroup();nbase=3 if cubic else 2
 for k in range(n):
  x=(k-(n-1)/2)*2.1;p='1' if k==0 else symbol if k==1 else rf'{symbol}^{{{k}}}'
  g.add(node(p,x,y_top,1.8,PURPLE))
  js=([0] if k==0 else [1] if k==1 else [2] if k==2 else [0,1] if k==3 else [1,2] if k==4 else [0,1,2]) if cubic else [k%2]
  for j in js:
   bx=(j-(nbase-1)/2)*3.7
   g.add(CubicBezier([x,y_top-.4,0],[x,y_top-1.1,0],[bx,y_bottom+1,0],[bx,y_bottom+.4,0],color=[GOLD,BLUE,PURPLE][j],stroke_width=1.4))
 for j in range(nbase):
  bx=(j-(nbase-1)/2)*3.7;s='1' if j==0 else symbol if j==1 else rf'{symbol}^2'
  g.add(node(s,bx,y_bottom,2.7,[GOLD,BLUE,PURPLE][j]))
 return g

def coordinate(a=3,b=2):
 origin=np.array([-2.5,-1.1,0]);unit=.8;p=origin+[unit*a,unit*b,0]
 g=VGroup(Line(origin+[-1.2,0,0],origin+[4,0,0],color=MUTED),Line(origin+[0,-.5,0],origin+[0,3.1,0],color=MUTED))
 for x in range(-1,5):
  for y in range(4):g.add(Dot(origin+[unit*x,unit*y,0],radius=.023,color='#405064'))
 g.add(Line(origin,origin+[unit*a,0,0],color=GOLD,stroke_width=4),Line(origin+[unit*a,0,0],p,color=BLUE,stroke_width=4),Arrow(origin,p,buff=0,color=INK),Dot(p,color=MINT),eq(f'({a},{b})',p[0]+.55,p[1]+.3,30,MINT,w=2),eq('1',1.8,-1.4,30,GOLD),eq(r'\sqrt2',-2.6,2.3,31,BLUE),eq(r'3+2\sqrt2\ \longleftrightarrow\ (3,2)',3.7,1.3,38,w=6),eq(r'a+b\sqrt2\ \longleftrightarrow\ (a,b)',3.7,-.2,35,w=6),eq(r'a,b\in\mathbb Q',3.7,-1.3,32,MINT,w=6))
 return g

def cubic_graph():
 a=axes(-2.8,.4,6.5,3.6,(-1.5,1.65,1),(-2,2,1));beta=1.324717957244746
 g=a.plot(lambda x:x**3-x-1,x_range=[-1.5,1.65],color=BLUE)
 return VGroup(a,g,Dot(a.c2p(beta,0),color=MINT),DashedLine(a.c2p(beta,-1.3),a.c2p(beta,0),color=MINT),eq(r'\beta',a.c2p(beta,-1.3)[0],a.c2p(beta,-1.3)[1]-.25,31,MINT),eq(r'x^3-x-1',-2.8,2.8,39,BLUE,w=6),eq(r'\beta^3=\beta+1',3.8,1.5,49,MINT,w=6),eq(r'\beta\approx1.324717957\ldots',3.8,.1,31,MUTED,w=6),tx('유리근 후보 ±1은 근이 아님',3.8,-1,24,MUTED,w=6),tx('3차 기약 다항식 · 최소 차수 3',3.8,-1.8,24,MINT,w=6))

def coordinate3():
 o=np.array([-3.2,-1.5,0]);vectors=[np.array([2.5,.65,0]),np.array([-1.5,1.55,0]),np.array([0,3.25,0])];g=VGroup()
 for v,s,c in zip(vectors,['1',r'\beta',r'\beta^2'],[GOLD,BLUE,PURPLE]):g.add(Arrow(o,o+v,buff=0,color=c),eq(s,*(o+v+[.15,.2,0])[:2],32,c,w=1.2))
 p=o+.65*vectors[0]+.45*vectors[1]+.63*vectors[2]
 g.add(Arrow(o,p,buff=0,color=INK),Dot(p,color=MINT),eq('(a,b,c)',p[0]+.8,p[1]+.2,29,MINT,w=2),eq(r'a+b\beta+c\beta^2',3.6,1.4,49,w=6),eq(r'a,b,c\in\mathbb Q',3.6,.25,34,MINT,w=6),eq(r'[\mathbb Q(\beta):\mathbb Q]=3',3.6,-1,40,MINT,w=6))
 return g

def correspond(left=r'x',right=r'\pi',n=5):
 g=VGroup()
 for k in range(n):
  y=2.1-k*.87;l='1' if k==0 else left if k==1 else rf'{left}^{{{k}}}';r='1' if k==0 else right if k==1 else rf'{right}^{{{k}}}'
  g.add(node(l,-3.7,y,4.6,BLUE),node(r,3.7,y,4.6,ORANGE),DoubleArrow([-1.25,y,0],[1.25,y,0],buff=.05,color=PURPLE,stroke_width=1.5))
 return g

def infinite_slots(n=6):
 g=row(r'\pi',n=n,y=1.7)
 for k in range(n):
  x=(k-(n-1)/2)*13/n;s='1' if k==0 else r'\pi' if k==1 else rf'\pi^{{{k}}}'
  g.add(Arrow([x,1.2,0],[x,-.1,0],buff=.05,color=ORANGE,stroke_width=1.5),node(s,x,-.6,13/n-.16,ORANGE))
 return g

def comparison():
 g=VGroup()
 for cx,col,title,sym in [(-3.7,MINT,'Algebraic',r'\alpha'),(3.7,ORANGE,'Transcendental',r'\pi')]:
  g.add(tx(title,cx,2.6,30,col,w=6),eq(r'\alpha=\sqrt2,\quad\alpha^2=2' if cx<0 else r'\forall f\in\mathbb Q[x]\setminus\{0\}:\ f(\pi)\ne0',cx,1.85,25,col,w=6.7))
  for k in range(5):
   x=cx+(k-2)*1.25;s='1' if k==0 else sym if k==1 else rf'{sym}^{{{k}}}'
   g.add(node(s,x,.75,1.1,MUTED))
   target=cx+(-1.2 if k%2==0 else 1.2) if cx<0 else x
   g.add(Line([x,.35,0],[target,-.8,0],color=GOLD if cx<0 else ORANGE,stroke_width=1))
  for j in range(2 if cx<0 else 5):
   x=cx+(j-.5)*2.4 if cx<0 else cx+(j-2)*1.25;s='1' if j==0 else sym if j==1 else rf'{sym}^{{{j}}}'
   g.add(node(s,x,-1.2,1.7 if cx<0 else 1.1,col))
  g.add(eq(r'\dim_{\mathbb Q}\mathbb Q(\sqrt2)=2' if cx<0 else r'\dim_{\mathbb Q}\mathbb Q(\pi)=\infty',cx,-2.25,31,col,w=6.5))
 return g

def network(n=12):
 center=np.array([0,.55,0]);g=VGroup()
 for k in range(n):
  angle=TAU*k/n;p=center+2.25*np.array([np.cos(angle),np.sin(angle),0]);s='1' if k==0 else r'\pi' if k==1 else r'\cdots' if k==n-1 else rf'\pi^{{{k}}}'
  g.add(Line(center,p,color='#334259',stroke_width=1),Circle(radius=.29,color=PURPLE,stroke_width=1).move_to(p),eq(s,p[0],p[1],21,PURPLE,w=.52))
 g.add(Circle(radius=.62,color=ORANGE,fill_color=BG,fill_opacity=1).move_to(center),eq(r'\pi',0,.55,62,ORANGE))
 return g

def shots(i):
 if i==1:
  yield 0,dict(formula=eq(r'f(\alpha)=a_0+a_1\alpha+\cdots+a_n\alpha^n=0',y=1.5,size=55,color=MINT),condition=eq(r'f\in\mathbb Q[x]\setminus\{0\}',y=-.1,size=38,color=GOLD),title=tx('대수적 관계',y=-1.6,size=36))
  yield 5,dict(relation=eq(r'f(\alpha)=0',y=2.7,size=47,color=MINT),count=eq(r'\aleph_0<2^{\aleph_0}',-4.8,1,40,w=4),approx=eq(r'\left|\alpha-\frac pq\right|\ge\frac{C(\alpha)}{q^d}',0,1,34,w=4.8),construct=eq(r'\sqrt\pi\notin K_{\mathrm{constructible}}',4.9,1,31,color=ORANGE,w=4.4),labels=VGroup(tx('표현의 범위',-4.8,-.3,28),tx('근사의 한계',0,-.3,28),tx('정확한 작도의 한계',4.9,-.3,28)),notes=tx('대수적 실수의 측도는 0 · 근사 하한은 대수적 무리수, 차수 d≥2에 적용',y=-1.65,size=23,color=MUTED),conditions=eq(r'p\in\mathbb Z,\quad q\in\mathbb N_{>0},\quad C(\alpha)>0',y=-2.3,size=26,color=MUTED))
  yield 19,dict(relation=eq(r'f(\alpha)=0',y=2.5,size=51,color=MINT),powers=row(r'\alpha',y=.7),question=tx('대수적 관계는 연산 공간의 구조를 어떻게 결정할까?',y=-1.2,size=32),english=tx('How Does a Relation Shape a Space?',y=-2.3,size=25,color=MUTED))
 if i==2:
  yield 25,dict(q=eq(r'\mathbb Q',-4.3,1.3,80),element=eq(r'\sqrt2',0,1.3,73,MINT),field=eq(r'\mathbb Q(\sqrt2)',4.2,1.3,66,MINT,w=5),arrows=VGroup(Arrow([-3,1.3,0],[-1.3,1.3,0],color=MUTED),Arrow([1.2,1.3,0],[2.8,1.3,0],color=MUTED)),operations=eq(r'+,\ -,\ \times,\ \div',y=-.6,size=47),note=tx('0이 아닌 원소로 나눔 · ℚ와 √2를 포함하는 가장 작은 체',y=-2,size=26,color=MUTED))
  for t,n in [(31,3),(33,4),(35,5)]:
   yield t,dict(alpha=eq(r'\alpha=\sqrt2',y=2.6,size=48,color=MINT),powers=row(r'\alpha',n=n,y=.6),multiply=eq(r'\times\alpha\quad\times\alpha\quad\times\alpha',y=-1.1,size=35,color=MUTED),note=tx('같은 곱셈으로 거듭제곱을 생성한다',y=-2.2,size=28))
  yield 36,dict(rule=eq(r'\boxed{\alpha^2=2}',y=2.2,size=60,color=MINT),before=node(r'\alpha\cdot\alpha',-2.8,.3,3,PURPLE),after=node('2',2.8,.3,3,GOLD),arrow=Arrow([-1,.3,0],[1,.3,0],color=MUTED),note=tx('등식이 표현을 축약하는 규칙이 된다',y=-1.7,size=31))
  yield 41,dict(rule=eq(r'\alpha^2=2',y=2.6,size=43,color=MINT),cube=eq(r'\alpha^3=\alpha^2\alpha=2\alpha',-3.7,.8,43,color=BLUE,w=6.8),fourth=eq(r'\alpha^4=(\alpha^2)^2=4',3.7,.8,43,color=GOLD,w=6.8),basis=eq(r'1,\quad\alpha',y=-1.6,size=57,color=MINT))
 if i==3:
  for t,n,last in [(45,4,r'\alpha^3=2\alpha'),(48,5,r'\alpha^4=4'),(50,6,r'\alpha^5=4\alpha')]:
   yield t,dict(rule=eq(r'\alpha=\sqrt2,\quad\alpha^2=2',y=2.8,size=36,color=MINT),flow=reductions(n),last=eq(last,y=-1.75,size=37),basis=tx('독립한 기본 성분은 1과 α',y=-2.4,size=24,color=MUTED))
  yield 52,dict(sum=eq(r'(a+b\alpha)+(c+d\alpha)=(a+c)+(b+d)\alpha',y=2.5,size=35),product=eq(r'(a+b\alpha)(c+d\alpha)=(ac+2bd)+(ad+bc)\alpha',y=1.1,size=35),inverse=eq(r'\frac1{a+b\alpha}=\frac{a}{a^2-2b^2}-\frac{b}{a^2-2b^2}\alpha',y=-.55,size=44,color=GOLD),condition=eq(r'a,b,c,d\in\mathbb Q,\quad(a,b)\ne(0,0)\Rightarrow a^2-2b^2\ne0',y=-2.1,size=30,color=MUTED))
  yield 58,dict(field=eq(r'\mathbb Q(\sqrt2)=\{a+b\sqrt2:a,b\in\mathbb Q\}',y=2.2,size=49,color=MINT),inclusion=eq(r'\mathbb Q\subset\mathbb Q(\sqrt2)',y=.5,size=61),examples=eq(r'\frac12,\quad\sqrt2,\quad1+\sqrt2,\quad2-3\sqrt2,\quad\frac{1+\sqrt2}{3}',y=-1,size=38,color=MINT),name=tx('Field Extension · 체 확장',y=-2.25,size=28))
 if i==4:
  yield 64,dict(coordinates=coordinate(),note=tx('기저 성분의 좌표 · 표시한 격자는 예시이며 계수는 모든 유리수',y=-2.35,size=24,color=MUTED))
  yield 74,dict(basis=eq(r'B=\{1,\sqrt2\}',y=2.5,size=55,color=MINT),left=node('1',-3.6,.7,5.5,GOLD),right=node(r'\sqrt2',3.6,.7,5.5,BLUE),dimension=eq(r'\dim_{\mathbb Q}\mathbb Q(\sqrt2)=[\mathbb Q(\sqrt2):\mathbb Q]=2',y=-.8,size=42,color=MINT),note=tx('ℚ²와 벡터공간으로 동형 · 차원 2는 원소 개수 2라는 뜻이 아니다',y=-2.25,size=24,color=MUTED))
 if i==5:
  yield 79,dict(general=eq(r'\mathbb Q(\alpha)',y=1.7,size=71,color=MINT),question=tx('다른 대수적 수에서도 관계가 거듭제곱을 축약한다',y=-.5,size=32),powers=row(r'\alpha',y=-1.8))
  yield 82,dict(example=cubic_graph())
  for t,n in [(87,4),(90,6)]:
   yield t,dict(rule=eq(r'\beta^3=\beta+1',y=2.85,size=41,color=MINT),flow=reductions(n,r'\beta',True),formulas=eq(r'\beta^4=\beta^2+\beta,\qquad\beta^5=\beta^2+\beta+1',y=-2.15,size=35))
  yield 93,dict(coordinates=coordinate3(),note=tx('ℚ 위의 3차원'+' · 좌표축은 기저의 개념도',y=-2.3,size=24,color=MUTED))
  yield 98,dict(basis=eq(r'\{1,\beta,\beta^2\}',y=2.5,size=53,color=MINT),inverse=eq(r'\beta(\beta^2-1)=1\quad\Rightarrow\quad\beta^{-1}=\beta^2-1',y=.9,size=44,color=GOLD),bezout=eq(r'\gcd(g,m_\beta)=1\ \Rightarrow\ ug+vm_\beta=1\ \Rightarrow\ u(\beta)g(\beta)=1',y=-.65,size=32),note=tx('비영 원소의 역원도 2차 이하로 축약 · Bézout 항등식',y=-2.15,size=25,color=MUTED))
  yield 101,dict(example2=eq(r'x^2-2\ \longrightarrow\ \{1,\sqrt2\}\ \longrightarrow\ 2',y=2.4,size=41,color=MINT),example3=eq(r'x^3-x-1\ \longrightarrow\ \{1,\beta,\beta^2\}\ \longrightarrow\ 3',y=1,size=41,color=MINT),basis=eq(r'B=\{1,\alpha,\ldots,\alpha^{d-1}\}',y=-.5,size=43),general=eq(r'\boxed{[\mathbb Q(\alpha):\mathbb Q]=\deg m_\alpha=d}',y=-1.8,size=46,color=GOLD),note=tx('α는 대수적 수 · mα는 ℚ 위 최소 다항식',y=-2.43,size=21,color=MUTED))
 if i==6:
  yield 107,dict(field=eq(r'\mathbb Q\ \longrightarrow\ \mathbb Q(\pi)',y=1.4,size=67,color=ORANGE),pi=eq(r'\pi=3.14159265358979\ldots',y=-.2,size=43,color=ORANGE),note=tx('동일한 사칙연산으로 확장한다',y=-1.9,size=31))
  for t,n in [(110,4),(112,6)]:yield t,dict(field=eq(r'\mathbb Q(\pi)',y=2.6,size=51,color=ORANGE),powers=row(r'\pi',n=n,y=.7),multiply=eq(r'\pi\times\pi\times\pi\times\cdots',y=-1.1,size=44,color=ORANGE),note=tx('거듭제곱 생성 규칙은 동일하다',y=-2.2,size=27))
  yield 114,dict(assume=tx('축약 관계가 있다고 가정하면',y=2.8,size=28,color=GOLD),relation=eq(r'\pi^3=a+b\pi+c\pi^2,\quad a,b,c\in\mathbb Q',y=1.5,size=47,color=GOLD),rearrange=eq(r'\pi^3-c\pi^2-b\pi-a=0',y=-.1,size=49),poly=eq(r'f(x)=x^3-cx^2-bx-a,\quad f(\pi)=0',y=-1.7,size=42),note=tx('증명을 위한 임시 가정 · 최고차항 계수 1이므로 영다항식이 아니다',y=-2.45,size=22,color=MUTED))
  yield 121,dict(assume=eq(r'\pi^n=\sum_{k=0}^{n-1}a_k\pi^k,\quad a_k\in\mathbb Q',y=2.2,size=49,color=GOLD),poly=eq(r'f(x)=x^n-\sum_{k=0}^{n-1}a_kx^k\in\mathbb Q[x]\setminus\{0\}',y=.4,size=45),root=eq(r'f(\pi)=0',y=-1.4,size=57),note=tx('임의의 차수 n≥1에도 같은 논리',y=-2.4,size=24,color=MUTED))
 if i==7:
  yield 126,dict(trans=eq(r'\forall f\in\mathbb Q[x]\setminus\{0\},\quad f(\pi)\ne0',y=2,size=49,color=ORANGE),assumed=eq(r'f(\pi)=0\quad\bot',y=.2,size=63,color=GOLD),conclusion=tx('유리수 계수의 축약 관계는 존재하지 않는다',y=-1.8,size=32,color=ORANGE))
  for t,n in [(132,4),(135,6)]:yield t,dict(flow=infinite_slots(n),independent=eq(r'a_0+a_1\pi+\cdots+a_n\pi^n=0\ \Rightarrow\ a_0=\cdots=a_n=0',y=-1.8,size=35),note=tx('거듭제곱마다 새로운 ℚ 선형독립 성분',y=-2.4,size=24,color=ORANGE))
  yield 138,dict(powers=row(r'\pi',n=7,y=1.4),ellipsis=eq(r'\cdots',6.85,1.4,43,color=ORANGE,w=.6),dimension=eq(r'\boxed{\dim_{\mathbb Q}\mathbb Q(\pi)=\infty}',y=-.3,size=65,color=ORANGE),note=tx('ℚ 위 선형독립인 거듭제곱이 무한히 많으므로',y=-1.6,size=29),distinction=tx('이 거듭제곱들은 ℚ[π]의 기저 · ℚ(π) 전체의 기저라는 뜻은 아니다',y=-2.4,size=23,color=MUTED))
 if i==8:
  yield 145,dict(correspondence=correspond(n=5),question=tx('형식적 부정원 x와 구체적인 수 π',y=-2.3,size=27))
  yield 150,dict(f=eq(r'f(x)=1+2x+x^2',-3.7,2.5,40,color=BLUE,w=6.8),g=eq(r'g(x)=3-x+2x^2',3.7,2.5,40,color=BLUE,w=6.8),coeffs=VGroup(slots('x',coeff=[1,2,1],n=3,y=.1,width=6).shift(LEFT*3.7),slots('x',coeff=[3,-1,2],n=3,y=.1,width=6).shift(RIGHT*3.7)),fv=eq(r'f(\pi)=1+2\pi+\pi^2',-3.7,-1.5,37,color=ORANGE,w=6.8),gv=eq(r'g(\pi)=3-\pi+2\pi^2',3.7,-1.5,37,color=ORANGE,w=6.8),note=eq(r'f,g\in\mathbb Q[x],\quad f\ne g',y=-2.4,size=28,color=MUTED))
  yield 157,dict(assume=eq(r'f(\pi)=g(\pi)\;?',y=2.6,size=53,color=GOLD),difference=eq(r'(1+2\pi+\pi^2)-(3-\pi+2\pi^2)=0',y=1,size=42),h=eq(r'h(x)=f(x)-g(x)=-2+3x-x^2\ne0',y=-.5,size=44),root=eq(r'h(\pi)=0',y=-1.9,size=49,color=GOLD))
  yield 163,dict(condition=eq(r'h=f-g\in\mathbb Q[x]\setminus\{0\}',y=2.3,size=47),contradiction=eq(r'h(\pi)=0\quad\bot\quad h(\pi)\ne0',y=.5,size=55,color=ORANGE),conclusion=eq(r'f\ne g\quad\Longrightarrow\quad f(\pi)\ne g(\pi)',y=-1.4,size=49,color=MINT),note=tx('π를 대입하는 평가 사상은 단사',y=-2.4,size=25,color=MUTED))
 if i==9:
  yield 168,dict(rings=eq(r'\mathbb Q[x]\ \cong\ \mathbb Q[\pi]',y=2.6,size=56,color=PURPLE),first=eq(r'x+1\ \longleftrightarrow\ \pi+1',y=1.3,size=46),second=eq(r'x^2+2x\ \longleftrightarrow\ \pi^2+2\pi',y=.1,size=46),third=eq(r'x^3-2\ \longleftrightarrow\ \pi^3-2',y=-1.1,size=46),note=tx('Ring Isomorphism · 유리수 계수의 덧셈과 곱셈을 보존',y=-2.35,size=24,color=PURPLE))
  yield 172,dict(rings=eq(r'\mathbb Q[x]\ \cong\ \mathbb Q[\pi]',y=2.6,size=50,color=PURPLE),left=eq(r'(x+1)(x-1)=x^2-1',-3.7,.9,39,color=BLUE,w=6.8),right=eq(r'(\pi+1)(\pi-1)=\pi^2-1',3.7,.9,39,color=ORANGE,w=6.8),arrow=DoubleArrow([-1,.0,0],[1,.0,0],color=PURPLE),note=tx('대입 전후의 곱셈 결과가 대응한다',y=-1.7,size=30))
  yield 176,dict(left=eq(r'\frac{f(x)}{g(x)}\in\mathbb Q(x)',-3.7,1.7,52,color=BLUE,w=6.8),right=eq(r'\frac{f(\pi)}{g(\pi)}\in\mathbb Q(\pi)',3.7,1.7,52,color=ORANGE,w=6.8),condition=eq(r'g\in\mathbb Q[x]\setminus\{0\}\quad\Rightarrow\quad g(\pi)\ne0',y=.0,size=43,color=GOLD),iso=eq(r'\boxed{\mathbb Q(x)\cong\mathbb Q(\pi)}',y=-1.5,size=54,color=PURPLE),note=tx('Field Isomorphism · 비영 분모로 나누는 연산까지 보존',y=-2.4,size=23,color=MUTED))
 if i==10:
  yield 181,dict(correspondence=correspond(n=5),left=eq(r'\mathbb Q(x)',-3.7,3.05,36,color=BLUE,w=6),right=eq(r'\mathbb Q(\pi)',3.7,3.05,36,color=ORANGE,w=6),iso=eq(r'\mathbb Q(x)\cong\mathbb Q(\pi)',y=-2.35,size=36,color=PURPLE))
  yield 187,dict(variable=eq('x',-3.7,1.9,88,color=BLUE,w=6),pi=eq(r'\pi=3.1415926535\ldots',3.7,1.9,43,color=ORANGE,w=6),lc=tx('형식적 부정원',-3.7,.5,30,BLUE,w=6),rc=tx('값이 정해진 초월수',3.7,.5,30,ORANGE,w=6),iso=eq(r'\mathbb Q(x)\ \cong\ \mathbb Q(\pi)',y=-.9,size=60,color=PURPLE),scope=tx('유리수 계수의 대수적 연산 구조가 동형이다',y=-2.25,size=27,color=MUTED))
 if i==11:
  yield 192,dict(poly=eq(r'f(x)=a_0+a_1x+\cdots+a_nx^n,\quad a_k\in\mathbb Q',y=2.5,size=43,color=MINT),examples=eq(r'\frac23,\quad\sqrt2,\quad\varphi,\quad\beta',y=.8,size=54,color=MINT),trans=eq(r'\pi,\qquad e,\qquad L',y=-.7,size=56,color=ORANGE),question=tx('다항식 관계로 표현할 수 있는 수는 어디까지일까?',y=-2.2,size=30))
  yield 198,dict(relation=eq(r'f(\alpha)=0',y=2.7,size=56,color=MINT),branches=VGroup(*(VGroup(Line([0,1.9,0],[x,.9,0],color=MUTED,stroke_width=1),box(x,.45,3.1,.9,PURPLE if j==3 else MUTED),tx(label,x,.45,27,PURPLE if j==3 else INK,w=2.9)) for j,(x,label) in enumerate([(-5.25,'표현'),(-1.75,'근사'),(1.75,'작도'),(5.25,'체 확장')]))),structure=tx('Algebraic Structure',y=-1.2,size=40,color=PURPLE),meaning=tx('수를 표현하는 관계가 연산 공간의 구조를 결정한다',y=-2.3,size=28))
  yield 207,dict(compare=comparison())
  yield 211,dict(compare=comparison(),note=tx('축약 규칙의 존재와 부재 · 모든 차원은 ℚ를 기준으로 한다',y=3.2,size=22,color=MUTED))
 if i==12:
  g=VGroup(Ellipse(width=8,height=3.8,color=MINT).move_to([-1.7,.65,0]),eq(r'\sqrt2,\quad\frac23,\quad\varphi,\quad\beta',-1.7,.65,49,MINT,w=7),Circle(radius=.7,color=ORANGE).move_to([4.6,.65,0]),eq(r'\pi',4.6,.65,67,ORANGE),tx('대수적 관계로 표현되는 수',-1.7,2.1,28,MINT,w=7))
  yield 215,dict(boundary=g,meaning=tx('표현의 경계를 넘어서',y=-2.15,size=33))
  yield 219,dict(network=network(),conclusion=tx('수학적 표현의 한계는 새로운 구조의 시작점이다',y=-2.35,size=31,color=ORANGE))

def motion(i,t):
 if i==3 and t in [45,48,50]:
  n={45:4,48:5,50:6}[t];k=n-1;x=k*1.05;j=k%2;end=np.array([(j-.5)*3.7,-.7,0]);s=rf'\alpha^{{{k}}}'
 else:return None
 start=np.array([x,1.5,0]);m=eq(s,x,1.5,34,color=INK,w=1.6);path=CubicBezier(start,start+DOWN*1.3,end+UP*1.3,end)
 return m,path

class Film(Scene):
 index=1
 def construct(self):
  s=T['scenes'][self.index-1];self.body={};self.caption=VGroup();audits=[]
  self.add(tx('초월수  /  05  RELATIONS & EXTENSIONS',-3.4,4.06,18,MUTED,w=8),tx(s['title'],3.9,4.06,21,INK,w=6.6),Line([-7.4,3.65,0],[7.4,3.65,0],color='#304153',stroke_width=1),box(0,-3.46,14.8,1.35,'#283646'))
  changes=dict(shots(self.index));captions={r['start']:r['text'] for r in T['lines'] if s['start']<=r['start']<s['end']};events=sorted(changes.keys()|captions.keys()|{s['end']})
  for t,end in zip(events,events[1:]):
   if t in captions:
    self.remove(self.caption);rows=textwrap.wrap(captions[t],width=56,break_long_words=False,break_on_hyphens=False)
    self.caption=VGroup(*(tx(line,size=23,w=13.8) for line in rows)).arrange(DOWN,buff=.11).move_to([0,-3.46,0]).set_z_index(30)
    assert self.caption.height<=1.20,(t,self.caption.height)
    self.add(self.caption)
   anim=[]
   if t in changes:
    target=changes[t]
    for key,old in list(self.body.items()):
     if key not in target:anim.append(FadeOut(old));self.body.pop(key)
    for key,new in target.items():
     bounds=[float(new.get_left()[0]),float(new.get_right()[0]),float(new.get_bottom()[1]),float(new.get_top()[1])]
     assert bounds[0]>=-7.5 and bounds[1]<=7.5 and bounds[2]>=-2.65 and bounds[3]<=3.48,(self.index,t,key,bounds)
     audits.append(dict(time=t,key=key,bounds=bounds));old=self.body.get(key)
     if old is None:anim.append(FadeIn(new,shift=UP*.06))
     elif isinstance(old,MathTex) and isinstance(new,MathTex):anim.append(TransformMatchingTex(old,new))
     else:anim.append(ReplacementTransform(old,new))
     self.body[key]=new
   if anim:self.play(*anim,run_time=.8)
   remainder=end-t-(.8 if anim else 0);moving=motion(self.index,t)
   if moving:
    mob,path=moving;self.add(mob);self.play(MoveAlongPath(mob,path),run_time=1,rate_func=smooth);self.remove(mob);remainder-=1
   self.wait(remainder+1e-7)
  assert abs(self.time-(s['end']-s['start']))<.04,(self.index,self.time)
  (R/'scenes'/f'{self.index:02d}'/'layout_audit.json').write_text(json.dumps(audits,indent=2),encoding='utf-8')
