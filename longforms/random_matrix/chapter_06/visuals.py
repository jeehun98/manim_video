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


KINDS=['normal','uniform','rademacher'];NAMES=['정규분포','균등분포','이산분포'];COLORS=[BLUE,GREEN,PURPLE];XS=[-4.5,0,4.5]
def law(kind,x,y,w=2.9,h=1.15,c=None):
 c=c or COLORS[KINDS.index(kind)];g=VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
 if kind=='normal':
  g.add(VMobject(color=c,stroke_width=2.6).set_points_as_corners([[x+v/3*w/2,y+np.exp(-v*v/2)*h,0] for v in np.linspace(-3,3,91)]))
 elif kind=='uniform':
  g.add(Polygon([x-w*.35,y,0],[x-w*.35,y+h,0],[x+w*.35,y+h,0],[x+w*.35,y,0],stroke_color=c,stroke_width=2,fill_color=c,fill_opacity=.12))
 else:
  for s in [-1,1]:g.add(Line([x+s*w*.27,y,0],[x+s*w*.27,y+h,0],color=c,stroke_width=2.5),Dot([x+s*w*.27,y+h,0],radius=.055,color=c))
 return g
def laws(y=1.1):return VGroup(*[law(k,x,y) for k,x in zip(KINDS,XS)])
def mapmat(kind,n=100,x=0,y=.2,size=2.6):
 a=D[f'a_{kind}_{n}'];g=VGroup();step=size/len(a)
 for i in range(len(a)):
  for j in range(len(a)):
   v=float(a[i,j]);c=BLUE if v>=0 else ORANGE;opacity=float(min(abs(v)/3,1))
   color=interpolate_color(ManimColor(BG),ManimColor(c),opacity)
   g.add(Square(step*.96,stroke_width=0,fill_color=color,fill_opacity=1).move_to([x+(j-4.5)*step,y+(4.5-i)*step,0]))
 return g
