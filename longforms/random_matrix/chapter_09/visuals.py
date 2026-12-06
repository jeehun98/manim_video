"""Two routes to the same spectral statistic: matrix operations and moments."""
from pathlib import Path
import importlib.util,json,textwrap
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rm_common',R.parent/'chapter_00'/'visuals.py');common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
tx,eq,heat,arrow=common.tx,common.eq,common.heat,common.arrow
BG,BLUE,ORANGE,GOLD,INK,MUTED=common.BG,common.BLUE,common.ORANGE,common.GOLD,common.INK,common.MUTED
FW=128/9;config.frame_width=FW;config.frame_height=8;config.background_color=BG
D=np.load(R/'experiments.npz')
GREEN='#42b888';PURPLE='#a48cde'





def idx(theta):return int(round(theta*10))
def theory(theta):return 2 if theta<=1 else theta+1/theta
def squared(theta):return 0 if theta<=1 else 1-1/theta**2
def cells(n=3,x=0,y=.5,size=2.4,label='1',c=GOLD):
 g=VGroup();st=size/n
 for i in range(n):
  for j in range(n):
   p=[x+(j-(n-1)/2)*st,y+((n-1)/2-i)*st,0];g.add(VGroup(Square(st*.95,color=c,stroke_width=.8,fill_color=c,fill_opacity=.15).move_to(p),eq(label,*p[:2],size=30,c=c,w=st*.8)))
 return g
