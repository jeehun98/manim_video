"""Grokking, 0–154s. Illustrative data only; no model training is claimed."""
import json, os, sys, textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('GK_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30
config.background_color='#0E131D'
BG='#0E131D'; INK='#E8EBEF'; DIM='#929EAE'; BLUE='#68ADE6'; GREEN='#4AC99E'; GOLD='#E6C46A'; RED='#EB777C'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
MASK=np.zeros((12,12),dtype=bool)
MASK.flat[np.random.default_rng(20261212).choice(144,43,replace=False)]=True
# The pedagogical examples used as training pairs must belong to that same split.
for pair in [(3,4),(8,7),(5,6),(2,9)]:MASK[pair]=True
MASK[9,8]=False

def txt(s,x=0,y=0,size=28,color=INK):return text(s,x,y,size,color)
def math(s,x=0,y=0,size=38,color=INK):return MathTex(s,font_size=size,color=color).move_to([x,y,0])
def card(s,x,y,w=2.3,h=.65,color=BLUE,size=26):
 return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.12,color=color,stroke_width=1.4,fill_color=color,fill_opacity=.09).move_to([x,y,0]),txt(s,x,y,size,color))
def network(x=2.6,y=.6,scale=1):
 nodes=VGroup(*[VGroup(*[Dot([x+(i-1.5)*1.05*scale,y+(j-1.5)*.83*scale,0],radius=.105*scale,color=BLUE,stroke_color=BLUE,stroke_width=1.7,fill_color=BG,fill_opacity=1) for j in range(4)]) for i in range(4)])
 edges=VGroup(*[Line(a.get_center(),b.get_center(),color=BLUE,stroke_width=1,stroke_opacity=.22) for l,r in zip(nodes,nodes[1:]) for a in l for b in r])
 return VGroup(edges,nodes)
def pairs(x=-4.6,y=1.5):
 return VGroup(*[math(s,x,y-i*.82,32,BLUE) for i,s in enumerate([r'3+4\to7',r'8+7\to3',r'5+6\to11',r'2+9\to11'])])
def circle(x=0,y=.55,r=1.9,labels=True):
 g=VGroup(Circle(radius=r,color=GOLD,stroke_width=1.5,stroke_opacity=.65).move_to([x,y,0]),Line([x-r-.22,y,0],[x+r+.22,y,0],color=DIM,stroke_opacity=.35),Line([x,y-r-.22,0],[x,y+r+.22,0],color=DIM,stroke_opacity=.35))
 for n in range(12):
  a=n*TAU/12;v=np.array([np.cos(a),np.sin(a),0]);g.add(Dot(np.array([x,y,0])+r*v,radius=.055,color=GOLD))
  if labels:g.add(txt(str(n),x+(r+.28)*v[0],y+(r+.28)*v[1],18,DIM))
 return g
def ring_vectors(x=-2.8,y=.5,r=1.75):
 g=circle(x,y,r);p=np.array([x,y,0])
 for n,col in [(8,BLUE),(3,GREEN)]:g.add(Arrow(p,p+r*np.array([np.cos(n*TAU/12),np.sin(n*TAU/12),0]),buff=0,color=col,stroke_width=3))
 return g
def table(mode='hidden',x=0,y=.45,step=.37,labels=False,progress=None):
 g=VGroup();cells=VGroup();values=VGroup()
 for a in range(12):
  for b in range(12):
   tr=bool(MASK[a,b]);col=BLUE if tr else GREEN;known=tr or mode in ('full','split','reveal')
   if mode=='blank':known=False
   px=x+(b-5.5)*step;py=y+(5.5-a)*step
   opacity=.23 if known else .035
   if mode in ('full','blank'):col=DIM;opacity=.09
   if progress is not None:
    # Ordered illustrative correctness, shared with the graph's progress variable.
    rank=(a*37+b*19)%144/144
    good=rank<(train(progress) if tr else test(progress))
    opacity=.36 if good else .045;known=good
   cells.add(Square(side_length=step*.92,stroke_width=.45,color=col,fill_color=col,fill_opacity=opacity).move_to([px,py,0]))
   if mode!='blank':values.add(txt(str((a+b)%12) if known else '?',px,py,step*37,col if known else DIM))
 g.add(cells,values)
 if labels:
  g.add(*[txt(str(i),x+(i-5.5)*step,y+6.4*step,step*36,DIM) for i in range(12)])
  g.add(*[txt(str(i),x-6.5*step,y+(5.5-i)*step,step*36,DIM) for i in range(12)])
  g.add(txt('b',x,y+7.35*step,20,DIM),txt('a',x-7.2*step,y,20,DIM))
 return g
