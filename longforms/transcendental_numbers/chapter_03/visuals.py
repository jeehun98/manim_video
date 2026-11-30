"""Rational approximation, factorial digit design and an exact contradiction."""
import importlib.util,json,textwrap
from pathlib import Path
from math import factorial,log10
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('transcendental_shared',R.parent/'chapter_01'/'visuals.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
tx,eq,box,slots,axes=shared.tx,shared.eq,shared.box,shared.slots,shared.axes
BG,INK,MUTED=shared.BG,shared.INK,shared.MUTED
MINT,BLUE,GOLD,PURPLE,ORANGE=shared.MINT,shared.BLUE,shared.GOLD,shared.PURPLE,shared.ORANGE
PINK='#DF91BD'
T=json.loads((R/'timing.json').read_text(encoding='utf-8'))
config.tex_dir='media/transcendental_numbers_chapter_03_185s/tex'
def approximation(p,q):
 alpha=np.sqrt(2);value=p/q;error=abs(value-alpha);span=4*error
 line=NumberLine(x_range=[alpha-span,alpha+span,span/2],length=11.2,include_ticks=False,color=MUTED).move_to([0,.85,0])
 pos=line.n2p(value);center=line.n2p(alpha)
 g=VGroup(line,Dot(center,color=MINT),Dot(pos,color=GOLD),DashedLine(pos,[pos[0],-.1,0],color=GOLD),eq(rf'\frac{{{p}}}{{{q}}}' if q!=1 else str(p),pos[0],-.55,42,GOLD),eq(r'\sqrt2',center[0],2.2,50,MINT),Line([pos[0],1.5,0],[center[0],1.5,0],color=PINK,stroke_width=4),tx('Error',(pos[0]+center[0])/2,1.85,22,PINK),tx(f'{alpha-span:.6f}',-5.6,.25,20,MUTED,w=2.6),tx(f'{alpha+span:.6f}',5.6,.25,20,MUTED,w=2.6))
 return g
def integer_axis():
 g=VGroup(Line([-5.5,.45,0],[5.5,.45,0],color=MUTED))
 for n in range(-4,5):
  x=n*1.25;g.add(Dot([x,.45,0],color=ORANGE if n==0 else GOLD),eq(str(n),x,-.1,27,ORANGE if n==0 else MUTED))
 g.add(Line([-.18,.25,0],[.18,.65,0],color=ORANGE),Line([-.18,.65,0],[.18,.25,0],color=ORANGE),Line([0,1.0,0],[1.25,1.0,0],color=MINT),eq('1',.625,1.36,30,MINT))
 return g
def digit_tape(active=()):
 g=VGroup()
 for n in range(1,25):
  c=(n-1)%12;r=(n-1)//12;x=-5.75+c*1.04;y=2.1-r*1.5;is_one=n in active;col=ORANGE if is_one else MUTED
  g.add(box(x,y,.82,.65,col),eq('1' if is_one else '0',x,y,31,col),tx(str(n),x,y-.55,18,MUTED,w=.8))
 return g
def compressed_tape(cut=6):
 g=VGroup();positions=[1,2,6,24,120];xs=[-5.6,-3.6,-1.4,1.4,4.8]
 for n,x in zip(positions,xs):
  c=GOLD if n<=cut else PINK
  g.add(box(x,1.45,1.0,.8,c),eq('1',x,1.45,42,c),tx(str(n),x,2.25,24,MUTED,w=1.3))
 for x in [-2.5,0,3.15]:g.add(eq(r'\cdots',x,1.45,28,MUTED))
 g.add(tx('자리 사이의 긴 0 구간을 압축하여 표시',y=.35,size=23,color=MUTED))
 return g
def cutoff(cut):
 x=-.1 if cut==6 else 3.0
 return VGroup(DashedLine([x,.75,0],[x,2.8,0],color=INK,stroke_width=2),tx('Cutoff',x,.0,22,INK,w=1.7))
def log_comparison(n):
 a=axes(0,.3,11.5,3.4,(0,26,5),(-140,4,20))
 lower=a.plot(lambda x:log10(.25)-4*x,x_range=[0,26],color=BLUE)
 upper=a.plot(lambda x:log10(2)-(n+1)*x,x_range=[0,min(26,140/(n+1))],color=MINT)
 x=factorial(n);y=log10(2)-factorial(n+1)
 g=VGroup(a,lower,upper,Dot(a.c2p(x,y),color=MINT,radius=.09),eq(r'\log_{10}q',5.9,-1.6,23,MUTED),tx('log₁₀ Error',-6.4,.4,20,MUTED,w=1.1),eq(rf'n={n},\quad q_n=10^{{{factorial(n)}}}',y=2.8,size=35,color=MINT))
 return g
def shots(i):
 if i==1:
  line=NumberLine(x_range=[1,1.6,.1],length=12,include_ticks=False,color=MUTED).move_to([0,.7,0]);g=VGroup(line)
  for value,symbol,col,y in [(1,'1',GOLD,1.8),(1.4,r'\frac75',GOLD,1.8),(17/12,r'\frac{17}{12}',GOLD,-.45),(1.5,r'\frac32',GOLD,1.8),(np.sqrt(2),r'\sqrt2',MINT,2.8)]:
   p=line.n2p(value);g.add(Dot(p,color=col),DashedLine(p,[p[0],y-.35 if y>0 else y+.35,0],color=col,stroke_width=1),eq(symbol,p[0],y,35,col))
  yield 0,dict(line=g,error=eq(r'\left|\sqrt2-\frac pq\right|',y=-1.35,size=50,color=BLUE),meaning=tx('How Accurately Can We Approximate?',y=-2.4,size=24))
  for t,p,q in [(4,1,1),(7,3,2),(10,7,5),(12,17,12)]:
   error=abs(p/q-np.sqrt(2))
   yield t,dict(line=approximation(p,q),info=eq(rf'q={q},\qquad E=\left|\sqrt2-\frac pq\right|\approx {error:.5f}',y=-1.6,size=35,color=PINK),note=tx('이 근사열에서 오차가 감소 · 각 단계는 오차에 맞추어 확대',y=-2.35,size=23,color=MUTED))
  yield 14,dict(left=eq(r'\frac pq\longrightarrow\sqrt2',-3.6,1.9,50,GOLD,w=6),right=eq(r'(\sqrt2)^2-2=0',3.6,1.9,48,BLUE,w=6),error=eq(r'\left|\sqrt2-\frac pq\right|',-3.6,-.1,50,PINK,w=6),relation=eq(r'f(x)=x^2-2',3.6,-.1,43,BLUE,w=6),question=tx('대수적 관계는 근사의 정확도를 어떻게 제한할까?',y=-2,size=29))
 if i==2:
  yield 20,dict(polynomial=eq(r'f(x)=x^2-2',y=2.75,size=43,color=BLUE),left=eq(r'f(\sqrt2)=(\sqrt2)^2-2=0',-3.6,.8,40,MINT,w=6.5),right=eq(r'f(p/q)=\left(\frac pq\right)^2-2\ne0',3.6,.8,40,GOLD,w=6.5),condition=eq(r'p\in\mathbb Z,\quad q\in\mathbb N',y=-1.25,size=37),note=tx('p/q는 유리수, √2는 무리수',y=-2.25,size=27,color=MUTED))
  yield 25,dict(start=eq(r'\left(\frac pq\right)^2-2',-4.7,1.8,48,w=4),middle=eq(r'\frac{p^2}{q^2}-\frac{2q^2}{q^2}',0,1.8,48,w=4),result=eq(r'\frac{p^2-2q^2}{q^2}',4.7,1.8,51,GOLD,w=4),arrows=VGroup(Arrow([-3.1,1.8,0],[-2.1,1.8,0],color=MUTED,buff=.1),Arrow([2.1,1.8,0],[3.1,1.8,0],color=MUTED,buff=.1)),note=tx('분모 q²로 통일',y=-.6,size=30,color=PURPLE),condition=eq(r'p,q\in\mathbb Z,\quad q>0',y=-2,size=34,color=MUTED))
  yield 30,dict(numerator=eq(r'p^2-2q^2\in\mathbb Z\setminus\{0\}',y=2.6,size=45,color=GOLD),integers=integer_axis(),reason=eq(r'p^2=2q^2\ \Longrightarrow\ p/q=\pm\sqrt2\notin\mathbb Q',y=-1.1,size=36,color=MUTED),bound=eq(r'|p^2-2q^2|\ge1',y=-2.15,size=44,color=MINT))
  yield 37,dict(numerator=eq(r'|p^2-2q^2|\ge1',y=2,size=49,color=GOLD),fraction=eq(r'\left|\frac{p^2-2q^2}{q^2}\right|\ge\frac1{q^2}',y=.05,size=57,color=MINT),note=tx('다항식의 값에 대한 하한 · 아직 근사 오차 자체는 아니다',y=-2,size=26,color=MUTED))
 if i==3:
  yield 41,dict(before=eq(r'\left|\left(\frac pq\right)^2-(\sqrt2)^2\right|\ge\frac1{q^2}',y=2.25,size=43),factored=eq(r'\left|\frac pq-\sqrt2\right|\,\left|\frac pq+\sqrt2\right|\ge\frac1{q^2}',y=.5,size=48),error=eq(r'E=\left|\frac pq-\sqrt2\right|',-3.6,-1.3,43,PINK,w=6),other=eq(r'B=\left|\frac pq+\sqrt2\right|',3.6,-1.3,43,MUTED,w=6))
  yield 48,dict(error=eq(r'E=\left|\frac pq-\sqrt2\right|',-3.6,2,43,PINK,w=6),other=eq(r'B=\left|\frac pq+\sqrt2\right|',3.6,2,43,MUTED,w=6),limit=eq(r'\frac pq\to\sqrt2\quad\Longrightarrow\quad B\to2\sqrt2',y=.1,size=45),bound=eq(r'E<1\ \Longrightarrow\ B<1+2\sqrt2<4',y=-1.8,size=40,color=MINT))
  yield 53,dict(product=eq(r'EB\ge\frac1{q^2},\quad B<4',y=2.35,size=44),lower=eq(r'E\ge\frac1{4q^2}',y=.4,size=68,color=PINK),condition=eq(r'E\ge1\ \Longrightarrow\ E\ge1\ge\frac1{4q^2}',y=-1.35,size=35,color=MUTED),result=tx('모든 p∈ℤ, q∈ℕ에 대해 C=1/4 사용 가능',y=-2.35,size=24,color=MINT))
 if i==4:
  yield 59,dict(transition=eq(r'x^2-2\quad\longrightarrow\quad f(x)=\sum_{k=0}^{d}a_kx^k',y=2.7,size=39,color=BLUE),generator=slots('x',[r'a_0',r'a_1',r'a_2',r'a_3',r'a_4'],n=5,y=.3),conditions=eq(r'a_k\in\mathbb Z,\quad f(\alpha)=0,\quad\deg f=d\ge2',y=-1.2,size=35),note=tx('α는 대수적 무리수 · f는 정수 계수 기약다항식',y=-2.3,size=25,color=MUTED))
  yield 63,dict(eval=eq(r'f(p/q)=a_0+a_1\frac pq+\cdots+a_d\frac{p^d}{q^d}',y=2.4,size=41),common=eq(r'=\frac{a_0q^d+a_1pq^{d-1}+\cdots+a_dp^d}{q^d}',y=.65,size=43,color=GOLD),integer=eq(r'=\frac K{q^d},\quad K\in\mathbb Z\setminus\{0\}',y=-.9,size=38),bound=eq(r'|f(p/q)|\ge\frac1{q^d}',y=-2.15,size=39,color=MINT))
  yield 71,dict(local=eq(r'|f(p/q)-f(\alpha)|\le M\left|\frac pq-\alpha\right|',y=2.3,size=43),lower=eq(r'\frac1{q^d}\le M\left|\frac pq-\alpha\right|',y=.6,size=48),result=eq(r'\left|\alpha-\frac pq\right|\ge\frac C{q^d}',y=-1.3,size=49,color=BLUE),note=tx('평균값 정리 · 근방에서 M≥max(1, |f′|), C=min(1, 1/M)>0',y=-2.4,size=21,color=MUTED))
  yield 79,dict(title=tx('Liouville’s Approximation Theorem',y=2.6,size=34),formula=eq(r'\left|\alpha-\frac pq\right|\ge\frac{C(\alpha)}{q^d}',y=.6,size=64,color=BLUE),conditions=eq(r'\alpha\in\overline{\mathbb Q}\setminus\mathbb Q,\quad d=\deg\alpha\ge2,\quad C(\alpha)>0',y=-1.3,size=32),quantifier=eq(r'\forall p\in\mathbb Z,\quad\forall q\in\mathbb N',y=-2.35,size=32,color=MUTED))
 if i==5:
  yield 82,dict(left=eq(r'E\ge\frac C{q^d}',-3.6,1.6,61,BLUE,w=6),right=eq(r'E_{\mathrm{new}}<\frac C{q^d}\;?',3.6,1.6,57,PINK,w=6),question=tx('근사 한계를 위반하는 수를 직접 설계할 수 있을까?',y=-.5,size=31),note=tx('분모의 크기보다 더 빠르게 오차가 감소하도록',y=-2,size=26,color=MUTED))
  yield 88,dict(tape=digit_tape(),rule=eq(r'\mathrm{Position}=n!\quad(n\ge1)',y=-1.35,size=43,color=PURPLE),note=tx('팩토리얼 위치에는 1, 나머지에는 0',y=-2.35,size=27,color=MUTED))
  yield 91,dict(tape=digit_tape([1,2,6]),rule=eq(r'1!=1,\quad2!=2,\quad3!=6',y=-1.35,size=42,color=PURPLE),note='keep')
  yield 94,dict(tape=digit_tape([1,2,6,24]),rule=eq(r'1,2,6,24,120,\ldots',y=-1.35,size=43,color=PURPLE),note=tx('1은 1!, 2!, 3!, 4!, 5!, …번째 자리에 등장',y=-2.35,size=25,color=MUTED))
  yield 98,dict(tape=compressed_tape(120),factorial=eq(r'1!\to2!\to3!\to4!\to5!\to\cdots',y=-1.2,size=43,color=PURPLE),note=tx('0 구간은 계속 길어지며 1은 무한히 등장',y=-2.25,size=25,color=MUTED))
  yield 101,dict(series=eq(r'L=10^{-1}+10^{-2}+10^{-6}+10^{-24}+\cdots',y=2.1,size=43),definition=eq(r'L=\sum_{n=1}^{\infty}10^{-n!}',y=.1,size=64,color=ORANGE),name=tx('Liouville Constant',y=-1.8,size=33,color=ORANGE),start=tx('합은 n=1부터 시작',y=-2.4,size=21,color=MUTED))
 if i==6:
  yield 104,dict(tape=compressed_tape(6),cut=cutoff(6),rational=eq(r'L_3=0.110001=\frac{110001}{10^6},\quad q_3=10^6',y=-1.15,size=38,color=GOLD),tail=eq(r'E_3=L-L_3=10^{-24}+10^{-120}+\cdots',y=-2.25,size=33,color=PINK))
  yield 112,dict(q=eq(r'q_3=10^6',-3.6,2.3,47,GOLD,w=6),error=eq(r'E_3\approx10^{-24}',3.6,2.3,47,PINK,w=6),rewrite=eq(r'10^{-24}=10^{-6\cdot4}=(10^6)^{-4}',y=.55,size=45),result=eq(r'E_3\approx\frac1{q_3^4}',y=-1.15,size=59,color=PINK),note=tx('≈는 첫 나머지 항에 의한 근사 · 엄밀한 상한은 곧 유도',y=-2.4,size=22,color=MUTED))
  yield 119,dict(tape=compressed_tape(24),cut=cutoff(24),rational=eq(r'q_4=10^{24}',-3.4,-1.25,48,GOLD,w=6),tail=eq(r'E_4=10^{-120}+10^{-720}+\cdots',3.4,-1.25,35,PINK,w=6.5),note=tx('24번째 자리의 1까지 근삿값에 포함',y=-2.4,size=24,color=MUTED))
  yield 123,dict(tape='keep',cut='keep',rational='keep',tail='keep',note=eq(r'120=24\times5,\qquad10^{-120}=(10^{24})^{-5}',y=-2.35,size=31,color=PINK))
  yield 128,dict(left=eq(r'q_3=10^6,\quad E_3\approx\frac1{q_3^4}',-3.6,1.5,42,PINK,w=6.5),right=eq(r'q_4=10^{24},\quad E_4\approx\frac1{q_4^5}',3.6,1.5,42,PINK,w=6.5),exponent=eq(r'4\longrightarrow5\longrightarrow6\longrightarrow\cdots',y=-.6,size=49,color=PURPLE),meaning=tx('오차 감소를 결정하는 지수 자체가 증가한다',y=-2.1,size=28))
 if i==7:
  yield 132,dict(definition=eq(r'L_n=\sum_{k=1}^{n}10^{-k!}=\frac{p_n}{q_n},\quad q_n=10^{n!}',y=2.3,size=43,color=GOLD),tail=eq(r'0<E_n=L-L_n=10^{-(n+1)!}+10^{-(n+2)!}+\cdots',y=.5,size=40,color=PINK),factorial=eq(r'(n+1)!=(n+1)n!',y=-1.15,size=46,color=PURPLE),note=tx('서로 다른 정수 자리의 합 · 항상 양의 나머지',y=-2.35,size=23,color=MUTED))
  yield 136,dict(tail=eq(r'E_n\le10^{-(n+1)!}\left(1+\frac1{10}+\frac1{10^2}+\cdots\right)',y=2.3,size=38),geometric=eq(r'=\frac{10}{9}\,10^{-(n+1)!}<2\cdot10^{-(n+1)!}',y=.7,size=43),rewrite=eq(r'2\cdot10^{-(n+1)n!}=\frac2{(10^{n!})^{n+1}}',y=-.8,size=43,color=PURPLE),bound=eq(r'0<L-L_n<\frac2{q_n^{n+1}}',y=-2.1,size=42,color=MINT))
  for t,n in [(141,3),(143,4),(145,5)]:
   yield t,dict(stage=eq(rf'n={n},\quad q_n=10^{{{factorial(n)}}}',y=2.5,size=42,color=GOLD),error=eq(rf'E_n<2\cdot10^{{-{factorial(n+1)}}}=\frac2{{q_n^{{{n+1}}}}}',y=.7,size=52,color=MINT),exponent=eq(rf'n+1={n+1}\quad\longrightarrow\quad\infty',y=-1.1,size=48,color=PURPLE),meaning=tx('분모에 대한 근사 지수가 제한 없이 증가',y=-2.3,size=27))
 if i==8:
  yield 147,dict(assumption=eq(r'L\in\overline{\mathbb Q}\;?',y=2.6,size=50),polynomial=eq(r'a_0+a_1L+\cdots+a_dL^d=0,\quad d<\infty',y=1.15,size=42,color=BLUE),left=eq(r'E_n\ge\frac C{q_n^d}',-3.6,-.8,52,BLUE,w=6),right=eq(r'E_n<\frac2{q_n^{n+1}}',3.6,-.8,52,MINT,w=6),irrational=tx('1은 무한히 등장하고 0 간격은 무한히 증가 → 비순환소수 → L∉ℚ',y=-2.35,size=22,color=MUTED))
  for t,n in [(155,3),(158,4)]:
   yield t,dict(graph=log_comparison(n),lower=tx('Lower Bound: C/qᵈ',-3.4,-1.95,24,BLUE,w=6),upper=tx('Upper Bound: 2/qₙⁿ⁺¹',3.4,-1.95,24,MINT,w=6),note=tx('예시 d=4, C=1/4 · 점은 qₙ에서 실제 오차가 아닌 상한',y=-2.4,size=20,color=MUTED))
  yield 161,dict(combined=eq(r'\frac C{q_n^d}\le E_n<\frac2{q_n^{n+1}}',y=2.35,size=53),rearrange=eq(r'0<C<\frac2{q_n^{n+1-d}}\longrightarrow0',y=.45,size=53,color=ORANGE),fixed=tx('임의의 고정된 d와 C>0에 대해 모순',y=-1.35,size=30,color=ORANGE),condition=eq(r'q_n=10^{n!}\to\infty,\quad n+1-d\to\infty',y=-2.35,size=31,color=MUTED))
  yield 163,dict(definition=eq(r'L=\sum_{n=1}^{\infty}10^{-n!}',y=2.1,size=56),result=eq(r'\boxed{L\notin\overline{\mathbb Q}}',y=.05,size=76,color=ORANGE),meaning=tx('Transcendental',y=-1.75,size=39,color=ORANGE),condition=tx('어떠한 유한 차수의 유리수 계수 다항식의 근도 될 수 없다',y=-2.4,size=23,color=MUTED))
 if i==9:
  yield 167,dict(left=eq(r'f(\alpha)=0\quad\Longrightarrow\quad\left|\alpha-\frac pq\right|\ge\frac C{q^d}',y=1.9,size=47,color=BLUE),right=eq(r'0<L-L_n<\frac2{q_n^{n+1}}\quad\Longrightarrow\quad L\notin\overline{\mathbb Q}',y=-.35,size=45,color=MINT),note=tx('모든 초월수가 이러한 Liouville 근사 성질을 갖는 것은 아니다',y=-2.1,size=25,color=MUTED))
  circle=Circle(radius=1.05,color=ORANGE).move_to([0,.8,0]);a=axes(4.7,.65,3.4,2.4,(-1,1.5,1),(-.1,4.6,1))
  yield 175,dict(left=eq(r'L=\sum_{n=1}^{\infty}10^{-n!}',-4.6,.9,37,ORANGE,w=4),middle=VGroup(circle,Line([-1.05,.8,0],[1.05,.8,0],color=MUTED),eq(r'\pi=C/d',0,-.9,36,ORANGE)),right=VGroup(a,a.plot(lambda x:np.exp(x),x_range=[-1,1.5],color=ORANGE),eq(r'e=\sum_{n=0}^{\infty}\frac1{n!}',4.7,-1.2,33,ORANGE,w=4)),labels=VGroup(tx('의도적으로 구성한 수',-4.6,2.65,22,MUTED,w=4),tx('기하학에서 등장',0,2.65,22,MUTED,w=4),tx('해석학에서 등장',4.7,2.65,22,MUTED,w=4)),question=tx('π와 e의 초월성은 어떻게 증명할까?',y=-2.35,size=29))
  c=Circle(radius=1.65,color=ORANGE).move_to([0,.65,0])
  yield 182,dict(circle=VGroup(c,Line([-2,.65,0],[2,.65,0],color=MUTED),Line([0,-1.35,0],[0,2.65,0],color=MUTED),Dot([1.65,.65,0],color=ORANGE),eq('1',1.95,.3,28),eq('-1',-2,.3,28),eq('i',.25,2.7,30,MUTED)),question=eq(r'\pi\notin\overline{\mathbb Q}\;?',y=-1.65,size=44,color=ORANGE),meaning=tx('Why Is It Transcendental?',y=-2.45,size=26))

class Film(Scene):
 index=1
 def construct(self):
  s=T['scenes'][self.index-1];self.body={};self.caption=VGroup();audits=[]
  self.add(tx('초월수  /  03  RATIONAL APPROXIMATION',-3.4,4.06,18,MUTED,w=8.0),tx(s['title'],3.9,4.06,21,INK,w=6.6),Line([-7.4,3.65,0],[7.4,3.65,0],color='#304153',stroke_width=1),box(0,-3.46,14.8,1.35,'#283646'))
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
