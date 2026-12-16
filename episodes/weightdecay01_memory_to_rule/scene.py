"""Computed weight-decay toy model, 174-second portrait film."""
import importlib.util,json,os,sys,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('grokking_reuse',ROOT/'longforms/grokking/part_03/scene.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('GK_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30;config.background_color='#10141E'
BLUE,GREEN,GOLD,PURPLE,RED,DIM,INK,BG=g.BLUE,g.GREEN,g.GOLD,g.PURPLE,g.RED,g.DIM,g.INK,'#10141E'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'));M=np.load(HERE/'model.npz');X=M['x'];Y=M['y'];H=M['history']
def txt(s,x=0,y=0,size=30,color=INK):return Text(s,font='Malgun Gothic',font_size=size,color=color,line_spacing=.65).move_to([x,y,0])
def eq(s,y=0,size=37,color=INK,x=0):
 m=MathTex(s,font_size=size,color=color)
 if m.width>7.5:m.scale_to_fit_width(7.5)
 return m.move_to([x,y,0])
def box(s,x=0,y=0,w=6.5,h=1,color=GOLD,size=30):return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.13,color=color,stroke_width=1.6,fill_color=color,fill_opacity=.07).move_to([x,y,0]),txt(s,x,y,size,color))
def arr(a,b,color=DIM):return Arrow(a,b,buff=.13,color=color,stroke_width=2,max_tip_length_to_length_ratio=.18)
def bars(theta,y=2.8,dy=1.4,height=.45,values=True):
 out=VGroup();w=theta[0];mem=theta[1:];scale=.65;left=-2.7
 for i,(x,m) in enumerate(zip(X,mem)):
  yy=y-i*dy;a=w*x;b=m
  out.add(txt(str(i+1),-3.45,yy,26,BLUE))
  if abs(a)>.0001:out.add(Rectangle(width=abs(a)*scale,height=height,fill_color=GOLD,fill_opacity=.95,stroke_width=0).move_to([left+a*scale/2,yy,0]))
  if abs(b)>.0001:out.add(Rectangle(width=abs(b)*scale,height=height,fill_color=PURPLE,fill_opacity=.95,stroke_width=0).move_to([left+a*scale+b*scale/2,yy,0]))
  if values:out.add(txt(f'{a+b:.2f}',3.4,yy,26,GREEN))
 return out

def circuit():
 v=VGroup(txt('입력',-2.7,5,24,BLUE),txt('공유 w',0,5,24,GOLD),txt('개별 기억',2.7,5,24,PURPLE))
 for i in range(4):
  x=-2.7+i*1.8
  v.add(box(str(i+1),x,3.7,1.2,.7,BLUE,28),box('× w',x,2,1.2,.7,GOLD,26),box('m'+str(i+1),x+.4,.3,.95,.7,PURPLE,24),box('+',x,-1.3,.7,.7,DIM,25),box('ŷ'+str(i+1),x,-3,1.2,.7,GREEN,25),arr([x,3.3,0],[x,2.4,0]),arr([x,1.6,0],[x-.4,-.9,0],GOLD),arr([x+.4,-.1,0],[x+.2,-.9,0],PURPLE),arr([x,-1.7,0],[x,-2.6,0]))
 return v

def biasgraph():
 ax=Axes(x_range=[0,2.05,.5],y_range=[0,125,40],x_length=6.7,y_length=2.6,tips=False,axis_config={'color':DIM,'stroke_width':1,'font_size':20},x_axis_config={'include_numbers':True},y_axis_config={'include_numbers':True}).move_to([0,-2,0]);curve=ax.plot(lambda w:w*w+30*(2-w)**2,x_range=[0,2],color=GOLD);return VGroup(ax,curve),ax

