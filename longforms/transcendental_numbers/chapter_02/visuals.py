"""Chapter 2: finite enumeration, diagonal extraction and shrinking covers."""
import importlib.util,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
SHARED=R.parent/'chapter_01'/'visuals.py'
spec=importlib.util.spec_from_file_location('transcendental_shared',SHARED)
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
tx,eq,box,slots,axes=shared.tx,shared.eq,shared.box,shared.slots,shared.axes
BG,INK,MUTED=shared.BG,shared.INK,shared.MUTED
MINT,BLUE,GOLD,PURPLE,ORANGE=shared.MINT,shared.BLUE,shared.GOLD,shared.PURPLE,shared.ORANGE
PINK='#DF91BD'
T=json.loads((R/'timing.json').read_text(encoding='utf-8'))
config.tex_dir='media/transcendental_numbers_chapter_02_268s/tex'
DIGITS=['314159','271828','141421','618033','732050','236067']
DIAGONAL=''.join(DIGITS[n][n] for n in range(6))
NEW=''.join('2' if d=='1' else '1' for d in DIAGONAL)
def row(items,y,color=INK,size=36,width=12):
 step=width/len(items)
 return VGroup(*(eq(s,(k-(len(items)-1)/2)*step,y,size,color,w=step-.1) for k,s in enumerate(items)))
def grid_n1():
 vals=[['-x-1','-1','x-1'],['-x','0','x'],['-x+1','1','x+1']];g=VGroup()
 for i,items in enumerate(vals):
  for j,s in enumerate(items):
   x=-3.2+3.2*j;y=1.6-i*1.15;c=ORANGE if s=='0' else BLUE
   g.add(box(x,y,2.8,.9,c),eq(s,x,y,34,c))
   if s=='0':g.add(Line([x-1.25,y+.35,0],[x+1.25,y-.35,0],color=ORANGE,stroke_width=2))
 for k in range(3):g.add(eq(str(k-1),-3.2+k*3.2,2.5,25,GOLD),eq(str(k-1),-5.45,1.6-k*1.15,25,GOLD))
 g.add(eq('a_1',5.7,2.5,28,GOLD),eq('a_0',-6.5,.45,28,GOLD))
 return g
def lattice():
 g=VGroup()
 for k in range(5):
  for j in range(5):
   for i in range(5):
    x=-2.65+i*.93+k*.37;y=-1.9+j*.69+k*.19
    g.add(Dot([x,y,0],radius=.045,color=ORANGE if (i,j,k)==(2,2,2) else BLUE))
 return g
def number_grid(highlight=0):
 g=VGroup()
 for r,s in enumerate(DIGITS):
  y=2.65-r*.61;g.add(eq(rf'r_{{{r+1}}}',-4.7,y,25,MUTED),eq('0.',-3.75,y,27))
  for c,d in enumerate(s):
   x=-2.65+c*1.07;col=PINK if c==r and r<highlight else MUTED
   g.add(box(x,y,.84,.49,col),eq(d,x,y,27,PINK if c==r and r<highlight else INK))
  g.add(eq(r'\ldots',4.2,y,24,MUTED))
 g.add(eq(r'\vdots',-4.7,-1.05,27,MUTED))
 return g
def digit_operation():
 g=VGroup()
 for k,(a,b) in enumerate(zip(DIAGONAL,NEW)):
  x=(k-2.5)*1.8
  g.add(box(x,1.4,1.4,.7,PINK),eq(a,x,1.4,38,PINK),Arrow([x,.95,0],[x,.25,0],buff=.06,color=MUTED),box(x,-.35,1.4,.7,ORANGE),eq(b,x,-.35,38,ORANGE))
 return g
CENTERS=[-5.6,-1.2,-3.35,3.2,1.0,5.65]
def cover(eps=1):
 g=VGroup(Line([-6.7,.85,0],[6.7,.85,0],color=MUTED,stroke_width=1.2))
 for n,x in enumerate(CENTERS,1):
  length=4*eps/(2**n)
  g.add(Rectangle(width=length,height=.48,stroke_width=1,stroke_color=MINT,fill_color=MINT,fill_opacity=.16).move_to([x,.85,0]),Dot([x,.85,0],radius=.055,color=MINT),eq(rf'\alpha_{{{n}}}',x,.2 if n%2 else 1.55,27,MUTED))
 return g
