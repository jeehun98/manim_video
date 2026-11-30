"""Portrait layout for Euler geometry, algebraic contradiction and contraposition."""
import importlib.util,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
R=Path(__file__).resolve().parent;W=R.parents[1]
spec=importlib.util.spec_from_file_location('euler_pi_shared',W/'longforms/transcendental_numbers/chapter_04/visuals.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
BG,INK,MUTED=base.BG,base.INK,base.MUTED
MINT,BLUE,GOLD,PURPLE,ORANGE=base.MINT,base.BLUE,base.GOLD,base.PURPLE,base.ORANGE
RED='#E87575'
config.frame_width=9;config.frame_height=16;config.background_color=BG
config.tex_dir='media/transcendental01_euler_pi_173s/tex'
T=json.loads((R/'timing.json').read_text(encoding='utf-8'))
def tx(s,x=-.15,y=0,size=28,color=INK,w=7.4):return base.tx(s,x,y,size,color,w)
def eq(s,x=-.15,y=0,size=43,color=INK,w=7.4):return base.eq(s,x,y,size,color,w)
def box(x,y,w,h,c=MUTED):return base.box(x,y,w,h,c)
def down(y1,y2,col=MUTED):return Arrow([-.15,y1,0],[-.15,y2,0],buff=.07,color=col,stroke_width=1.7,max_tip_length_to_length_ratio=.15)
def card(s,y,col=BLUE,label='',h=1.2):
 g=VGroup(box(-.15,y,6.9,h,col),eq(s,y=y+.15 if label else y,size=44,color=col))
 if label:g.add(tx(label,y=y-.34,size=22,color=col))
 return g
def flow(inp,out,reverse=False):
 col1,col2=(ORANGE,MINT) if reverse else (MINT,ORANGE)
 g=VGroup(card(inp,3.5,col1,'초월수 · z≠0' if reverse else '0이 아닌 대수적 수'),card(r'e^z',.8,BLUE,'Exponential Function'),card(out,-1.9,col2,'대수적 수' if reverse else '초월수'))
 g.add(down(1.7,2.7,PURPLE) if reverse else down(2.7,1.7),down(-1,0,PURPLE) if reverse else down(0,-1))
 return g
def unit(theta=PI,y=2.2,r=1.9):return VGroup(base.circle_frame(-.15,y,r),base.pointer(theta,-.15,y,r))
def expgraph():
 a=base.axes(-.15,2,6.7,3.7,(-.4,2.15,1),(-.3,8.8,2));p=a.c2p(1,np.e)
 return VGroup(a,a.plot(lambda x:np.exp(x),x_range=[-.4,2.15],color=BLUE),Dot(p,color=ORANGE),DashedLine(a.c2p(1,0),p,color=MUTED),DashedLine(a.c2p(0,np.e),p,color=MUTED),eq('1',p[0],a.c2p(1,0)[1]-.35,28),eq('e',a.c2p(0,np.e)[0]-.35,p[1],32,ORANGE),eq('y=e^x',2.2,4.1,37,BLUE,w=2.5))
def rootgraph():
 a=base.axes(-.15,3,6.7,3.2,(-2.2,2.2,1),(-2.5,3,1));g=VGroup(a,a.plot(lambda x:x*x-2,x_range=[-2.15,2.15],color=BLUE))
 for n in [-1,1]:
  p=a.c2p(n*np.sqrt(2),0);g.add(Dot(p,color=MINT),eq(r'-\sqrt2' if n<0 else r'\sqrt2',p[0],p[1]-.5,30,MINT,w=1.6))
 return g
def closure():
 g=VGroup(box(-.15,1.3,7,5.2,MINT),tx('Algebraic Numbers',y=3.25,size=29,color=MINT))
 for x,s in [(-1.9,'a'),(1.6,'b')]:g.add(box(x,1.9,2.5,1,MINT),eq(s,x,1.9,48,MINT,w=2))
 g.add(eq(r'+\quad-\quad\times\quad\div',y=.3,size=43,color=BLUE),tx('대수적 수',y=-.7,size=31,color=MINT),tx('0으로 나누는 경우 제외',y=-2.3,size=24,color=MUTED))
 return g
def fork():
 g=VGroup(eq(r'\pi\in\overline{\mathbb Q}\quad\text{(assumed)}',y=5.4,size=36,color=GOLD),eq(r'e^{i\pi}=-1',y=4,size=58))
 for x,col,title,s,lab in [(-2,ORANGE,'Hermite–Lindemann',r'e^{i\pi}\notin\overline{\mathbb Q}','초월수여야 한다'),(1.7,MINT,'Euler',r'-1\in\overline{\mathbb Q}','대수적 수이다')]:
  g.add(box(x,1.6,3.4,3.1,col),tx(title,x,2.6,19,col,w=3.1),eq(s,x,1.6,33,col,w=3.0),tx(lab,x,.6,23,col,w=3.1),Line([x,0,0],[x,-1.1,0],color=RED,stroke_width=2),Line([x,-1.1,0],[-.15,-1.1,0],color=RED,stroke_width=2))
 g.add(tx('×',y=-1.1,size=60,color=RED,w=1),tx('동일한 하나의 값',y=-2.25,size=29),tx('Contradiction',y=-3.3,size=33,color=RED))
 return g
def chain(highlight=0):
 rows=[(r'\pi\in\overline{\mathbb Q}','처음의 임시 가정'),(r'i\pi\in\overline{\mathbb Q}\setminus\{0\}','곱셈에 대한 닫힘'),(r'e^{i\pi}\notin\overline{\mathbb Q}','Hermite–Lindemann'),(r'-1\notin\overline{\mathbb Q}\quad\bot','−1은 대수적 수')];g=VGroup()
 for j,(s,label) in enumerate(rows):
  y=4.9-j*2.05;c=GOLD if j==highlight else RED if j==3 else MUTED
  g.add(card(s,y,c,label,h=1.45))
  if j<3:g.add(down(y-.8,y-1.25,col=RED if highlight==j else MUTED))
 g.add(tx('모순에서 처음의 가정으로 역추적',y=-3.3,size=25,color=RED))
 return g
def timeline():
 g=VGroup(Line([-2.9,5.2,0],[-2.9,-2.1,0],color=MUTED))
 for y,col,date,name,s in [(4.8,PURPLE,'18th Century','Euler',r'e^{i\theta}=\cos\theta+i\sin\theta'),(1.8,BLUE,'1873','Hermite',r'e\notin\overline{\mathbb Q}'),(-1.2,ORANGE,'1882','Lindemann',r'\pi\notin\overline{\mathbb Q}')]:
  g.add(Dot([-2.9,y,0],radius=.1,color=col),tx(date,-.0,y+.25,24,MUTED,w=5),tx(name,0,y-.35,32,col,w=5),eq(s,0,y-1.05,32,col,w=5.8))
 return g
def shots(i):
 if i==1:
  a=base.axes(-2.0,3.9,2.8,1.7,(-1,1.2,1),(0,3.5,1));b=base.axes(1.7,3.9,2.8,1.7,(-PI,PI,PI),(-1.2,1.2,1))
  yield 0,dict(graphs=VGroup(a,a.plot(np.exp,x_range=[-1,1.2],color=BLUE),b,b.plot(np.sin,x_range=[-PI,PI],color=PURPLE)),labels=VGroup(tx('Exponential',-2,2.5,22,BLUE,w=3),tx('Trigonometric',1.7,2.5,22,PURPLE,w=3)),circle=unit(PI/4,y=.1,r=1.4),formula=eq(r'e^{i\theta}=\cos\theta+i\sin\theta',y=-2.4,size=40),name=tx('Euler’s Formula',y=-3.55,size=27))
  yield 6,dict(formula=eq(r'e^{i\theta}=\cos\theta+i\sin\theta',y=4.6,size=41),arrow=down(3.6,2.7),identity=eq(r'e^{i\pi}=-1',y=1.8,size=65),pi=eq(r'\pi',y=-.3,size=90),question=VGroup(tx('이 공식은',y=-2,size=30),tx('원주율의 무엇을 증명할까?',y=-3,size=29)))
 if i==2:
  yield 12,dict(number=eq(r'\sqrt2',y=2.3,size=105,color=MINT),note=tx('두 정수의 비율로는 표현할 수 없다',y=-.4,size=27),irrational=eq(r'\sqrt2\notin\mathbb Q',y=-2,size=49,color=MINT))
  square=Square(side_length=2.5,color=MUTED).move_to([-.15,3,0]);a=square.get_corner(DL);b=square.get_corner(UR)
  yield 14,dict(square=VGroup(square,Line(a,b,color=MINT,stroke_width=4),eq(r'\sqrt2',.2,3,49,MINT,w=2.1),eq('1',-.15,1.3,30),eq('1',-1.8,3,30)),irrational=eq(r'\sqrt2\ne\frac pq\quad(p,q\in\mathbb Z,\ q\ne0)',y=.1,size=32),polynomial=eq(r'(\sqrt2)^2-2=0',y=-1.8,size=49,color=MINT),meaning=tx('다항식의 근으로는 정확히 표현된다',y=-3.3,size=26,color=MINT))
  yield 21,dict(graph=rootgraph(),algebraic=card(r'\exists f\in\mathbb Q[x]\setminus\{0\}:\ f(\alpha)=0',-.25,MINT,'대수적 수',h=1.5),trans=card(r'\forall f\in\mathbb Q[x]\setminus\{0\}:\ f(\tau)\ne0',-2.65,ORANGE,'초월수',h=1.5))
 if i==3:
  yield 29,dict(history=VGroup(tx('1873',y=5.3,size=30,color=MUTED),tx('Charles Hermite',y=4.65,size=33)),graph=expgraph(),e=eq(r'e\notin\overline{\mathbb Q}',y=-1.1,size=58,color=ORANGE),label=tx('e는 초월수',y=-2.5,size=31,color=ORANGE))
  yield 35,dict(special=eq(r'e=e^1',y=4,size=66,color=ORANGE),arrow=down(2.8,1.4),general=eq(r'e^z',y=.1,size=96,color=BLUE),question=tx('입력값을 바꾸면 어떻게 될까?',y=-2.1,size=30),note=tx('증명 방법의 발전으로 드러난 일반적 성질',y=-3.5,size=23,color=MUTED))
  yield 40,dict(flow=flow(r'\alpha',r'e^\alpha'),condition=eq(r'\alpha\in\overline{\mathbb Q},\quad\alpha\ne0',y=5.4,size=37,color=MINT),exception=eq(r'\alpha=0:\ e^0=1\quad\text{(exception)}',y=-3.6,size=29,color=MUTED))
  yield 47,dict(name=VGroup(tx('Hermite–Lindemann',y=4.8,size=33),tx('Theorem',y=4.15,size=27)),input=eq(r'\alpha\in\overline{\mathbb Q}\setminus\{0\}',y=2.3,size=49,color=MINT),arrow=down(1.2,.3),output=eq(r'e^\alpha\notin\overline{\mathbb Q}',y=-.9,size=58,color=ORANGE),note=tx('알려진 정리로 사용 · 정리의 증명은 생략',y=-3.3,size=23,color=MUTED))
 if i==4:
  yield 49,dict(first=card('2',4.4,MINT,'x−2=0'),arrow1=down(3.5,2.8),out1=eq(r'e^2\notin\overline{\mathbb Q}',y=1.9,size=50,color=ORANGE),second=card(r'\sqrt2',-.1,MINT,'x²−2=0'),arrow2=down(-1,-1.7),out2=eq(r'e^{\sqrt2}\notin\overline{\mathbb Q}',y=-2.7,size=50,color=ORANGE))
  yield 56,dict(complex=eq(r'z=x+iy\in\mathbb C',y=4.5,size=48,color=PURPLE),split=eq(r'e^{x+iy}=e^x e^{iy}',y=2.2,size=52),imaginary=eq(r'i\in\overline{\mathbb Q}\setminus\{0\}',y=-.1,size=47,color=MINT),out=eq(r'e^i\notin\overline{\mathbb Q}',y=-2.4,size=55,color=ORANGE))
 if i==5:
  yield 59,dict(formula=eq(r'e^{i\theta}=\cos\theta+i\sin\theta',y=5.5,size=41),circle=unit(0),note=tx('θ∈ℝ · 각도는 라디안',y=-.7,size=26,color=MUTED),name=tx('지수함수와 회전',y=-2.7,size=33))
  yield 62,dict(formula=eq(r'e^{i\theta}=\cos\theta+i\sin\theta',y=5.5,size=41),circle=unit(0),note=tx('복소평면의 단위원을 따라 회전',y=-.7,size=28,color=PURPLE),name=eq(r'(\cos\theta,\sin\theta)',y=-2.7,size=42))
  yield 68,dict(formula=eq(r'e^0=1,\qquad e^{i\pi}=-1',y=5.5,size=43,color=MINT),circle='keep',note=tx('0에서 π까지 반 바퀴',y=-.7,size=30,color=PURPLE),name=eq(r'1\ \longrightarrow\ -1',y=-2.7,size=52))
  yield 74,dict(formula=eq(r'e^{i\pi}=\cos\pi+i\sin\pi',y=5.5,size=43),circle='keep',note=eq(r'=-1+i\cdot0',y=-.7,size=43),name=eq(r'\boxed{e^{i\pi}=-1}',y=-2.7,size=63,color=MINT))
 if i==6:
  yield 80,dict(identity=eq(r'e^{i\pi}=-1',y=4.9,size=64),assumption=card(r'\pi\in\overline{\mathbb Q}\;?',1.7,GOLD,'증명을 위한 임시 가정',h=1.8),note=tx('확정된 사실이 아닌 가정',y=-1,size=27,color=GOLD))
  yield 83,dict(circle=unit(PI/2,y=3,r=1.45),eq1=eq(r'i^2=-1',y=.4,size=63,color=PURPLE),eq2=eq(r'i^2+1=0',y=-1.1,size=53),result=eq(r'i\in\overline{\mathbb Q}',y=-3,size=61,color=MINT))
  yield 87,dict(closure=closure(),condition=eq(r'a,b\in\overline{\mathbb Q}',y=5.1,size=47,color=MINT),title=tx('사칙연산에 대한 닫힘',y=-3.6,size=29))
 if i==7:
  yield 91,dict(inputs=eq(r'\sqrt2\times\sqrt3',y=4.6,size=65,color=MINT),polys=eq(r'x^2-2=0,\quad x^2-3=0',y=3.1,size=33),arrow=down(2.3,1.5),product=eq(r'\sqrt2\sqrt3=\sqrt6',y=.7,size=66,color=MINT),square=eq(r'(\sqrt6)^2=6',y=-1.2,size=51),root=eq(r'x^2-6=0',y=-3,size=48,color=MINT))
  yield 98,dict(assumption=tx('π의 대수성은 임시 가정',y=5.4,size=28,color=GOLD),inputs=eq(r'i\times\pi',y=3.7,size=82),closure=eq(r'a,b\in\overline{\mathbb Q}\Rightarrow ab\in\overline{\mathbb Q}',y=1.7,size=39,color=MINT),result=card(r'i\pi\in\overline{\mathbb Q}',-.6,GOLD,'가정에서 도출된 결론',h=1.6),nonzero=eq(r'i\pi\ne0',y=-3,size=54,color=GOLD))
 if i==8:
  yield 105,dict(theorem=tx('Hermite–Lindemann',y=5.4,size=31),flow=flow(r'i\pi',r'e^{i\pi}'),condition=eq(r'i\pi\in\overline{\mathbb Q}\setminus\{0\}\quad\text{(assumed)}',y=-3.6,size=30,color=GOLD))
 if i==9:
  yield 112,dict(required=eq(r'e^{i\pi}\notin\overline{\mathbb Q}',y=5.3,size=49,color=ORANGE),circle=unit(PI,y=2.3,r=1.7),identity=eq(r'e^{i\pi}=-1',y=-.3,size=61,color=MINT),algebraic=eq(r'-1\in\overline{\mathbb Q}',y=-2.1,size=49,color=MINT),root=eq(r'(-1)+1=0',y=-3.6,size=35,color=MUTED))
  yield 117,dict(fork=fork())
  yield 121,dict(fork='keep',same=eq(r'e^{i\pi}=-1',y=-4.25,size=35))
 if i==10:
  for t,h in [(125,3),(127,2),(129,0)]:yield t,dict(chain=chain(h))
  yield 131,dict(result=eq(r'\boxed{\pi\notin\overline{\mathbb Q}}',y=2.5,size=87,color=ORANGE),pi=eq(r'\pi',y=-.2,size=115,color=ORANGE),label=tx('π는 초월수',y=-2.4,size=40,color=ORANGE))
 if i==11:
  yield 133,dict(flow=flow(r'\alpha',r'e^\alpha'),title=tx('입력 → 계산 → 출력',y=5.4,size=32,color=BLUE),question=tx('출력의 성질을 먼저 알고 있다면?',y=-3.6,size=27))
  yield 139,dict(flow=flow('z',r'e^z',reverse=True),title=tx('입력 ← 추론 ← 출력',y=5.4,size=32,color=PURPLE),contra=eq(r'z\ne0,\ e^z\in\overline{\mathbb Q}\ \Rightarrow\ z\notin\overline{\mathbb Q}',y=-3.45,size=33,color=PURPLE),note=tx('역명제가 아닌 대우 · z=0은 제외',y=-4.25,size=23,color=MUTED))
  yield 149,dict(flow=flow(r'i\pi','-1',reverse=True),title=tx('출력에서 입력을 추론',y=5.4,size=31,color=PURPLE),division=eq(r'\pi=\frac{i\pi}{i}\notin\overline{\mathbb Q}',y=-3.35,size=43,color=ORANGE),note=tx('i는 0이 아닌 대수적 수 · 닫힘 성질 사용',y=-4.25,size=23,color=MUTED))
 if i==12:
  yield 155,dict(timeline=timeline(),result=eq(r'\pi\notin\overline{\mathbb Q}',y=-3.7,size=48,color=ORANGE))
  yield 161,dict(circle=unit(PI,y=3.9,r=1.25),identity=eq(r'e^{i\pi}=-1',y=1.8,size=54,color=MINT),plus=eq('+',y=.6,size=35,color=MUTED),theorem=eq(r'\alpha\in\overline{\mathbb Q}\setminus\{0\}\Rightarrow e^\alpha\notin\overline{\mathbb Q}',y=-.6,size=33),result=card(r'\pi\notin\overline{\mathbb Q}',-2.9,ORANGE,'Lindemann · 1882',h=1.65))
  yield 171,dict(names=tx('Euler → Hermite → Lindemann',y=5.1,size=27,color=MUTED),pi=eq(r'\pi',y=2.7,size=110,color=ORANGE),identity=eq(r'e^{i\pi}+1=0',y=.7,size=60),meaning=VGroup(tx('하나의 수학적 발견은',y=-1.9,size=30),tx('또 다른 증명의 시작점이 된다.',y=-3,size=29,color=ORANGE)))

class Film(Scene):
 index=1
 def construct(self):
  s=T['scenes'][self.index-1];self.body={};self.caption=VGroup();audits=[];theta=ValueTracker(0)
  self.add(tx('EULER · π · TRANSCENDENCE',y=7.25,size=20,color=MUTED),tx(s['title'],y=6.65,size=27),Line([-4,6.1,0],[3.7,6.1,0],color='#304153',stroke_width=1),box(-.25,-5.95,7.7,2.3,'#283646'))
  changes=dict(shots(self.index));captions={r['start']:r['text'] for r in T['lines'] if s['start']<=r['start']<s['end']};events=sorted(changes.keys()|captions.keys()|{s['end']})
  for t,end in zip(events,events[1:]):
   if t in captions:
    self.remove(self.caption);self.caption=caption(captions[t]).set_z_index(30);self.add(self.caption)
   if self.index==5 and t==68:theta.set_value(0)
   if self.index==5 and t==74:theta.set_value(PI);self.body['circle'].update(0);self.body['circle'].clear_updaters()
   anim=[]
   if t in changes:
    target=changes[t]
    if self.index==5 and t==62:target['circle']=VGroup(base.circle_frame(-.15,2.2,1.9),always_redraw(lambda:base.pointer(theta.get_value(),-.15,2.2,1.9)))
    for key,old in list(self.body.items()):
     if key not in target:anim.append(FadeOut(old));self.body.pop(key)
    for key,new in target.items():
     if isinstance(new,str):continue
     b=bounds(new);assert valid(b),(self.index,t,key,b);audits.append(dict(time=t,key=key,bounds=b));old=self.body.get(key)
     if old is None:anim.append(FadeIn(new,shift=UP*.06))
     elif isinstance(old,MathTex) and isinstance(new,MathTex):anim.append(TransformMatchingTex(old,new))
     else:anim.append(ReplacementTransform(old,new))
     self.body[key]=new
   if anim:self.play(*anim,run_time=.6)
   remain=end-t-(.6 if anim else 0)
   if self.index==5 and t in [62,68]:self.play(theta.animate.set_value(TAU if t==62 else PI),run_time=remain,rate_func=linear)
   else:self.wait(remain+1e-7)
  assert abs(self.time-(s['end']-s['start']))<.04,(self.index,self.time)
  (R/'scenes'/f'{self.index:02d}'/'layout_audit.json').write_text(json.dumps(audits,indent=2),encoding='utf-8')
def bounds(m):return [float(m.get_left()[0]),float(m.get_right()[0]),float(m.get_bottom()[1]),float(m.get_top()[1])]
def valid(b):return b[0]>=-4.1 and b[1]<=3.85 and b[2]>=-4.5 and b[3]<=5.85
def caption(s):
 rows=textwrap.wrap(s,width=26,break_long_words=False,break_on_hyphens=False)
 m=VGroup(*(tx(x,x=0,size=24,w=7.25) for x in rows)).arrange(DOWN,buff=.13).move_to([-.25,-5.95,0]);b=bounds(m)
 assert b[0]>=-4.1 and b[1]<=3.5 and b[2]>=-7.1 and b[3]<=-4.8,(s,b)
 return m
