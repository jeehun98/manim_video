"""Shared visual objects and replaceable, sentence-timed 16:9 scenes."""
import json, textwrap
from pathlib import Path
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
T=json.loads((R/'timing.json').read_text(encoding='utf-8'))
BG,INK,MUTED='#10151E','#EEF0ED','#94A3B8'
MINT,BLUE,GOLD,PURPLE,ORANGE='#5EEAD4','#60A5FA','#D7BC70','#B49CD7','#ED9B50'
config.frame_width=16;config.frame_height=9;config.background_color=BG
def fit(m,x,y,w=14):
 if m.width>w:m.scale_to_fit_width(w)
 return m.move_to([x,y,0])
def tx(s,x=0,y=0,size=28,color=INK,w=14):return fit(Text(s,font='Malgun Gothic',font_size=size,color=color),x,y,w)
def eq(s,x=0,y=0,size=43,color=INK,w=14):return fit(MathTex(s,font_size=size,color=color),x,y,w)
def box(x,y,w,h,color=MUTED):return RoundedRectangle(width=w,height=h,corner_radius=.1,stroke_width=1,stroke_color=color,fill_color=BG,fill_opacity=.5).move_to([x,y,0])
def slots(symbol='x',coeff=None,n=6,y=1.4,width=13,start=0):
 g=VGroup();step=width/n
 for k in range(n):
  x=(k-(n-1)/2)*step;power=k+start;p='1' if power==0 else symbol if power==1 else rf'{symbol}^{{{power}}}'
  g.add(VGroup(box(x,y,step-.12,.66,PURPLE),eq(p,x,y,31,PURPLE,w=step-.2)))
  if coeff is not None:
   a=coeff[k] if k<len(coeff) else 0
   g.add(VGroup(box(x,y+1.2,step-.12,.66,GOLD),eq(str(a),x,y+1.2,30,GOLD,w=step-.2)),Arrow([x,y+.84,0],[x,y+.39,0],buff=0,color=MUTED,stroke_width=1.3,max_tip_length_to_length_ratio=.2))
 return g
def axes(x=0,y=0,w=6,h=3,xr=(-2,2,1),yr=(-2,3,1)):
 return Axes(x_range=xr,y_range=yr,x_length=w,y_length=h,axis_config={'color':MUTED,'stroke_width':1.2,'include_ticks':False,'include_tip':False}).move_to([x,y,0])
def pair(left,right,lcap='',rcap=''):
 return dict(left=eq(left,-3.7,1.4,60,MINT,w=6),right=eq(right,3.7,1.4,60,ORANGE,w=6),lc=tx(lcap,-3.7,2.65,23,MINT,w=6),rc=tx(rcap,3.7,2.65,23,ORANGE,w=6))
def examples():
 ns=[r'\frac23',r'\sqrt2',r'\varphi',r'\sqrt2+\sqrt3',r'\alpha']
 fs=['3x-2=0','x^2-2=0','x^2-x-1=0','x^4-10x^2+1=0','x^5-x-1=0']
 g=VGroup()
 for k,(a,b) in enumerate(zip(ns,fs)):
  y=2.5-k*.94;g.add(eq(a,-4.7,y,32,MINT,w=3),Arrow([-2.9,y,0],[-1.9,y,0],buff=.1,color=MUTED),eq(b,1.4,y,34,BLUE,w=7),tx(f'Degree {[1,2,2,4,5][k]}',5.9,y,18,MUTED,w=2))
 return g
def coefficient_table():
 g=VGroup();vals=[[-2,3,0,0,0,0],[-2,0,1,0,0,0],[-1,-1,1,0,0,0],[1,0,-10,0,1,0],[-1,-1,0,0,0,1]]
 for j in range(6):g.add(eq('1' if j==0 else rf'x^{{{j}}}',-4.2+1.7*j,2.65,27,PURPLE))
 for i,row in enumerate(vals):
  y=1.85-.8*i
  for j,a in enumerate(row):g.add(box(-4.2+1.7*j,y,1.45,.59,GOLD if a else '#304153'),eq(str(a),-4.2+1.7*j,y,26,GOLD if a else '#526174'))
 return g
