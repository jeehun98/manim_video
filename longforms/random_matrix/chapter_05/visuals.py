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

def normal(x,y,w=3,h=1.2,c=BLUE):
 g=VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
 g.add(VMobject(color=c,stroke_width=2).set_points_as_corners([[x+v/3*w/2,y+np.exp(-v*v/2)*h,0] for v in np.linspace(-3,3,91)]));return g
def box(s,x,y,c=BLUE):
 return VGroup(RoundedRectangle(width=2.2,height=.9,corner_radius=.1,stroke_color=c,fill_color=c,fill_opacity=.09).move_to([x,y,0]),eq(s,x,y,35,c,w=2))
def graph(points,edges,labels=None,colors=None,loops=False):
 lines=VGroup();nodes=VGroup();labs=VGroup();colors=colors or [BLUE]*len(edges)
 for (i,j),c in zip(edges,colors):lines.add(Line(points[i],points[j],color=c,stroke_width=3.3))
 for i,p in enumerate(points):
  if loops:lines.add(Circle(.25,color=MUTED,stroke_width=1,stroke_opacity=.5).move_to(np.array(p)+UP*.56))
  nodes.add(VGroup(Circle(.28,color=BLUE,stroke_width=1.4,fill_color=BG,fill_opacity=1).move_to(p),tx((labels or [str(k+1) for k in range(len(points))])[i],p[0],p[1],24,w=.4)))
 return VGroup(lines,nodes,labs)
def square(x=0,y=.6,scale=1):return [np.array([x+a*scale,y+b*scale,0.]) for a,b in [(-2,1.1),(2,1.1),(2,-1.1),(-2,-1.1)]]
def chain(x=0,y=.7,span=3):return [np.array([x-span,y,0.]),np.array([x,y,0.]),np.array([x+span,y,0.])]
def edge_label(s,a,b,c=GOLD,offset=.3):
 p=(np.array(a)+np.array(b))/2;return eq(s,p[0],p[1]+offset,28,c,w=2)
def semicircle(x=0,y=-1.5,w=7,h=2.2):
 pts=[[x+v*w/4,y+np.sqrt(max(0,4-v*v))/2*h,0] for v in np.linspace(-2,2,121)]
 fill=Polygon(*[np.array(p) for p in pts],stroke_width=0,fill_color=BLUE,fill_opacity=.2)
 line=VMobject(color=GOLD,stroke_width=2.8).set_points_as_corners(pts)
 g=VGroup(fill,line,Line([x-w/2-.2,y,0],[x+w/2+.2,y,0],color=MUTED,stroke_width=1))
 for v in [-2,0,2]:g.add(tx(str(v),x+v*w/4,y-.28,18,MUTED,w=.7))
 return g
def dyck_line(word,x,y,w=1.5,h=.24,c=BLUE):
 z=0;pts=[[x-w/2,y,0]]
 for j,d in enumerate(word):z+=int(d);pts.append([x-w/2+(j+1)*w/len(word),y+z*h,0])
 return VGroup(Line([x-w/2-.05,y,0],[x+w/2+.05,y,0],color=MUTED,stroke_width=.7,stroke_opacity=.4),VMobject(color=c,stroke_width=2).set_points_as_corners(pts))
