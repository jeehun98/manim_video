"""Grokking finale: regularization, inductive bias, and learned mathematics."""
import importlib.util,json,os,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('grokking_part3',HERE.parent/'part_03/scene.py')
p3=importlib.util.module_from_spec(spec);spec.loader.exec_module(p3)
p2=p3.prev;p1=p2.previous
txt,math,card=p3.txt,p3.math,p3.card
BLUE,GREEN,GOLD,PURPLE,RED,DIM,INK,BG=p3.BLUE,p3.GREEN,p3.GOLD,p3.PURPLE,p3.RED,p3.DIM,p3.INK,p3.BG
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

def link(a,b,color=DIM):return Arrow(a,b,buff=.12,color=color,stroke_width=2,max_tip_length_to_length_ratio=.16)
def label(s,x,y,col=DIM,size=25):return txt(s,x,y,size,col)
def normspace():
 ax=Axes(x_range=[-1.2,3.4,1],y_range=[-1.2,3.4,1],x_length=4.4,y_length=4.4,tips=False,axis_config={'color':DIM,'stroke_width':1,'include_numbers':True,'font_size':20}).move_to([-3,.2,0])
 line=ax.plot(lambda x:2-x,x_range=[-1.1,3.1],color=BLUE)
 g=VGroup(ax,line,math('w_1',-.4,-1.1,25),math('w_2',-4.05,2.7,25),math('w_1+w_2=2',-2.7,2.85,27,BLUE))
 return g,ax

def flow():
 g=VGroup();xs=[-5.7,-2.7,1,5.3];ys=[1.85,.35,-1.15]
 g.add(card('8, 7',-6,.3,1.2,1,BLUE,32))
 for k,y in zip([1,2,3],ys):
  g.add(p3.circle_k(k,-3.8,y,.52),p3.ray(8,k,-3.8,y,.52,BLUE),p3.ray(7,k,-3.8,y,.52,PURPLE),math('k='+str(k),-4.85,y,20,DIM),card('cos(A+B)\nsin(A+B)',-.5,y,2.5,.93,GOLD,23),p3.circle_k(k,3,y,.52),p3.ray(15,k,3,y,.52,GREEN),link([-3.15,y,0],[-1.8,y,0]),link([.85,y,0],[2.35,y,0],GOLD))
 g.add(label('입력',-6,2.85),label('원형 임베딩',-3.8,2.85),label('회전 합성',-.5,2.85,GOLD),label('결과',3,2.85,GREEN),math(r'L_c=\sum_{k=1}^3\cos(2\pi k(15-c)/12)',.2,-2.35,28,GOLD))
 return g

