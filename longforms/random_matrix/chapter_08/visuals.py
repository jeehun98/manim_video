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




N=300
def rho(x):return np.sqrt(np.maximum(0,4-np.asarray(x)**2))/(2*np.pi)
def semi(x,y,w=7,h=1.4,c=GOLD):
 pts=[[x+v*w/4,y+np.sqrt(max(0,4-v*v))/2*h,0] for v in np.linspace(-2,2,101)]
 return VGroup(Polygon(*[np.array(p) for p in pts],stroke_width=0,fill_color=BLUE,fill_opacity=.1),VMobject(color=c,stroke_width=2.5).set_points_as_corners(pts),Line([x-w/2-.2,y,0],[x+w/2+.2,y,0],color=MUTED,stroke_width=1))
def points(vals,x=0,y=0,w=10,limit=2.2,c=BLUE,r=.024):
 return VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1),*[Dot([x+float(v)/limit*w/2,y,0],radius=r,color=c,fill_opacity=.8) for v in vals])
def local(key,x,y,w=5,c=BLUE,lo=-.15,hi=.15):
 v=np.sort(D[key]);v=v[(v>=lo)&(v<=hi)];return points(v,x,y,w,(hi-lo)/2,c,r=.04)
def global_hist(key,x,y,w=5.2,h=1.7,c=BLUE):
 edges=D['global_bins'];vals=D[key];den=np.histogram(vals,bins=edges)[0]/(len(vals)*.2);g=VGroup()
 for j,v in enumerate(den):
  hh=max(.001,float(v)/.4*h);g.add(Rectangle(width=w/25,height=hh,stroke_width=0,fill_color=c,fill_opacity=.55).move_to([x+(j-12)*w/25,y+hh/2,0]))
 g.add(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
 g.add(VMobject(color=GOLD,stroke_width=2).set_points_as_corners([[x+v/5*w,y+float(rho(v))/.4*h,0] for v in np.linspace(-2,2,111)]));return g
def spacing_axes(x=0,y=-1.65,w=10,h=3,max_s=4):
 return Axes(x_range=[0,max_s,max_s/4],y_range=[0,1.1,.25],x_length=w,y_length=h,axis_config=dict(include_tip=False,color=MUTED,stroke_width=1),tips=False).move_to([x,y+h/2,0])
def spacing_curve(ax,kind,max_s=4):
 f=(lambda s:np.exp(-s)) if kind=='independent' else (lambda s:np.pi/2*s*np.exp(-np.pi*s*s/4))
 return VMobject(color=PURPLE if kind=='independent' else BLUE,stroke_width=2.5).set_points_as_corners([ax.c2p(s,f(s)) for s in np.linspace(0,max_s,161)])
def gap_hist(ax,key,c):
 vals=D[key];den=np.histogram(vals,bins=D['bins'])[0]/(len(vals)*.1);g=VGroup()
 for j,v in enumerate(den):
  p0=ax.c2p(j*.1,0);p1=ax.c2p((j+1)*.1,float(v));h=max(.001,p1[1]-p0[1]);g.add(Rectangle(width=p1[0]-p0[0],height=h,stroke_color=c,stroke_width=.5,fill_color=c,fill_opacity=.18).move_to([(p0[0]+p1[0])/2,p0[1]+h/2,0]))
 return g
def symbol_matrix(x=0,y=0,size=2.2):
 g=VGroup();st=size/2
 for i,j,s in [(0,0,'a'),(0,1,'b'),(1,0,'b'),(1,1,'c')]:
  p=[x+(j-.5)*st,y+(.5-i)*st,0];color=GOLD if i==j else BLUE
  g.add(VGroup(Square(st*.95,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.12).move_to(p),eq(s,*p[:2],size=43,c=color,w=st*.7)))
 return g
def example(a,b,c=-1,x=0,y=.2):
 e=np.linalg.eigvalsh([[a,b],[b,c]]);g=VGroup(eq(r'A=\begin{pmatrix}'+f'{a:.2f}&{b:.2f}'+r'\\'+f'{b:.2f}&{c:.2f}'+r'\end{pmatrix}',x,2.3,32,w=7),Line([x-5.3,y,0],[x+5.3,y,0],color=MUTED,stroke_width=1))
 for t in range(-3,4):g.add(tx(str(t),x+t*1.5,y-.3,18,MUTED,w=.5))
 for v,s,offset in zip(e,[r'\lambda_-',r'\lambda_+'],[-.45,.45]):g.add(Dot([x+v*1.5,y,0],radius=.07,color=BLUE),eq(s,x+v*1.5+offset,y+.55,27,BLUE,w=1))
 g.add(Line([x+e[0]*1.5,y-.65,0],[x+e[1]*1.5,y-.65,0],color=GOLD,stroke_width=2),eq(r'\Delta='+f'{e[1]-e[0]:.3f}',x,-1.2,37,GOLD),eq(r'a-c='+f'{a-c:.2f}',x-3,-2.15,30,GOLD),eq(r'2b='+f'{2*b:.2f}',x+3,-2.15,30,BLUE))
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
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 08  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('같은 분포, 다른 고유값 간격',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  self.fixed_ui=base.set_z_index(100);self.add(self.fixed_ui)
 def shot1(self):
  self.ui();self.add(semi(0,.2,9,1.8),tx('반원 분포에서 독립 추출',0,2.75,28,PURPLE));v=D['first_x'][:8]
  dots=VGroup(*[Dot([float(z)*9/4,.2+float(rho(z))*1.8*np.pi,0],radius=.045,color=PURPLE) for z in v]);self.add(dots)
  self.play(*[dot.animate.move_to([float(z)*9/4,-1.1,0]) for dot,z in zip(dots,v)],run_time=1)
  self.add(points(D['first_x'],0,-1.1,9,2,c=PURPLE,r=.02),eq(r'X_1,\ldots,X_n\overset{\mathrm{iid}}{\sim}\rho_{\mathrm{sc}}',0,-2.2,34,PURPLE))
 def shot2(self):
  self.ui();self.add(semi(-4.5,1,2.4,.9),tx('반원에서 독립 추출',-4.5,2.5,23,PURPLE,w=4),points(D['first_x'],2.2,1.25,7.5,2.2,PURPLE,r=.022),heat(D['matrix'],x=-4.5,y=-1,size=1.8),points(D['first_e'],2.2,-.8,7.5,2.2,BLUE,r=.022))
  self.play(FadeIn(tx('정규 대칭행렬의 고유값',2.2,-1.65,26,BLUE,w=7)),FadeIn(tx('같은 n = 300 · 같은 축과 눈금',0,-2.5,25,MUTED)),run_time=.8)
 def shot3(self):
  self.ui();self.add(global_hist('all_x',-3.4,.45,c=PURPLE),global_hist('all_e',3.4,.45,c=BLUE),tx('독립 추출',-3.4,2.7,27,PURPLE),tx('대칭행렬 고유값',3.4,2.7,27,BLUE))
  self.play(FadeIn(local('first_x',-3.4,-1.65,c=PURPLE)),FadeIn(local('first_e',3.4,-1.65,c=BLUE)),run_time=1)
  self.add(tx('첫 시행 · 같은 중앙 구간 [−0.15, 0.15]',0,-2.4,25,MUTED),tx('위: 150회 집계된 전체 분포 / 아래: 한 표본의 실제 점',0,-2.75,18,MUTED))
 def shot4(self):
  self.ui()
  for key,y,c,name in [('first_x',1.25,PURPLE,'독립 추출'),('first_e',-.65,BLUE,'행렬 고유값')]:
   v=np.sort(D[key]);v=v[(v>-.075)&(v<.075)];g=points(v,0,y,10,.075,c,r=.05);self.add(g,tx(name,-5.4,y+.6,24,c,w=2))
   bars=VGroup(*[Line([float(a)/.075*5,y-.35,0],[float(b)/.075*5,y-.35,0],color=c,stroke_width=3) for a,b in zip(v[:-1],v[1:])],*[Line([float(a)/.075*5,y-.48,0],[float(a)/.075*5,y-.22,0],color=GOLD,stroke_width=1.3) for a in v]);self.play(Create(bars),run_time=.65)
  self.add(eq(r'\lambda_1\leq\cdots\leq\lambda_n,\qquad\Delta_i=\lambda_{i+1}-\lambda_i',0,-2.3,32,GOLD))
 def shot5(self):
  self.ui();self.add(semi(-3.5,.2,5.4,1.85),tx('중앙은 조밀 · 가장자리는 성김',-3.5,2.7,24,MUTED,w=6))
  for x in [-1.5,0]:
   px=-3.5+x*5.4/4;self.add(DashedLine([px,.2,0],[px,.2+float(rho(x))*1.85*np.pi,0],color=BLUE,stroke_width=1.5))
  self.add(eq(r'\overline\Delta(x)\approx\frac1{n\rho_{\mathrm{sc}}(x)}',3.1,1.8,35,GOLD,w=5.7),eq(r's_i=\frac{\Delta_i}{\overline\Delta(x_i)}\approx n\rho_{\mathrm{sc}}(x_i)\Delta_i',3.1,.4,31,GOLD,w=6),eq(r'x_i=\frac{\lambda_i+\lambda_{i+1}}2',3.1,-.75,29,w=5))
  self.play(FadeIn(tx('국소적인 평균 간격을 1로 맞추기',0,-1.85,28,BLUE)),FadeIn(tx('개별 간격은 서로 다름 · 두 점 모두 [−1.5, 1.5]인 간격만 비교',0,-2.6,22,MUTED)),run_time=.8)
 def shot6(self):
  self.ui();self.add(tx('n = 300 · 150회 · 위치별 평균 간격으로 정규화',0,2.85,25,MUTED))
  for j,t in enumerate([.1,.2,.5]):
   y=1.8-j*1.4;self.add(eq(f's<{t:g}',-5.3,y,28,GOLD,w=1.5))
   for k,(key,c,name) in enumerate([('spacing_x',PURPLE,'독립'),('spacing_e',BLUE,'행렬')]):
    p=float(np.mean(D[key]<t));yy=y+.25-k*.55;self.add(tx(name,-3.6,yy,22,c,w=1.1));bar=Rectangle(width=max(.015,p*13),height=.23,stroke_width=0,fill_color=c,fill_opacity=.8).move_to([-2.7+p*13/2,yy,0]);self.play(FadeIn(bar),FadeIn(tx(f'{p*100:.2f}%',4.8,yy,27,c,w=2)),run_time=.35)
  self.add(tx('작은 간격이 행렬 고유값에서 덜 등장한다',0,-2.6,26,GOLD))
 def shot7(self):
  self.ui();ax=spacing_axes(y=-1.65,h=3.8);self.add(ax,tx('확률밀도',-5.6,2.5,20,MUTED,w=2))
  for v in [0,.5,1]:self.add(tx(f'{v:g}',*(ax.c2p(0,v)[:2]+[-.35,0]),size=18,c=MUTED,w=.5))
  self.play(FadeIn(gap_hist(ax,'spacing_x',PURPLE)),FadeIn(gap_hist(ax,'spacing_e',BLUE)),run_time=.9)
  self.play(Create(spacing_curve(ax,'independent')),Create(spacing_curve(ax,'matrix')),run_time=1.1)
  for v in [0,1,2,3,4]:self.add(tx(str(v),*(ax.c2p(v,0)[:2]+[0,-.25]),size=18,c=MUTED,w=.5))
  self.add(tx('독립: 지수 극한 비교곡선',-3.3,2.85,23,PURPLE,w=6),tx('행렬: 위그너 추측식 근사',3.3,2.85,23,BLUE,w=6),tx('실제 간격 히스토그램 · n300 × 150회 · 가로축: 정규화 간격 s',0,-2.65,21,MUTED))
 def shot8(self):
  self.ui();ax=spacing_axes(x=-2.7,y=-1.3,w=5.6,h=3,max_s=.6);self.add(ax,spacing_curve(ax,'independent',.6),spacing_curve(ax,'matrix',.6),tx('0에 가까운 간격 s',-2.7,-1.95,24,MUTED,w=6))
  self.play(FadeIn(tx('고유값 반발',3.5,1.3,38,GOLD,w=5)),FadeIn(tx('Level Repulsion',3.5,.35,27,BLUE,w=5)),run_time=.8)
  self.add(tx('밀어내는 힘이 아닌 통계적 억제',3.5,-.8,24,MUTED,w=4.8),tx('곡선은 비교용 · 작은 간격의 빈도가 다르다',0,-2.6,24,MUTED))
 def shot9(self):
  self.ui();m=heat(D['matrix'],x=-3.7,y=.6,size=2.8);self.add(m,arrow([-1.8,.6,0],[.3,.6,0]))
  self.play(FadeIn(symbol_matrix(3.3,.6)),run_time=.9)
  self.add(eq(r'A=\begin{pmatrix}a&b\\b&c\end{pmatrix}',0,-1.85,40,GOLD),tx('2×2 모형에서 간격이 결정되는 원리',0,2.8,28,MUTED))
 def shot10(self):
  self.ui();self.add(symbol_matrix(-4.9,1,size=1.8),eq(r'\det(A-\lambda I)=0',0,2.65,33))
  self.play(FadeIn(eq(r'\lambda^2-(a+c)\lambda+ac-b^2=0',1,1.65,35,w=10)),run_time=1)
  self.play(FadeIn(eq(r'\lambda_\pm=\frac{a+c}2\ \pm\ \frac12\sqrt{(a-c)^2+4b^2}',1,.25,39,w=10.5)),run_time=1.1)
  self.play(FadeIn(eq(r'\Delta=\lambda_+-\lambda_-=\sqrt{(a-c)^2+4b^2}',0,-1.7,43,GOLD,w=12)),run_time=1)
  self.add(tx('두 고유값 사이의 간격 · 정확한 공식',0,-2.6,25,MUTED))
 def shot11(self):
  self.ui();g=example(.5,.7);self.add(g)
  for a,b in [(-1,.7),(-1,.08)]:self.play(Transform(g,example(a,b)),run_time=1.2)
  self.add(tx('a = c만으로는 부족 · b도 작아져야 한다',0,-2.65,24,MUTED))
 def shot12(self):
  self.ui();x=-2.6;y=.3;scale=1.35;self.add(Line([x-2.4,y,0],[x+2.4,y,0],color=MUTED,stroke_width=1),Line([x,y-2.1,0],[x,y+2.1,0],color=MUTED,stroke_width=1),tx('u = a−c',x+2.1,y-.3,20,GOLD,w=2),tx('v = 2b',x+.5,y+2.2,20,BLUE,w=2),Circle(.5*scale,color=GOLD,stroke_width=1.7).move_to([x,y,0]))
  def position(u,v):return VGroup(Line([x,y,0],[x+u*scale,y+v*scale,0],color=GOLD,stroke_width=3),Dot([x+u*scale,y+v*scale,0],radius=.065,color=BLUE))
  p=position(1.3,1.1);self.add(p);self.play(Transform(p,position(.2,.18)),run_time=1.4)
  self.add(eq(r'\Delta=\sqrt{u^2+v^2}',3.2,1.3,43,GOLD,w=6),tx('원점에서 점 (u,v)까지의 거리',3.2,.1,26,MUTED,w=5.7),eq(r'\Delta<\varepsilon\iff u^2+v^2<\varepsilon^2',3.2,-1.25,31,w=6),tx('두 변수가 동시에 원점 근처로',0,-2.6,26,GOLD))
 def shot13(self):
  self.ui();self.add(tx('독립인 두 수의 차이',-3.5,2.75,26,PURPLE,w=6),tx('대칭행렬 고유값의 간격',3.5,2.75,26,BLUE,w=6),Line([-5.9,1,0],[-1.1,1,0],color=MUTED,stroke_width=1),Line([1.3,1,0],[5.7,1,0],color=MUTED,stroke_width=1),Line([3.5,-.8,0],[3.5,2.5,0],color=MUTED,stroke_width=1))
  region=VGroup(Rectangle(width=2,height=.28,color=PURPLE,fill_color=PURPLE,fill_opacity=.18).move_to([-3.5,1,0]),Circle(1,color=BLUE,fill_color=BLUE,fill_opacity=.13).move_to([3.5,1,0]));self.add(region)
  self.play(Transform(region,VGroup(Rectangle(width=.6,height=.28,color=PURPLE,fill_color=PURPLE,fill_opacity=.18).move_to([-3.5,1,0]),Circle(.3,color=BLUE,fill_color=BLUE,fill_opacity=.13).move_to([3.5,1,0]))),run_time=1.5)
  self.add(eq(r'\mathbb P(|X-Y|<\varepsilon)\sim C_1\varepsilon',-3.5,-1.3,31,PURPLE,w=6.2),eq(r'\mathbb P(\Delta<\varepsilon)\sim C_2\varepsilon^2',3.5,-1.3,31,BLUE,w=6.2),tx('길이 ∝ ε',-3.5,.1,26,PURPLE,w=4),tx('면적 ∝ ε²',3.5,-.65,26,BLUE,w=4))
  self.add(tx('원점 주변의 밀도가 매끄럽고 양수일 때의 작은 ε 점근 비교',0,-2.55,23,MUTED))
 def shot14(self):
  self.ui();self.add(symbol_matrix(0,1.4,1.8));l=eq(r'\lambda_-',-3.8,-.5,48,BLUE);r=eq(r'\lambda_+',3.8,-.5,48,BLUE)
  self.play(Create(arrow([-.4,.4,0],[-3.2,-.25,0],GOLD)),Create(arrow([.4,.4,0],[3.2,-.25,0],GOLD)),FadeIn(l),FadeIn(r),run_time=1)
  self.add(eq(r'(a,b,c)\longmapsto(\lambda_-,\lambda_+)',0,-1.65,36,GOLD),tx('같은 확률적 입력이 두 고유값을 함께 결정',0,-2.55,27,MUTED))
 def shot15(self):
  self.ui();self.add(semi(-3.5,1.05,4.7,1.2,c=PURPLE),semi(3.5,1.05,4.7,1.2,c=BLUE),tx('독립 추출',-3.5,2.8,27,PURPLE),tx('행렬 고유값',3.5,2.8,27,BLUE))
  for kind,x in [('independent',-3.5),('matrix',3.5)]:
   ax=spacing_axes(x=x,y=-1.8,w=4.7,h=1.85);self.add(ax,spacing_curve(ax,kind))
  self.add(tx('전체적인 반원 극한은 같아도, 국소 간격의 통계는 다르다',0,-2.6,26,GOLD))
 def shot16(self):
  self.ui();self.add(heat(D['matrix'],x=-3.5,y=.8,size=2.6),eq('+',0,.8,56,INK));p=VGroup()
  for i in range(8):
   for j in range(8):p.add(Square(.31,stroke_color=BG,stroke_width=.6,fill_color=GOLD,fill_opacity=.35).move_to([3.5+(j-3.5)*.32,.8+(3.5-i)*.32,0]))
  self.play(FadeIn(p),run_time=.8)
  self.add(tx('무작위 행렬 W',-3.5,-1.2,28,BLUE),tx('규칙적인 구조 θP',3.5,-1.2,28,GOLD),eq(r'M=W+\theta P',0,-2.25,43,GOLD))