def semi(x,y,w=5.6,h=1.65):
 pts=[[x+v*w/4,y+np.sqrt(max(0,4-v*v))/2*h,0] for v in np.linspace(-2,2,111)]
 return VGroup(Polygon(*[np.array(p) for p in pts],stroke_width=0,fill_color=BLUE,fill_opacity=.14),VMobject(color=BLUE,stroke_width=2.5).set_points_as_corners(pts),Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
def specplot(theta,x=1.5,y=-.1,w=8.4,h=1.9,labels=True):
 k=idx(theta);vals=D['spectra'][k];g=VGroup();edges=D['bins'];left=-2.5;right=4.5
 def xx(v):return x+(v-(left+right)/2)/(right-left)*w
 density=np.histogram(vals[:-1],bins=edges)[0]/(1000*.2)
 for j,v in enumerate(density):
  hh=max(.001,float(v)/.4*h);g.add(Rectangle(width=w/35,height=hh,stroke_width=0,fill_color=BLUE,fill_opacity=.5 if v else 0).move_to([xx((edges[j]+edges[j+1])/2),y+hh/2,0]))
 g.add(VMobject(color=BLUE,stroke_width=2).set_points_as_corners([[xx(v),y+np.sqrt(max(0,4-v*v))/(2*np.pi)/.4*h,0] for v in np.linspace(-2,2,111)]),Line([xx(left),y,0],[xx(right),y,0],color=MUTED,stroke_width=1),DashedLine([xx(2),y-.85,0],[xx(2),y+h+.1,0],color=MUTED,stroke_width=1.1))
 g.add(*[Dot([xx(float(v)),y-.65,0],radius=.014,color=BLUE,fill_opacity=.45) for v in vals[:-1]],Dot([xx(float(vals[-1])),y-.65,0],radius=.065,color=GOLD))
 if labels:
  for v in [-2,0,2,4]:g.add(tx(str(v),xx(v),y-.98,18,MUTED,w=.5))
  g.add(eq(r'\lambda_{\max}='+f'{vals[-1]:.3f}',xx(float(vals[-1]))-.2,y-.2,24,GOLD,w=3))
 return g
def slider(theta,y=-2.1):
 g=VGroup(Line([-4.8,y,0],[4.8,y,0],color=MUTED,stroke_width=2),Dot([-4.8+theta/4*9.6,y,0],radius=.07,color=GOLD))
 for t in [0,1,2,3,4]:g.add(tx(str(t),-4.8+t/4*9.6,y-.28,18,GOLD if t==1 else MUTED,w=.5))
 g.add(tx(f'정보 강도 θ = {theta:.1f}',0,2.85,29,GOLD));return g
def experiment(theta):
 return VGroup(heat((D['w']+theta/1000)*np.sqrt(1000),x=-4.7,y=.55,size=2.2),tx('Mθ 부분 · 색상 단위 1/√n',-4.7,-1.05,20,MUTED,w=3.8),specplot(theta),slider(theta))
def direction(theta,x=1,y=-.6,length=2.5):
 k=idx(theta);alpha=np.sqrt(D['overlap'][k]);g=VGroup()
 g.add(Arrow([x,y,0],[x+length,y,0],buff=0,color=GOLD,stroke_width=4),Arrow([x,y,0],[x+alpha*length,y+np.sqrt(max(0,1-alpha*alpha))*length,0],buff=0,color=BLUE,stroke_width=4),eq('u',x+length+.25,y,27,GOLD,w=.5),eq('v_1',x+alpha*length+.3,y+np.sqrt(max(0,1-alpha*alpha))*length,27,BLUE,w=.8))
 g.add(tx(f'제곱 내적 {D["overlap"][k]*100:.1f}%',4.8,1.4,26,BLUE,w=3.3),tx(f'각도 {D["angle"][k]:.1f}°',4.8,.5,26,MUTED,w=3))
 return g
def barvector(vals,x,y,c=BLUE,w=3.3,h=.28):
 g=VGroup(Line([x-w/2-.1,y,0],[x+w/2+.1,y,0],color=MUTED,stroke_width=1));st=w/len(vals)
 for i,v in enumerate(vals):
  hh=abs(float(v))*h;g.add(Rectangle(width=st*.75,height=max(.001,hh),stroke_width=0,fill_color=c if v>=0 else ORANGE,fill_opacity=.8).move_to([x+(i-(len(vals)-1)/2)*st,y+np.sign(v)*hh/2,0]))
 return g
class Chapter(MovingCameraScene):
 index=1
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1];self.target_duration=self.rec['duration_seconds'];self.audit=[]
  getattr(self,f'shot{self.index}')()
  if self.time<self.target_duration-1e-6:
   frames=round((self.target_duration-self.time)*float(config.frame_rate));self.wait((frames+1e-5)/float(config.frame_rate))
  assert abs(self.time-self.target_duration)<1/30+1e-6,(self.time,self.target_duration)
  (R/self.rec['directory']/'layout_audit.json').write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def cam(self,x=0,y=0,w=FW):return self.camera.frame.animate.set(width=w).move_to([x,y,0])
 def ui(self):
  line=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines'][self.index-1]
  cap=VGroup(*[tx(s,size=25,w=12.3) for s in textwrap.wrap(line['text'],width=54,break_long_words=False,break_on_hyphens=False)]).arrange(DOWN,buff=.1).move_to([0,-3.35,0])
  self.audit.append(dict(left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 09  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('구조의 삽입과 정보 검출',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  self.fixed_ui=base.set_z_index(100);self.add(self.fixed_ui)
 def shot1(self):
  self.ui();self.add(cells(x=-3.5),eq(r'\div n',0,.5,42,GOLD));self.play(FadeIn(cells(x=3.5,label=r'\frac13')),run_time=.9)
  self.add(eq(r'P=\frac1n\mathbf1\mathbf1^\top',0,-1.7,43,GOLD),tx('3×3 예시: 모든 원소가 1/3',0,-2.6,25,MUTED))
 def shot2(self):
  self.ui();self.add(eq(r'\frac13\begin{pmatrix}1&1&1\\1&1&1\\1&1&1\end{pmatrix}\!\begin{pmatrix}1\\4\\-2\end{pmatrix}=\begin{pmatrix}1\\1\\1\end{pmatrix}',0,1.8,39,w=12))
  a=barvector([1,4,-2],-3.3,-.6,w=4,h=.28);b=barvector([1,1,1],3.3,-.6,GOLD,w=4,h=.28);self.add(a,tx('입력 x = (1, 4, −2)',-3.3,-1.65,26,BLUE,w=6),tx('평균을 모든 위치에 배치',3.3,-1.65,26,GOLD,w=6))
  self.play(FadeIn(b),Create(arrow([-.8,-.2,0],[.8,-.2,0])),run_time=.9)
  self.add(eq(r'Px=\overline x\,\mathbf1,\qquad\overline x=\frac{1+4-2}3=1',0,-2.5,31,GOLD))
 def shot3(self):
  self.ui();origin=np.array([-3.,.25,0]);u=np.array([1,1,0])/np.sqrt(2);pts=[np.array([a,b,0]) for a,b in [(-1.6,.5),(.4,1.7),(1.6,-.8),(-.8,-1.4),(1.5,1.1),(-1.7,-.3)]]
  self.add(Line(origin-2.7*u,origin+2.7*u,color=GOLD,stroke_width=2.5));dots=VGroup(*[Dot(origin+p,radius=.055,color=BLUE) for p in pts]);self.add(dots)
  self.play(*[dot.animate.move_to(origin+np.dot(p,u)*u) for dot,p in zip(dots,pts)],run_time=1.5)
  self.add(eq(r'u=\frac1{\sqrt n}\mathbf1,\quad P=uu^\top',3.2,2,35,GOLD,w=6),eq(r'Pu=u\quad(\lambda=1)',3.2,.7,35,GOLD,w=6),eq(r'Pz=0\quad(z\perp u)',3.2,-.5,35,BLUE,w=6),tx('남는 방향 하나 · 나머지 고유값은 0',0,-2.15,28,MUTED),tx('왼쪽: n=2 투영의 기하학적 예시',0,-2.65,20,MUTED))
 def shot4(self):
  self.ui();self.add(heat(D['w']*np.sqrt(1000),x=-3.6,y=.9,size=2.2),cells(n=4,x=3.6,y=.9,size=2.2,label=r'\theta/n'),eq('+',0,.9,52),tx('무작위성 W',-3.6,-.7,27,BLUE),tx('방향 정보 θP',3.6,-.7,27,GOLD))
  self.play(FadeIn(eq(r'M_\theta=W+\theta P=W+\theta uu^\top',0,2.75,39,GOLD)),run_time=.8)
  self.add(eq(r'(M_\theta)_{ij}=W_{ij}+\frac\theta n',0,-1.85,39),tx('같은 W를 유지 · θ는 삽입하는 정보의 강도',0,-2.6,25,MUTED))
 def shot5(self):
  self.ui();panel=experiment(0);self.add(panel);self.play(Transform(panel,experiment(.5)),run_time=1.5);self.add(tx('약한 구조는 존재하지만 전체 스펙트럼은 유사',0,-2.65,20,MUTED))
 def shot6(self):
  self.ui();panel=experiment(.5);self.add(panel)
  for t in [1,1.5,2,3]:self.play(Transform(panel,experiment(t)),run_time=1)
  self.add(tx('n = 1,000 · 실제 스펙트럼 / 점선: 극한 경계 2',0,-2.65,20,MUTED))
 def shot7(self):
  self.ui();ax=Axes(x_range=[0,4,1],y_range=[1.8,4.5,.5],x_length=7,y_length=3.5,axis_config=dict(include_tip=False,color=MUTED,stroke_width=1)).move_to([-2.4,.35,0]);self.add(ax)
  curve=VMobject(color=GOLD,stroke_width=3).set_points_as_corners([ax.c2p(t,theory(t)) for t in np.linspace(0,4,161)]);self.play(Create(curve),run_time=1)
  self.add(*[Dot(ax.c2p(float(t),float(D['spectra'][k,-1])),radius=.035,color=BLUE) for k,t in enumerate(D['theta']) if k%5==0],DashedLine(ax.c2p(1,1.8),ax.c2p(1,4.5),color=GOLD,stroke_width=1.5))
  for t in [0,1,2,3,4]:self.add(tx(str(t),*(ax.c2p(t,1.8)[:2]+[0,-.25]),size=18,c=MUTED,w=.5))
  for v in [2,3,4]:self.add(tx(str(v),*(ax.c2p(0,v)[:2]+[-.3,0]),size=18,c=MUTED,w=.5))
  self.add(eq(r'\lambda_{\max}\to\begin{cases}2,&0\leq\theta\leq1\\\theta+\theta^{-1},&\theta>1\end{cases}',3.9,1.1,32,GOLD,w=5),tx('파랑: 실제 n1000 / 골드: 점근 극한',3.9,-.5,24,MUTED,w=4.8),tx('정보 강도 θ',-2.4,-2.2,26),tx('유한 n에서는 경계와 고유값에 변동이 존재한다',0,-2.7,22,MUTED))
 def shot8(self):
  self.ui();g=direction(.5,x=-1,y=-.7,length=2.9);self.add(g,tx('고차원 두 방향의 각도를 보존한 2차원 표현',0,2.85,24,MUTED))
  theta=tx('θ = 0.5',-4.6,1.2,32,GOLD,w=3);self.add(theta)
  for t in [1,1.5,2,3]:self.play(Transform(g,direction(t,x=-1,y=-.7,length=2.9)),Transform(theta,tx(f'θ = {t:.1f}',-4.6,1.2,32,GOLD,w=3)),run_time=.8)
  self.add(eq(r'|u^\top v_1|^2',4.8,-.7,33,BLUE,w=3),tx('고유벡터의 부호를 정렬 · 수직 방향 자체의 궤적을 뜻하지 않음',0,-2.6,21,MUTED))
 def shot9(self):
  self.ui();self.add(specplot(3,x=-3.4,y=.8,w=5.8,h=1.5),tx('고유값: 구조가 있다는 단서',-3.4,2.85,26,GOLD,w=6),direction(3,x=.5,y=.2,length=2.15),tx('고유벡터: 구조의 방향 추정',3.5,2.85,26,BLUE,w=6))
  self.add(barvector(D['u'][:24],-3.4,-1.6,GOLD,w=5,h=8),barvector(D['vectors'][30,:24],3.4,-1.6,BLUE,w=5,h=8),tx('u의 첫 24성분',-3.4,-2.2,23,GOLD,w=5),tx('v₁의 첫 24성분',3.4,-2.2,23,BLUE,w=5),tx('두 성분 그래프는 같은 세로축 · θ = 3',0,-2.7,20,MUTED))
 def shot10(self):
  self.ui();panel=experiment(3);self.add(panel)
  for t in [2,1.5,1,.7]:self.play(Transform(panel,experiment(t)),run_time=.85)
  self.add(tx('θ = 0.7 > 0: 정보는 존재 · 최고 고유쌍만으로는 검출이 어려움',0,-2.65,20,GOLD))
 def shot11(self):
  self.ui();self.add(semi(-3.5,.9,4.7,1.35),tx('검출 기준',-3.5,2.85,29,BLUE),tx('무작위성이 만드는 스펙트럼의 경계',-3.5,.1,24,MUTED,w=6),tx('검출 조건',3.5,2.85,29,GOLD))
  ax=Axes(x_range=[0,3.5,1],y_range=[1.8,4,.5],x_length=4.5,y_length=2.3,axis_config=dict(include_tip=False,color=MUTED,stroke_width=1)).move_to([3.5,1.25,0]);self.add(ax,VMobject(color=GOLD,stroke_width=2.5).set_points_as_corners([ax.c2p(t,theory(t)) for t in np.linspace(0,3.5,121)]),DashedLine(ax.c2p(1,1.8),ax.c2p(1,4),color=GOLD,stroke_width=1),tx('이 모형의 점근적 임계 강도 θ = 1',3.5,-.2,23,MUTED,w=6))
  self.play(FadeIn(tx('무작위성의 이해에서 정보의 발견 조건으로',0,-1.45,31,GOLD)),run_time=.8)
  self.add(tx('양의 rank-one 정보 · 정규화된 위그너 모형 · 최고 고유값·고유벡터 분석',0,-2.55,21,MUTED))