def shots(i):
 if i==1:
  c=Circle(radius=1.15,color=ORANGE).move_to([-3.8,.8,0]);diam=Line([-4.95,.8,0],[-2.65,.8,0],color=MUTED)
  a=axes(3.6,.7,5.4,3,(-1.4,1.7,1),(-.2,5.5,1));graph=a.plot(lambda x:np.exp(x),x_range=[-1.4,1.65],color=ORANGE)
  yield 0,dict(geometry=VGroup(c,diam,eq('C=\u03c0 d'.replace('\u03c0',r'\pi'),-3.8,-.8,32,ORANGE),eq('d',-3.8,1.08,25,MUTED)),exponential=VGroup(a,graph,Dot(a.c2p(1,np.e),color=ORANGE),eq('y=e^x',4.9,2.2,30,ORANGE)),title=tx('Transcendental Numbers',y=-1.8,size=32,color=ORANGE))
  yield 6,dict(left=eq(r'\pi=3.1415926535\ldots',-3.7,1.45,38,ORANGE,w=6.5),right=eq(r'e=2.7182818284\ldots',3.7,1.45,38,ORANGE,w=6.5),rule=eq(r'f(\pi)\ne0,\qquad f(e)\ne0',y=-.05,color=INK),condition=eq(r'\forall f\in\mathbb Q[x]\setminus\{0\}',y=-1.1,size=32,color=MUTED),title=tx('유한 차수 · 유리수 계수 · 영다항식 제외',y=-2,size=24,color=GOLD))
 if i==2:
  yield 15,dict(main=eq(r'\mathbb R=(\overline{\mathbb Q}\cap\mathbb R)\;\sqcup\;\{\mathrm{transcendentals}\}',y=1.5,size=42),measure=eq(r'm(\overline{\mathbb Q}\cap\mathbb R)=0',y=.1,color=MINT),meaning=tx('‘거의 모든’ 실수는 초월수',y=-1,size=33,color=ORANGE),note=tx('측도에 대한 명제 · 대수적 실수도 모든 구간에 조밀하다',y=-2,size=23,color=MUTED))
 if i==3:
  g=VGroup(*(eq(rf'f_{k}\longrightarrow\alpha_{{{k}}}',-4,2.1-k*.65,32) for k in range(1,5)))
  digits=['31415','27182','14142','61803','73205'];grid=VGroup()
  for r,row in enumerate(digits):
   for c,d in enumerate(row):
    x=1+c*.82;y=2.1-r*.65;grid.add(box(x,y,.65,.49,ORANGE if c==r else MUTED),tx(d,x,y,22,ORANGE if c==r else INK))
  yield 21,dict(list=g,diagonal=grid,lefttitle=tx('다항식과 근의 목록',-4,2.8,24,MINT),righttitle=tx('대각선에서 새로운 수를 구성',3,2.8,24,ORANGE),question=tx('같은 무한이어도 크기는 같을까?',y=-1.8,size=30))
  yield 27,dict(list='keep',diagonal='keep',lefttitle='keep',righttitle='keep',question=eq(r'\aleph_0<2^{\aleph_0}',y=-1.8,size=48,color=GOLD))
 if i==4:
  a=axes(0,.6,11,3.3,(0,5,1),(-6,0,1));g1=a.plot(lambda x:-.65*x-1,x_range=[0,5],color=BLUE);g2=a.plot(lambda x:-1.0*x-.7,x_range=[0,5],color=MINT)
  yield 32,dict(graph=VGroup(a,g1,g2),bound=eq(r'|\alpha-p/q|\ge C(\alpha)/q^d',y=2.85,size=34,color=BLUE),constant=eq(r'L=\sum_{n=1}^{\infty}10^{-n!}',y=-1.8,size=40,color=MINT),note=eq(r'\alpha\in\overline{\mathbb Q}\setminus\mathbb Q,\ d\ge2,\ C(\alpha)>0',4.4,-1,21,MUTED,w=5.3))
 if i==5:
  c=Circle(radius=1.65,color=MUTED).move_to([0,.6,0]);arc=Arc(radius=1.65,start_angle=0,angle=PI,color=ORANGE,stroke_width=5).shift([0,.6,0])
  yield 39,dict(circle=VGroup(c,Line([-2,.6,0],[2,.6,0],color=MUTED),eq('-1',-1.95,.2,24),eq('1',1.95,.2,24)),arc=arc,formula=eq(r'e^{i\pi}=-1',y=-1.75,color=ORANGE),theta=eq(r'\pi',y=2.55,color=ORANGE))
 if i==6:
  yield 45,dict(main=eq(r'\pi',y=2.8,color=ORANGE),basis=slots(r'\pi',n=6,y=.9),more=slots(r'\pi',n=6,y=-.15,start=6),claim=eq(r'1,\pi,\pi^2,\ldots\quad\text{linearly independent over }\mathbb Q',y=-1.7,size=32,color=PURPLE))
 if i==7:
  g=VGroup()
  for w,h,x,col in [(13,4.2,0,MUTED),(9.1,3.35,-1.6,BLUE),(6.2,2.6,-2.5,MINT),(2.7,1.5,-3.5,MUTED)]:g.add(Ellipse(width=w,height=h,color=col,stroke_width=1.4).move_to([x,.6,0]))
  g.add(eq(r'\mathbb Q',-3.6,.55,40),eq(r'\sqrt2',-1.4,.7,36,MINT),eq(r'\alpha',1.7,.7,36,BLUE),eq(r'\pi',4.7,1,45,ORANGE),eq('e',4.4,-.3,40,ORANGE),tx('실수',0,2.95,22,MUTED),tx('대수적 실수',-1.7,2.15,23,BLUE),tx('有理数'.replace('有理数','근호로 표현 가능한 실수'),-2.4,1.52,19,MINT,w=5))
  yield 51,dict(sets=g,meaning=tx('표현의 한계에서 새로운 구조로',y=-2.1,size=29))
 if i==8:
  yield 63,dict(examples=VGroup(*(eq(s,x,1,46,MINT,w=3.2) for s,x in zip([r'\frac23',r'\sqrt2',r'\varphi',r'\sqrt2+\sqrt3'],[-5.2,-1.8,1.8,5.2]))),question=tx('수를 그 수가 만족하는 관계로 나타내기',y=-1.2,size=30))
  bar=VGroup(*(Rectangle(width=1.25,height=.7,color=MUTED,fill_color=MINT,fill_opacity=.6 if k<2 else .05).move_to([-5.15+k*1.25,1,0]) for k in range(3)))
  a=axes(3.65,-.1,5.6,3.0,(-.3,1.5,.5),(-3,3,1));line=a.plot(lambda x:3*x-2,x_range=[-.3,1.5],color=BLUE)
  yield 68,dict(bar=bar,fraction=eq(r'\frac23',-3.9,2.4,54,MINT),meaning=tx('세 부분 중 두 부분',-3.9,-.1,24),equation=eq(r'x=\frac23\quad\Longrightarrow\quad3x=2',3.6,2.6,35,w=6),graph=VGroup(a,line,Dot(a.c2p(2/3,0),color=MINT)),rule=eq('3x-2=0',3.6,-2,38,BLUE))
 if i==9:
  sq=Square(side_length=2.3,color=MUTED).move_to([-3.9,.6,0]);diag=Line(sq.get_corner(DL),sq.get_corner(UR),color=MINT,stroke_width=5)
  a=axes(3.7,.1,5.5,3.3,(-2,2,1),(-2.5,2.5,1));g=a.plot(lambda x:x*x-2,x_range=[-2,2],color=BLUE)
  yield 76,dict(geometry=VGroup(sq,diag,eq(r'\sqrt2',-3.8,1,40,MINT),eq('1',-3.9,-.9,27)),graph=VGroup(a,g,Dot(a.c2p(np.sqrt(2),0),color=MINT),Dot(a.c2p(-np.sqrt(2),0),color=MUTED)),rule=eq('x^2-2=0',3.7,2.7,40,BLUE),root=eq(r'x=+\sqrt2',3.7,-2,32,MINT))
  rect=Rectangle(width=3.7,height=2.287,color=MINT).move_to([-3.8,.7,0]);cut=Line([-3.8-1.85+2.287,-.4435,0],[-3.8-1.85+2.287,1.8435,0],color=MUTED)
  yield 82,dict(rect=VGroup(rect,cut,eq('1',-4.5,.7,30),eq(r'\varphi-1',-2.65,.7,28,MINT)),start=eq(r'\varphi=1+\frac1\varphi',3.5,2,40),middle=eq(r'\varphi^2=\varphi+1',3.5,.4,40),rule=eq(r'\varphi^2-\varphi-1=0,\quad\varphi>0',3.5,-1.4,36,BLUE,w=6.5))
  yield 87,dict(start=eq(r'x=\sqrt2+\sqrt3',-3.7,1.8,44,MINT,w=6),middle=eq(r'x^2=5+2\sqrt6',-3.7,.1,40,w=6),step=eq(r'(x^2-5)^2=24',3.6,1.8,40,w=6),rule=eq(r'x^4-10x^2+1=0',3.6,.1,41,BLUE,w=6),note=eq(r'x=\sqrt2+\sqrt3\quad(\text{largest real root})',y=-1.8,size=31,color=MUTED))
 if i==10:
  yield 93,dict(**pair(r'\sqrt2+\sqrt3',r'\alpha','根号'.replace('根号','근호 표현 가능'),'근호 표현 불가'),lp=eq('x^4-10x^2+1=0',-3.7,-.1,35,BLUE,w=6.5),rp=eq('x^5-x-1=0',3.7,-.1,35,BLUE,w=6.5),note=tx('α는 x⁵−x−1의 유일한 실근',3.7,-1.2,22,MUTED,w=6),claim=tx('두 수 모두 다항식의 근',y=-2.1,size=28,color=BLUE))
  yield 99,dict(examples=examples())
 if i==11:
  yield 106,dict(table=coefficient_table(),formula=eq(r'f(x)=a_0+a_1x+\cdots+a_nx^n',y=-2.2,size=34))
  yield 110,dict(generator=slots('x',[r'a_0',r'a_1',r'a_2',r'a_3',r'a_4',r'a_5'],y=.7),formula=eq(r'f(x)=\sum_{k=0}^{n}a_kx^k',y=-.9,size=44,color=BLUE),finite=tx('유한 개의 항을 더한다',y=-2,size=25,color=MUTED))
  yield 117,dict(generator=slots('x',[r'a_0',r'a_1',r'a_2',r'a_3',r'a_4',r'a_5'],y=.7),condition=eq(r'a_k\in\mathbb Q,\quad f\not\equiv0',y=-.6,size=35,color=GOLD),definition=eq(r'f(\alpha)=0\quad\Longrightarrow\quad\alpha\in\overline{\mathbb Q}',y=-1.8,size=40,color=MINT))
 if i==12:
  for time,q in [(124,2),(127,3),(129,4)]:
   a=axes(0,-.3,10,3.1,(-2.5,2.5,1),(-4.5,3,1));g=a.plot(lambda x:x*x-q,x_range=[-min(2.5,np.sqrt(q+2.8)),min(2.5,np.sqrt(q+2.8))],color=BLUE)
   yield time,dict(coeff=slots('x',[-q,0,1],n=3,y=1.8),graph=VGroup(a,g,Dot(a.c2p(np.sqrt(q),0),color=MINT),Dot(a.c2p(-np.sqrt(q),0),color=MINT)),formula=eq(rf'f(x)=x^2-{q},\quad x=\pm\sqrt{{{q}}}',y=-2.2,size=32,color=MINT))
  yield 132,dict(generator=slots('x',[r'a_0',r'a_1',r'a_2',r'a_3',r'a_4',r'a_5'],y=.6),formula=eq(r'2\longrightarrow3\longrightarrow4\longrightarrow\cdots',y=-1.3,size=43,color=BLUE),note=tx('增加'.replace('增加','차수와 계수를 바꾸어 새로운 다항식 구성'),y=-2.1,size=25))
  nl=NumberLine(x_range=[0,4,1],length=12,include_ticks=False,color=MUTED).move_to([0,.5,0]);dots=VGroup(*(Dot(nl.n2p(v),radius=.04,color=MINT) for v in [0,.25,.5,.7,1,np.sqrt(2),1.62,2,2.25,2.6,3,3.4,3.6,4]))
  yield 134,dict(line=VGroup(nl,dots,Dot(nl.n2p(PI),radius=.085,color=ORANGE),eq(r'\pi',nl.n2p(PI)[0],1.2,48,ORANGE)),formula=eq(r'f(\pi)\ne0\quad\forall f\in\mathbb Q[x]\setminus\{0\}',y=-.8,size=38,color=ORANGE),note=tx('π의 알려진 성질 · 유한한 탐색으로 증명하는 장면이 아님',y=-2,size=23,color=MUTED))
 if i==13:
  yield 142,dict(**pair(r'\sqrt2',r'\pi','대수적 무리수','초월수'),ld=eq(r'1.41421356237\ldots',-3.7,-.1,35,w=6),rd=eq(r'3.14159265358\ldots',3.7,-.1,35,w=6),note=tx('두 수 모두 무한 비순환소수',y=-1.7,size=29))
  yield 150,dict(powers=slots(r'(\sqrt2)',n=5,y=1.5),relation=eq(r'(\sqrt2)^2=2\cdot1',y=-.1,size=49,color=MINT),rule=eq(r'-2\cdot1+0\cdot\sqrt2+1\cdot(\sqrt2)^2=0',y=-1.7,size=37,color=MINT))
  yield 156,dict(powers=slots(r'\pi',[r'a_0',r'a_1',r'a_2',r'a_3',r'a_4',r'a_5'],y=.6),condition=eq(r'a_0+a_1\pi+\cdots+a_n\pi^n=0,\quad a_k\in\mathbb Q',y=-.7,size=36),result=eq(r'\Longrightarrow\quad a_0=a_1=\cdots=a_n=0',y=-1.8,size=39,color=ORANGE))
  yield 163,dict(powers='keep',condition='keep',result=eq(r'\forall n<\infty:\quad a_0=\cdots=a_n=0',y=-1.8,size=39,color=ORANGE))
 if i==14:
  yield 167,dict(title=tx('Transcendental Number',y=2.6,size=34,color=ORANGE),formula=eq(r'f(\tau)\ne0',y=1.25,size=63,color=ORANGE),quantifier=eq(r'\forall f\in\mathbb Q[x]\setminus\{0\}',y=-.1,size=42),conditions=tx('유한 차수 · 유리수 계수 · 영다항식 제외',y=-1.7,size=28,color=GOLD))
  left=slots(r'\sqrt2',n=2,y=-.8,width=5).shift(LEFT*3.7);right=slots(r'\pi',n=4,y=-.8,width=6).shift(RIGHT*3.7)
  yield 172,dict(**pair(r'\sqrt2',r'\pi','대수적 관계가 존재','비자명한 유한 관계가 없음'),lr=eq(r'(\sqrt2)^2-2=0',-3.7,.3,36,MINT,w=6),rr=eq(r'f(\pi)\ne0\quad(f\in\mathbb Q[x]\setminus\{0\})',3.7,.3,28,ORANGE,w=6.6),bases=VGroup(left,right),meaning=tx('소수점의 모습보다 거듭제곱 사이의 관계',y=-2.05,size=27))
 if i==15:
  yield 183,dict(generator=slots('x',[r'a_0',r'a_1',r'a_2',r'a_3',r'a_4',r'a_5'],y=.7),formula=eq(r'f(x)=\sum_{k=0}^{n}a_kx^k,\quad a_k\in\mathbb Q',y=-.7,size=39),range=eq(r'n=1,2,3,\ldots',y=-1.9,size=36,color=BLUE))
  yield 188,dict(generator='keep',formula='keep',range=eq(r'f_1(x),\ f_2(x),\ f_3(x),\ldots',y=-1.9,size=39,color=MINT))
  yield 192,dict(lt=tx('대수적 실수',-3.7,2.5,29,MINT),rt=tx('실수 전체',3.7,2.5,29,ORANGE),left=eq(r'\overline{\mathbb Q}\cap\mathbb R',-3.7,1.2,47,MINT,w=6),right=eq(r'\mathbb R',3.7,1.2,50,ORANGE),question=eq(r'\left|\overline{\mathbb Q}\cap\mathbb R\right|\;\overset{?}{=}\;|\mathbb R|',y=-.3,size=48),meaning=tx('모든 무한의 크기는 같을까?',y=-1.9,size=30))