def numberline(end=11,y=.2):
 x0=-6.15;dx=12.3/end
 g=VGroup(Line([x0,y,0],[6.15,y,0],color=DIM,stroke_width=1.5))
 for n in range(end+1):g.add(Line([x0+n*dx,y-.10,0],[x0+n*dx,y+.10,0],color=DIM),txt(str(n),x0+n*dx,y-.42,20,DIM))
 return g,lambda n:np.array([x0+n*dx,y,0])
def train(t):return 1-(1-1/12)*np.exp(-min(t,.3)*28)
def test(t):return 1/12+(1-1/12)/(1+np.exp(-55*(t-.77)))
def graph(t=0,x=1.3,y=.4,w=9.4,h=3.75):
 ax=Axes(x_range=[0,1,.25],y_range=[0,1,.25],x_length=w,y_length=h,tips=False,axis_config={'color':DIM,'stroke_width':1.2,'include_ticks':False}).move_to([x,y,0])
 g=VGroup(ax)
 for v in [0,.5,1]:g.add(DashedLine(ax.c2p(0,v),ax.c2p(1,v),color=DIM,stroke_opacity=.2),txt(f'{int(v*100)}%',*(ax.c2p(0,v)[:2]+[-.44,0]),18,DIM))
 g.add(txt('학습 진행 단계',x,y-h/2-.48,22,DIM))
 if t>0:
  for f,col in [(train,BLUE),(test,GREEN)]:
   pts=[ax.c2p(u,float(f(u))) for u in np.linspace(0,t,max(3,int(t*160)))];g.add(VMobject(color=col,stroke_width=3).set_points_as_corners(pts),Dot(pts[-1],radius=.065,color=col))
 return g,ax
def legends(x=-4.7,y=-2.35):return VGroup(txt('학습 정확도',x,y,21,BLUE),txt('테스트 정확도',x+2.8,y,21,GREEN))