def spectrum(kind,n,x,y,w=3.8,h=2.35):
 edges=D['bins'];vals=D[f'e_{kind}_{n}'];density=np.histogram(vals,bins=edges)[0]/(n*.2);c=COLORS[KINDS.index(kind)];g=VGroup()
 for i,v in enumerate(density):
  hh=max(.001,float(v)/.45*h);g.add(Rectangle(width=w/25,height=hh,stroke_color=BG,stroke_width=.4,fill_color=c,fill_opacity=.65 if v else 0,stroke_opacity=1 if v else 0).move_to([x+(i-12)*w/25,y+hh/2,0]))
 g.add(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
 for v in [-2,0,2]:g.add(tx(str(v),x+v/5*w,y-.28,18,MUTED,w=.6))
 pts=[[x+v/5*w,y+np.sqrt(max(0,4-v*v))/(2*np.pi)/.45*h,0] for v in np.linspace(-2,2,121)]
 g.add(VMobject(color=GOLD,stroke_width=2.5).set_points_as_corners(pts))
 return g
def semi(x,y,w=4.5,h=1.7):
 pts=[[x+v*w/4,y+np.sqrt(max(0,4-v*v))/2*h,0] for v in np.linspace(-2,2,121)]
 return VGroup(Polygon(*[np.array(p) for p in pts],stroke_width=0,fill_color=BLUE,fill_opacity=.15),VMobject(color=GOLD,stroke_width=2.5).set_points_as_corners(pts),Line([x-w/2-.15,y,0],[x+w/2+.15,y,0],color=MUTED,stroke_width=1))
def pathgraph(x,y,w=3.2,repeat=False):
 pts=[np.array([x-w/2,y,0]),np.array([x,y,0]),np.array([x+w/2,y,0])];g=VGroup()
 if repeat:pts=[np.array([x-w/2,y,0]),np.array([x+w/2,y,0])]
 for i in range(len(pts)-1):g.add(Line(pts[i],pts[i+1],color=BLUE if i==0 else GREEN,stroke_width=3.5))
 for i,p in enumerate(pts):g.add(Circle(.23,color=MUTED,stroke_width=1.2,fill_color=BG,fill_opacity=1).move_to(p),tx(str(i+1),*p[:2],size=22,w=.4))
 if repeat:g.add(eq(r'X^4',x,y+.55,31,BLUE))
 else:g.add(eq(r'X^2',x-w/4,y+.55,29,BLUE),eq(r'Y^2',x+w/4,y+.55,29,GREEN))
 return g
def clt_hist(kind,m,x,y,w=3.7,h=2.4):
 vals=D[f'clt_{kind}_{m}'];c=COLORS[KINDS.index(kind)];g=VGroup()
 if kind=='rademacher':
  # Lattice mass divided by lattice spacing, at the actual support points.
  support=(-m+2*np.arange(m+1))/np.sqrt(m);spacing=2/np.sqrt(m)
  for v in support:
   if abs(v)>3.7:continue
   mass=np.mean(np.isclose(vals,v,atol=1e-8));hh=mass/spacing/.5*h
   g.add(Line([x+v/7.4*w,y,0],[x+v/7.4*w,y+hh,0],color=c,stroke_width=2),Dot([x+v/7.4*w,y+hh,0],radius=.035,color=c))
 else:
  edges=np.linspace(-3.7,3.7,38);density=np.histogram(vals,bins=edges)[0]/(len(vals)*.2)
  for i,v in enumerate(density):
   hh=max(.001,v/.5*h);g.add(Rectangle(width=w/37,height=hh,stroke_width=0,fill_color=c,fill_opacity=.5).move_to([x+(i-18)*w/37,y+hh/2,0]))
 g.add(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
 curve=VMobject(color=GOLD,stroke_width=2).set_points_as_corners([[x+v/7.4*w,y+np.exp(-v*v/2)/np.sqrt(2*np.pi)/.5*h,0] for v in np.linspace(-3.7,3.7,111)]);g.add(curve)
 for v in [-3,0,3]:g.add(tx(str(v),x+v/7.4*w,y-.25,17,MUTED,w=.5))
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
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 06  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('서로 다른 난수, 같은 극한',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  self.fixed_ui=base.set_z_index(100);self.add(self.fixed_ui)
 def shot1(self):
  self.ui();self.add(law('normal',-4.5,.4),tx('정규분포',-4.5,-.25,28,BLUE),eq(r'N(0,1)',-4.5,-1.2,34,BLUE))
  for kind,x,name,c,s in zip(KINDS[1:],XS[1:],NAMES[1:],COLORS[1:],[r'U(-\sqrt3,\sqrt3)',r'P(X=-1)=P(X=1)=\tfrac12']):
   self.play(Create(law(kind,x,.4)),FadeIn(tx(name,x,-.25,28,c)),FadeIn(eq(s,x,-1.2,29,c,w=4)),run_time=1.2)
  self.add(tx('확률밀도',-4.5,2.1,22,MUTED),tx('확률밀도',0,2.1,22,MUTED),tx('확률질량 · 각각 1/2',4.5,2.1,22,MUTED),tx('입력 난수의 분포만 변경',0,-2.25,28,GOLD))
 def shot2(self):
  self.ui();self.add(eq(r'\mathbb E[X]=0,\qquad\operatorname{Var}(X)=1',0,2.5,38,GOLD))
  for kind,x,c,name in zip(KINDS,XS,COLORS,NAMES):
   self.add(law(kind,x,.9,w=2.1,h=.65),tx(name,x,2,24,c))
   self.play(FadeIn(mapmat(kind,x=x,y=-.8,size=2.1)),Create(arrow([x,.65,0],[x,.3,0],c)),run_time=.6)
  self.add(tx('상삼각·대각은 독립 추출, 대칭 위치에는 같은 값',0,-2.35,24,MUTED))
 def shot3(self):
  self.ui();mats=VGroup(*[mapmat(k,x=x,y=.75,size=3.1) for k,x in zip(KINDS,XS)]);self.add(mats)
  for kind,x,c,name,note in zip(KINDS,XS,COLORS,NAMES,['0 주변이 많음','일정한 범위','오직 −1과 +1']):self.add(tx(name,x,2.75,26,c),tx(note,x,-1.15,24,MUTED))
  scale=VGroup()
  for j,v in enumerate(np.linspace(-3,3,101)):
   c=BLUE if v>=0 else ORANGE;color=interpolate_color(ManimColor(BG),ManimColor(c),min(abs(v)/3,1))
   scale.add(Rectangle(width=.09,height=.22,stroke_width=0,fill_color=color,fill_opacity=1).move_to([-4.5+j*.09,-2,0]))
  self.play(FadeIn(scale),run_time=.7)
  for v in [-3,0,3]:self.add(tx(str(v),v*1.5,-2.38,19,MUTED,w=.7))
  self.add(tx('동일 값 → 동일 색 · 실제 대칭행렬의 10×10 부분',0,-2.7,19,MUTED))
 def shot4(self):
  self.ui();self.add(eq(r'W=\frac A{\sqrt n}',0,2.65,36,GOLD))
  plots=VGroup(*[spectrum(k,100,x,-.8) for k,x in zip(KINDS,XS)]);self.add(plots)
  for x,name,c in zip(XS,NAMES,COLORS):self.add(tx(name,x,2,25,c))
  counter=tx('n = 100',0,-1.5,31);self.add(counter)
  for n in [500,1000]:
   self.play(Transform(plots,VGroup(*[spectrum(k,n,x,-.8) for k,x in zip(KINDS,XS)])),Transform(counter,tx(f'n = {n:,}',0,-1.5,31)),run_time=1.65)
  self.play(FadeIn(eq(r'\rho_{\mathrm{sc}}(x)=\frac{\sqrt{4-x^2}}{2\pi}\,\mathbf1_{[-2,2]}(x)',0,-2.2,27,GOLD)),run_time=.8)
  self.add(tx('실제 고유값 · 공통 구간 폭 0.2 · 골드: 이론밀도',0,-2.7,17,MUTED))
 def shot5(self):
  self.ui();self.add(mapmat('normal',x=-4,y=.6,size=2.7),arrow([-2.2,.6,0],[-.5,.6,0]),pathgraph(2.8,.6,w=4.7),eq(r'\mathbb E[X^2Y^2]',2.8,-.7,37,GOLD))
  self.play(FadeIn(eq(r'\mathbb E[m_4(W)]=\frac1{n^3}\sum_{i,j,k,l}\mathbb E[a_{ij}a_{jk}a_{kl}a_{li}]',0,-2.05,34)),run_time=1)
 def shot6(self):
  self.ui()
  for kind,x,c,name,m4 in zip(KINDS,XS,COLORS,NAMES,['3',r'\frac95=1.8','1']):
   self.add(law(kind,x,.8,w=2.5,h=1),tx(name,x,2.4,26,c),eq(r'\mathbb E[X^4]',x,-.05,31,c))
   self.play(FadeIn(eq(m4,x,-1.2,48,c)),run_time=.65)
  self.add(eq(r'\mathbb E[X^2]=1\quad\text{in all three models}',0,-2.35,28,GOLD))
 def shot7(self):
  self.ui();self.add(pathgraph(-3.7,1.5,w=3.2,repeat=True),pathgraph(-3.7,-.7,w=3.2),tx('한 연결을 네 번',-3.7,2.65,24,BLUE),tx('두 연결을 두 번씩',-3.7,.35,24,GOLD))
  self.add(eq(r'\frac{n(n-1)}{n^3}\mathbb E[X^4]',.6,1.8,29,BLUE,w=4),eq(r'\frac{n(n-1)(n-2)}{n^3}\mathbb E[X^2]\mathbb E[Y^2]',.6,-.5,27,GOLD,w=4.6))
  def vals(n):
   g=VGroup(tx(f'n = {n:,}',4.9,2.65,25,w=2.7))
   for j,(name,c,v) in enumerate(zip(['정규','균등','이산'],COLORS,[3,1.8,1])):
    g.add(tx(name,3.7,1.75-j*.45,20,c,w=1),tx(f'{v*(n-1)/n**2:.3f}',5.3,1.75-j*.45,24,c,w=1.5),tx(name,3.7,-.55-j*.45,20,c,w=1),tx(f'{(n-1)*(n-2)/n**2:.3f}',5.3,-.55-j*.45,24,GOLD,w=1.5))
   return g
  v=vals(5);self.add(v)
  for n in [100,1000]:self.play(Transform(v,vals(n)),run_time=1.3)
  self.play(FadeIn(eq(r'\longrightarrow 0',.6,.7,31,BLUE)),FadeIn(eq(r'\longrightarrow 1',.6,-1.65,31,GOLD)),run_time=.8)
  self.add(tx('각 경로 구조 하나의 기여 · 전체 네 번째 모멘트와 구분',0,-2.55,21,MUTED))
 def shot8(self):
  self.ui()
  for kind,x,name,c in zip(KINDS,XS,NAMES,COLORS):
   self.add(tx(name,x,2.55,26,c),pathgraph(x,1.15,w=2.7))
   self.play(FadeIn(eq(r'1\times1=1',x,-.2,39,GOLD)),run_time=.5)
  self.play(FadeIn(eq(r'\mathbb E[X^2Y^2]=\mathbb E[X^2]\mathbb E[Y^2]=1',0,-1.55,37)),run_time=.7)
  self.add(tx('독립인 X,Y · 분산1인 난수를 각각 두 번 사용',0,-2.4,26,MUTED))
 def shot9(self):
  self.ui();self.add(laws(1.6))
  self.play(FadeIn(eq(r'\mathbb E[X]=0,\quad\operatorname{Var}(X)=1',0,.6,36,GOLD)),run_time=.7)
  self.play(FadeIn(tx('독립 상삼각 · 대칭성 · √n 정규화',0,-.1,24,MUTED)),Create(semi(0,-2.4,5.5,1.7)),run_time=1)
  self.add(tx('보편성  Universality',4.5,-1.4,28,GOLD,w=3.5),tx('서로 다른 입력 분포 → 같은 전역 스펙트럼 극한',0,3,22,MUTED))
 def shot10(self):
  self.ui();self.add(eq(r'S_m=\frac{X_1+\cdots+X_m}{\sqrt m}\ \xrightarrow{\ d\ }\ N(0,1)',0,2.55,33,GOLD))
  for x,name,c in zip(XS,NAMES,COLORS):self.add(tx(name,x,1.8,24,c))
  plots=VGroup(*[clt_hist(k,1,x,-1.45) for k,x in zip(KINDS,XS)]);counter=tx('m = 1',0,-2.05,25);self.add(plots,counter)
  for m in [5,30]:self.play(Transform(plots,VGroup(*[clt_hist(k,m,x,-1.45) for k,x in zip(KINDS,XS)])),Transform(counter,tx(f'm = {m}',0,-2.05,25)),run_time=1.6)
  self.add(tx('iid · 평균0 · 분산1 / 이산 합: 격자 질량÷간격 / 골드: 정규밀도',0,-2.65,19,MUTED))
 def shot11(self):
  self.ui();self.add(laws(1.85))
  left=eq(r'\frac1{\sqrt m}\sum_{i=1}^m X_i',-3.5,.8,37,BLUE);right=eq(r'\operatorname{Spec}\!\left(\frac A{\sqrt n}\right)',3.5,.8,37,GOLD)
  self.play(FadeIn(left),FadeIn(right),run_time=.8)
  self.play(Create(arrow([-3.5,.2,0],[-3.5,-.4,0],BLUE)),Create(arrow([3.5,.2,0],[3.5,-.4,0],GOLD)),Create(law('normal',-3.5,-2.1,w=4,h=1.5)),Create(semi(3.5,-2.1,4,1.5)),run_time=1.1)
  self.add(tx('정규화한 합 → 정규 극한',-3.5,-2.55,24,BLUE,w=6),tx('대칭행렬의 고유값 → 반원 극한',3.5,-2.55,24,GOLD,w=6))
 def shot12(self):
  self.ui();g=VGroup();st=.63
  for i in range(5):
   for j in range(5):
    p=[-3.4+(j-2)*st,.5+(2-i)*st,0];c=GOLD if (i,j) in [(0,3),(3,0)] else MUTED
    g.add(VGroup(Square(st*.96,color=c,stroke_width=.8,fill_color=c,fill_opacity=.13).move_to(p),eq('a_{'+str(i+1)+str(j+1)+'}',*p[:2],size=22,c=c,w=st*.8)))
  self.add(g,law('normal',3.2,.8,w=3,h=1),eq(r'N(0,1)',3.2,2.35,32,BLUE),tx('입력 분포는 고정',3.2,.2,24,BLUE))
  self.play(Create(SurroundingRectangle(g[3],color=GOLD,buff=.03)),Create(SurroundingRectangle(g[15],color=GOLD,buff=.03)),run_time=.7)
  self.play(FadeIn(eq(r'a_{14}=a_{41}',3.2,-.8,39,GOLD)),FadeIn(tx('난수 사이의 관계를 바꾸면?',3.2,-1.7,27,GOLD,w=5.7)),run_time=.9)