def lengths():
 g=VGroup()
 for n in range(1,6):
  y=2.55-(n-1)*.85;length=8/(2**(n-1));x=-5+length/2
  g.add(Rectangle(width=length,height=.46,stroke_color=MINT,stroke_width=1,fill_color=MINT,fill_opacity=.15).move_to([x,y,0]),eq(rf'I_{n}',-6.2,y,27,MUTED),eq(rf'\varepsilon/{2**n}',-4.6+length,y,29,MINT,w=3))
 return g
def sum_bar(eps=1,y=.15):
 g=VGroup();left=-5.6;total=11.2*eps
 for n in range(1,9):
  w=total/2**n;g.add(Rectangle(width=w,height=.48,stroke_color=MINT,stroke_width=1,fill_color=MINT,fill_opacity=.2).move_to([left+w/2,y,0]));left+=w
 return g
def density(a,b):
 g=VGroup(Line([-6,.7,0],[6,.7,0],color=MUTED,stroke_width=1.3),eq(str(a),-6,.1,28,MUTED),eq(str(b),6,.1,28,MUTED))
 for k in range(1,10):g.add(Dot([-6+1.2*k,.7,0],radius=.055,color=MINT))
 g.add(eq(rf'({a},\ {b})',y=2.15,size=43,color=ORANGE),tx('확대할 때마다 새로운 유리수들이 나타난다',y=-1.2,size=26,color=MINT),tx('표시한 점들은 유리수 · 점 사이에도 무한히 많은 대수적 수와 초월수가 존재',y=-2.2,size=20,color=MUTED))
 return g