def symbolic(x=-3.6,y=.5,size=2.7):
 g=VGroup();st=size/4
 for i in range(4):
  for j in range(4):
   p=[x+(j-1.5)*st,y+(1.5-i)*st,0];c=GOLD if (i,j) in [(0,1),(1,0)] else MUTED
   g.add(VGroup(Square(st*.95,color=c,stroke_width=.7,fill_color=c,fill_opacity=.13).move_to(p),eq('a_{'+str(i+1)+str(j+1)+'}',*p[:2],size=22,c=c,w=st*.8)))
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
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 05  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('난수의 곱과 경로의 구조',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  fixed=base.copy().set_z_index(100)
  def pin(m):m.become(base.copy().scale(self.camera.frame.width/FW,about_point=ORIGIN).shift(self.camera.frame.get_center())).set_z_index(100)
  fixed.add_updater(pin);pin(fixed);self.add(fixed)
 def walk(self,points,path,colors=None,seconds=3.2,y=-1.6,x=0):
  dot=Dot(points[path[0]],radius=.11,color=GOLD).set_z_index(10);self.add(dot)
  counter=tx(f'이동 0 / {len(path)-1}',x,y,25,GOLD);self.add(counter)
  for k,(a,b) in enumerate(zip(path,path[1:]),1):
   c=(colors or {}).get(tuple(sorted((a,b))),GOLD)
   e=Line(points[a],points[b],color=c,stroke_width=5).set_z_index(-1)
   self.play(Create(e),dot.animate.move_to(points[b]),Transform(counter,tx(f'이동 {k} / {len(path)-1}',x,y,25,GOLD)),run_time=seconds/(len(path)-1))
  self.remove(dot);return counter
 def shot1(self):
  self.ui();self.add(normal(-3,1.2,c=BLUE),normal(3,1.2,c=GREEN),eq(r'X\sim N(0,1)',-3,2.8,29,BLUE),eq(r'Y\sim N(0,1)',3,2.8,29,GREEN),tx('서로 독립적으로 추출',0,-2.15,27,MUTED))
  l=box(f'{D["x"][0]:.2f}',-2.6,-.2,BLUE);r=box(f'{D["y"][0]:.2f}',2.6,-.2,GREEN);v=eq(f'{D["x"][0]*D["y"][0]:.3f}',0,-1.2,39,GOLD)
  self.add(l,r,v,eq(r'\times',0,-.2,38))
  for j in range(1,6):
   self.play(Transform(l,box(f'{D["x"][j]:.2f}',-2.6,-.2,BLUE)),Transform(r,box(f'{D["y"][j]:.2f}',2.6,-.2,GREEN)),Transform(v,eq(f'{D["x"][j]*D["y"][j]:.3f}',0,-1.2,39,GOLD)),run_time=.75)
 def shot2(self):
  self.ui();vals=D['x'][:30]*D['y'][:30];g=VGroup(Line([-5.7,.8,0],[5.7,.8,0],color=MUTED,stroke_width=1))
  for i,v in enumerate(vals):
   h=float(v)*.58;g.add(Rectangle(width=.24,height=max(.008,abs(h)),stroke_width=0,fill_color=BLUE if v>0 else ORANGE,fill_opacity=.8).move_to([-5.5+i*11/29,.8+h/2,0]))
  self.play(LaggedStart(*[FadeIn(a) for a in g],lag_ratio=.015),run_time=.8)
  self.play(FadeIn(eq(r'\mathbb E[XY]=\mathbb E[X]\mathbb E[Y]=0',0,-1.15,38)),FadeIn(tx('양수와 음수의 기여가 평균에서 상쇄',0,-2.1,27,MUTED)),run_time=.8)
 def shot3(self):
  self.ui();self.add(box('X',-4.8,2.1,BLUE),box('Y',-2,2.1,GREEN),eq(r'\times',-3.4,2.1,30),box('X',2,2.1,BLUE),eq(r'\times',3.4,2.1,30))
  duplicate=box('X',2,2.1,BLUE);self.play(TransformFromCopy(duplicate,box('X',4.8,2.1,BLUE)),run_time=.8)
  self.add(tx('두 번 독립 추출',-3.4,2.95,22,MUTED),tx('한 번 뽑아 두 번 사용',3.4,2.95,22,MUTED))
  ax=Axes(x_range=[0,4,1],y_range=[-.6,1.4,.5],x_length=10.3,y_length=2.6,axis_config=dict(include_tip=False,color=MUTED,stroke_width=1)).move_to([0,-.35,0])
  self.add(ax)
  for exponent in range(5):self.add(tx(['1','10','100','1,000','10,000'][exponent],*ax.c2p(exponent,-.6)[:2]+[0,-.25],size=17,c=MUTED,w=1.1))
  for v in [0,1]:self.add(tx(str(v),*(ax.c2p(0,v)[:2]+[-.3,0]),size=18,c=MUTED,w=.4),DashedLine(ax.c2p(0,v),ax.c2p(4,v),color=MUTED,stroke_width=1,stroke_opacity=.4))
  idx=np.unique(np.geomspace(10,10000,160).astype(int));curves=[]
  for key,c in [('mean_xy',BLUE),('mean_x2',GREEN)]:curves.append(VMobject(color=c,stroke_width=2.8).set_points_as_corners([ax.c2p(np.log10(k),D[key][k-1]) for k in idx]))
  self.play(*[Create(c) for c in curves],run_time=3.5)
  self.play(FadeIn(eq(r'\overline{XY}='+f'{D["mean_xy"][-1]:.3f}',-3,-2.2,29,BLUE)),FadeIn(eq(r'\overline{X^2}='+f'{D["mean_x2"][-1]:.3f}',3,-2.2,29,GREEN)),run_time=.8)
  self.add(tx('실제 10,000회 · 가로축 log₁₀(시행 수) · seed 42',0,-2.65,18,MUTED))
 def shot4(self):
  self.ui();self.add(eq(r'm_4(W)=\frac1n\operatorname{Tr}(W^4)',0,2.3,40))
  terms=VGroup(*[box(s,x,.4,GOLD) for s,x in zip([r'w_{ij}',r'w_{jk}',r'w_{kl}',r'w_{li}'],[-4.5,-1.5,1.5,4.5])]);self.play(FadeIn(terms),run_time=.6)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A^4)=\sum_{i,j,k,l}a_{ij}a_{jk}a_{kl}a_{li}',0,-1.7,36)),run_time=.8)
 def shot5(self):
  self.ui();m=symbolic();pts=square(3.3,.5,.65);g=graph(pts,[(0,1),(1,2),(2,3),(3,0),(0,2),(1,3)],loops=True)
  self.add(m,tx('정규화 전 행렬 A',-3.6,2.65,25),arrow([-1.6,.5,0],[1.4,.5,0]),tx('무방향 가중 그래프',3.3,2.65,25))
  self.play(Create(g),run_time=1.5)
  pair=VGroup(SurroundingRectangle(m[1],color=GOLD,buff=.02),SurroundingRectangle(m[4],color=GOLD,buff=.02))
  e=Line(pts[0],pts[1],color=GOLD,stroke_width=5);self.play(Create(pair),Create(e),run_time=.8)
  self.play(FadeIn(eq(r'a_{12}=a_{21}',3.3,1.9,32,GOLD)),run_time=.7)
  self.play(Indicate(g[1][0],color=GOLD),Indicate(g[1][1],color=GOLD),run_time=.7)
  self.play(FadeIn(tx('같은 연결을 반대로 지나도 같은 난수',0,-1.7,29,GOLD)),FadeIn(tx('대각 원소 aᵢᵢ는 한 점의 고리',0,-2.4,22,MUTED)),run_time=.8)
 def shot6(self):
  self.ui();pts=chain(y=1);g=graph(pts,[(0,1),(1,2)]);self.add(g,edge_label('a_{12}',pts[0],pts[1]),edge_label('a_{23}',pts[1],pts[2]))
  self.walk(pts,[0,1,2],seconds=2.2,y=-.1)
  self.play(FadeIn(eq(r'a_{12}\cdot a_{23}',0,-1,42,GOLD)),run_time=.7)
  self.play(FadeIn(eq(r'(A^2)_{13}=\sum_j a_{1j}a_{j3}',0,-2.15,35)),FadeIn(tx('합의 한 항 = 연결을 따라 이동한 가중치의 곱',0,2.6,26,MUTED)),run_time=.8)
 def shot7(self):
  self.ui();pts=square(y=.8);self.add(graph(pts,[(0,1),(1,2),(2,3),(3,0)]))
  self.walk(pts,[0,1,2,3,0],seconds=3.2,y=-.85)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A^4)=\sum_{i,j,k,l}a_{ij}a_{jk}a_{kl}a_{li}',0,-1.7,36)),FadeIn(tx('출발점 = 도착점 · 모든 시작점과 중간점을 합산',0,2.65,25,MUTED)),run_time=.8)
 def shot8(self):
  self.ui();pts=square(y=.9);cs=[BLUE,GREEN,ORANGE,PURPLE];g=graph(pts,[(0,1),(1,2),(2,3),(3,0)],colors=cs);self.add(g)
  labels=VGroup(*[edge_label(s,pts[a],pts[b],c,.32 if a%2==0 else 0) for s,(a,b),c in zip(['X','Y','Z','T'],[(0,1),(1,2),(2,3),(3,0)],cs)])
  labels[1].shift(RIGHT*.45);labels[3].shift(LEFT*.45);self.play(FadeIn(labels),run_time=.7)
  f=eq(r'\mathbb E[XYZT]=\mathbb E[X]\mathbb E[Y]\mathbb E[Z]\mathbb E[T]',0,-1.25,34)
  self.play(FadeIn(f),run_time=1);self.play(FadeIn(eq(r'=0\times0\times0\times0=0',0,-2.15,35,GOLD)),g.animate.set_opacity(.3),run_time=1)
  self.add(tx('개별 곱은 0이 아니어도, 기댓값은 0',0,2.7,25,MUTED))
 def shot9(self):
  self.ui();pts=chain(y=1.1);cs={(0,1):BLUE,(1,2):GREEN};self.add(graph(pts,[(0,1),(1,2)],colors=[BLUE,GREEN]),edge_label('X',pts[0],pts[1],BLUE),edge_label('Y',pts[1],pts[2],GREEN))
  self.walk(pts,[0,1,2,1,0],colors=cs,seconds=3.7,y=.1)
  self.play(FadeIn(eq(r'X\,Y\,Y\,X=X^2Y^2',0,-.9,39,GOLD)),run_time=.7)
  self.play(FadeIn(eq(r'\mathbb E[X^2Y^2]=\mathbb E[X^2]\mathbb E[Y^2]=1',0,-2.05,35)),run_time=.8)
 def shot10(self):
  self.ui();left=chain(-3.4,1.1,1.2)[:2];right=chain(3.4,1.1,1.2);self.add(graph(left,[(0,1)]),graph(right,[(0,1),(1,2)],colors=[BLUE,GREEN]),tx('두 점 반복',-3.9,2.65,26),tx('세 점 · 구조 하나',3.4,2.65,26))
  self.add(eq(r'\mathbb E[X^4]=3',-3.9,.15,33,BLUE),eq(r'\mathbb E[X^2Y^2]=1',3.4,.15,33,GOLD),eq(r'n(n-1)\sim n^2',-3.9,-.7,31,BLUE),eq(r'n(n-1)(n-2)\sim n^3',3.4,-.7,31,GOLD))
  count=VGroup(tx('n = 10',0,-1.5,26),tx('90개',-3.9,-2.15,31,BLUE),tx('720개',3.4,-2.15,31,GOLD));self.add(count)
  self.play(Transform(count,VGroup(tx('n = 100',0,-1.5,26),tx('9,900개',-3.9,-2.15,31,BLUE),tx('970,200개',3.4,-2.15,31,GOLD))),run_time=2)
  self.add(tx('비교: 각 경로 구조에 서로 다른 점을 배치하는 개수',0,-2.65,19,MUTED))
 def shot11(self):
  self.ui();f=eq(r'm_4(W)=\frac1n\operatorname{Tr}\!\left(\frac A{\sqrt n}\right)^4',0,2.35,38);self.add(f)
  self.play(Transform(f,eq(r'm_4(W)=\frac1n\cdot\frac1{n^2}\operatorname{Tr}(A^4)=\frac1{n^3}\operatorname{Tr}(A^4)',0,2.35,37)),run_time=1.4)
  rows=[('서로 다른 네 연결',r'0',MUTED),('세 점 · 구조 하나',r'\frac{n(n-1)(n-2)}{n^3}',GOLD),('두 점 · 네 번 반복',r'\frac{3n(n-1)}{n^3}',BLUE)]
  for j,(name,s,c) in enumerate(rows):self.add(tx(name,-3.8,1.1-j*1.15,25,c,w=4.8),eq(s,.15,1.1-j*1.15,29,c,w=3))
  def values(n):return VGroup(tx(f'n = {n:,}',4,2.9,22,MUTED,w=3),*[tx(f'{v:.3f}',4,1.1-j*1.15,31,c,w=2) for j,(v,c) in enumerate([(0,MUTED),((n-1)*(n-2)/n**2,GOLD),(3*(n-1)/n**2,BLUE)])])
  nums=values(10);self.play(FadeIn(nums),run_time=.7)
  for n in [100,1000]:self.play(Transform(nums,values(n)),run_time=1.2)
  self.play(FadeIn(tx('각 구조의 기여도 · 전체 유한 n 합에는 고리 등도 포함',0,-2.2,22,MUTED)),FadeIn(eq(r'1+1\longrightarrow 2',0,-2.65,28,GOLD)),run_time=.8)
 def shot12(self):
  self.ui();a=[np.array([-3.3,1.6,0]),np.array([-4.8,0,0]),np.array([-1.8,0,0])];b=[np.array([2,1.6,0]),np.array([3.3,.8,0]),np.array([4.8,0,0])]
  self.add(graph(a,[(0,1),(0,2)],labels=['i','j','k'],colors=[BLUE,GREEN]),graph(b,[(0,1),(1,2)],labels=['i','j','k'],colors=[BLUE,GREEN]),tx('방문 → 복귀 → 방문 → 복귀',-3.3,2.65,23),tx('연속 방문 → 연속 복귀',3.3,2.65,23),eq(r'i\to j\to i\to k\to i',-3.3,-.8,27,w=6),eq(r'i\to j\to k\to j\to i',3.3,-.8,27,w=6))
  da=Circle(.37,color=GOLD,stroke_width=2.5).move_to(a[0]);db=Circle(.37,color=GOLD,stroke_width=2.5).move_to(b[0]);self.add(da,db)
  for k,(ia,ib) in enumerate(zip([1,0,2,0],[1,2,1,0])):
   self.play(da.animate.move_to(a[ia]),db.animate.move_to(b[ib]),run_time=1)
  self.play(FadeIn(eq(r'X^2Y^2',-3.3,-1.55,35,BLUE)),FadeIn(eq(r'XYYX',3.3,-1.55,35,GREEN)),run_time=.7)
  self.play(FadeIn(eq(r'\underbrace{1}_{\text{A}}+\underbrace{1}_{\text{B}}=2',0,-2.45,36,GOLD)),run_time=.8)
 def shot13(self):
  self.ui();self.add(tx('새 연결로 이동 ↑     지나온 연결로 복귀 ↓',0,2.85,23,MUTED))
  for r,y,c in [(2,1.65,GOLD),(3,.15,BLUE),(4,-1.65,BLUE)]:
   words=D[f'dyck{r}'];self.add(tx(f'{2*r}번 이동 · {len(words)}가지',-5.2,y+.55,24,c,w=2.6))
   paths=VGroup()
   for k,word in enumerate(words):
    cols=7 if r==4 else len(words);row=k//cols;col=k%cols;x=(-3.1+col*1.35) if r==4 else (-2.8+col*2.1)
    if r==2:x=-1.7+k*5
    paths.add(dyck_line(word,x,y-row*.65,w=1.12 if r==4 else 1.65,h=.14 if r==4 else .23,c=c))
   self.play(LaggedStart(*[Create(p) for p in paths],lag_ratio=.08),run_time=1.2)
  self.add(eq(r'\mathbb E[m_4(W)]\to2,\quad \mathbb E[m_6(W)]\to5,\quad \mathbb E[m_8(W)]\to14',0,-2.55,27,GOLD,w=12))
 def shot14(self):
  self.ui();self.add(eq(r'C_r=\frac1{r+1}\binom{2r}{r}',-3.7,2.3,37,GOLD),tx('카탈란 수',-3.7,1.45,27,GOLD),eq(r'1,\ 1,\ 2,\ 5,\ 14,\ldots',-3.7,.6,36),semicircle(3,.25,4.8,2.4))
  self.play(FadeIn(eq(r'\int_{-2}^2 x^{2r}\frac{\sqrt{4-x^2}}{2\pi}\,dx=C_r',0,-.9,30)),run_time=1)
  self.play(FadeIn(eq(r'\int_{-2}^2 x^{2r+1}\frac{\sqrt{4-x^2}}{2\pi}\,dx=0',0,-1.85,30)),FadeIn(tx('홀수 차수: 대칭인 양수·음수 기여의 상쇄',0,-2.55,20,MUTED)),run_time=1)
 def shot15(self):
  self.ui();x0=-4.7;x1=3.3;lo=.3;hi=5.8
  def xx(v):return x0+(float(v)-lo)/(hi-lo)*(x1-x0)
  self.add(tx('각 크기마다 독립 행렬 100개',0,2.85,25,MUTED),DashedLine([xx(2),-1.75,0],[xx(2),2.4,0],color=GOLD,stroke_width=2),tx('극한 2',xx(2),2.45,20,GOLD,w=1.5))
  for j,n in enumerate([10,30,100,300]):
   y=1.75-j*1.02;vals=D[f'm4_{n}'];mean=np.mean(vals);sd=np.std(vals)
   points=VGroup(*[Dot([xx(v),y+(k%5-2)*.035,0],radius=.025,color=BLUE,fill_opacity=.4) for k,v in enumerate(vals)])
   band=Line([xx(mean-sd),y,0],[xx(mean+sd),y,0],color=BLUE,stroke_width=7,stroke_opacity=.65)
   self.add(Line([x0,y,0],[x1,y,0],color=MUTED,stroke_width=.8,stroke_opacity=.3),tx(f'n = {n}',-5.7,y,23,w=1.5))
   self.play(FadeIn(points),Create(band),FadeIn(Dot([xx(mean),y,0],radius=.065,color=GOLD)),FadeIn(tx(f'σ = {sd:.3f}',4.8,y,23,w=2.8)),run_time=.8)
  for v in [1,2,3,4,5]:self.add(tx(str(v),xx(v),-1.75,18,MUTED,w=.5))
  self.add(tx('네 번째 모멘트 m₄',-.7,-2.15,25),tx('점: 실제 표본값 · 굵은 구간: 평균 ± 표준편차',0,-2.65,21,MUTED))
 def shot16(self):
  self.ui();self.add(heat(D['matrix'],x=-4.8,y=1.2,size=1.8),tx('무작위 대칭행렬',-4.8,-.1,22,MUTED,w=3))
  p=square(-1.5,1.25,.42);g=graph(p,[(0,1),(1,2),(2,3),(3,0)]).set_opacity(.25)
  q=[np.array([1.7,1.95,0]),np.array([.8,.55,0]),np.array([2.6,.55,0])];t=graph(q,[(0,1),(0,2)],colors=[GOLD,GOLD]);self.add(g,t,arrow([-3.65,1.2,0],[-2.7,1.2,0]),tx('기댓값 0',-1.5,-.1,22,MUTED,w=2),tx('극한에 남는 구조',1.7,-.1,22,GOLD,w=3))
  nums=VGroup(*[VGroup(RoundedRectangle(width=1.3,height=.65,corner_radius=.06,stroke_color=GOLD,fill_color=GOLD,fill_opacity=.06).move_to([x,-1.1,0]),tx(str(v),x,-1.1,32,GOLD,w=1)) for v,x in zip([1,1,2,5,14],[-4,-2,0,2,4])]);self.play(FadeIn(nums),run_time=1)
  sc=semicircle(0,-2.35,7,.8);self.play(Create(sc),run_time=1.4)
  self.wait(1.5)
  self.add(tx('난수의 반복 구조에서 나타나는 반원 분포',4.8,1.2,25,GOLD,w=3.8))