class WeightDecayFilm(g.prev.previous.Grokking):
 shot=1
 def construct(self):
  row=DATA['scenes'][self.shot-1];duration=row['end']-row['start'];self.body=Group()
  self.add(txt('암기는 어떻게 규칙으로 바뀔까?',0,7.25,24,DIM),Line([-3.8,6.8,0],[3.8,6.8,0],color=DIM,stroke_opacity=.25))
  caprows=[r for r in DATA['captions'] if row['start']<=r['start']<row['end']];caps=[txt(r['text'],0,-5.75,28) for r in caprows]
  for c in caps:assert c.width<=7.9 and c.get_bottom()[1]>-6.9 and c.get_top()[1]<-4.65,(self.shot,c.width,c.height)
  cap=caps[0].copy().set_z_index(51);state=[0]
  def update(m):
   i=max([j for j,r in enumerate(caprows) if r['start']-row['start']<=self.time+1e-5] or [0])
   if i!=state[0]:m.become(caps[i]).set_z_index(51);state[0]=i
  cap.add_updater(update);self.add(Rectangle(width=9,height=2.6,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-5.9,0]).set_z_index(50),cap)
  getattr(self,f's{self.shot:02}')();self.to(duration);cap.clear_updaters();bounds=[]
  for o in self.body:
   if o.width and o.height:
    b=[float(o.get_left()[0]),float(o.get_right()[0]),float(o.get_bottom()[1]),float(o.get_top()[1])];bounds.append(b);assert b[0]>=-4.25 and b[1]<=4.25 and b[2]>=-4.4 and b[3]<=6.4,(self.shot,b)
  out=Path(os.environ['GK_AUDIT']);out.mkdir(parents=True,exist_ok=True);(out/f'{self.shot:02}.json').write_text(json.dumps(dict(scene=f'{self.shot:02}',duration=self.time,body_bounds=bounds,captions=[dict(start=r['start'],end=r['end'],text=r['text'],bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]) for r,c in zip(caprows,caps)])),encoding='utf-8')
 def title(self,s,color=INK):self.put(txt(s,0,5.9,32,color))
 def clearbody(self):
  self.play(*[FadeOut(o) for o in list(self.body)],run_time=.5);self.body=Group()
 def s01(self):
  self.title('Weight Decay');n=g.prev.previous.network(0,2.7,1.65);self.put(n);self.play(Create(n),run_time=1.5)
  self.to(2);self.play(n[0].animate.set_stroke(width=.5,opacity=.15),run_time=2)
  self.put(eq(r'\theta\longrightarrow(1-\eta\lambda)\theta',-.5,38,GOLD),txt('가중치 크기 억제',0,-1.9,31,GOLD),txt('과적합 완화 · 일반화 성능 개선',0,-3.1,27,DIM))
 def s02(self):
  self.title('같은 정답, 다른 계산 방식')
  a=VGroup(*[box(str(v),-2.7+i*1.8,3.7,1.35,1.1,PURPLE,36) for i,v in enumerate([2,4,6,8])]);self.put(a,txt('개별 정답의 기억',0,4.9,30,PURPLE));self.to(2)
  common=box('× 2',0,.5,2.4,1.1,GOLD,43);self.put(common,txt('공통 계산 규칙',0,-3.2,32,GOLD))
  for i in range(4):
   x=-2.7+i*1.8;self.put(txt(str(i+1),x,2,31,BLUE),txt(str(2*(i+1)),x,-1.6,31,GREEN),arr([x,1.5,0],[0,1.1,0],GOLD),arr([0,-.1,0],[x,-1.1,0],GOLD))
  self.play(FadeIn(common),a.animate.fade(.6),run_time=1.5)
 def s03(self):
  self.title('두 연산의 상호작용');a=box('Weight Decay',0,3.5,6,1.1,PURPLE,34);b=box('Backpropagation',0,-.5,6,1.1,GOLD,33)
  self.put(a,b,eq(r'\theta\mapsto(1-\eta\lambda)\theta',2.2,35,PURPLE),eq(r'\nabla_\theta\mathcal L',-1.9,42,GOLD),arr([3,2.7,0],[3,.3,0],RED),arr([-3,.3,0],[-3,2.7,0],GOLD),txt('오차 발생 → 오차 보정',0,-3.4,30,DIM));self.play(Indicate(a),Indicate(b),run_time=1)
 def s04(self):
  self.title('Training Dataset');ax=Axes(x_range=[0,5,1],y_range=[0,10,2],x_length=6.4,y_length=6.3,tips=False,axis_config={'color':DIM,'include_numbers':True,'font_size':25}).move_to([0,.7,0]);self.put(ax,txt('입력 x',0,-3.4,27,DIM))
  for x,y in zip(X,Y):
   d=Dot(ax.c2p(x,y),color=BLUE,radius=.1);self.put(d,txt(f'({int(x)}, {int(y)})',*(ax.c2p(x,y)[:2]+[.4,.35]),24,BLUE));self.play(FadeIn(d),run_time=.4)
 def s05(self):
  self.title('두 종류의 가중치');c=circuit();self.put(c);self.play(LaggedStart(*[FadeIn(o) for o in c],lag_ratio=.02),run_time=2);self.put(eq(r'\hat y_i=wx_i+m_i',-4.05,34))
 def s06(self):
  self.title('공유 w = 0',GOLD);self.put(bars(M['initial']),eq(r'\mathbf m=(2,4,6,8)^\top',4.6,33,PURPLE),txt('개별 기억만으로 모든 정답 일치',0,-3.3,29,PURPLE));self.to(1.5);self.play(Indicate(self.body[1],color=GREEN),run_time=1)
 def s07(self):
  self.title('오차가 0이면?');self.put(box('Data Loss = 0',0,4.2,6.5,1,GREEN,37),eq(r'\nabla_\theta\mathcal L_{\rm data}=0',2.2,40),eq(r'\theta_{t+1}=\theta_t',.6,40,GOLD))
  for i,v in enumerate([0,2,4,6,8]):self.put(box(str(v),-2.8+i*1.4,-1.4,1.15,.9,GOLD if i==0 else PURPLE,31),txt('Δ = 0',-2.8+i*1.4,-2.45,21,DIM))
  self.put(txt('데이터 손실에 의한 변화가 없다',0,-3.8,28,DIM))
 def s08(self):
  self.title('10% 가중치 감쇠');b=bars(M['initial']);self.put(b,eq(r'\theta\leftarrow0.9\theta',4.6,42,GOLD));self.to(1.5);self.swap(b,bars(M['decayed']),2);self.put(txt('공유 가중치: 0 → 0',0,-3.4,28,GOLD))
 def s09(self):
  self.title('정확했던 예측에 다시 생긴 오차');b=bars(M['decayed']);self.put(b)
  for i,e in enumerate([.2,.4,.6,.8]):
   yy=2.8-i*1.4;rect=Rectangle(width=e*.65,height=.45,fill_color=RED,fill_opacity=.95,stroke_width=0).move_to([-2.7+(.9*Y[i]+e/2)*.65,yy,0]);self.put(rect,txt(f'e = {e:.1f}',1.8,yy-.57,24,RED));self.play(FadeIn(rect),run_time=.3)
  self.put(eq(r'e_i=y_i-\hat y_i',-3,34,RED),eq(r'\mathcal L=\tfrac12\sum_i e_i^2=0.6',-3.95,33,RED))
 def s10(self):
  self.title('오차에도 남아 있는 규칙성')
  self.put(eq(r'\mathbf x=(1,2,3,4)^\top',4.45,32,BLUE),eq(r'\mathbf e=(0.2,0.4,0.6,0.8)^\top',3.25,31,RED))
  ax=Axes(x_range=[0,4.5,1],y_range=[0,1,.2],x_length=6.6,y_length=3.8,tips=False,axis_config={'color':DIM,'include_numbers':True,'font_size':20}).move_to([0,-.2,0]);self.put(ax)
  line=ax.plot(lambda x:.2*x,x_range=[0,4.2],color=GOLD);self.put(line,*[Dot(ax.c2p(x,.2*x),color=RED) for x in X]);self.play(Create(line),run_time=1.4);self.put(eq(r'\mathbf e=0.2\mathbf x',-3.5,44,GOLD))
 def s11(self):
  self.title('Forward → Backward');c=circuit();self.put(c);self.play(c.animate.fade(.45),run_time=.5)
  for i in range(4):
   x=-2.7+i*1.8;a=arr([x,-2.5,0],[x,3.3,0],RED);self.put(a);self.play(GrowArrow(a),run_time=.4)
  self.put(eq(r'\mathcal L=\frac12\sum_i(wx_i+m_i-y_i)^2',-3.9,31))
 def s12(self):
  self.title('개별 기억에는 개별 기울기')
  for i in range(4):
   x=-2.7+i*1.8;self.put(box('m'+str(i+1),x,3.5,1.35,1.1,PURPLE,29),box(f'{-.2*(i+1):.1f}',x,-1.8,1.4,.9,RED,27),arr([x,-1.2,0],[x,2.8,0],PURPLE),txt('× 1',x,.6,25,DIM))
  self.put(eq(r'\frac{\partial\mathcal L}{\partial m_i}=-e_i',-3.5,41,PURPLE),txt('각 입력의 오차는 해당 기억으로',0,5,28,PURPLE))
 def s13(self):
  self.title('공유 가중치에는 기울기의 합');self.put(box('공유 w',0,4.4,3,1,GOLD,35),eq(r'\Sigma',2.65,55,GOLD),arr([0,3.15,0],[0,3.8,0],GOLD))
  for i in range(4):
   x=-2.7+i*1.8;self.put(box(f'{-.2*(i+1):.1f}',x,-2.1,1.4,.9,RED,27),txt('× '+str(i+1),x,-.7,25,BLUE),box(f'{-.2*(i+1)**2:.1f}',x,.8,1.4,.8,GOLD,26),arr([x,1.3,0],[0,2.3,0],GOLD));self.play(Indicate(self.body[-2],color=GOLD),run_time=.3)
  self.put(eq(r'-0.2-0.8-1.8-3.2=-6',-3.65,31,GOLD))
 def s14(self):
  self.title('기울기의 합산 = 벡터 내적')
  self.put(eq(r'-\mathbf e',4.5,37,RED,x=-2.3),eq(r'\mathbf x',4.5,37,BLUE,x=0),txt('성분별 곱',2.4,4.5,25,GOLD))
  for i in range(4):
   y=3.25-i*1.25;self.put(eq(f'{-.2*(i+1):.1f}',y,34,RED,x=-2.3),eq(str(i+1),y,34,BLUE,x=0),eq(f'{-.2*(i+1)**2:.1f}',y,34,GOLD,x=2.4),txt('×',-1.2,y,27,DIM))
  self.put(eq(r'\frac{\partial\mathcal L}{\partial w}=-\langle\mathbf e,\mathbf x\rangle=-6',-3.1,38,GOLD))
 def s15(self):
  self.title('규칙성이 기울기를 보강한다');o=np.array([-2.7,.7,0]);a=Arrow(o,o+[5.1,3.3,0],buff=0,color=BLUE,stroke_width=5);b=Arrow(o,o+[1.02,.66,0],buff=0,color=RED,stroke_width=5)
  self.put(a,b,txt('x',2.8,4.3,30,BLUE),eq(r'\mathbf e=0.2\mathbf x',-.3,36,RED),txt('4차원 벡터의 방향 관계를 나타낸 개념도',0,-1.3,20,DIM),eq(r'\langle\mathbf e,\mathbf x\rangle=0.2\|\mathbf x\|^2=6',-2.3,34,GOLD));self.play(GrowArrow(a),GrowArrow(b),run_time=1.2);self.to(4)
  self.put(box('w: 0 → 0.18',0,-3.55,5.8,1,GOLD,35));self.play(Indicate(b,color=GOLD),run_time=.8)
 def s16(self):
  self.title('두 계산 방식의 가중치 비용')
  self.put(txt('개별 기억',0,4.6,32,PURPLE),eq(r'2^2+4^2+6^2+8^2=120',3.4,36,PURPLE),txt('공통 규칙',0,1,32,GOLD),eq(r'2^2=4',-.1,44,GOLD))
  for y,width,col in [(2.1,6.6,PURPLE),(-1.4,6.6/30,GOLD)]:self.put(Rectangle(width=width,height=.5,fill_color=col,fill_opacity=.9,stroke_width=0).move_to([-3.3+width/2,y,0]))
  self.put(txt('동일한 정답 · 두 방식 모두 학습 오차 0',0,-3.3,26,GREEN))
 def s17(self):
  self.title('같은 정답을 만드는 여러 가중치');self.put(eq(r'm_i=(2-w)x_i',4.65,36,PURPLE));b=bars(M['initial'],y=3.2,dy=.85,height=.36);self.put(b)
  track=ValueTracker(0);b.add_updater(lambda o:o.become(bars(np.r_[track.get_value(),(2-track.get_value())*X],y=3.2,dy=.85,height=.36)))
  gr,ax=biasgraph();self.put(gr,eq(r'\|\theta\|^2=w^2+30(2-w)^2',-.55,32,GOLD));dot=Dot(ax.c2p(0,120),color=PURPLE);dot.add_updater(lambda o:o.move_to(ax.c2p(track.get_value(),track.get_value()**2+30*(2-track.get_value())**2)));self.put(dot)
  self.play(track.animate.set_value(60/31),run_time=4,rate_func=linear);b.clear_updaters();dot.clear_updaters();self.put(txt('최소 노름: w ≈ 1.94 (기억 성분은 조금 남음)',0,-4,23,GREEN))
 def s18(self):
  self.title('감쇠 + 오차 보정의 반복');self.put(eq(r'\theta_{t+1}=0.997\theta_t-0.03\nabla\mathcal L(\theta_t)',4.65,30,GOLD),txt('η = 0.03 · λ = 0.1 · 실제 계산',0,3.7,23,DIM))
  for j,step in enumerate([0,300,2000]):
   yy=2.7-j*2.1;self.put(bars(H[step],y=yy,dy=.4,height=.24,values=False),txt(f'Step {step}   w = {H[step,0]:.3f}',0,yy+.55,24,GOLD));self.play(FadeIn(self.body[-2]),run_time=.7)
  self.put(txt('공통 계산 증가 · 개별 기억 감소',0,-4,27,GOLD))
 def s19(self):
  self.title('외부의 예측 · 내부의 계산');self.put(txt('출력은 거의 일정',0,4.8,29,GREEN))
  for i in range(4):self.put(Line([-2.8,3.9-i*.55,0],[2.9,3.9-i*.55,0],color=GREEN),txt('≈'+str(2*(i+1)),-3.5,3.9-i*.55,22,GREEN))
  ax=Axes(x_range=[0,2000,1000],y_range=[0,1,.5],x_length=6.5,y_length=3.7,tips=False,axis_config={'color':DIM,'include_ticks':False}).move_to([0,-.4,0]);self.put(ax)
  for col,values in [(GOLD,H[:,0]/2),(PURPLE,H[:,1]/2)]:
   curve=VMobject(color=col).set_points_as_corners([ax.c2p(i,float(values[i])) for i in range(0,2001,10)]);self.put(curve);self.play(Create(curve),run_time=1.3)
  self.put(txt('공통 계산',2.5,1.8,25,GOLD),txt('개별 기억',2.5,-2.5,25,PURPLE),txt('같은 예측을 만드는 내부 구성은 변화',0,-3.9,27))
 def s20(self):
  self.title('학습하지 않은 입력 5');self.put(box('5',0,4.3,1.7,1.2,BLUE,46),box('개별 기억\n기본값 0',-2,1.6,3.4,1.3,PURPLE,27),box('공통 계산\n× 1.925',2,1.6,3.4,1.3,GOLD,27),arr([0,3.6,0],[-2,2.4,0]),arr([0,3.6,0],[2,2.4,0]),box('≈ 9.62',0,-.7,4,1.2,GREEN,43),txt('정답 = 10',0,-2.1,29,DIM),eq(r'\hat y(x)\approx2x',-3.5,43,GOLD))
 def s21(self):
  self.title('Modular Addition · Grokking');self.put(txt('Nanda et al. · ICLR 2023',0,4.95,25,DIM))
  tab=g.prev.previous.table('split',x=-1.9,y=3.3,step=.20);net=g.prev.previous.network(1.8,2.9,.65);self.put(tab,net);self.play(FadeIn(tab),Create(net),run_time=1)
  for j,x in enumerate([-2.5,0,2.5]):
   c=g.prev.unit(x,-.2,.75,(2+j*3,),(GOLD,),False);m=g.prev.embedding(x,1.3,.12);m.fade(j*.4);self.put(c,m,txt(['암기','회로 형성','정리'][j],x,-1.45,23,DIM));self.play(FadeIn(c),run_time=.6)
  graph,ax=g.prev.previous.graph(1,x=0,y=-2.75,w=6.2,h=1.1);graph.remove(graph[1],graph[2],graph[3],graph[4],graph[5],graph[6]);self.put(txt('학습 정확도',-1.8,-1.95,18,BLUE),txt('테스트 정확도',1.6,-1.95,18,GREEN),graph,txt('연구 설명용 개념도 · 연산표는 mod 12',0,-4.1,20,DIM))
 def s22(self):
  self.title('가중치 크기 ≠ 수학적 복잡성')
  for j,(a,b,n) in enumerate([(1,1,'2'),(10,.1,'100.01')]):
   y=3.5-j*3.5;self.put(eq(r'x\ \longrightarrow\ \times '+str(a)+r'\ \longrightarrow\ \times '+str(b)+r'\ \longrightarrow x',y,30),eq(r'\|\theta\|^2='+n,y-1.2,38,GOLD));self.play(FadeIn(self.body[-1]),run_time=.6)
  self.put(txt('같은 함수, 서로 다른 가중치 크기',0,-3.6,29,GREEN))
 def s23(self):
  self.title('계산 구조에 작용하는 선택 압력');self.put(box('Weight Decay',0,4.6,6.8,1,PURPLE,33),box('규칙성이 남아 있는 오차\ne = 0.2x',0,2.6,6.8,1.25,RED,29),box('역전파를 통한 기울기의 합산',0,.5,6.8,1,GOLD,29),arr([0,3.9,0],[0,3.35,0]),arr([0,1.85,0],[0,1.1,0]));b=bars(H[0],y=-.8,dy=.55,height=.28,values=False);self.put(b);self.to(5);self.swap(b,bars(H[-1],y=-.8,dy=.55,height=.28,values=False),2);self.put(eq(r'\boxed{\hat y\approx2x}',-3.65,45,GOLD));self.to(11)

class Shot01(WeightDecayFilm):shot=1

class Shot02(WeightDecayFilm):shot=2

class Shot03(WeightDecayFilm):shot=3

class Shot04(WeightDecayFilm):shot=4

class Shot05(WeightDecayFilm):shot=5

class Shot06(WeightDecayFilm):shot=6

class Shot07(WeightDecayFilm):shot=7

class Shot08(WeightDecayFilm):shot=8

class Shot09(WeightDecayFilm):shot=9

class Shot10(WeightDecayFilm):shot=10

class Shot11(WeightDecayFilm):shot=11

class Shot12(WeightDecayFilm):shot=12

class Shot13(WeightDecayFilm):shot=13

class Shot14(WeightDecayFilm):shot=14

class Shot15(WeightDecayFilm):shot=15

class Shot16(WeightDecayFilm):shot=16

class Shot17(WeightDecayFilm):shot=17

class Shot18(WeightDecayFilm):shot=18

class Shot19(WeightDecayFilm):shot=19

class Shot20(WeightDecayFilm):shot=20

class Shot21(WeightDecayFilm):shot=21

class Shot22(WeightDecayFilm):shot=22

class Shot23(WeightDecayFilm):shot=23
