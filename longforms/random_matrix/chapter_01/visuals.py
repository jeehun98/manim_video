"""A number → a random matrix → a random linear map; exact-duration shots."""
import importlib.util,itertools,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('random_matrix_intro_shared',R.parent/'chapter_00'/'visuals.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
tx,eq,arrow=shared.tx,shared.eq,shared.arrow
BG,BLUE,ORANGE,GOLD,INK,MUTED=shared.BG,shared.BLUE,shared.ORANGE,shared.GOLD,shared.INK,shared.MUTED
GREEN='#62bf9c';FW=128/9
config.frame_width=FW;config.frame_height=8;config.background_color=BG
D=np.load(R/'experiments.npz');A0=D['a0'];ENSEMBLE=D['ensemble']
def cells(a,x=0,y=0,size=2,numbers=True,unknown=False):
 a=np.array(a).reshape(2,2);step=size/2;g=VGroup()
 for i in range(2):
  for j in range(2):
   v=a[i,j];isunknown=np.isnan(v);c=MUTED if isunknown else BLUE if v>0 else ORANGE
   p=np.array([x+(j-.5)*step,y+(.5-i)*step,0])
   cell=RoundedRectangle(width=step*.94,height=step*.94,corner_radius=.06,stroke_width=.8,stroke_color=c,fill_color=c,fill_opacity=.13 if isunknown else .23).move_to(p)
   if numbers:
    s='?' if isunknown else f'{int(v):+d}' if abs(v)==1 else f'{v:.2f}'
    g.add(VGroup(cell,tx(s,*p[:2],size=27 if size>1.5 else 19,w=step*.8,c=c)))
   else:g.add(cell)
 return g
def brackets(x=0,y=0,size=2):
 dx=size/2+.14;dy=size/2+.08
 return VGroup(*[VMobject(color=INK,stroke_width=2).set_points_as_corners([[x+s*(dx-.13),y+dy,0],[x+s*dx,y+dy,0],[x+s*dx,y-dy,0],[x+s*(dx-.13),y-dy,0]]) for s in [-1,1]])
def coin(v=1,x=0,y=0,r=.7):
 return VGroup(Circle(radius=r,color=GOLD,stroke_width=2.2,fill_color=GOLD,fill_opacity=.1).move_to([x,y,0]),Circle(radius=r*.86,color=GOLD,stroke_width=.7,stroke_opacity=.4).move_to([x,y,0]),tx('+1' if v==1 else '−1',x,y,36 if r>.6 else 23,BLUE if v==1 else ORANGE,w=r*1.4))
def coin_pair():return VGroup(coin(1,-2,.3),coin(-1,2,.3),tx('앞면 · 1/2',-2,-.8,24),tx('뒷면 · 1/2',2,-.8,24),eq(r'P(X=1)=P(X=-1)=\frac12',0,-2,34))
def row_coins():return VGroup(*[coin(v,x,-6.15,.43) for v,x in zip([1,-1,1,1],[-4.5,-1.5,1.5,4.5])])
def built_matrix():return cells(A0,0,-8.75,1.95)
def ensemble(depth=4,center=(16,-8,0),with_probs=True):
 vals=list(itertools.product([1.,-1.],repeat=depth));n=len(vals);cols=4 if n>=4 else 2;rows=int(np.ceil(n/cols));g=VGroup()
 for k,v in enumerate(vals):
  a=np.full(4,np.nan);a[:depth]=v
  x=center[0]+(k%cols-(cols-1)/2)*2.7;y=center[1]+((rows-1)/2-k//cols)*1.32
  m=cells(a,x,y,1.05)
  if depth==4 and with_probs:m=VGroup(m,tx('1/16',x,y-.64,16,MUTED,w=1))
  g.add(m)
 return g
def matrix_tex(a,x,y,size=33):
 rows=[' & '.join(f'{int(v)}' if float(v).is_integer() else f'{v:.2f}' for v in row) for row in np.array(a)]
 return eq(r'A=\begin{pmatrix}'+r'\\'.join(rows)+r'\end{pmatrix}',x,y,size,w=5)
def grid(a=np.eye(2),center=(16,0,0),unit=1.1,extent=1.5):
 a=np.array(a);o=np.array(center);g=VGroup()
 def p(v):return o+np.r_[a@np.array(v)*unit,0]
 for v in np.arange(-extent,extent+.01,.5):
  for u,w in [([v,-extent],[v,extent]),([-extent,v],[extent,v])]:
   start,end=p(u),p(w)
   # Singular maps can send a whole grid line to a point.
   if np.linalg.norm(end-start)<1e-5:end=start+np.array([1e-5,1e-5,0])
   g.add(Line(start,end,color=BLUE,stroke_width=1.15,stroke_opacity=.38))
 return g
def reference(center=(16,0,0),w=5.6,h=4.6):
 o=np.array(center);return VGroup(Line(o+[-w/2,0,0],o+[w/2,0,0],color=MUTED,stroke_width=1.1,stroke_opacity=.55),Line(o+[0,-h/2,0],o+[0,h/2,0],color=MUTED,stroke_width=1.1,stroke_opacity=.55))
def unit_square(a=np.eye(2),center=(16,0,0),unit=1.1):
 a=np.array(a);o=np.array(center)
 return Polygon(*[o+np.r_[a@v*unit,0] for v in [np.array([0,0]),np.array([1,0]),np.array([1,1]),np.array([0,1])]],color=BLUE,stroke_width=2.5,fill_color=BLUE,fill_opacity=.12)
def basis(a=np.eye(2),center=(16,0,0),unit=1.1):
 a=np.array(a);o=np.array(center)
 return VGroup(*[arrow(o,o+np.r_[a[:,i]*unit,0],c) for i,c in enumerate([BLUE,GREEN])])
def mini_map(a,x,y):
 return VGroup(reference((x,y,0),3.3,3),grid(a,(x,y,0),.48,1.5),unit_square(a,(x,y,0),.48),basis(a,(x,y,0),.48))
def comparisons():
 g=VGroup()
 for i,(a,name) in enumerate(zip(D['transforms'],['회전과 확대','반대 방향 회전','직선으로 축소'])):
  x=27.7+4.3*i;g.add(VGroup(matrix_tex(a,x,2.4,27),mini_map(a,x,0),tx(name,x,-2.15,23,w=3.8)))
 return g
class Chapter(MovingCameraScene):
 index=1
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1];self.target=self.rec['duration_seconds'];self.audit=[]
  getattr(self,f'shot{self.index}')()
  if self.time<self.target-1e-6:self.wait(self.target-self.time)
  assert abs(self.time-self.target)<1/30+1e-6,(self.time,self.target)
  (R/self.rec['directory']/'layout_audit.json').write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def cam(self,x=0,y=0,w=FW):return self.camera.frame.animate.set(width=w).move_to([x,y,0])
 def ui(self):
  line=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines'][self.index-1]
  cap=VGroup(*[tx(s,size=25,w=12.3) for s in textwrap.wrap(line['text'],width=54,break_long_words=False,break_on_hyphens=False)]).arrange(DOWN,buff=.1).move_to([0,-3.35,0])
  self.audit.append(dict(left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 01  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('행렬을 확률적 대상으로 바라보기',3.8,3.63,19,w=5.7),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  fixed=base.copy().set_z_index(100)
  def pin(m):m.become(base.copy().scale(self.camera.frame.width/FW,about_point=ORIGIN).shift(self.camera.frame.get_center())).set_z_index(100)
  fixed.add_updater(pin);pin(fixed);self.add(fixed)
 def shot1(self):
  self.ui();cell=cells([1,np.nan,np.nan,np.nan],size=2)[0].move_to([0,.4,0]);self.add(cell)
  c=coin(1,0,.4,.9);self.play(ReplacementTransform(cell,c),run_time=.7)
  self.play(c.animate.stretch(.09,0),run_time=.3)
  self.play(c.animate.stretch(1/.09,0),run_time=.3)
  self.wait(.6)
  self.play(c.animate.stretch(.09,0),run_time=.3)
  other=coin(-1,0,.4,.9);other.stretch(.09,0);self.remove(c);self.add(other)
  self.play(other.animate.stretch(1/.09,0),run_time=.3)
  self.wait(.5)
  self.play(ReplacementTransform(other,coin_pair()),run_time=.9)
 def shot2(self):
  self.add(coin_pair());self.ui();m=cells([np.nan]*4,0,-8.75,1.95);coins=row_coins();bs=brackets(0,-8.75,1.95)
  self.add(m,bs);self.play(self.cam(0,-8),run_time=.7)
  self.play(LaggedStart(*[FadeIn(c) for c in coins],lag_ratio=.12),run_time=.5)
  target=built_matrix()
  for i in range(4):
   tag=tx(f'{i+1}번 시행',[-4.5,-1.5,1.5,4.5][i],-5.43,18,MUTED,w=2)
   self.play(FadeIn(tag),Indicate(coins[i],color=GOLD,scale_factor=1.08),run_time=.3)
   moving=coins[i][2].copy();self.add(moving)
   self.play(moving.animate.move_to(target[i].get_center()),m[i][0].animate.set_stroke(BLUE if i!=1 else ORANGE).set_fill(BLUE if i!=1 else ORANGE,opacity=.23),run_time=.6)
   self.remove(moving,m[i]);self.add(target[i])
  self.play(FadeIn(eq(r'A_0=\begin{pmatrix}1&-1\\1&1\end{pmatrix}',0,-10.3,31)),run_time=.4)
 def shot3(self):
  self.camera.frame.move_to([0,-8,0]);self.add(built_matrix(),brackets(0,-8.75,1.95));self.ui()
  current=ensemble(1);self.add(current);self.play(self.cam(16,-8),run_time=.8)
  heading=tx('하나의 원소마다 두 가지 선택',16,-5.1,25);self.add(heading)
  for depth in [2,3,4]:
   nxt=ensemble(depth,with_probs=False)
   self.play(LaggedStart(*[TransformFromCopy(current[k//2],nxt[k]) for k in range(len(nxt))],lag_ratio=.035),run_time=1.2)
   self.remove(current,*list(current),*list(nxt));current=nxt;self.add(current)
  probs=VGroup(*[tx('1/16',*m.get_center()[:2]+np.array([0,-.64]),size=16,c=MUTED,w=1) for m in current])
  self.play(FadeIn(probs),run_time=.7)
  self.play(Transform(heading,eq(r'2^4=16,\qquad P(A=A_k)=\left(\frac12\right)^4=\frac1{16}',16,-5.1,28,w=11)),run_time=.7)
 def shot4(self):
  self.camera.frame.move_to([16,-8,0]);ens=ensemble();self.add(ens);self.ui()
  self.play(ens.animate.scale(.55).move_to([19,-7.7,0]),run_time=1)
  pair=VGroup(coin(-1,11.6,-7.4,.55),coin(1,13.3,-7.4,.55),eq(r'X\in\{-1,1\}',12.45,-9,32),tx('확률변수',12.45,-5.9,25),tx('무작위 행렬',19,-5.9,25),eq(r'A\in\{-1,1\}^{2\times2}',19,-9.8,29))
  self.play(FadeIn(pair),run_time=.8)
  self.play(Indicate(pair[1],color=GOLD),run_time=.6)
  selected=ens[4];outline=SurroundingRectangle(selected,color=GOLD,buff=.1,corner_radius=.1)
  self.play(Create(outline),run_time=.7)
  target=cells(A0,16,-8,2.2);self.play(TransformFromCopy(selected[0],target),FadeOut(pair),FadeOut(ens),FadeOut(outline),run_time=1.1)
  self.add(target);self.play(self.cam(16,-8,11.5),FadeIn(eq(r'A_0=\begin{pmatrix}1&-1\\1&1\end{pmatrix}',16,-5.7,30)),run_time=.8)
 def distribution(self,kind,x,y):
  g=VGroup(Line([x-1.5,y,0],[x+1.5,y,0],color=MUTED,stroke_width=1.2));sx=.65
  if kind=='binary':
   for v in [-1,1]:g.add(Line([x+v*sx,y,0],[x+v*sx,y+1.1,0],color=BLUE,stroke_width=3),Dot([x+v*sx,y+1.1,0],radius=.055,color=BLUE))
  elif kind=='uniform':g.add(Polygon([x-sx,y,0],[x-sx,y+1.1,0],[x+sx,y+1.1,0],[x+sx,y,0],color=BLUE,fill_color=BLUE,fill_opacity=.13,stroke_width=2))
  else:
   xs=np.linspace(-2.3,2.3,100);g.add(VMobject(color=BLUE,stroke_width=2.5).set_points_as_corners([[x+v*sx,y+1.3*np.exp(-v*v/2),0] for v in xs]))
  return g
 def shot5(self):
  self.camera.frame.set(width=11.5).move_to([16,-8,0]);self.add(cells(A0,16,-8,2.2));self.ui()
  self.play(self.cam(16,0),run_time=.8)
  for i,(kind,name,a) in enumerate([('binary','이산분포 · 확률질량',A0),('uniform','균등분포 · 확률밀도',D['uniform']),('normal','정규분포 · 확률밀도',D['normal'])]):
   x=11.6+4.4*i;plot=self.distribution(kind,x,.5);mat=cells(a,x,-1.3,1.5)
   self.play(Create(plot),FadeIn(tx(name,x,2.25,23,w=4)),run_time=.6)
   self.play(LaggedStart(*[FadeIn(m,shift=DOWN*.45) for m in mat],lag_ratio=.13),GrowArrow(arrow([x,.25,0],[x,-.4,0])),run_time=.8)
  self.play(FadeIn(tx('원소를 고르는 분포는 달라도, 행렬을 구성하는 방식은 같다',16,-2.55,22,MUTED,w=12)),run_time=.6)
 def shot6(self):
  self.camera.frame.move_to([16,0,0]);self.ui()
  old=VGroup(*[cells(a,11.6+4.4*i,-1.3,1.5) for i,a in enumerate([A0,D['uniform'],D['normal']])]);self.add(old)
  c=(32,-.3,0);ref=reference(c);gr=grid(np.eye(2),c,.85,1.5);sq=unit_square(np.eye(2),c,.85);vec=basis(np.eye(2),c,.85)
  self.add(ref,gr,sq,vec);self.play(self.cam(29,0,15.2),run_time=.8)
  matrix=cells(A0,25.2,.45,2.25);self.add(matrix);self.play(FadeIn(brackets(25.2,.45,2.25)),FadeIn(tx('행렬의 열 = 기본 벡터가 이동할 위치',29,2.65,26,w=12)),run_time=.6)
  # Highlight columns in the same colors as the vectors representing their images.
  col1=SurroundingRectangle(VGroup(matrix[0],matrix[2]),color=BLUE,buff=.04)
  col2=SurroundingRectangle(VGroup(matrix[1],matrix[3]),color=GREEN,buff=.04)
  self.play(Create(col1),Transform(vec[0],basis(A0,c,.85)[0]),run_time=1.1)
  self.play(FadeIn(eq(r'A_0e_1=\begin{pmatrix}1\\1\end{pmatrix}',25.2,-1.6,31,c=BLUE,w=4)),run_time=.4)
  self.play(Create(col2),Transform(vec[1],basis(A0,c,.85)[1]),run_time=1.1)
  self.play(FadeIn(eq(r'A_0e_2=\begin{pmatrix}-1\\1\end{pmatrix}',29.4,-2.2,31,c=GREEN,w=4)),run_time=.4)
  self.play(Transform(gr,grid(A0,c,.85,1.5)),Transform(sq,unit_square(A0,c,.85)),run_time=1.5)
 def shot7(self):
  self.camera.frame.set(width=15.2).move_to([29,0,0]);self.ui();c=(32,-.3,0)
  mat=matrix_tex(A0,25.2,.6,36);ref=reference(c);gr=grid(A0,c,.85,1.5);sq=unit_square(A0,c,.85);vec=basis(A0,c,.85)
  self.add(mat,ref,gr,sq,vec);self.play(self.cam(29,0),run_time=.6)
  for a in D['transforms'][1:]:
   self.play(Transform(gr,grid(np.eye(2),c,.85,1.5)),Transform(sq,unit_square(np.eye(2),c,.85)),Transform(vec,basis(np.eye(2),c,.85)),run_time=.5)
   self.play(Transform(mat,matrix_tex(a,25.2,.6,36)),run_time=.3)
   self.wait(.2)
   self.play(Transform(gr,grid(a,c,.85,1.5)),Transform(sq,unit_square(a,c,.85)),Transform(vec,basis(a,c,.85)),run_time=1)
  final=comparisons();self.play(FadeOut(mat),FadeOut(ref),FadeOut(gr),FadeOut(sq),FadeOut(vec),FadeIn(final),self.cam(32,0),run_time=.8)
  self.play(FadeIn(tx('가능한 16개 행렬 중 선택한 세 가지 예시',32,-2.65,20,MUTED,w=12)),run_time=.4)
 def shot8(self):
  self.camera.frame.move_to([32,0,0]);comp=comparisons();self.add(comp,tx('가능한 16개 행렬 중 선택한 세 가지 예시',32,-2.65,20,MUTED,w=12));self.ui()
  self.play(LaggedStart(*[Indicate(comp[i][1],color=GOLD,scale_factor=1.04) for i in range(3)],lag_ratio=.15),run_time=1.2)
  question=tx('서로 다른 공간 변환을 어떻게 비교할까?',32,2.6,30,w=12)
  self.play(FadeOut(VGroup(*[comp[i][0] for i in range(3)])),FadeIn(question),run_time=.7)
  self.wait(.6)
  o=np.array([32,-.25,0]);ref=reference(o,7.5,4.5);rays=VGroup(*[arrow(o,o+[2*np.cos(t),2*np.sin(t),0],BLUE) for t in np.linspace(0,2*np.pi,10,endpoint=False)])
  self.play(FadeOut(comp),FadeIn(ref),FadeIn(rays),run_time=1.3)
  self.play(self.cam(32,0,13.2),run_time=.7)