def shots(i):
 if i==1:
  yield 0,dict(lt=tx('대수적 실수',-3.7,2.5,29,MINT),rt=tx('실수 전체',3.7,2.5,29,ORANGE),left=eq(r'\overline{\mathbb Q}\cap\mathbb R',-3.7,1.2,47,MINT,w=6),right=eq(r'\mathbb R',3.7,1.2,50,ORANGE),question=eq(r'|\overline{\mathbb Q}\cap\mathbb R|\;\overset{?}{=}\;|\mathbb R|',y=-.3,size=48),formula=eq(r'f(x)=\sum_{k=0}^{n}a_kx^k',y=-1.85,size=36,color=BLUE))
  yield 3,dict(polynomials=row(['x-1=0','x-2=0','x^2-2=0'],2,BLUE,35),arrows=VGroup(*(Arrow([x,1.3,0],[x,.55,0],color=MUTED,buff=0) for x in [-4,0,4])),roots=row(['1','2',r'\pm\sqrt2'],0,MINT,45),infinite=eq(r'x-m=0\quad(m=1,2,3,\ldots)',y=-1.4,size=37),numbers=eq(r'1,2,3,4,\ldots',y=-2.2,size=32,color=MINT))
  yield 9,dict(left=eq(r'\overline{\mathbb Q}\cap\mathbb R',-3.6,1.8,48,MINT,w=6),right=eq(r'\mathbb R',3.6,1.8,52,ORANGE,w=6),question=eq(r'\infty\;\overset{?}{=}\;\infty',y=-.05,size=64),meaning=tx('무한의 크기도 비교할 수 있을까?',y=-1.8,size=30))
  yield 13,dict(generator=slots('x',[r'a_0',r'a_1',r'a_2',r'a_3',r'a_4',r'a_5'],y=.7),question=tx('가능한 모든 다항식을 빠짐없이 나열하려면?',y=-1.3,size=31))
 if i==2:
  yield 19,dict(main=eq(r'\frac12x^2+\frac13x-\frac14=0',y=2.2,size=50),coeff=slots('x',[r'-\frac14',r'\frac13',r'\frac12'],n=3,y=-.1),condition=eq(r'a_k\in\mathbb Q',y=-2,size=36,color=GOLD))
  yield 24,dict(main=eq(r'\operatorname{lcm}(2,3,4)=12\ne0',y=2.75,size=35,color=GOLD),multiply=eq(r'12\left(\frac12x^2+\frac13x-\frac14\right)=0',y=1.35,size=45),expand=eq(r'\frac{12}{2}x^2+\frac{12}{3}x-\frac{12}{4}=0',y=-.05,size=43),result=eq(r'6x^2+4x-3=0',y=-1.7,size=50,color=BLUE))
  for t,k in [(32,1),(33,6),(34,12)]:
   a=axes(0,.35,9,3.5,(-1.6,1,1),(-6,10,2))
   # Only show the portion inside the axes' y range; roots remain fixed.
   xs=np.linspace(-1.55,1,280);pts=[a.c2p(x,k*(.5*x*x+x/3-.25)) for x in xs if -6<=k*(.5*x*x+x/3-.25)<=10]
   curve=VMobject(color=BLUE).set_points_smoothly(pts)
   roots=[(-2-np.sqrt(22))/6,(-2+np.sqrt(22))/6]
   yield t,dict(graph=VGroup(a,curve,*(Dot(a.c2p(x,0),color=MINT) for x in roots)),rule=eq(rf'{k}\left(\frac12x^2+\frac13x-\frac14\right)=0',y=2.8,size=37),note=tx('곱하는 상수는 바뀌어도 근의 위치는 같다',y=-2.1,size=27,color=MINT))
  yield 35,dict(left=eq(r'f\in\mathbb Q[x],\quad f\ne0',-3.5,1.8,40,w=6.5),right=eq(r'Df\in\mathbb Z[x],\quad D\ne0',3.5,1.8,40,BLUE,w=6.5),equivalence=eq(r'f(\alpha)=0\quad\Longleftrightarrow\quad Df(\alpha)=0',y=-.1,size=45,color=MINT),note=tx('모든 대수적 수를 정수 계수 다항식의 근으로 표현 가능',y=-1.8,size=29))
 if i==3:
  yield 40,dict(formula=eq(r'f(x)=a_0+a_1x+\cdots+a_nx^n',y=2.5,size=42),left=eq(r'\deg f\le N',-3.5,.6,48,PURPLE,w=6),right=eq(r'|a_k|\le N,\quad a_k\in\mathbb Z',3.5,.6,39,GOLD,w=6.5),note=tx('차수와 계수의 크기를 함께 제한',y=-1.2,size=29),nonzero=eq(r'f\ne0',y=-2.2,size=33,color=ORANGE))
  yield 44,dict(grid=grid_n1(),rule=eq(r'N=1,\quad f(x)=a_0+a_1x',y=3.1,size=33),count=eq(r'3^2-1=8',y=-1.65,size=42,color=GOLD),note=tx('영다항식 제외 · 상수 1, −1 포함',y=-2.4,size=22,color=MUTED))
  yield 50,dict(grid='keep',rule='keep',count=eq(r'|P_1|=8<\infty',y=-1.65,size=42,color=MINT),note='keep')
  yield 54,dict(generator=slots('x',[r'a_0',r'a_1',r'a_2'],n=3,y=1.6),range=eq(r'a_k\in\{-2,-1,0,1,2\}',y=.2,size=40,color=GOLD),title=eq('N=2',y=-1.25,size=46,color=BLUE),count=eq(r'5^3-1=124',y=-2.15,size=35,color=MINT))
  yield 57,dict(lattice=lattice(),title=eq(r'N=2:\quad 5\times5\times5',y=2.75,size=38,color=BLUE),count=eq(r'5^3-1=124',y=-2.35,size=35,color=MINT),zero=tx('계수 (0,0,0)은 제외',5.05,1.2,20,ORANGE,w=3.6))
  yield 65,dict(lattice='keep',title='keep',count=eq(r'|P_2|=124<\infty',y=-2.35,size=35,color=MINT),zero='keep')
  for t,n in [(68,3),(71,4),(73,5)]:
   yield t,dict(generator=slots('x',[rf'a_{k}' for k in range(n+1)],n=n+1,y=1.0),bound=eq(rf'N={n},\quad |a_k|\le {n}',y=-.3,size=42,color=GOLD),count=eq(rf'|P_{{{n}}}|=({2*n+1})^{{{n+1}}}-1<\infty',y=-1.5,size=39,color=MINT),note=tx('어떤 다항식도 충분히 큰 N에서 반드시 포함된다',y=-2.35,size=24))
 if i==4:
  nested=VGroup()
  for w,h,x,c,n in [(7,4.5,-2.3,PURPLE,3),(5.6,3.5,-2.8,BLUE,2),(3.9,2.4,-3.4,MINT,1)]:nested.add(box(x,.4,w,h,c),eq(rf'P_{n}',x+w/2-.6,.4+h/2-.45,28,c))
  listing=VGroup(*(eq(rf'{n}\ :\ f_{{{n}}}',4.5,2.2-(n-1)*.72,32,BLUE) for n in range(1,6)))
  yield 75,dict(sets=nested,list=listing,arrow=Arrow([1.5,.4,0],[3.2,.4,0],buff=.1,color=MUTED),note=tx('각 단계에서 새로 등장한 다항식만 이어 붙인다',y=-2.35,size=25,color=MINT))
  yield 80,dict(chain=eq(r'P_1\subseteq P_2\subseteq P_3\subseteq\cdots',y=2.5,size=44,color=BLUE),new=eq(r'P_1,\quad P_2\setminus P_1,\quad P_3\setminus P_2,\ldots',y=.9,size=38),enumeration=eq(r'f_1,f_2,f_3,\ldots',y=-.6,size=49,color=MINT),note=tx('유한한 묶음들을 순서대로 · 중복 없이',y=-2.05,size=28))
 if i==5:
  gs=VGroup()
  for x,formula,fun,xr,rootlist in [(-4.6,'x-1',lambda x:x-1,(-.5,2.2,1),[1]),(0,'x^2-2',lambda x:x*x-2,(-1.9,1.9,1),[-np.sqrt(2),np.sqrt(2)]),(4.6,'x^3-x',lambda x:x*x*x-x,(-1.3,1.3,1),[-1,0,1])]:
   a=axes(x,.55,3.7,2.7,xr,(-2.1,2.1,1));gs.add(a,a.plot(fun,x_range=[xr[0],xr[1]],color=BLUE),*(Dot(a.c2p(r,0),color=MINT) for r in rootlist),eq(formula,x,2.65,33,BLUE),tx(f'{len(rootlist)} root'+('s' if len(rootlist)>1 else ''),x,-1.3,24,MINT))
  yield 84,dict(graphs=gs,bound=eq(r'\#\{\mathrm{distinct\ roots}\}\le\deg f',y=-2.15,size=32),note=tx('화면은 실근 기준 · 복소근을 포함해도 가산',y=3.25,size=20,color=MUTED))
  yield 89,dict(polys=row(['x-1','x^2-2','x^2-1','x^3-2'],2.4,BLUE,35),arrows=VGroup(*(Arrow([x,1.75,0],[x,.8,0],buff=0,color=MUTED) for x in [-4.5,-1.5,1.5,4.5])),roots=row(['1',r'-\sqrt2,\sqrt2','-1,1',r'\sqrt[3]2'],.2,MINT,34),flat=eq(r'1,-\sqrt2,\sqrt2,-1,1,\sqrt[3]2,\ldots',y=-1.45,size=39,color=MINT),note=tx('0이 아닌 상수 다항식은 근을 만들지 않는다',y=-2.35,size=23,color=MUTED))
  yield 97,dict(before=eq(r'1,-\sqrt2,\sqrt2,-1,\boxed{1},\sqrt[3]2,\ldots',y=2,size=43),dedup=tx('같은 수를 정확히 식별하여 중복 제거',y=.5,size=28,color=ORANGE),after=eq(r'1,-\sqrt2,\sqrt2,-1,\sqrt[3]2,\ldots',y=-1.1,size=45,color=MINT))
  yield 102,dict(roots=row(['1',r'-\sqrt2',r'\sqrt2','-1',r'\sqrt[3]2',r'\ldots'],1.8,MINT,36),arrows=row([r'\updownarrow']*6,.75,MUTED,30),naturals=row(['1','2','3','4','5',r'\ldots'],-.2,INK,36),result=eq(r'|\overline{\mathbb Q}\cap\mathbb R|=\aleph_0',y=-1.45,size=42,color=MINT),name=tx('Countably Infinite',y=-2.3,size=27,color=MINT))
 if i==6:
  yield 107,dict(known=eq(r'\mathbb N\longleftrightarrow\overline{\mathbb Q}\cap\mathbb R',y=2,size=46,color=MINT),question=eq(r'\mathbb N\overset{?}{\longleftrightarrow}\mathbb R',y=.2,size=54,color=ORANGE),meaning=tx('실수 전체도 목록으로 만들 수 있을까?',y=-1.7,size=30))
  g=VGroup(*(eq(rf'r_{{{n+1}}}=0.{s}\ldots',y=2.5-n*.63,size=32) for n,s in enumerate(DIGITS)))
  yield 111,dict(list=g,assumption=tx('가정: (0,1)의 모든 실수가 목록에 있다',y=-1.8,size=29,color=ORANGE),canonical=tx('끝에 9가 무한히 반복되지 않는 표준 소수 표현',y=-2.4,size=21,color=MUTED))
 if i==7:
  for t,n in [(117,1),(121,2),(125,3),(129,6)]:
   yield t,dict(matrix=number_grid(n),selected=row([d if k<n else r'\cdot' for k,d in enumerate(DIAGONAL)],-1.65,PINK,34,width=7),note=tx('각 행에서 그 행 번호와 같은 자리의 숫자를 선택',y=-2.4,size=22,color=MUTED))
  yield 133,dict(operation=digit_operation(),rule=eq(r'g(d)=\begin{cases}2&d=1\\1&d\ne1\end{cases}',y=2.8,size=34,color=INK),note=tx('각 자리에서 반드시 다른 숫자를 선택',y=-1.8,size=27,color=ORANGE))
  yield 138,dict(operation=digit_operation(),new=eq(rf'r_*=0.{NEW}\ldots',y=-1.75,size=52,color=ORANGE),rule=tx('새 수는 1과 2만 사용하므로 소수 표현의 중복 문제가 없다',y=2.8,size=22,color=MUTED))
  for t,n in [(143,0),(146,1),(149,2)]:
   a=DIGITS[n];b=NEW;comparison=VGroup()
   for k,(d,e) in enumerate(zip(a,b)):
    x=(k-2.5)*1.4;col=ORANGE if k==n else MUTED
    comparison.add(eq(d,x,1.15,42,col),eq(e,x,-.05,42,col))
    if k==n:comparison.add(box(x,.55,1.1,2.0,ORANGE))
   yield t,dict(compare=comparison,oldlabel=eq(rf'r_{{{n+1}}}',-6,1.15,36,MUTED),newlabel=eq(r'r_*',-6,-.05,36,ORANGE),difference=eq(rf'r_*\ne r_{{{n+1}}}',y=-1.7,size=52,color=ORANGE),note=tx(f'{n+1}번째 자리에서 다르다',y=2.8,size=29))
  yield 152,dict(result=eq(r'r_*\ne r_n\qquad\forall n\in\mathbb N',y=1.45,size=53,color=ORANGE),reason=eq(r'(r_*)_n=g(d_{nn})\ne d_{nn}',y=-.15,size=44),meaning=tx('어떤 행을 선택해도 그 행과 다른 자리가 있다',y=-1.85,size=29))
  yield 156,dict(list=eq(r'\{r_1,r_2,r_3,\ldots\}',-3.4,1.2,42,w=6),outside=eq(r'r_*',4,1.2,76,ORANGE),contradiction=eq(r'r_*\notin\{r_1,r_2,r_3,\ldots\}',y=-.6,size=46,color=ORANGE),meaning=tx('모두 나열했다는 가정과 모순',y=-2,size=29,color=ORANGE))
  yield 163,dict(result=eq(r'r_*\ne r_n\quad\forall n',y=1.5,size=57,color=ORANGE),name=tx('Cantor’s Diagonal Argument',y=-.2,size=39),meaning=tx('목록의 대각선에서 목록 밖의 수를 만든다',y=-1.9,size=29))
 if i==8:
  yield 166,dict(left=tx('Countable',-3.8,2.6,32,MINT),right=tx('Uncountable',3.8,2.6,32,ORANGE),lc=eq(r'\mathbb N\longleftrightarrow A',-3.8,1,42,MINT,w=6),rc=eq(r'\mathbb N\not\longleftrightarrow\mathbb R',3.8,1,42,ORANGE,w=6.5),comparison=eq(r'\aleph_0<2^{\aleph_0}',y=-1.2,size=61,color=GOLD),condition=eq(r'A=\overline{\mathbb Q}\cap\mathbb R',y=-2.3,size=30,color=MUTED))
  yield 173,dict(result=eq(r'|A|=\aleph_0<|\mathbb R|=2^{\aleph_0}',y=1.6,size=54,color=GOLD),meaning=tx('기수: 집합을 이루는 원소의 개수',y=-.1,size=31),note=tx('이제 길이의 관점으로 · 기수와 측도는 다른 개념',y=-1.9,size=28,color=MUTED))
 if i==9:
  nl=NumberLine(x_range=[0,1,.2],length=12,include_ticks=False,color=MUTED).move_to([0,.2,0]);nums=[1,.5,1/3,np.sqrt(2)/2,2/3]
  g=VGroup(nl)
  for n,v in enumerate(nums,1):g.add(Dot(nl.n2p(v),color=MINT),eq(rf'\alpha_{n}',nl.n2p(v)[0],.8+(n%2)*.5,27,MINT))
  yield 179,dict(order=row(['1',r'\frac12',r'\frac13',r'\frac{\sqrt2}2',r'\frac23'],2.65,MINT,35),line=g,note=tx('열거 순서는 수직선의 대소 순서와 다르다',y=-1.5,size=29),condition=eq(r'A=\{\alpha_1,\alpha_2,\ldots\}',y=-2.3,size=32,color=MUTED))
  yield 185,dict(cover=cover(),formula=eq(r'I_n=\left(\alpha_n-\frac{\varepsilon}{2^{n+1}},\ \alpha_n+\frac{\varepsilon}{2^{n+1}}\right)',y=-1.0,size=39),length=eq(r'|I_n|=\frac{\varepsilon}{2^n},\quad\varepsilon>0',y=-2.1,size=36,color=MINT),note=tx('길이는 반지름의 2배 · 구간은 서로 겹쳐도 된다',y=2.8,size=24,color=MUTED))
  yield 190,dict(lengths=lengths(),formula=eq(r'\frac\varepsilon2,\ \frac\varepsilon4,\ \frac\varepsilon8,\ \frac\varepsilon{16},\ldots',y=-2.15,size=36,color=MINT))
 if i==10:
  yield 200,dict(sum=sum_bar(),series=eq(r'\sum_{n=1}^{\infty}|I_n|=\frac\varepsilon2+\frac\varepsilon4+\frac\varepsilon8+\cdots',y=2.5,size=43,color=MINT),result=eq(r'=\varepsilon\left(\frac12+\frac14+\frac18+\cdots\right)=\varepsilon',y=-1.45,size=42),note=tx('구간을 실제로 이어 붙인 배치가 아니라 길이를 합한 막대',y=-2.35,size=21,color=MUTED))
  yield 207,dict(cover=cover(.65),sum=sum_bar(.65,y=-1.0),epsilon=eq(r'\varepsilon>0\quad\text{arbitrarily small}',y=2.7,size=37,color=MINT),formula=eq(r'A\subseteq\bigcup_{n=1}^{\infty}I_n,\quad\sum_{n=1}^{\infty}|I_n|=\varepsilon',y=-2.15,size=32))
  for t,e in [(210,.3),(213,.12),(216,.035)]:
   yield t,dict(cover=cover(e),sum=sum_bar(e,y=-1.0),epsilon=eq(rf'\varepsilon\ \searrow\quad({e:g}\ \mathrm{{illustration}})',y=2.7,size=34,color=MINT),formula=eq(r'A\subseteq\bigcup_{n=1}^{\infty}I_n,\quad\sum_{n=1}^{\infty}|I_n|=\varepsilon',y=-2.15,size=32),note=tx('점은 고정 · 덮개만 축소 · 그림은 유한한 예시',y=1.95,size=22,color=MUTED))
  yield 218,dict(condition=eq(r'A=\overline{\mathbb Q}\cap\mathbb R\subseteq\bigcup_{n=1}^{\infty}I_n',y=2.7,size=36),bound=eq(r'0\le\mu(A)\le\mu\!\left(\bigcup I_n\right)\le\sum|I_n|=\varepsilon',y=1.1,size=40),quantifier=eq(r'\forall\varepsilon>0',y=-.25,size=43,color=MINT),result=eq(r'\boxed{\mu(A)=0}',y=-1.65,size=56,color=MINT))
 if i==11:
  yield 222,dict(cover=cover(.035),claim=tx('측도가 0이라는 것이 점들이 드물다는 뜻일까?',y=2.65,size=31),meaning=tx('길이와 조밀성은 서로 다른 성질',y=-1.3,size=32,color=GOLD),note=tx('점을 지우지 않고 수직선을 확대해 본다',y=-2.3,size=25,color=MUTED))
  yield 227,dict(zoom=density(.6,.7))
  yield 230,dict(zoom=density(.64,.65))
  yield 232,dict(interval=VGroup(Line([-6.5,1.45,0],[6.5,1.45,0],color=ORANGE,stroke_width=3),*(Dot([-6.5+k*.65,1.45,0],radius=.035,color=MINT) for k in range(21))),unit=eq(r'[0,1]',y=2.65,size=40),measure=eq(r'\mu(A\cap[0,1])=0,\quad\mu([0,1]\setminus A)=1',y=-.15,size=42,color=GOLD),meaning=tx('거의 모든 실수는 초월수',y=-1.45,size=34,color=ORANGE),note=tx('대수적 실수와 초월수 모두 모든 열린 구간에 조밀하다',y=-2.35,size=23,color=MUTED))
 if i==12:
  yield 238,dict(polynomial=eq(r'\sum_{k=0}^{n}a_kx^k',-4,1.7,48,BLUE,w=5),roots=eq(r'f_1,f_2,\ldots\ \longrightarrow\ \alpha_1,\alpha_2,\ldots',2.6,1.7,38,MINT,w=8),cardinality=eq(r'|A|=\aleph_0<2^{\aleph_0}=|\mathbb R|',y=-.1,size=45,color=GOLD),measure=eq(r'\mu(A)=0',y=-1.75,size=46,color=MINT))
  yield 247,dict(constants=eq(r'\pi,\quad e,\quad L,\quad\tau,\ldots',y=2.25,size=62,color=ORANGE),known=eq(r'\mu(A)=0',-3.5,.3,47,MINT,w=6),question=eq(r'\tau\notin A\;?',3.5,.3,51,GOLD,w=6),meaning=tx('집합이 작다는 사실만으로 특정 수의 초월성을 판정할 수 없다',y=-1.6,size=28),note=tx('τ는 성질을 판정할 대상인 수',y=-2.4,size=21,color=MUTED))
  yield 256,dict(target=eq(r'\tau',y=2.5,size=74,color=GOLD),question=eq(r'f(\tau)\ne0\quad\forall f\in\mathbb Q[x]\setminus\{0\}\;?',y=.7,size=42),meaning=tx('특정한 수에 대해 직접 증명하려면?',y=-1.0,size=31),distance=eq(r'\left|\tau-\frac pq\right|',y=-2.05,size=36,color=BLUE))
  nl=NumberLine(x_range=[1,1.6,.1],length=12,include_ticks=False,color=MUTED).move_to([0,.7,0]);g=VGroup(nl)
  for value,symbol,col,up in [(1,'1',GOLD,True),(1.4,r'\frac75',GOLD,True),(17/12,r'\frac{17}{12}',GOLD,False),(1.5,r'\frac32',GOLD,True),(np.sqrt(2),r'\sqrt2',MINT,True)]:
   p=nl.n2p(value);y=2.8 if col==MINT else 1.8 if up else -.45
   g.add(Dot(p,color=col),DashedLine(p,[p[0],y-.35 if up else y+.35,0],color=col,stroke_width=1),eq(symbol,p[0],y,35,col))
  yield 262,dict(line=g,distance=eq(r'\left|\sqrt2-\frac pq\right|',y=-1.35,size=50,color=BLUE),meaning=tx('How Accurately Can We Approximate?',y=-2.4,size=24))