class GrokkingPart4(p3.GrokkingPart3):
 shot=83
 def construct(self):
  self.row=next(s for s in DATA['scenes'] if int(s['id'])==self.shot);self.body=Group()
  ch=8 if self.shot<=93 else 9;title='암기보다 규칙을 선호하게 만드는 조건' if ch==8 else '인공지능이 수학을 발견한다는 것'
  self.add(txt(f'{ch}장  /  {title}',0,4.02,22,DIM).to_edge(LEFT,buff=.75),Line([-7.25,3.62,0],[7.25,3.62,0],color=DIM,stroke_opacity=.2),txt('수학적 예시 · 개념도 · 실제 측정값 아님',4.7,3.28,16,DIM))
  rows=[r for r in DATA['sentences'] if self.row['start']<=r['start']<self.row['end']]
  caps=[Text('\n'.join(textwrap.wrap(r['text'],48,break_long_words=False)),font='Malgun Gothic',font_size=25,line_spacing=.65,color=INK).move_to([0,-3.65,0]) for r in rows]
  for c in caps:assert c.width<14.8 and c.get_bottom()[1]>-4.3 and c.get_top()[1]<-3.05
  self.add(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50),caps[0].set_z_index(51))
  getattr(self,'s'+str(self.shot))();self.to(self.row['end']-self.row['start'])
  bounds=[]
  for obj in self.body:
   if obj.width and obj.height:
    b=[float(obj.get_left()[0]),float(obj.get_right()[0]),float(obj.get_bottom()[1]),float(obj.get_top()[1])];bounds.append(b)
    assert b[0]>=-7.8 and b[1]<=7.8 and b[2]>=-2.96 and b[3]<=3.2,(self.shot,b)
  out=Path(os.environ['GK_AUDIT']);out.mkdir(parents=True,exist_ok=True)
  (out/(self.row['id']+'.json')).write_text(json.dumps(dict(scene=self.row['id'],duration=self.time,captions=[dict(start=r['start'],end=r['end'],text=r['text'],bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]) for r,c in zip(rows,caps)],body_bounds=bounds)),encoding='utf-8')
 def s83(self):
  m=p2.embedding(0,.55,.36);n=math(r'\|\theta\|^2',0,-1.7,43,GOLD);self.put(m,n,label('푸리에 계산 구조',-4.7,.55,GOLD,26),label('나머지 성분',4.7,.55,PURPLE,26));self.to(.6)
  self.play(*[FadeOut(o) for o in list(self.body) if o is not m],m.animate.scale(.7).move_to([-3.6,-1,0]),run_time=1);self.body=Group(m)
  g,ax=p1.graph(1,x=0,y=1.6,w=11,h=1.35);self.put(g,label('학습 정확도 ≈ 100%',0,2.9,BLUE));self.to(3)
  m2=p2.embedding(-3.6,-1,.252,phase=1);self.swap(m,m2,1.2)
  c=p2.unit(3.5,-1,1.2,(3,),(GOLD,),False);self.put(c,txt('?',0,-1,48,GOLD));self.play(Create(c),run_time=1)
 def s84(self):
  m=p2.embedding(0,.8,.3);self.put(m);t=p1.table('full',x=0,y=1,step=.25);self.swap(m,t,.8)
  a=card('개별 관계 저장',-3.8,-1.9,4.5,.9,PURPLE,28)
  b=card('공통 계산 규칙',3.8,-1.9,4.5,.9,GOLD,28);self.put(a,b,link([0,-.6,0],[-3.8,-1.4,0]),link([0,-.6,0],[3.8,-1.4,0]));self.play(FadeIn(a),FadeIn(b),run_time=.7)
 def s85(self):
  self.put(label('개별 정답의 저장',-3.9,2.75,PURPLE,30),label('공통 계산 규칙',3.6,2.75,GOLD,30),DashedLine([0,2.3,0],[0,-2.4,0],color=DIM,stroke_opacity=.4))
  samples=[('(3,4)',7),('(8,7)',3),('(5,6)',11),('(2,9)',11),('(9,8)',5)]
  for i,(ab,c) in enumerate(samples):
   y=1.7-i*.85;o=card(f'{ab} → {c}',-3.8,y,4.6,.65,PURPLE,26);self.put(o);self.play(FadeIn(o),run_time=.35)
  common=VGroup(RoundedRectangle(width=2.3,height=1.6,corner_radius=.12,color=GOLD).move_to([3.4,.15,0]),label('회전 합성',3.4,-.35,GOLD,22),p2.unit(3.4,.45,.32,(3,),(GOLD,),False));self.put(common)
  for i,(ab,c) in enumerate(samples):
   y=1.7-i*.85;self.put(txt(ab,1.1,y,23),txt(str(c),6,y,26,GREEN),link([1.65,y,0],[2.2,.15,0]),link([4.6,.15,0],[5.6,y,0],GOLD))
  self.play(FadeIn(common),run_time=.9);self.put(label('동일한 정답을 만드는 서로 다른 표현',0,-2.65,DIM,24))
 def s86(self):
  t=p1.table('full',x=-3.5,y=.3,step=.34);self.put(t)
  highlights=VGroup(*[Square(side_length=.31,fill_color=GOLD,fill_opacity=.7,stroke_width=0).move_to([-3.5+(b-5.5)*.34,.3+(5.5-a)*.34,0]) for a in range(12) for b in range(12) if (a+b)%12==3]);self.put(highlights);self.play(FadeIn(highlights),run_time=.8)
  c=p2.unit(3.7,.3,1.65,(3,),(GREEN,),False);self.put(c,link([-.8,.3,0],[1.5,.3,0],GOLD),label('같은 나머지 → 같은 결과 방향',0,-2.4,GOLD,28),math(r'(0,3),\ (1,2),\ (2,1),\ldots,(8,7)',0,2.8,29,BLUE));self.play(GrowArrow(c[-1]),run_time=.9)
 def s87(self):
  m=p2.embedding(-4,.8,.31);b=p3.bars(x=3.5,y=.65,w=5,h=2.5).scale(.9);loss=card('Data Loss',2.7,-1.9,3,.7,RED,27)
  self.put(m,b,loss,label('가중치 θ',-4,2.6),link([-1.7,.8,0],[.6,.8,0]),link([2.7,-1.4,0],[-3.5,-1.4,0],RED),math(r'\theta\leftarrow\theta-\eta\nabla_\theta\mathcal L_{\rm data}',-2.1,-2.6,28,BLUE))
  self.play(Indicate(b,color=GREEN),run_time=.7);self.to(2.3);self.swap(m,p2.embedding(-4,.8,.31,phase=.8),.9)
  self.put(label('기본 경사하강법의 예시 · 연구에서는 AdamW 사용',0,2.95,DIM,20))
 def s88(self):
  g,ax=normspace();self.put(g,math(r'\hat y=w_1x_1+w_2x_2',3.4,2.35,31),math(r'x_1=x_2=1,\quad y=2',3.4,1.6,29,BLUE))
  dots=VGroup(*[Dot(ax.c2p(a,b),color=GOLD,radius=.07) for a,b in [(2,0),(0,2),(1,1),(3,-1)]]);self.put(dots);self.play(FadeIn(dots),run_time=.8)
  self.put(math(r'(2,0):\quad\hat y=2,\ \|\theta\|^2=4',3.45,.6,27),math(r'(3,-1):\quad\hat y=2,\ \|\theta\|^2=10',3.45,-.15,27))
  radius=ValueTracker(2);circ=always_redraw(lambda:Circle(radius=radius.get_value()*4.4/4.6,color=PURPLE,stroke_width=2).move_to(ax.c2p(0,0)))
  self.add(circ);self.to(3.4);self.play(radius.animate.set_value(np.sqrt(2)),run_time=2.2,rate_func=smooth);circ.clear_updaters();self.body.add(circ)
  self.put(math(r'(1,1):\quad\|\theta\|^2=2',3.45,-1.2,31,GOLD),label('같은 예측, 추가적인 선호 기준',2.9,-2.3,GOLD,26));self.play(Indicate(dots[2],color=GREEN,scale_factor=2),run_time=.7)
 def s89(self):
  left=card('예측 오차',-3.6,1.5,4.7,1.1,BLUE,31);right=card('가중치에 대한 비용',3.6,1.5,4.7,1.1,GOLD,31)
  self.put(left,right,math('+',0,1.5,42),math(r'\mathcal J(\theta)=\mathcal L_{\rm data}(\theta)+\frac\lambda2\|\theta\|^2',0,-.2,43,GOLD),label('L2 Regularization',0,-1.45,GOLD,28),label('AdamW의 분리된 가중치 감쇠와는 구분',0,-2.4,DIM,23));self.play(FadeIn(right),run_time=.8)
 def s90(self):
  o=np.array([-4,.5,0]);rings=VGroup(*[Circle(radius=r,color=DIM,stroke_opacity=.35).move_to(o) for r in [.55,1.1,1.65]])
  v=Arrow(o,o+[1.4,1.2,0],buff=0,color=PURPLE);self.put(rings,v,label('Weight Decay',-4,2.75,GOLD,30),math(r'\theta\mapsto(1-\eta\lambda)\theta',2.5,2,35,GOLD),math(r'\theta_{t+1}=(1-\eta_t\lambda)\theta_t-\eta_tu_t',2.5,.8,30),label('uₜ : Adam의 적응적 업데이트 방향',2.5,-.1,DIM,22))
  self.play(v.animate.put_start_and_end_on(o,o+[.8,.69,0]),run_time=1.6)
  update=Arrow(o+[.8,.69,0],o+[1.05,.4,0],buff=0,color=BLUE);self.put(update);self.play(GrowArrow(update),run_time=.7);self.to(3)
  self.play(*[FadeOut(o) for o in list(self.body)],run_time=.5);self.body=Group()
  for x,alpha,name in [(-4.7,1,'초기 암기'),(0,.45,'회로 형성'),(4.7,.06,'정리 이후')]:
   m=p2.embedding(x,1.35,.2);m.fade(1-alpha);c=p2.unit(x,-.8,.95,(2,),(GOLD,),False);self.put(m,c,label(name,x,2.75,DIM,25));self.play(FadeIn(c),run_time=.5)
  self.put(label('암기 관련 성분 감소 · 푸리에 구조의 상대적 기여 증가',0,-2.35,GOLD,28),label('Nanda et al. §5.3 · 해당 연구 설정에서 관찰',0,-2.8,DIM,18))
 def s91(self):
  self.put(math('y=w_2w_1x',0,2.85,35,GOLD))
  for i,(a,b,n) in enumerate([(1,1,'2'),(10,.1,'100.01')]):
   y=1.4-i*2.1;g=VGroup(card('x',-6,y,1,.7,BLUE),card('× '+str(a),-3.5,y,2.1,.85,BLUE),card('× '+str(b),-.3,y,2.1,.85,PURPLE),card('x',2.5,y,1,.7,GREEN),math(r'\|\theta\|^2='+n,5.1,y,31,GOLD),link([-5.4,y,0],[-4.6,y,0]),link([-2.4,y,0],[-1.4,y,0]),link([.8,y,0],[1.9,y,0]))
   self.put(g);self.play(FadeIn(g),run_time=.6);self.to(2.5 if i==0 else 4)
  self.put(label('가중치 크기는 다르지만 계산하는 함수는 동일하다',0,-2.45,INK,29))
 def s92(self):
  top=card('동일한 학습 데이터',0,2.7,4,.7,BLUE,28);self.put(top)
  for i,x in enumerate([-4.8,0,4.8]):
   net=p1.network(0,0,.55).move_to([x,.8,0]);self.put(net,link([0,2.25,0],[x,1.65,0]),label(['모델 구조','정규화','초기화'][i],x,1.95,DIM,24));self.play(FadeIn(net),run_time=.6)
   if i==0:g=p2.embedding(x,-1.25,.18)
   else:g=VGroup(*[p2.unit(x+dx,-1.25,.55,(n,),(GOLD,),False) for dx,n in [(-.7,2+i),(.7,7+i)]])
   self.put(g,label(['암기 중심 표현','푸리에 구조 A','푸리에 구조 B'][i],x,-2.55,PURPLE if i==0 else GOLD,25));self.play(FadeIn(g),run_time=.6)
 def s93(self):
  ax=Axes(x_range=[-2.2,2.2,1],y_range=[-2.5,2.5,1],x_length=10.7,y_length=3.9,tips=False,axis_config={'include_ticks':False,'color':DIM}).move_to([0,.2,0]);self.put(ax)
  curves=VGroup(*[ax.plot(lambda x,a=a:x+a*np.sin(PI*x),x_range=[-2,2],color=c) for a,c in [(.45,BLUE),(-.45,PURPLE),(0,GOLD)]])
  self.put(curves,VGroup(*[Dot(ax.c2p(x,x),color=BLUE,radius=.09) for x in range(-2,3)]),label('동일한 학습 데이터에 부합하는 여러 함수',0,2.9,INK,29));self.play(Create(curves),run_time=1.3)
  x=.5;scan=DashedLine(ax.c2p(x,-2.5),ax.c2p(x,1.3),color=DIM);pts=VGroup(*[Dot(ax.c2p(x,x+a),color=c,radius=.075) for a,c in [(.45,BLUE),(-.45,PURPLE),(0,GOLD)]]);self.put(scan,pts,label('새 입력',1.2,-2.3,DIM,23));self.play(FadeIn(pts),run_time=.8)
  self.to(5.2);self.put(label('Inductive Bias — 귀납적 편향',0,-2.75,GOLD,28));self.play(Indicate(curves[2],color=GOLD),run_time=.8)
 def s94(self):
  q=math(r'3+4\longrightarrow7',0,.5,65,BLUE);self.put(q);self.play(FadeIn(q,shift=RIGHT*.7),run_time=.8)
 def s95(self):
  p=p1.pairs(-4.7,1.5);n=p1.network(2.6,.4,1);self.put(p,n,link([-2,.4,0],[-.3,.4,0]),label('입력과 정답',-4.7,-2.2,DIM,27),label('Neural Network',2.6,-2.2,DIM,27));self.pulse(n,1.8)
 def s96(self):
  n=p1.network(3,.5,.85);self.put(n,card('제공한 정보\n(8, 7) → 3',-4.3,1.7,4.3,1.1,BLUE,28),link([-2,1.7,0],[.8,.6,0],BLUE))
  hidden=VGroup(RoundedRectangle(width=4.6,height=2.5,corner_radius=.12,color=DIM).move_to([-4.3,-1.1,0]),label('직접 제공하지 않은 구조',-4.3,-.35,DIM,24),p2.unit(-5.6,-1.4,.5,(2,),(DIM,),False),math(r'\sin(A+B)',-3.4,-1.4,27,DIM));self.put(hidden,DashedLine([-1.9,-1.1,0],[.8,.1,0],color=DIM),txt('×',-.5,-.45,55,RED));self.play(FadeIn(hidden),run_time=.9);self.pulse(n,1.5)
 def s97(self):
  g=flow();self.put(g);self.play(LaggedStart(*[FadeIn(o) for o in g],lag_ratio=.035),run_time=2.8);self.to(4)
  for y,k in zip([1.85,.35,-1.15],[1,2,3]):
   result=p3.ray(15,k,3,y,.52,GREEN);self.play(GrowArrow(result),run_time=.5);self.remove(result)
  self.to(7.4);self.play(g.animate.scale(.7).move_to([0,1.1,0]),run_time=.9)
  b=p3.bars(x=0,y=-1.9,w=11,h=1);# labels are rebuilt to keep bottom margin
  b=VGroup(*[o for o in b if o.get_bottom()[1]>-2.95]);self.put(b,card('정답 3',6.25,-1.3,1.8,.8,GREEN,27));self.play(FadeIn(b),run_time=.9)
 def s98(self):
  g=self.metrics(0,1,5.5,True)
 def s99(self):
  a=RoundedRectangle(width=6,height=4.6,corner_radius=.15,color=DIM).move_to([-3.7,.1,0]);b=a.copy().move_to([3.7,.1,0]);self.put(a,b,label('기존의 수학적 지식',-3.7,2.85,INK,30),label('학습된 신경망',3.7,2.85,INK,30),math(r'e^{i\theta}=\cos\theta+i\sin\theta',-3.7,1.2,33,GOLD),math(r'\cos(A+B)=\cos A\cos B-\sin A\sin B',-3.7,.1,25),label('Fourier Analysis',-3.7,-1.1,DIM,30),p1.network(3.7,.1,.7),label('이미 알려진 수학적 구조가 학습된 계산 안에서 발견되었다',0,-2.7,INK,27));self.to(2);self.play(Indicate(b,color=GOLD),run_time=.8)
 def s100(self):
  self.put(label('수학적 표현',-3.9,2.85,INK,30),label('학습된 계산 구조',3.8,2.85,INK,30))
  for i,(name,formula) in enumerate([('단위원과 순환군',r'e^{2\pi in/P}'),('삼각함수 덧셈정리',r'\cos(A+B),\ \sin(A+B)'),('푸리에 기저',r'\sum_k\alpha_k\cos(\omega_k(a+b-c))')]):
   y=1.65-i*1.65;a=VGroup(RoundedRectangle(width=5.7,height=1.35,corner_radius=.12,color=DIM).move_to([-3.9,y,0]),label(name,-3.9,y+.36,GOLD,27),math(formula,-3.9,y-.25,26,GOLD));self.put(a,DashedLine([-.85,y,0],[.85,y,0],color=GOLD))
   if i==0:g=p2.unit(3.8,y,.55,(2,),(GOLD,),False)
   elif i==1:g=p2.circuit().scale(.25).move_to([3.8,y,0])
   else:g=VGroup(*[p3.wave(k,3.8,y+(2-k)*.28,4.6,.15) for k in [1,2,3]])
   self.put(g);self.play(FadeIn(g),run_time=.8)
  self.put(label('Mechanistic Interpretability',0,-2.8,DIM,23))
 def s101(self):
  a=VGroup(RoundedRectangle(width=4.4,height=3.9,corner_radius=.12,color=GOLD).move_to([-4,.4,0]),label('Mathematics',-4,2.85,GOLD,33),math(r'y=Wx+b',-4,.95,34),math(r'\nabla_\theta\mathcal L(\theta)',-4,.15,34),math(r'\mathrm{softmax}(z)',-4,-.7,34));self.put(a,p1.network(3.5,.5,.8),link([-1.6,.5,0],[.8,.5,0],GOLD),label('설계',-.3,1.15,GOLD,27))
 def s102(self):
  a=card('수학적 원리\nMathematics',0,2.2,4,1.1,GOLD,29);b=VGroup(RoundedRectangle(width=4,height=2.4,corner_radius=.12,color=BLUE).move_to([4.6,-1,0]),label('Neural Network',4.6,-1.85,BLUE,25),p1.network(4.6,-.7,.38));c=VGroup(RoundedRectangle(width=4,height=2.4,corner_radius=.12,color=GOLD).move_to([-4.6,-1,0]),label('학습된 수학적 구조',-4.6,-1.85,GOLD,25),p2.unit(-4.6,-.65,.65,(2,),(GOLD,),False))
  self.put(a,b,c,link([2,2.1,0],[4.6,.35,0],GOLD),link([2.5,-1,0],[-2.5,-1,0],GOLD),link([-4.6,.35,0],[-2,2.1,0],GOLD),label('설계',4,1.5,GOLD),label('학습',0,-.65,GOLD),label('분석',-4,1.5,GOLD));self.play(FadeIn(c),run_time=.9)
 def s103(self):
  a=card('동일한 수학 문제',0,2.6,4.5,.8,BLUE,30);self.put(a)
  for i,x in enumerate([-4.7,0,4.7]):
   n=p1.network(x,.85,.43);self.put(n,link([0,2.15,0],[x,1.65,0]),link([x,.05,0],[x,-.6,0]))
   if i<2:c=p2.unit(x,-1.3,.8,(2+i*3,),(GOLD,),False)
   else:c=VGroup(Circle(radius=.8,color=GOLD,stroke_opacity=.5).move_to([x,-1.3,0]),txt('?',x,-1.3,44,GOLD))
   self.put(c);self.play(FadeIn(c),run_time=.55)
  self.put(label('공통된 수학적 구조에 도달할까?',0,-2.7,GOLD,31));self.to(4.8)

class Shot83(GrokkingPart4):shot=83

class Shot84(GrokkingPart4):shot=84

class Shot85(GrokkingPart4):shot=85

class Shot86(GrokkingPart4):shot=86

class Shot87(GrokkingPart4):shot=87

class Shot88(GrokkingPart4):shot=88

class Shot89(GrokkingPart4):shot=89

class Shot90(GrokkingPart4):shot=90

class Shot91(GrokkingPart4):shot=91

class Shot92(GrokkingPart4):shot=92

class Shot93(GrokkingPart4):shot=93

class Shot94(GrokkingPart4):shot=94

class Shot95(GrokkingPart4):shot=95

class Shot96(GrokkingPart4):shot=96

class Shot97(GrokkingPart4):shot=97

class Shot98(GrokkingPart4):shot=98

class Shot99(GrokkingPart4):shot=99

class Shot100(GrokkingPart4):shot=100

class Shot101(GrokkingPart4):shot=101

class Shot102(GrokkingPart4):shot=102

class Shot103(GrokkingPart4):shot=103
