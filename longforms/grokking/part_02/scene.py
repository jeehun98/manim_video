"""Grokking chapters 3–5. Ideal explanatory geometry, not measured embeddings."""
import importlib.util,json,os,sys,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('grokking_previous',HERE.parent/'part_01/scene.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
txt,math,card=previous.txt,previous.math,previous.card
network,circle,table,pairs=previous.network,previous.circle,previous.table,previous.pairs
BG,INK,DIM,BLUE,GREEN,GOLD,RED=previous.BG,previous.INK,previous.DIM,previous.BLUE,previous.GREEN,previous.GOLD,previous.RED
PURPLE='#B7A0DB'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
TAU12=TAU/12

def vec(n):return np.array([np.cos(n*TAU12),np.sin(n*TAU12),0.])
def arrow(n,x=-2.8,y=.4,r=1.8,color=BLUE):
 p=np.array([x,y,0.]);return Arrow(p,p+r*vec(n),buff=0,stroke_width=3,color=color)
def unit(x=-2.8,y=.4,r=1.8,ns=(8,),cols=(BLUE,),labels=True):
 return VGroup(circle(x,y,r,labels),*[arrow(n,x,y,r,c) for n,c in zip(ns,cols)])
def projection(n,x,y,r=1.35,color=BLUE):
 p=np.array([x,y,0.]);q=p+r*vec(n)
 return VGroup(DashedLine(q,[q[0],y,0],color=color,stroke_width=1.5),DashedLine(q,[x,q[1],0],color=color,stroke_width=1.5))
def embedding(x=0,y=.6,step=.32,labels=False,phase=0):
 # Fixed illustrative matrix. No claim that these are measured model coordinates.
 g=VGroup()
 for i in range(8):
  for j in range(12):
   value=np.sin(.6*i+1.35*j+phase)+.4*np.cos(.7*j-i)
   col=BLUE if value>=0 else RED
   g.add(Square(side_length=step*.92,fill_color=col,fill_opacity=.2+.32*min(1,abs(value)),stroke_width=.4,color=BG).move_to([x+(j-5.5)*step,y+(3.5-i)*step,0]))
 if labels:g.add(*[txt(str(j),x+(j-5.5)*step,y+4.6*step,step*48,DIM) for j in range(12)])
 return g
def previous_end():
 m=VGroup(*[Square(side_length=.32,fill_color=GOLD if (i+j)%7==0 else BLUE,fill_opacity=.22+.12*((i*3+j)%5),stroke_width=.5,color=BG).move_to([(j-5.5)*.35,(3.5-i)*.35+.65,0]) for i in range(8) for j in range(12)])
 col=VGroup(*[m[i*12+3].copy() for i in range(8)]).scale(1.5).move_to([3.2,.55,0]);m.scale(.7).shift(LEFT*2.8)
 return VGroup(m,col,math(r'W_E=[\,\mathbf e_0\ \mathbf e_1\ \cdots\ \mathbf e_{11}\,]',0,2.75,32,GOLD),math(r'\mathbf e_3',4.25,.5,35,GOLD),txt('학습된 숫자 하나의 벡터 표현',0,-2.3,27,DIM))
def model(x=0,y=.5):
 labels=['Embedding','Multi-Head Attention','MLP','Unembedding'];boxes=VGroup(*[card(t,x,y+1.2-i*.82,4.8,.6,GOLD if i==0 else BLUE,24) for i,t in enumerate(labels)])
 edges=VGroup(*[Line([x,y+.9-i*.82,0],[x,y+.68-i*.82,0],color=DIM,stroke_width=1.4) for i in range(3)])
 return VGroup(edges,boxes)
def waves(x=-3.4,y=.7,w=5.3):
 g=VGroup();px=lambda n:x-w/2+w*n/16
 for f,col,base,name in [(np.cos,BLUE,y+.75,'cos'),(np.sin,PURPLE,y-.85,'sin')]:
  g.add(Line([x-w/2,base,0],[x+w/2,base,0],color=DIM,stroke_opacity=.4))
  g.add(VMobject(color=col,stroke_width=2.4).set_points_as_corners([[px(n),base+.57*f(TAU*14*n/113),0] for n in np.linspace(0,16,300)]))
  g.add(txt(name,x-w/2-.35,base,20,col))
 g.add(txt('숫자 토큰 n · 0–16 구간',x,y-1.9,19,DIM))
 return g,px
def ring113(x=0,y=.4,r=1.7):
 return VGroup(Circle(radius=r,color=DIM,stroke_width=1).move_to([x,y,0]),*[Dot([x+r*np.cos(TAU*14*n/113),y+r*np.sin(TAU*14*n/113),0],radius=.025,color=GOLD) for n in range(113)])
def integer_line(y=.5,remainder=False,start=0,end=12):
 x0=-6.1;dx=12.2/(end-start)
 g=VGroup(DoubleArrow([x0-.25,y,0],[6.35,y,0],buff=0,color=DIM,stroke_width=1.2,tip_length=.12))
 for n in range(start,end+1):
  x=x0+(n-start)*dx;g.add(Dot([x,y,0],radius=.045,color=GOLD if n%12==0 else BLUE),txt(str(n%12 if remainder else n),x,y-.45,22,GOLD if remainder and n%12==0 else DIM))
 return g,lambda n:np.array([x0+(n-start)*dx,y,0])
def identity_formulas(x=0,y=.8,size=36):
 return VGroup(math(r'\cos(A+B)=\cos A\cos B-\sin A\sin B',x,y,size,BLUE),math(r'\sin(A+B)=\sin A\cos B+\cos A\sin B',x,y-1.4,size,PURPLE))
def two_components():
 g=VGroup()
 for n,x,col,s in [(8,-3.6,BLUE,'A'),(7,3.6,PURPLE,'B')]:
  g.add(unit(x,.9,1.3,(n,),(col,),False),projection(n,x,.9,1.3,col),math(r'\mathbf u('+s+r')=\begin{pmatrix}\cos '+s+r'\\\sin '+s+r'\end{pmatrix}',x,-1.35,34,col))
 return g
def circuit(vertical=False,full=False):
 g=VGroup();input_x=-5.8
 names=[r'x_A',r'y_A',r'x_B',r'y_B'] if full else [r'\cos A',r'\sin A',r'\cos B',r'\sin B']
 inp=VGroup(*[VGroup(RoundedRectangle(width=1.8,height=.63,corner_radius=.08,color=BLUE if i<2 else PURPLE,fill_opacity=.06,fill_color=BLUE if i<2 else PURPLE,stroke_width=1.2).move_to([input_x,1.9-i*1.13,0]),math(n,input_x,1.9-i*1.13,26,BLUE if i<2 else PURPLE)) for i,n in enumerate(names)])
 g.add(inp);products=VGroup();wires=VGroup();outputs=VGroup()
 pairs_idx=[(0,2),(1,3),(1,2),(0,3)] if full else ([(1,2),(0,3)] if vertical else [(0,2),(1,3)])
 ys=[2, .7,-.6,-1.9] if full else [1.4,-.9]
 for i,((a,b),y) in enumerate(zip(pairs_idx,ys)):
  x=-2.1 if full else -1.5
  node=VGroup(Circle(radius=.29,color=GOLD,fill_color=GOLD,fill_opacity=.1).move_to([x,y,0]),txt('×',x,y,27,GOLD));products.add(node)
  for idx in [a,b]:wires.add(Line(inp[idx].get_right(),node.get_left(),color=DIM,stroke_opacity=.6,stroke_width=1.2))
 sums=[(1.3,1.3),(1.3,-1.2)] if full else [(2,.3)]
 for j,(x,y) in enumerate(sums):
  node=VGroup(Circle(radius=.36,color=GOLD,fill_color=GOLD,fill_opacity=.08).move_to([x,y,0]),math(r'\Sigma',x,y,30,GOLD));outputs.add(node)
  ids=[j*2,j*2+1] if full else [0,1]
  for offset,i in enumerate(ids):
   negative=offset==1 and (full and j==0 or not full and not vertical)
   color=RED if negative else GOLD
   wires.add(Line(products[i].get_right(),node.get_left(),color=color,stroke_width=1.6))
   wires.add(txt('−' if negative else '+',x-.85,(products[i].get_y()+y)/2+.15,24,color))
  result=(r'x_{A+B}' if j==0 else r'y_{A+B}') if full else (r'\sin(A+B)' if vertical else r'\cos(A+B)')
  box=VGroup(RoundedRectangle(width=2.7,height=.75,corner_radius=.1,color=GREEN,stroke_width=1.3).move_to([5,y,0]),math(result,5,y,29,GREEN));outputs.add(Line(node.get_right(),box.get_left(),color=GREEN),box)
 g.add(wires,products,outputs)
 return g
def heatmaps():
 g=Group();a,b=np.meshgrid(np.arange(36),np.arange(36),indexing='ij');A=TAU*a/36;B=TAU*b/36
 funcs=[np.cos(A)*np.cos(B),np.sin(A)*np.sin(B),np.cos(A+B)]
 names=[r'\cos A\cos B',r'\sin A\sin B',r'\cos(A+B)']
 for cx,f,name in zip([-4.7,0,4.7],funcs,names):
  rgb=np.zeros((36,36,3));pos=np.array([104,173,230]);neg=np.array([235,119,124]);background=np.array([19,28,43])
  for i in range(36):
   for j in range(36):rgb[i,j]=background+((pos if f[i,j]>=0 else neg)-background)*abs(f[i,j])
  image=ImageMobject(rgb.astype(np.uint8)).set_resampling_algorithm(RESAMPLING_ALGORITHMS['nearest']).set_height(2.9).move_to([cx,.5,0])
  g.add(Group(image,math(name,cx,2.35,28),txt('입력 b',cx,-1.25,19,DIM)))
 # Group is required for raster mobjects.
 return Group(*g)

class GrokkingPart2(previous.Grokking):
 shot=23
 def construct(self):
  self.row=next(s for s in DATA['scenes'] if int(s['id'])==self.shot);self.body=Group()
  ch=3 if self.shot<=30 else 4 if self.shot<=42 else 5
  heads={3:'인공지능의 내부에서 발견된 기하학적 구조',4:'덧셈을 회전으로 바꾸는 수학',5:'인공지능이 만들어 낸 계산 공식'}
  head=txt(f'{ch}장  /  {heads[ch]}',0,4.02,22,DIM).to_edge(LEFT,buff=.75)
  self.add(head,Line([-7.25,3.62,0],[7.25,3.62,0],color=DIM,stroke_opacity=.2),txt('설명용 시각화 · 실제 측정 좌표 아님',4.8,3.28,16,DIM))
  rows=[s for s in DATA['sentences'] if self.row['start']<=s['start']<self.row['end']]
  captions=[txt('\n'.join(textwrap.wrap(s['text'],width=48,break_long_words=False)),0,-3.65,25) for s in rows]
  for cap in captions:assert cap.width<14.8 and cap.get_bottom()[1]>-4.3 and cap.get_top()[1]<-3.05
  plate=Rectangle(width=16,height=1.45,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  cap=captions[0].copy().set_z_index(51);self.cap_index=0
  def change(m):
   idx=max(i for i,s in enumerate(rows) if s['start']<=self.row['start']+self.time+1e-5)
   if idx!=self.cap_index:m.become(captions[idx]).set_z_index(51);self.cap_index=idx
  cap.add_updater(change);self.add(plate,cap)
  getattr(self,'s'+str(self.shot))();self.to(self.row['end']-self.row['start']);cap.clear_updaters()
  bounds=[]
  for obj in self.body:
   if obj.width and obj.height:
    b=[float(obj.get_left()[0]),float(obj.get_right()[0]),float(obj.get_bottom()[1]),float(obj.get_top()[1])];bounds.append(b)
    assert b[0]>=-7.8 and b[1]<=7.8 and b[2]>=-2.95 and b[3]<=3.2,(self.shot,b)
  out=Path(os.environ['GK_AUDIT']);out.mkdir(parents=True,exist_ok=True)
  (out/(self.row['id']+'.json')).write_text(json.dumps(dict(scene=self.row['id'],duration=self.time,captions=[dict(start=s['start'],end=s['end'],text=s['text'],bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]) for s,c in zip(rows,captions)],body_bounds=bounds)),encoding='utf-8')
 def s23(self):
  start=previous_end();self.put(start);m=embedding(-3,.5,.37,True);col=VGroup(*[m[i*12+8].copy() for i in range(8)]);outline=SurroundingRectangle(col,color=GOLD,buff=.04)
  self.swap(start,m,.9);self.put(outline);self.play(Create(outline),run_time=.4)
  numeric=math(r'8\mapsto\mathbf e_8=\begin{pmatrix}0.23\\-0.51\\0.86\\0.14\\\vdots\\-0.37\end{pmatrix}',3.7,.5,36,GOLD)
  self.put(numeric);self.play(TransformFromCopy(col,numeric),run_time=1.1);self.put(txt('임베딩 행렬 W_E',-3,2.7,27,DIM))
 def s24(self):
  m=embedding(-3,.5,.37,True);values=VGroup(*[DecimalNumber(v,num_decimal_places=2,font_size=30,color=BLUE if v>=0 else RED).move_to([3.5,1.7-i*.65,0]) for i,v in enumerate([.23,-.51,.86,.14])]);self.put(m,values,txt('학습 가능한 임베딩',1.9,2.7,28,GOLD),math(r'\mathbf e_8',2.05,.7,36,GOLD))
  self.to(.8)
  self.play(Transform(m,embedding(-3,.5,.37,True,1)),*[ChangeDecimalToValue(o,v) for o,v in zip(values,[-.1,-.4,.6,.2])],run_time=1.1)
  self.play(Transform(m,embedding(-3,.5,.37,True,2)),*[ChangeDecimalToValue(o,v) for o,v in zip(values,[.7,-.5,.8,.1])],run_time=1.1)
  self.put(txt('개별 좌표와 전체 행렬이 함께 학습된다',0,-2,26,DIM))
 def s25(self):
  eq=math(r'c=(a+b)\bmod12',0,2.7,36);self.put(eq);self.swap(eq,math(r'c=(a+b)\bmod113',0,2.7,36,GOLD),1)
  m=model(0,.25);self.put(m);self.play(LaggedStart(*[FadeIn(o) for o in m[1]],lag_ratio=.2),run_time=1.3)
  info=VGroup(txt('d = 128',-4.4,1.45,25,DIM),txt('4 heads',-4.4,.63,25,DIM),txt('512 neurons',-4.4,-.19,25,DIM),txt('1 Layer',4.3,.6,29,GOLD),txt('ReLU Transformer',4.3,-.1,23,DIM),txt('Nanda et al. · 2023',0,-2.35,23,GOLD));self.put(info)
  self.to(5);self.play(Indicate(m[1][0],color=GOLD),Indicate(m[1][2],color=GOLD),run_time=1)
  self.put(txt('잔차 연결과 세부 연산을 생략한 구조',0,-1.75,19,DIM))
 def s26(self):
  m=embedding(0,1.8,.26);self.put(m,txt('숫자 토큰 방향의 주기적 성분을 분석',0,2.9,27,DIM))
  scan=Rectangle(width=.25,height=2.1,color=GOLD,stroke_width=1.4).move_to([-1.45,1.8,0]);self.put(scan);self.play(scan.animate.shift(RIGHT*2.9),run_time=1.4)
  self.play(m.animate.stretch_to_fit_width(10).stretch_to_fit_height(1.6).move_to([0,1.6,0]),FadeOut(scan),run_time=.6);self.body.remove(scan)
  w,px=waves(0,-.65,10);w.remove(w[-1]);w.scale(.9);self.put(w);self.play(Create(w),run_time=1.3)
  f=math(r'\cos(2\pi kn/113),\quad\sin(2\pi kn/113)',0,-2.35,28,GOLD);self.put(f);self.play(Write(f),run_time=.7)
 def s27(self):
  w,px=waves();self.put(w);center=np.array([3.2,.55,0]);r=1.65
  axes=VGroup(Line(center+LEFT*1.9,center+RIGHT*1.9,color=DIM,stroke_opacity=.5),Line(center+DOWN*1.9,center+UP*1.9,color=DIM,stroke_opacity=.5));self.put(axes)
  n=ValueTracker(0);line=DashedLine([px(0),-.85,0],[px(0),2.2,0],color=GOLD)
  line.add_updater(lambda m:m.set_x(px(n.get_value())));dot=Dot(center+RIGHT*r,radius=.075,color=GOLD);dot.add_updater(lambda m:m.move_to(center+r*np.array([np.cos(TAU*14*n.get_value()/113),np.sin(TAU*14*n.get_value()/113),0])))
  samples=VGroup(Dot(radius=.055,color=BLUE),Dot(radius=.055,color=PURPLE))
  def sample_update(m):
   t=n.get_value();m[0].move_to([px(t),1.45+.57*np.cos(TAU*14*t/113),0]);m[1].move_to([px(t),-.15+.57*np.sin(TAU*14*t/113),0])
  samples.add_updater(sample_update);self.put(line,dot,samples);self.play(n.animate.set_value(3),run_time=1.2,rate_func=linear)
  theta=TAU*14*3/113;q=center+r*np.array([np.cos(theta),np.sin(theta),0]);proj=VGroup(Line(center,[q[0],center[1],0],color=BLUE,stroke_width=4),Line([q[0],center[1],0],q,color=PURPLE,stroke_width=4))
  self.put(proj);self.play(Create(proj),run_time=.6)
  def projected(m):
   q=dot.get_center();m[0].put_start_and_end_on(center,[q[0],center[1],0]);m[1].put_start_and_end_on([q[0],center[1],0],q)
  proj.add_updater(projected);self.to(3.3)
  dots=VGroup(*[Dot(center+r*np.array([np.cos(TAU*14*i/113),np.sin(TAU*14*i/113),0]),radius=.025,color=GOLD) for i in range(113)])
  self.play(LaggedStart(*[FadeIn(d) for d in dots],lag_ratio=.008),n.animate.set_value(16),FadeOut(proj),run_time=2,rate_func=linear);proj.clear_updaters();self.body.remove(proj);self.body.add(dots)
  line.clear_updaters();dot.clear_updaters();samples.clear_updaters();outline=Circle(radius=r,color=DIM,stroke_width=1).move_to(center);self.put(outline,math(r'\cos^2(\omega_kn)+\sin^2(\omega_kn)=1',3.1,-1.8,24,GOLD));self.play(Create(outline),run_time=.5)
 def s28(self):
  a=ring113(-3.5,.5,1.7);self.put(a,txt('연구 설정: P = 113',-3.5,2.75,27,DIM),txt('k = 14의 이상적인 푸리에 좌표',-3.5,-1.8,22,DIM))
  b=circle(3.5,.5,1.7);self.put(b,txt('설명용: P = 12, k = 1',3.5,2.75,27,GOLD),Arrow([-1.1,.5,0],[1,.5,0],color=GOLD))
  self.play(Create(b),run_time=1.3);self.put(math(r'\omega=2\pi k/113\quad\longrightarrow\quad2\pi/12',0,-2.5,30,GOLD))
 def s29(self):
  tokens=VGroup(*[card(str(n),-5.6+(i%4)*.75,1.5-(i//4)*.9,.62,.6,BLUE,21) for i,n in enumerate([8,2,0,5,11,3,6,9,1,4,10,7])]);n=network(.1,.6,.65);c=circle(4.6,.5,1.5,False)
  self.put(tokens,n,c,txt('입력 기호',-4.5,-1.9,26,BLUE),txt('학습된 표현',4.6,-1.9,26,GOLD));self.pulse(n,1.2)
  self.put(Arrow([-2.2,.5,0],[-1.2,.5,0],color=DIM),Arrow([1.4,.5,0],[2.7,.5,0],color=DIM))
 def s30(self):
  c=circle(0,.55,1.7);self.put(c,math(r'8+7\equiv3\pmod{12}',0,-2.1,38,GOLD))
  for n,col in [(8,BLUE),(7,PURPLE)]:
   d=Dot(np.array([0,.55,0])+1.7*vec(n),color=col,radius=.09);self.put(d);self.play(Indicate(d,color=col),run_time=.6)
  self.to(3.8);nl,_=integer_line(.45,False,0,11)
  self.swap(c,nl,1.2)
 def s31(self):
  nl,pt=integer_line(.45,False,0,11);self.put(nl,txt('정수의 수직선',0,2.45,30,DIM));self.play(Create(nl),run_time=.9)
 def s32(self):
  a,p=integer_line(1.4,False,3,18);self.put(a,txt('일반적인 정수',-4.7,2.45,26,DIM));d=Dot(p(9),radius=.08,color=BLUE);self.put(d)
  for n in [10,11,12,13]:self.play(d.animate.move_to(p(n)),run_time=.7)
  self.to(4);b,q=integer_line(-.6,True,3,18);self.put(b,txt('12를 기준으로 한 나머지',-4.4,.4,26,GOLD));self.play(Create(b),run_time=.7)
  e=Dot(q(11),radius=.08,color=GOLD);self.put(e);self.to(7)
  self.play(e.animate.move_to(q(12)),d.animate.move_to(p(12)),run_time=.6);self.put(math(r'n\sim n+12',0,-2.2,34,GOLD))
 def s33(self):
  v=ValueTracker(0);r=1.9;ss=np.linspace(0,TAU,220)
  def bent(values,t):
   u=np.asarray(values)-PI
   raw=np.c_[r*u,np.zeros_like(u),np.zeros_like(u)] if t<1e-5 else np.c_[r*np.sin(t*u)/t,r*(1-np.cos(t*u))/t,np.zeros_like(u)]
   if t>=1e-5:
    ang=-PI/2*t;c,s=np.cos(ang),np.sin(ang);raw=raw@np.array([[c,s,0],[-s,c,0],[0,0,1]])
   return raw
  def locations(t):
   raw=bent(ss,t);lo=raw.min(axis=0);hi=raw.max(axis=0);center=(lo+hi)/2
   scale=min(1,12.3/max(.01,hi[0]-lo[0]),4.35/max(.01,hi[1]-lo[1]))
   return (raw-center)*scale+[0,.5,0],(bent(np.arange(13)*TAU12,t)-center)*scale+[0,.5,0]
  curve=VMobject(color=DIM,stroke_width=2)
  pts,ns=locations(0);dots=VGroup(*[Dot(p,radius=.05,color=GOLD if n in [0,12] else BLUE) for n,p in enumerate(ns)])
  labels=VGroup(*[txt(str(n%12),p[0],p[1]-.35,19,DIM) for n,p in enumerate(ns)])
  def update(m):
   t=v.get_value();pts,ns=locations(t);curve.set_points_as_corners(pts)
   for d,l,p in zip(dots,labels,ns):
    d.move_to(p);offset=np.array([0,-.35,0]) if t<.01 else .24*(p-[0,.5,0])/max(.01,np.linalg.norm(p-[0,.5,0]));l.move_to(p+offset)
  g=VGroup(curve,dots,labels);update(g);g.add_updater(update);self.put(g)
  self.play(v.animate.set_value(1),run_time=3.2,rate_func=smooth);g.clear_updaters();self.swap(g,circle(0,.5,1.9),.4)
 def s34(self):
  c=circle(-3,.45,1.8);a=arrow(0,-3,.45,1.8,GOLD);self.put(c,a,math(r'360^\circ/12=30^\circ',3.2,1.7,40,GOLD),math(r'\theta_n=2\pi n/12',3.2,.5,38),math(r'n+12\ \mapsto\ \theta_n+2\pi',3.2,-.8,30,DIM))
  self.play(Rotate(a,TAU12,about_point=[-3,.45,0]),run_time=.8)
  arc=Arc(radius=.75,start_angle=0,angle=TAU12,color=GOLD).shift([-3,.45,0]);self.put(arc,math(r'30^\circ',-2,.8,25,GOLD));self.to(2.5)
  for i in range(11):self.play(Rotate(a,TAU12,about_point=[-3,.45,0]),run_time=.3)
 def s35(self):
  c=circle(-2.9,.45,1.9);a=arrow(8,-2.9,.45,1.9,BLUE);self.put(c,a,math(r'\theta_8=240^\circ',3.1,1.9,36,BLUE));self.to(2.4)
  self.put(math(r'\theta_7=210^\circ',3.1,.8,36,GOLD));self.to(4.2)
  b=a.copy().set_color(GREEN);self.put(b)
  path=Arc(radius=1.45,start_angle=8*TAU12,angle=7*TAU12,color=GOLD,stroke_width=2.5).shift([-2.9,.45,0]);self.put(path)
  for n in range(7):self.play(Rotate(b,TAU12,about_point=[-2.9,.45,0]),run_time=.4,rate_func=linear)
  self.put(math(r'8\to9\to10\to11\to0\to1\to2\to3',.2,-2.3,29,GREEN))
 def s36(self):
  c=unit(-2.9,.45,1.9,(8,3),(BLUE,GREEN));self.put(c,math(r'240^\circ+210^\circ=450^\circ',3.1,1.6,32,GOLD),math(r'450^\circ\equiv90^\circ\pmod{360^\circ}',3.1,.5,30),math(r'8+7\equiv3\pmod{12}',3.1,-.9,35,GREEN));self.play(Indicate(c[2],color=GREEN),run_time=.7)
 def s37(self):
  c=unit(3.6,.55,1.7,(8,3),(BLUE,GREEN));self.put(c,txt('대수적인 연산',-3.7,2.6,29,BLUE),txt('기하학적인 연산',3.6,2.6,29,GOLD),math(r'8+7\equiv3\pmod{12}',-3.7,.6,38),Arrow([-1.2,.6,0],[1.2,.6,0],color=GOLD),txt('나머지 덧셈 = 회전의 합성',0,-2.1,31,GOLD));self.play(Indicate(c[2],color=GREEN),run_time=1)
 def s38(self):
  c=unit(-3,.5,1.75,(1,),(GOLD,));self.put(c,projection(1,-3,.5,1.75,GOLD),txt('Re',-.85,.23,24,DIM),txt('Im',-2.75,2.6,24,DIM))
  f=VGroup(math(r'z_n=x+iy',3.3,1.6,38),math(r'=\cos\theta_n+i\sin\theta_n',3.3,.5,35),math(r'=e^{i\theta_n}',3.3,-.7,42,GOLD));self.put(f);self.play(Write(f),run_time=1.8)
 def s39(self):
  c=unit(3.8,.45,1.75,(8,),(BLUE,));self.put(c);eq=math(r'z_n=e^{i\theta_n}=e^{2\pi i n/12}',-2.7,2.45,36,GOLD);self.put(eq)
  a=math(r'z_a=e^{iA},\quad z_b=e^{iB}',-2.8,1,39);self.put(a);self.to(3)
  a=self.swap(a,math(r'z_a z_b=e^{iA}e^{iB}',-2.8,1,42),1)
  b=arrow(8,3.8,.45,1.75,GREEN);self.put(b);self.play(Rotate(b,7*TAU12,about_point=[3.8,.45,0]),run_time=1.5,rate_func=linear)
  self.swap(a,math(r'z_a z_b=e^{i(A+B)}',-2.8,1,43,GREEN),.6);self.put(txt('복소수의 곱셈 → 각도의 덧셈',-2.8,-.5,27,GOLD))
 def s40(self):
  c=circle(3.8,.4,1.6);self.put(c,math(r'(\mathbb Z_{12},+)',-3.8,2.6,36,BLUE),math(r'(\mu_{12},\times)',3.8,2.6,36,GOLD))
  tokens=VGroup(*[card(str(i),-5.1+(i%4)*.88,1.35-(i//4)*1,.7,.65,BLUE,23) for i in range(12)]);self.put(tokens,Arrow([-1.5,.4,0],[1.6,.4,0],color=GOLD),math(r'z_n^{12}=e^{2\pi i n}=1',0,-2.3,35,GOLD));self.play(LaggedStart(*[Indicate(o,color=GOLD) for o in list(c)[3::2]],lag_ratio=.03),run_time=1.6)
 def s41(self):
  boxes=[card('(a, b)',-3.8,1.9,4.2,.8,BLUE),card('(zₐ, zᵦ)',3.8,1.9,4.2,.8,GOLD),card('(a + b) mod 12',-3.8,-.55,4.2,.8,BLUE),card('zₐ zᵦ',3.8,-.55,4.2,.8,GOLD)]
  self.put(*boxes,Arrow([-1.5,1.9,0],[1.5,1.9,0],color=DIM),Arrow([-1.5,-.55,0],[1.5,-.55,0],color=DIM),Arrow([-3.8,1.35,0],[-3.8,.05,0],color=BLUE),Arrow([3.8,1.35,0],[3.8,.05,0],color=GOLD),math(r'\varphi\times\varphi',0,2.45,27,GOLD),math(r'\varphi',0,-.05,29,GOLD),txt('+',-4.5,.65,27,BLUE),txt('×',4.5,.65,27,GOLD))
  f=math(r'\varphi((a+b)\bmod12)=\varphi(a)\varphi(b)',0,-2.1,34,GREEN);self.put(f);self.play(Write(f),run_time=1.1)
 def s42(self):
  c=unit(3.8,.7,1.6,(8,7),(BLUE,PURPLE));self.put(c,math(r'e^{iA}\longleftrightarrow\begin{pmatrix}\cos A\\\sin A\end{pmatrix}',-3,1.6,36,BLUE),math(r'e^{iB}\longleftrightarrow\begin{pmatrix}\cos B\\\sin B\end{pmatrix}',-3,-.15,36,PURPLE));self.put(math(r'\mathbf u(A+B)=\begin{pmatrix}?\\?\end{pmatrix}',2,-1.8,37,GREEN));self.play(Indicate(c,color=GOLD,scale_factor=1.04),run_time=1)
 def s43(self):
  c=unit(0,.65,1.8,(8,7),(BLUE,PURPLE));self.put(c,math(r'A=240^\circ',-3.7,-2,34,BLUE),math(r'B=210^\circ',3.7,-2,34,PURPLE));self.play(Indicate(c[1],color=BLUE),Indicate(c[2],color=PURPLE),run_time=.8)
 def s44(self):
  c=unit(0,.65,1.8,(8,7),(BLUE,PURPLE));self.put(c);self.swap(c,two_components(),1.2);self.to(2.1)
  self.put(txt('가로 성분: cos',-3.6,2.9,24,BLUE),txt('세로 성분: sin',3.6,2.9,24,PURPLE))
 def s45(self):
  old=two_components();self.put(old)
  g=VGroup(unit(-4.8,.9,1.1,(8,),(BLUE,),False),unit(-.7,.9,1.1,(7,),(PURPLE,),False),unit(4.6,.9,1.1,(3,),(GREEN,),False),math(r'\mathbf u(A)',-4.8,-.8,29,BLUE),math(r'\mathbf u(B)',-.7,-.8,29,PURPLE),math(r'\begin{pmatrix}x_{A+B}\\y_{A+B}\end{pmatrix}=\begin{pmatrix}?\\?\end{pmatrix}',4.6,-1.2,31,GREEN),txt('합성',-2.8,.8,23,GOLD),Arrow([.9,.9,0],[2.7,.9,0],color=GOLD))
  self.swap(old,g,1.2);self.put(txt('각도를 더한 결과의 좌표를, 입력 좌표만으로 계산할 수 있을까?',0,-2.5,25,DIM))
 def s46(self):
  eq=math(r'e^{iA}e^{iB}=e^{i(A+B)}',0,2.1,43,GOLD);self.put(eq);self.to(.8)
  eq=self.swap(eq,math(r'(\cos A+i\sin A)(\cos B+i\sin B)',0,2.1,40),.8);self.to(3)
  terms=VGroup(math(r'\cos A\cos B',-3.5,.65,34,BLUE),math(r'i\cos A\sin B',3.5,.65,34,PURPLE),math(r'i\sin A\cos B',-3.5,-.65,34,PURPLE),math(r'i^2\sin A\sin B',3.5,-.65,34,RED));self.put(terms);self.play(LaggedStart(*[FadeIn(t,shift=DOWN*.15) for t in terms],lag_ratio=.15),run_time=1)
  self.to(5.2);self.swap(terms[3],math(r'-\sin A\sin B',3.5,-.65,34,RED),.7)
  # Remove the shared parent before collapsing the expanded terms to the identities.
  self.to(7);self.play(FadeOut(eq),*[FadeOut(m) for m in list(self.body) if m is not eq],run_time=.4);self.body=Group()
  f=identity_formulas(0,1.1,40);self.put(f,txt('삼각함수의 덧셈정리',0,2.65,30,GOLD));self.play(Write(f),run_time=.9)
 def show_circuit(self,vertical=False,full=False):
  g=circuit(vertical,full);self.put(g)
  self.play(LaggedStart(*[FadeIn(m) for m in g[2]],lag_ratio=.2),run_time=1.2)
  self.play(LaggedStart(*[Create(m) for m in g[1]],lag_ratio=.025),run_time=1.3)
  return g
 def s47(self):
  self.show_circuit(False);f=math(r'x_{A+B}=x_Ax_B-y_Ay_B',0,-2.45,36,GREEN);self.put(f);self.to(4);self.play(Write(f),run_time=.8)
 def s48(self):
  self.show_circuit(True);f=math(r'y_{A+B}=y_Ax_B+x_Ay_B',0,-2.45,36,GREEN);self.put(f);self.to(4);self.play(Write(f),run_time=.8)
 def s49(self):
  c=circuit(full=True);self.put(c);self.to(2.5)
  values=VGroup(math(r'\mathbf u(8)=\begin{pmatrix}-1/2\\-\sqrt3/2\end{pmatrix}',-4.1,1.4,34,BLUE),math(r'\mathbf u(7)=\begin{pmatrix}-\sqrt3/2\\-1/2\end{pmatrix}',-4.1,-.6,34,PURPLE),math(r'x=\frac{\sqrt3}{4}-\frac{\sqrt3}{4}=0',2.5,1.6,35,GREEN),math(r'y=\frac34+\frac14=1',2.5,.3,35,GREEN))
  self.swap(c,values,.6);self.to(5.8)
  result=VGroup(unit(3.4,.55,1.5,(3,),(GREEN,),False),math(r'(0,1)',3.5,2.5,35,GREEN),math(r'8+7\equiv3\pmod{12}',-3.4,.7,39,GREEN),txt('곱하고 더한 결과가 숫자 3의 방향과 일치',0,-2.2,26,DIM))
  self.swap(values,result,.7)
 def s50(self):
  c=circuit(full=True).scale(.46).move_to([-4.2,.4,0]);m=model(3.7,.4);self.put(c,m,txt('수학적 계산 구조',-4.2,2.85,26,GOLD),txt('트랜스포머의 분산된 계산',3.7,2.85,26,BLUE),Arrow([-.9,.5,0],[.9,.5,0],color=GOLD));self.to(2.5)
  old=Group(*list(self.body));h=heatmaps();self.play(*[FadeOut(o) for o in list(self.body)],FadeIn(h),run_time=.7);self.body=Group(h)
  self.put(txt('−',-2.35,.5,40,GOLD),txt('=',2.35,.5,40,GOLD),txt('이론 함수값의 패턴 · 실제 뉴런 활성값 아님',0,-2.2,24,DIM));self.to(6.5)
  self.play(*[FadeOut(o) for o in list(self.body)],FadeIn(old),run_time=.7);self.body=Group(*list(old))
  f=txt('Fourier Multiplication Algorithm',0,-2.25,30,GOLD);self.put(f);self.play(Write(f),run_time=.8)
 def s51(self):
  p=pairs(-5.4,1.7);r=unit(0,.55,1.25,(3,),(GOLD,),False);tb=table('hidden',4.7,.5,.27);self.put(p,r,tb,txt('학습 데이터',-5.4,2.85,26,BLUE),txt('계산 가능한 결과',4.7,2.85,26,GREEN),Arrow([-3.6,.5,0],[-1.6,.5,0],color=DIM),Arrow([1.6,.5,0],[2.8,.5,0],color=DIM));self.to(3)
  self.put(math(r'\sin(A+B),\ \cos(A+B)',0,-1.4,27,GOLD));self.to(5.5);self.swap(tb,table('reveal',4.7,.5,.27),1)
  self.put(txt('개별 정답에서 공통된 계산 구조로',0,-2.4,29,GOLD))
 def s52(self):
  c=unit(0,.5,1.5,(5,),(BLUE,),False);self.put(c);self.to(1.5)
  cs=VGroup(*[unit(x,.15,1.35,(5*k,),(col,),False) for x,k,col in [(-4.7,1,BLUE),(0,2,PURPLE),(4.7,3,GOLD)]])
  self.swap(c,cs,1)
  self.put(card('같은 입력 n',0,2.7,2.8,.55,BLUE,24),math(r'k=1',-4.7,-1.8,29,BLUE),math(r'k=2',0,-1.8,29,PURPLE),math(r'k=3',4.7,-1.8,29,GOLD),math(r'\omega_k=2\pi k/12',0,-2.5,28,DIM))
  self.to(4.5)
  self.play(*[Rotate(group[1],k*TAU12,about_point=[x,.15,0]) for group,k,x in zip(cs,[1,2,3],[-4.7,0,4.7])],run_time=1.6,rate_func=linear)

class Shot23(GrokkingPart2):shot=23
class Shot24(GrokkingPart2):shot=24
class Shot25(GrokkingPart2):shot=25
class Shot26(GrokkingPart2):shot=26
class Shot27(GrokkingPart2):shot=27
class Shot28(GrokkingPart2):shot=28
class Shot29(GrokkingPart2):shot=29
class Shot30(GrokkingPart2):shot=30
class Shot31(GrokkingPart2):shot=31
class Shot32(GrokkingPart2):shot=32
class Shot33(GrokkingPart2):shot=33
class Shot34(GrokkingPart2):shot=34
class Shot35(GrokkingPart2):shot=35
class Shot36(GrokkingPart2):shot=36
class Shot37(GrokkingPart2):shot=37
class Shot38(GrokkingPart2):shot=38
class Shot39(GrokkingPart2):shot=39
class Shot40(GrokkingPart2):shot=40
class Shot41(GrokkingPart2):shot=41
class Shot42(GrokkingPart2):shot=42
class Shot43(GrokkingPart2):shot=43
class Shot44(GrokkingPart2):shot=44
class Shot45(GrokkingPart2):shot=45
class Shot46(GrokkingPart2):shot=46
class Shot47(GrokkingPart2):shot=47
class Shot48(GrokkingPart2):shot=48
class Shot49(GrokkingPart2):shot=49
class Shot50(GrokkingPart2):shot=50
class Shot51(GrokkingPart2):shot=51
class Shot52(GrokkingPart2):shot=52