class Film(Scene):
 index=1
 def construct(self):
  s=T['scenes'][self.index-1];self.body={};self.caption=VGroup();audits=[]
  self.add(tx('초월수  /  02  COUNTABILITY & MEASURE',-3.4,4.06,18,MUTED,w=8.0),tx(s['title'],3.9,4.06,21,INK,w=6.6),Line([-7.4,3.65,0],[7.4,3.65,0],color='#304153',stroke_width=1),box(0,-3.46,14.8,1.35,'#283646'))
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
     if isinstance(new,str):continue
     bounds=[float(new.get_left()[0]),float(new.get_right()[0]),float(new.get_bottom()[1]),float(new.get_top()[1])]
     assert bounds[0]>=-7.5 and bounds[1]<=7.5 and bounds[2]>=-2.65 and bounds[3]<=3.48,(self.index,t,key,bounds)
     audits.append(dict(time=t,key=key,bounds=bounds))
     old=self.body.get(key)
     if old is None:anim.append(FadeIn(new,shift=UP*.06))
     elif isinstance(old,MathTex) and isinstance(new,MathTex):anim.append(TransformMatchingTex(old,new))
     else:anim.append(ReplacementTransform(old,new))
     self.body[key]=new
   if anim:self.play(*anim,run_time=.8)
   self.wait(end-t-(.8 if anim else 0)+1e-7)
  assert abs(self.time-(s['end']-s['start']))<.04,(self.index,self.time)
  (R/'scenes'/f'{self.index:02d}'/'layout_audit.json').write_text(json.dumps(audits,indent=2),encoding='utf-8')