class Grokking(MovingCameraScene):
 shot=1
 def to(self,t):
  frames=round((t-self.time)*30)
  if frames<0:raise ValueError((self.shot,self.time,t))
  if frames:self.wait(frames/30,frozen_frame=False)
 def construct(self):
  self.row=DATA['scenes'][self.shot-1];self.body=VGroup()
  chapter=0 if self.shot<=5 else 1 if self.shot<=15 else 2
  heads=['인공지능은 수학 공식을 발견할 수 있을까?','계산 방법 없이 계산을 학습시키기','정답을 암기하던 인공지능의 변화']
  self.add(txt(f'{chapter}장  /  {heads[chapter]}',-3.9,4.02,22,DIM),Line([-7.25,3.62,0],[7.25,3.62,0],color=DIM,stroke_opacity=.2),txt('설명용 시각화 · 실제 학습 결과 아님',4.95,3.28,16,DIM))
  rows=[s for s in DATA['sentences'] if self.row['start']<=s['start']<self.row['end']]
  captions=[txt('\n'.join(textwrap.wrap(r['text'],width=48,break_long_words=False)),0,-3.65,25) for r in rows]
  for cap in captions:assert cap.width<14.8 and cap.get_bottom()[1]>-4.3 and cap.get_top()[1]<-3.05
  plate=Rectangle(width=16,height=1.45,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  cap=captions[0].copy().set_z_index(51);self.cap_index=0
  def update_caption(m):
   idx=max(i for i,r in enumerate(rows) if r['start']<=self.row['start']+self.time+1e-5)
   if idx!=self.cap_index:m.become(captions[idx]).set_z_index(51);self.cap_index=idx
  cap.add_updater(update_caption);self.add(plate,cap)
  getattr(self,'s'+str(self.shot))();self.to(self.row['end']-self.row['start'])
  cap.clear_updaters()
  # Every displayed caption and registered body are checked against their reserved regions.
  bounds=[]
  for obj in self.body:
   if obj.width>0 and obj.height>0:
    b=[float(obj.get_left()[0]),float(obj.get_right()[0]),float(obj.get_bottom()[1]),float(obj.get_top()[1])];bounds.append(b)
    assert b[0]>=-7.8 and b[1]<=7.8 and b[2]>=-2.95 and b[3]<=3.2,(self.shot,b)
  out=Path(os.environ['GK_AUDIT']);out.mkdir(parents=True,exist_ok=True)
  (out/(self.row['id']+'.json')).write_text(json.dumps(dict(scene=self.row['id'],duration=self.time,captions=[dict(text=r['text'],start=r['start'],end=r['end'],bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]) for r,c in zip(rows,captions)],body_bounds=bounds)),encoding='utf-8')
 def put(self,*objs):self.add(*objs);self.body.add(*objs)
 def swap(self,old,new,run_time=1):
  self.play(ReplacementTransform(old,new),run_time=run_time);self.body.remove(old);self.body.add(new);return new
 def pulse(self,net,duration=1):
  self.play(LaggedStart(*[Indicate(layer,color=GOLD,scale_factor=1.13) for layer in net[1]],lag_ratio=.2),run_time=duration)
 def s1(self):
  p=pairs();n=network();self.put(p,n,Arrow([-2.8,.5,0],[.3,.5,0],color=DIM),txt('입력과 정답',-4.6,2.55,25,BLUE),txt('신경망',2.6,-1.6,24,DIM))
  self.play(LaggedStart(*[FadeIn(o,shift=UP*.15) for o in p],lag_ratio=.2),run_time=1.2);self.pulse(n,1.6)
 def s2(self):
  n=network(3,.6,.9);a=card('입력과 정답',-3.9,1.7,3.8,.9);b=card('계산 공식  f(a,b) = ?',-3.9,-.5,3.8,.9,DIM,23)
  self.put(n,a,b,Arrow([-1.8,1.6,0],[1,.9,0],color=BLUE),DashedLine([-1.8,-.5,0],[.5,-.5,0],color=DIM),txt('×',.1,-.5,44,RED))
  self.pulse(n,1);self.to(3);self.play(b.animate.set_opacity(.2),run_time=1)
 def s3(self):
  n=network(0,.6,1.05);p=pairs(-5.1,1.6);head=txt('학습 예시',-5.1,2.6,25,BLUE);self.put(n,p,head)
  self.pulse(n,1.2);self.to(3)
  q=math(r'9+8\to\ ?',-4.8,.3,40,GREEN);self.swap(p,q,.6)
  ans=txt('2  ×',5,.5,46,RED);self.put(ans);self.swap(head,txt('처음 보는 문제',-5.1,2.6,25,GREEN),.4);self.to(6)
  steps=txt('학습 지속',0,-1.8,24,GOLD);self.put(steps);self.pulse(n,1)
  self.swap(ans,txt('5  ✓',5,.5,46,GREEN),.7)
 def s4(self):
  n=network(0,.6,1.05);self.put(n)
  self.play(n.animate.scale(2.5).set_opacity(.05),run_time=1.7)
  ring=ring_vectors();self.swap(n,ring,1.3)
  f=VGroup(math(r'\cos(A+B)',3.55,1.8,32,GOLD),math(r'=\cos A\cos B-\sin A\sin B',3.55,1.05,27),math(r'\sin(A+B)',3.55,-.15,32,GOLD),math(r'=\sin A\cos B+\cos A\sin B',3.55,-.9,27))
  self.play(FadeIn(f,shift=LEFT*.2),run_time=1);self.body.add(f)
  self.put(txt('내부 표현을 단순화한 개념도',0,-2.4,20,DIM),txt('Nanda et al. · 2023',4.7,-2.4,18,DIM))
  self.play(Indicate(ring,color=GOLD,scale_factor=1.04),run_time=1)
 def s5(self):
  p=pairs(-4.7,1.7);r=ring_vectors(3.6,.8,1.3);q=txt('?',0,.6,64,GOLD);self.put(p,r,q)
  self.to(5)
  self.play(p.animate.scale(.72).shift(UP*.25),r.animate.scale(.8).shift(UP*.15),q.animate.shift(UP*.4),run_time=1)
  title=VGroup(txt('인공지능이 스스로',0,-.95,30),txt('수학 공식을 발견하는 방법',0,-1.73,37,GOLD),txt('Grokking & Mechanistic Interpretability',0,-2.4,18,DIM));self.put(title)
  self.play(FadeIn(title),run_time=1);self.to(10)
  target=math(r'3+4\longrightarrow7',0,.8,56)
  self.play(FadeOut(r),FadeOut(q),FadeOut(title),ReplacementTransform(p,target),run_time=2)
  self.body.remove(p,r,q,title);self.body.add(target)
 def s6(self):
  eq=math(r'3+4\longrightarrow7',0,.8,56);self.put(eq);self.to(.5)
  eq=self.swap(eq,math(r'a+b\longrightarrow c',0,.8,56),1)
  f=math(r'f(a,b)=(a+b)\bmod12',0,-.7,40,GOLD);self.put(f);self.play(Write(f),run_time=1)
 def s7(self):
  eq=math(r'c=(a+b)\bmod12',0,2.3,42);nl,pt=numberline();self.put(eq,nl,math(r'a,b\in\{0,1,\ldots,11\}',0,1.25,33,BLUE),txt('12개의 가능한 입력값',0,-1,26,DIM))
  self.play(Create(nl),run_time=1.1)
  dots=VGroup(Dot(pt(3),color=BLUE),Dot(pt(4),color=GOLD));self.put(dots)
  self.play(dots[0].animate.move_to(pt(8)),dots[1].animate.move_to(pt(7)),run_time=1.5)
 def s8(self):
  nl,pt=numberline(15,.25);eq=math(r'3+4=7',0,2,42);d=Dot(pt(3),color=BLUE,radius=.09);self.put(nl,eq,d)
  arc=ArcBetweenPoints(pt(3),pt(7),angle=-PI/1.5,color=BLUE);self.put(arc);self.play(MoveAlongPath(d,arc),run_time=1.5)
  self.swap(eq,math(r'(3+4)\bmod12=7',0,2,42),.5);self.to(3)
  self.play(FadeOut(arc),run_time=.2);self.body.remove(arc)
  for o in list(self.body):
   if isinstance(o,MathTex):eq=o
  eq=self.swap(eq,math(r'8+7=15',0,2,42),.5)
  self.play(d.animate.move_to(pt(8)),run_time=.3)
  arc=ArcBetweenPoints(pt(8),pt(15),angle=-PI/2,color=BLUE);self.put(arc);self.play(MoveAlongPath(d,arc),run_time=1)
  back=ArcBetweenPoints(pt(15),pt(3),angle=-PI/4,color=GREEN);self.put(back,txt('−12',0,-1.5,29,GREEN))
  d.set_color(GREEN);self.play(MoveAlongPath(d,back),run_time=1.1)
  self.swap(eq,math(r'(8+7)\bmod12=15\bmod12=3',0,2,38),.6)
 def s9(self):
  nl,pt=numberline(11,.25);self.put(nl)
  t=table('blank',2.9,.35,.37,True);self.swap(nl,t,1.3)
  self.put(math(r'12\times12=144',-3.7,.7,48,GOLD),txt('순서를 구분하는 입력 쌍',-3.7,-.4,24,DIM))
 def s10(self):
  t=table('blank',2.9,.35,.37,True);self.put(t,math(r'12\times12=144',-3.7,.7,48,GOLD),txt('순서를 구분하는 입력 쌍',-3.7,-.4,24,DIM))
  t=self.swap(t,table('full',2.9,.35,.37,True),1.5);self.to(2)
  t=self.swap(t,table('split',2.9,.35,.37,True),1.4)
  legend=VGroup(txt('학습 데이터',-3.8,2.15,28,BLUE),txt('테스트 데이터',-3.8,1.5,28,GREEN));self.put(legend);self.to(5)
  t=self.swap(t,table('hidden',2.9,.35,.37,True),.8)
  ex=math(r'(8,7)\to3',-3.7,-1.6,34,BLUE);self.put(ex);self.play(TransformFromCopy(t[1][8*12+7],ex),run_time=.7)
 def s11(self):
  nl,pt=numberline(5,1.6);nl.scale(.65).move_to([0,1.4,0]);self.put(nl)
  tokens=VGroup(*[card(str(n),-4.5+i*1.8,1.4,1.1,.8) for i,n in enumerate([3,0,5,1,4,2])]);self.swap(nl,tokens,1.4)
  self.put(txt('수의 크기·거리·순서를 직접 제공하지 않음',0,2.6,28,DIM))
  vec=VGroup(*[card('e'+str(n),-4.5+i*1.8,-.6,1.1,.7,BLUE,23) for i,n in enumerate([3,0,5,1,4,2])]);self.put(vec)
  self.play(LaggedStart(*[GrowArrow(Arrow(a.get_bottom(),b.get_top(),buff=.13,color=DIM,stroke_width=1.5)) for a,b in zip(tokens,vec)],lag_ratio=.1),run_time=1.5)
  self.put(txt('토큰 → 학습 가능한 임베딩 벡터',0,-1.9,27,BLUE))
 def s12(self):
  n=network(-1.7,.65,.9);inp=VGroup(card('8',-5.8,1.35,1,.8),card('7',-5.8,-.2,1,.8));self.put(n,inp,txt('입력 → 임베딩',-5.3,2.55,23,DIM))
  emb=VGroup(*[Rectangle(width=.24,height=.23,color=BLUE,fill_color=BLUE,fill_opacity=.2+.17*k).move_to([-4.65,1.7-k*.27,0]) for k in range(4)],*[Rectangle(width=.24,height=.23,color=BLUE,fill_color=BLUE,fill_opacity=.7-.13*k).move_to([-4.65,.15-k*.27,0]) for k in range(4)])
  self.put(emb);self.play(FadeIn(emb),run_time=.7);self.pulse(n,1.3)
  def bars(correct=False):
   vals=np.array([.3,.5,1.7,.9,.5,.3,.6,.4,.7,.4,.3,.5]);vals[3]=2.05 if correct else .9
   return VGroup(*[VGroup(Rectangle(width=.27,height=float(v),fill_color=GREEN if i==3 else RED if i==2 and not correct else BLUE,fill_opacity=.8,stroke_width=0).move_to([2.35+i*.34,-.25+v/2,0]),txt(str(i),2.35+i*.34,-.55,15,DIM)) for i,v in enumerate(vals)])
  bs=bars();self.put(bs,txt('정답 후보별 점수',4.2,2.55,24,DIM));self.play(FadeIn(bs),run_time=.7);self.to(4)
  loss=card('Loss',3.8,-1.8,2.2,.65,RED);self.put(loss,txt('정답: 3',4,-1,26,GREEN),DashedLine([2.6,-1.8,0],[-1.7,-1.8,0],color=RED),txt('가중치 수정',-.5,-2.4,23,DIM));self.to(6)
  self.pulse(n,.7);self.swap(bs,bars(True),.8)
 def s13(self):
  n=network(0,.6,.9);self.put(n)
  left=card('개별 정답의 암기',-3.7,.3,5.6,2.4,BLUE,32);right=card('공통 규칙의 구성',3.7,.3,5.6,2.4,GOLD,32)
  self.play(ReplacementTransform(n,VGroup(left,right)),run_time=1.4);self.body.remove(n);self.body.add(left,right)
  self.put(card('동일한 학습 데이터',0,2.5,4.1,.65),Line([0,2.15,0],[-3.7,1.5,0],color=DIM),Line([0,2.15,0],[3.7,1.5,0],color=DIM))
 def s14(self):
  self.put(txt('개별적인 정답의 암기',-3.9,2.5,30,BLUE),txt('공통 규칙의 구성',3.5,2.5,30,GOLD),DashedLine([0,2.1,0],[0,-2.4,0],color=DIM,stroke_opacity=.5))
  for i,(ab,out) in enumerate([('(3,4)','7'),('(8,7)','3'),('(5,6)','11'),('(2,9)','11')]):
   y=1.4-i*.95;row=VGroup(card(ab,-5.7,y,1.5,.6,BLUE,22),card('기억 '+str(i+1),-3.7,y,1.6,.6,BLUE,22),txt(out,-1.7,y,25),Line([-4.95,y,0],[-4.5,y,0],color=DIM),Line([-2.9,y,0],[-2.15,y,0],color=DIM));self.put(row);self.play(FadeIn(row),run_time=.45)
  self.to(4)
  block=card('f(a,b)',3.4,0,2,1.6,GOLD,36);self.put(block);self.play(FadeIn(block),run_time=.5)
  for i,(ab,out) in enumerate([('(3,4)','7'),('(8,7)','3'),('(5,6)','11'),('(2,9)','11')]):
   y=1.4-i*.95;row=VGroup(txt(ab,1.4,y,22,BLUE),txt(out,6,y,25),Line([1.9,y,0],[2.4,0,0],color=DIM),Line([4.4,0,0],[5.5,y,0],color=GOLD,stroke_opacity=.65));self.put(row);self.play(FadeIn(row),run_time=.5)
 def s15(self):
  a=table('hidden',-3.5,.5,.36);b=table('hidden',3.5,.5,.36);self.put(a,b,txt('개별 정답의 암기',-3.5,3,26,BLUE),txt('공통 규칙의 구성',3.5,3,26,GOLD))
  self.to(3)
  probe=VGroup(math(r'9+8\to\ ?',-3.5,-2.35,31,DIM),math(r'9+8\to5',3.5,-2.35,31,GREEN));self.put(probe);self.play(FadeIn(probe),run_time=.8)
  self.to(6);self.swap(b,table('reveal',3.5,.5,.36),1.2)
 def s16(self):
  a=table('hidden',-3.5,.5,.36);b=table('reveal',3.5,.5,.36);self.put(a,b)
  self.play(FadeOut(a),b.animate.scale(.7).move_to([-4.8,.5,0]),run_time=1.2);self.body.remove(a)
  g,ax=graph(0,1.75,.5,8.3,3.55);self.put(g,legends(-5.2,-2.2));self.play(Create(g),run_time=1)
  self.put(txt('같은 학습 단계에서 두 정확도를 관찰',1.75,2.8,25,DIM))
 def learning(self,t):
  if not hasattr(self,'learning_template'):
   self.learning_template=VGroup(table('reveal',-5.15,.5,.28),graph(0,1.75,.5,8.3,3.55)[0],legends(-5.1,-2.2))
   self.learning_axes=graph(0,1.75,.5,8.3,3.55)[1]
  result=self.learning_template.copy();tb=result[0];ax=self.learning_axes
  for a in range(12):
   for b in range(12):
    k=a*12+b;good=((a*37+b*19)%144/144)<(train(t) if MASK[a,b] else test(t))
    tb[0][k].set_fill(opacity=.36 if good else .045);tb[1][k].set_opacity(1 if good else .07)
  for f,col in [(train,BLUE),(test,GREEN)]:
   pts=[ax.c2p(u,float(f(u))) for u in np.linspace(0,max(t,.00001),max(3,int(t*160)))];result[1].add(VMobject(color=col,stroke_width=3).set_points_as_corners(pts),Dot(pts[-1],radius=.065,color=col))
  return result
 def animate_learning(self,tracker,group,end,duration):
  ax=self.learning_axes
  previous=[None]*144
  def update(m):
   t=tracker.get_value();tb=m[0]
   for a in range(12):
    for b in range(12):
     k=a*12+b;good=((a*37+b*19)%144/144)<(train(t) if MASK[a,b] else test(t))
     if previous[k]!=good:
      tb[0][k].set_fill(opacity=.36 if good else .045);tb[1][k].set_opacity(1 if good else .07);previous[k]=good
   for i,f in enumerate([train,test]):
    pts=[ax.c2p(u,float(f(u))) for u in np.linspace(0,max(t,.00001),max(3,int(t*100)))]
    m[1][-4+i*2].set_points_as_corners(pts);m[1][-3+i*2].move_to(pts[-1])
  group.add_updater(update)
  self.play(tracker.animate.set_value(end),run_time=duration,rate_func=linear)
  group.clear_updaters()
 def s17(self):
  v=ValueTracker(0);g=self.learning(0);self.put(g);self.animate_learning(v,g,.3,4.5)
  note=txt('학습 문제는 맞히지만, 새로운 문제는 아직 어렵다',0,2.9,26);self.put(note);self.play(FadeIn(note),run_time=.7)
 def s18(self):
  g=self.learning(.3);self.put(g)
  expanded=g.copy();ax=self.learning_axes
  for i,f in enumerate([train,test]):
   pts=[ax.c2p(u,float(f(u*.3))) for u in np.linspace(0,1,100)]
   expanded[1][-4+i*2].set_points_as_corners(pts);expanded[1][-3+i*2].move_to(pts[-1])
  self.play(Transform(g,expanded),run_time=.8)
  self.put(txt('학습 초기 구간 확대',1.7,2.9,24,DIM))
  shade=Rectangle(width=5,height=3,fill_color=RED,fill_opacity=.065,stroke_width=0).move_to([2,.5,0]);label=VGroup(txt('과적합',1.8,1.2,40),txt('Overfitting',1.8,.5,25,RED),BraceBetweenPoints([4.7,-1.15,0],[4.7,2.1,0],direction=RIGHT,color=RED))
  self.put(shade,label);self.play(FadeIn(shade),Write(label),run_time=1.4)
 def s19(self):
  g=self.learning(.3);self.put(g);v=ValueTracker(.3)
  self.put(txt('학습을 계속하면',1.6,2.9,30,GOLD),Arrow([-.1,.4,0],[4.5,.4,0],color=GOLD,stroke_width=2.5))
  self.animate_learning(v,g,.60,4.4)
 def s20(self):
  v=ValueTracker(.60);g=self.learning(.60);self.put(g)
  self.animate_learning(v,g,1,5.7)
  label=txt('학습하지 않은 문제까지 해결',1.6,2.9,29,GREEN);self.put(label);self.play(FadeIn(label),run_time=.6)
  self.to(7);self.play(Indicate(g[0],color=GREEN,scale_factor=1.06),run_time=.8)
 def s21(self):
  g,ax=graph(1,0,.2,12.2,3.7);self.put(g,txt('Grokking',0,2.9,43,GOLD),txt('지연된 일반화',0,2.25,25,DIM),txt('학습',-3.8,1.4,22,BLUE),txt('테스트',4.3,.5,22,GREEN))
  p=ax.c2p(.22,0);q=ax.c2p(.77,0);p[1]-=.65;q[1]-=.65
  delay=VGroup(Line(p,q,color=GOLD),Line(p,p+UP*.17,color=GOLD),Line(q,q+UP*.17,color=GOLD),txt('일반화가 나타나기까지의 지연',(p[0]+q[0])/2,p[1]-.35,23,GOLD));self.put(delay)
  self.play(Create(delay),run_time=1);self.put(txt('Power et al. · Grokking (2022)',-4.9,2.9,15,DIM))
 def s22(self):
  g,ax=graph(1,0,.2,12.2,3.7);self.put(g)
  focus=SurroundingRectangle(VGroup(Dot(ax.c2p(.7,.1)),Dot(ax.c2p(.87,1))),color=GOLD,buff=.12);self.put(focus);self.play(Create(focus),run_time=.5)
  n=network(0,.6,1.1);self.play(FadeOut(focus),ReplacementTransform(g,n),run_time=1.5);self.body.remove(g,focus);self.body.add(n)
  matrix=VGroup(*[Square(side_length=.32,fill_color=GOLD if (i+j)%7==0 else BLUE,fill_opacity=.22+.12*((i*3+j)%5),stroke_width=.5,color=BG).move_to([(j-5.5)*.35,(3.5-i)*.35+.65,0]) for i in range(8) for j in range(12)])
  self.swap(n,matrix,1.2);self.put(math(r'W_E=[\,\mathbf e_0\ \mathbf e_1\ \cdots\ \mathbf e_{11}\,]',0,2.75,32,GOLD))
  col=VGroup(*[matrix[i*12+3].copy() for i in range(8)]);self.put(col)
  self.play(matrix.animate.scale(.7).shift(LEFT*2.8),col.animate.scale(1.5).move_to([3.2,.55,0]),run_time=1.1)
  self.put(math(r'\mathbf e_3',4.25,.5,35,GOLD),txt('학습된 숫자 하나의 벡터 표현',0,-2.3,27,DIM))

class Shot01(Grokking):shot=1
class Shot02(Grokking):shot=2
class Shot03(Grokking):shot=3
class Shot04(Grokking):shot=4
class Shot05(Grokking):shot=5
class Shot06(Grokking):shot=6
class Shot07(Grokking):shot=7
class Shot08(Grokking):shot=8
class Shot09(Grokking):shot=9
class Shot10(Grokking):shot=10
class Shot11(Grokking):shot=11
class Shot12(Grokking):shot=12
class Shot13(Grokking):shot=13
class Shot14(Grokking):shot=14
class Shot15(Grokking):shot=15
class Shot16(Grokking):shot=16
class Shot17(Grokking):shot=17
class Shot18(Grokking):shot=18
class Shot19(Grokking):shot=19
class Shot20(Grokking):shot=20
class Shot21(Grokking):shot=21
class Shot22(Grokking):shot=22