class Film(Scene):
 index=1
 def construct(self):
  s=T['scenes'][self.index-1];self.body={};self.caption=VGroup();audits=[]
  self.add(tx('초월수  /  '+('INTRODUCTION' if s['start']<63 else '01  ALGEBRAIC & TRANSCENDENTAL'),-3.3,4.06,18,MUTED,w=8.6),tx(s['title'],3.7,4.06,21,INK,w=6.6),Line([-7.4,3.65,0],[7.4,3.65,0],color='#304153',stroke_width=1),box(0,-3.46,14.8,1.35,'#283646'))
  changes=dict(shots(self.index));captions={r['start']:r['text'] for r in T['lines'] if s['start']<=r['start']<s['end']};events=sorted(changes.keys()|captions.keys()|{s['end']})
  for t,end in zip(events,events[1:]):
   if t in captions:
    self.remove(self.caption);rows=textwrap.wrap(captions[t],width=56,break_long_words=False,break_on_hyphens=False)
    self.caption=VGroup(*(tx(row,size=23,w=13.8) for row in rows)).arrange(DOWN,buff=.11).move_to([0,-3.46,0]).set_z_index(30)
    assert self.caption.height<=1.20,(t,self.caption.height)
    self.add(self.caption)
   anim=[]
   if t in changes:
    target=changes[t]
    for k,old in list(self.body.items()):
     if k not in target:anim.append(FadeOut(old));self.body.pop(k)
    for k,new in target.items():
     if isinstance(new,str):continue
     bounds=[float(new.get_left()[0]),float(new.get_right()[0]),float(new.get_bottom()[1]),float(new.get_top()[1])]
     assert bounds[0]>=-7.5 and bounds[1]<=7.5 and bounds[2]>=-2.55 and bounds[3]<=3.45,(self.index,t,k,bounds)
     audits.append(dict(time=t,key=k,bounds=bounds))
     old=self.body.get(k)
     if old is None:anim.append(FadeIn(new,shift=UP*.08))
     elif isinstance(old,MathTex) and isinstance(new,MathTex):anim.append(TransformMatchingTex(old,new))
     else:anim.append(ReplacementTransform(old,new))
     self.body[k]=new
   if anim:self.play(*anim,run_time=.8)
   # Frozen waits use int(duration*fps); avoid losing a frame to float rounding.
   self.wait(end-t-(.8 if anim else 0)+1e-7)
  assert abs(self.time-(s['end']-s['start']))<.04,(self.index,self.time)
  (R/'scenes'/f'{self.index:02d}'/'layout_audit.json').write_text(json.dumps(audits,indent=2),encoding='utf-8')
