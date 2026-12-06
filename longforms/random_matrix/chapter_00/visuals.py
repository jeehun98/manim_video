"""Seven independently replaceable shots in one continuous mathematical workspace."""
from pathlib import Path
from functools import lru_cache
import json,textwrap
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
D=np.load(R/'experiments.npz')
BG='#10141e';BLUE='#579bea';ORANGE='#df9b50';GOLD='#e6b44f';INK='#e6eaf2';MUTED='#8593a8'
FW=128/9
config.frame_width=FW;config.frame_height=8;config.background_color=BG
@lru_cache(None)
def _text(s,size,c):return Text(s,font='Malgun Gothic',font_size=size,color=c)
def tx(s,x=0,y=0,size=25,c=INK,w=12):
 m=_text(s,size,c).copy()
 if m.width>w:m.scale_to_fit_width(w)
 return m.move_to([x,y,0])
@lru_cache(None)
def _math(s,size,c):return MathTex(s,font_size=size,color=c)
def eq(s,x=0,y=0,size=36,c=INK,w=10):
 m=_math(s,size,c).copy()
 if m.width>w:m.scale_to_fit_width(w)
 return m.move_to([x,y,0])
def heat(a,x=-3.4,y=.35,size=3,numbers=False):
 n=len(a);g=VGroup();step=size/n
 for i in range(n):
  for j in range(n):
   v=float(a[i,j]);c=BLUE if v>=0 else ORANGE
   cell=Square(side_length=step*.95,stroke_width=0,fill_color=interpolate_color(ManimColor(BG),ManimColor(c),float(np.clip(.15+abs(v)*.3,.15,.88))),fill_opacity=1).move_to([x+(j-(n-1)/2)*step,y+((n-1)/2-i)*step,0])
   if numbers:cell=VGroup(cell,tx(f'{v:.2f}',*cell.get_center()[:2],size=17,w=step*.85))
   g.add(cell)
 return g
def hist(vals,x=3,y=-1.65,w=5.4,h=3.1,theory=False):
 edges=np.linspace(-2.4,2.4,43);counts,_=np.histogram(vals,bins=edges);dens=counts/(len(vals)*np.diff(edges));base=np.array([x-w/2,y,0]);g=VGroup()
 for i,d in enumerate(dens):
  bh=max(.002,d/.37*h);g.add(Rectangle(width=w/42*.92,height=bh,stroke_width=0,fill_color=BLUE,fill_opacity=.55).move_to(base+[(i+.5)*w/42,bh/2,0]))
 g.add(Line(base,base+[w,0,0],color=MUTED,stroke_width=1.5))
 for v in [-2,0,2]:g.add(tx(str(v),x+v*w/4.8,y-.28,19,MUTED,w=.6))
 if theory:g.add(semicircle(x,y,w,h))
 return g
def semicircle(x=3,y=-1.65,w=5.4,h=3.1):
 xs=np.linspace(-2,2,151);return VMobject(color=BLUE,stroke_width=3).set_points_as_corners([[x+v*w/4.8,y+np.sqrt(max(0,4-v*v))/(2*np.pi)/.37*h,0] for v in xs])
def spectrum(vals,x=3,y=-1.65,w=5.4):
 return VGroup(*[Dot([x+v*w/4.8,y,0],radius=.035,color=BLUE) for v in vals])
def arrow(a,b,c=MUTED):return Arrow(a,b,buff=.12,color=c,stroke_width=2,max_tip_length_to_length_ratio=.15)
def at(g,center):return g.shift(np.array(center))
def ellipse_cloud(z,center=(16,-9,0),scale=1.95):
 return VGroup(*[Dot(np.array(center)+[scale*v.real,scale*v.imag,0],radius=.026,color=BLUE,fill_opacity=.8) for v in z])
def coords(center=(16,-9,0)):
 x,y,_=center
 return VGroup(Line([x-4.6,y,0],[x+4.6,y,0],color=MUTED,stroke_opacity=.6),Line([x,y-2,0],[x,y+2,0],color=MUTED,stroke_opacity=.6),tx('Re',x+4.8,y-.25,19,MUTED,w=.5),tx('Im',x+.3,y+1.9,19,MUTED,w=.5))
def initial():return heat(D['raw'],numbers=True)
def matrix_final():return heat(D['heat_trial2'])
def pair_panel():return VGroup(matrix_final(),hist(D['trial2']),semicircle(),tx('n = 1000',-3.4,2.35,27),tx('히트맵: 행렬의 일부',-3.4,-1.65,19,MUTED,w=4),eq(r'\rho(x)=\frac{1}{2\pi}\sqrt{4-x^2}',3,2.35,31),tx('고유값의 확률밀도',3,-2.25,22,MUTED,w=5),arrow([-1.45,.2,0],[-.15,.2,0]))
class Intro(MovingCameraScene):
 index=1
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1]
  self.start=self.rec['start'];self.target_duration=self.rec['duration_seconds'];self.audits=[]
  getattr(self,f'shot{self.index}')()
  remaining=self.target_duration-self.time
  if remaining>1e-6:self.wait(remaining)
  assert abs(self.time-self.target_duration)<1/float(config.frame_rate)+1e-6,(self.time,self.target_duration)
  (R/self.rec['directory']/'layout_audit.json').write_text(json.dumps(self.audits,indent=2),encoding='utf-8')
 def ui(self):
  rec=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines'][self.index-1]
  wraps=textwrap.wrap(rec['text'],width=54,break_long_words=False,break_on_hyphens=False)
  cap=VGroup(*[tx(s,size=25,w=12.3) for s in wraps]).arrange(DOWN,buff=.1).move_to([0,-3.35,0])
  assert cap.height<.9
  self.audits.append(dict(caption=True,left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
  pane=RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.97).move_to([0,-3.35,0])
  base=VGroup(pane,cap)
  if self.index>1:base.add(tx('CHAPTER 00  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('무작위 행렬에서 발견되는 수학적 세계',3.7,3.63,19,w=6),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  fixed=base.copy().set_z_index(100)
  def pin(m):
   f=self.camera.frame;m.become(base.copy().scale(f.width/FW,about_point=ORIGIN).shift(f.get_center())).set_z_index(100)
  fixed.add_updater(pin);pin(fixed);self.add(fixed);self.overlay=fixed
 def cam(self,x=0,y=0,w=FW):return self.camera.frame.animate.set(width=w).move_to([x,y,0])
 def shot1(self):
  matrix=initial();cell=matrix[0];self.camera.frame.set(width=2.5).move_to(cell)
  self.ui();self.add(cell)
  for v in [.19,-.83,float(D['raw'][0,0])]:
   value=VGroup(cell[0].copy(),tx(f'{v:.2f}',*cell.get_center()[:2],size=17,w=.42))
   self.play(Transform(cell,value),run_time=.3)
  self.add(matrix);others=VGroup(*list(matrix)[1:]);others.set_opacity(0)
  self.play(self.cam(),LaggedStart(*[m.animate.set_opacity(1) for m in others],lag_ratio=.008),run_time=2.2)
 def shot2(self):
  matrix=initial();self.add(matrix);self.ui()
  diag=DashedLine(matrix[0].get_center()+[-.25,.25,0],matrix[-1].get_center()+[.25,-.25,0],color=INK,stroke_width=2)
  formula=eq(r'X=X^{\mathsf T}',-3.4,2.35,34)
  self.play(Create(diag),FadeIn(formula),run_time=.6)
  target=heat(D['sym6'],numbers=True)
  self.play(LaggedStart(*[Transform(matrix[6*i+j],target[6*i+j]) for i in range(6) for j in range(i)],lag_ratio=.05),run_time=1.4)
  norm=eq(r'A_n=\frac{X_n}{\sqrt n}',-3.4,2.35,36)
  self.play(Transform(formula,norm),Transform(matrix,heat(D['sym6']/np.sqrt(6),numbers=True)),FadeOut(diag),run_time=1.5)
  ax=hist(D['eig10']);pts=spectrum(D['eig10']);link=arrow([-1.45,.2,0],[-.15,.2,0]);lbl=tx('n = 10',3,2.35,27)
  self.play(GrowArrow(link),FadeIn(pts,shift=RIGHT*.5),self.cam(.5,0,15.2),run_time=1.5)
  self.play(Transform(matrix,heat(D['heat10'])),FadeIn(lbl),ReplacementTransform(pts,ax),run_time=.8)
  for n in [100,1000]:
   self.play(Transform(matrix,heat(D[f'heat{n}'])),Transform(ax,hist(D[f'eig{n}'])),Transform(lbl,tx(f'n = {n}',3,2.35,27)),run_time=1.15)
  self.play(Create(semicircle()),FadeIn(tx('고유값의 확률밀도',3,-2.25,22,MUTED,w=5)),FadeIn(tx('평균 0 · 분산 1 · 대칭 쌍 외 독립',-3.4,-2.25,19,MUTED,w=5)),self.cam(),run_time=1.1)
 def shot3(self):
  # Reconstruct the exact incoming view, then update paired numerical samples.
  matrix=heat(D['heat1000']);h=hist(D['eig1000']);curve=semicircle();lab=tx('n = 1000',3,2.35,27)
  form=eq(r'A_n=\frac{X_n}{\sqrt n}',-3.4,2.35,36)
  self.add(matrix,h,curve,lab,form,arrow([-1.45,.2,0],[-.15,.2,0]),tx('고유값의 확률밀도',3,-2.25,22,MUTED,w=5),tx('평균 0 · 분산 1 · 대칭 쌍 외 독립',-3.4,-2.25,19,MUTED,w=5));self.ui()
  for j in range(3):
   self.play(Transform(matrix,heat(D[f'heat_trial{j}'])),Transform(h,hist(D[f'trial{j}'])),Transform(lab,tx(f'n = 1000  /  시행 {j+1}',3,2.35,26)),run_time=1.15)
  self.play(Indicate(curve,color=INK,scale_factor=1.02),run_time=.65)
 def graph_station(self):
  a=heat(D['sym6'][:4,:4],x=-3.6,y=-8.7,size=2.65,numbers=False)
  loc=[np.array([1.6,-7.3,0]),np.array([4.2,-7.3,0]),np.array([4.2,-8.8,0]),np.array([1.6,-8.8,0])]
  nodes=VGroup(*[VGroup(Circle(radius=.23,color=BLUE,fill_color=BG,fill_opacity=1).move_to(p),tx(str(i+1),*p[:2],size=22)) for i,p in enumerate(loc)])
  edges=VGroup(*[arrow(loc[i],loc[(i+1)%4],BLUE) for i in range(4)])
  return a,loc,nodes,edges
 def shot4(self):
  self.add(pair_panel());self.ui();a,loc,nodes,edges=self.graph_station()
  self.add(a);self.play(self.cam(0,-9),run_time=1.2)
  labels=VGroup(*[eq(s,-3.6+(j-1.5)*.68,-8.7,25,w=.65) for j,s in enumerate([r'a_{12}',r'a_{23}',r'a_{34}',r'a_{41}'])])
  self.play(FadeIn(labels),FadeIn(nodes),run_time=.8)
  self.play(LaggedStart(*[TransformFromCopy(labels[j],edges[j]) for j in range(4)],lag_ratio=.12),run_time=1.6)
  self.remove(*list(edges));edges=self.graph_station()[3];self.add(edges)
  self.play(FadeOut(a),labels.animate.arrange(RIGHT,buff=.16).move_to([-3.5,-7.6,0]),run_time=.6)
  self.play(FadeIn(tx('행렬 원소의 곱',-3.5,-8.3,25)),FadeIn(tx('출발점으로 돌아오는 경로',2.9,-9.35,22,MUTED,w=5)),run_time=.4)
  # Genuine running sample means, shown as time-series rather than exact cancellation.
  def avg(which,x):
   values=D[which];idx=np.linspace(0,len(values)-1,180).astype(int)
   return VMobject(color=BLUE if which=='prod' else GOLD,stroke_width=2).set_points_as_corners([[x-2+j/179*4,-10.7+np.clip(values[k],-.7,1.5)*.5,0] for j,k in enumerate(idx)])
  lines=VGroup(Line([-5.7,-10.7,0],[-1.3,-10.7,0],color=MUTED,stroke_opacity=.4),Line([.7,-10.7,0],[5.1,-10.7,0],color=MUTED,stroke_opacity=.4))
  e1=eq(r'\mathbb E[XY]=0',-3.5,-11.12,31);e2=eq(r'\mathbb E[X^2]=1',2.9,-11.12,31,c=GOLD)
  self.play(FadeIn(lines),Create(avg('prod',-3.5)),FadeIn(e1),run_time=1.3)
  self.play(Create(avg('square',2.9)),FadeIn(e2),Indicate(edges[0]),run_time=1.3)
  self.play(FadeIn(tx('独立'.replace('独立','독립')+' · 평균 0 · 분산 1 / 곡선: 반복 표본 평균',0,-6.5,20,MUTED,w=11)),run_time=.4)
 def shot5(self):
  self.camera.frame.move_to([0,-9,0]);a,loc,nodes,edges=self.graph_station();self.add(a,nodes,edges);self.ui()
  m=heat(D['heat_normal'],x=12.5,y=-8.6,size=2.5);h=at(hist(D['normal'],x=3,y=-1.1,w=4.4,h=1.8,theory=True),[16,-7.7,0])
  label=tx('Gaussian',12.5,-6.6,25)
  self.add(m,h,label)
  self.play(self.cam(16,-9),run_time=.8)
  condition=tx('평균 0 · 분산 1 / 대칭행렬',16,-11.35,20,MUTED)
  self.play(FadeIn(condition),run_time=.25)
  for kind,name in [('uniform','Uniform'),('binary','±1')]:
   self.play(Transform(m,heat(D[f'heat_{kind}'],x=12.5,y=-8.6,size=2.5)),Transform(h,at(hist(D[kind],x=3,y=-1.1,w=4.4,h=1.8,theory=True),[16,-7.7,0])),Transform(label,tx(name,12.5,-6.6,25)),run_time=.9)
  cloud=ellipse_cloud(D['ellipse'][0]);axes=coords();r=tx('ρ = 1.00',16,-6.6,27)
  # Clear the density before introducing the imaginary axis. No semicircle-to-disk morph.
  self.play(FadeOut(m),FadeOut(h),FadeOut(label),FadeOut(condition),FadeIn(axes),FadeIn(cloud),FadeIn(r),run_time=.65)
  for j in [3,6,9,12,16]:
   self.play(Transform(cloud,ellipse_cloud(D['ellipse'][j])),Transform(r,tx(f'ρ = {D["rhos"][j]:.2f}',16,-6.6,27)),run_time=.55)
  self.play(FadeIn(tx('複素'.replace('複素','복소')+'평면의 고유값 · n = 180',16,-10.95,21,MUTED)),run_time=.3)
 def spike_base(self):
  # All spectral points, including the maximum, are finite-matrix eigenvalues.
  x=16;y=-1.6;w=8.3
  g=hist(D['spike'][0][:-1],x=x,y=y,w=w,h=2.1,theory=True)
  # Wider plotting domain so the outlier is shown at its actual eigenvalue.
  def pos(v):return np.array([12.1+(v+2.4)*1.55,y,0])
  g=VGroup(Line(pos(-2.4),pos(4.2),color=MUTED,stroke_width=1.5))
  xs=np.linspace(-2,2,151);g.add(VMobject(color=BLUE,stroke_width=3).set_points_as_corners([pos(v)+[0,np.sqrt(max(0,4-v*v))*1.03,0] for v in xs]))
  for v in [-2,0,2,3,4]:g.add(tx(str(v),pos(v)[0],y-.28,18,MUTED,w=.6))
  g.add(DashedLine(pos(2),pos(2)+[0,2.2,0],color=MUTED,stroke_opacity=.35),tx('반원: 극한 밀도 / 점: 실제 고유값',16,-2.35,19,MUTED,w=10))
  return g,pos
 def shot6(self):
  self.camera.frame.move_to([16,-9,0]);old=ellipse_cloud(D['ellipse'][-1]);self.add(coords(),old);self.ui()
  base,pos=self.spike_base();self.add(base)
  self.play(self.cam(16,0),run_time=.8)
  noise=heat(D['wheat']*np.sqrt(260),x=12.8,y=1.85,size=1.3)
  signal=heat(np.ones((8,8)),x=16,y=1.85,size=1.3)
  for c in signal:c.set_fill(GOLD,opacity=.45)
  observed=noise.copy().move_to([19.2,1.85,0])
  self.play(FadeIn(noise),FadeIn(signal),FadeIn(tx('+',14.4,1.85,32)),FadeIn(tx('=',17.6,1.85,32)),FadeIn(observed),run_time=.8)
  self.play(FadeIn(tx('Noise',12.8,.9,20,BLUE)),FadeIn(tx('Signal',16,.9,20,GOLD)),FadeIn(tx('Observed',19.2,.9,20)),FadeIn(eq(r'M=W+\theta uu^{\mathsf T},\quad \|u\|=1',16,3,29)),run_time=.6)
  dots=VGroup(*[Dot(pos(v),radius=.024,color=BLUE) for v in D['spike'][0][:-1]])
  peak=Dot(pos(D['spike'][0][-1]),radius=.065,color=BLUE);theta=tx('θ = 0.00',20,0,24,w=2)
  self.play(FadeIn(dots),FadeIn(peak),FadeIn(theta),run_time=.5)
  for j in [4,7,10,13,16,20,24]:
   col=GOLD if D['theta'][j]>1.15 else BLUE
   obs=heat((D['wheat']+D['theta'][j]/260)*np.sqrt(260),x=19.2,y=1.85,size=1.3)
   self.play(peak.animate.move_to(pos(D['spike'][j][-1])).set_color(col),Transform(dots,VGroup(*[Dot(pos(v),radius=.024,color=BLUE) for v in D['spike'][j][:-1]])),Transform(theta,tx(f'θ = {D["theta"][j]:.2f}',20,0,24,w=2)),Transform(observed,obs),run_time=.5)
  v=D['spike'][-1,-1];tag=tx('분리된 고유값',pos(v)[0],-.45,23,GOLD,w=3)
  self.play(FadeIn(tag),Create(DashedLine(pos(v),pos(v)+[0,.8,0],color=GOLD)),self.cam(16.3,0,13.6),run_time=.7)
 def shot7(self):
  self.camera.frame.set(width=13.6).move_to([16.3,0,0]);base,pos=self.spike_base();self.add(base,Dot(pos(D['spike'][-1,-1]),radius=.065,color=GOLD));self.ui()
  center=np.array([32,.1,0]);ax=VGroup(Line([27.5,0,0],[36.5,0,0],color=MUTED,stroke_opacity=.45),Line([32,-2,0],[32,2.3,0],color=MUTED,stroke_opacity=.45))
  cloud=VGroup(*[Dot(center+[v[0]*1.4,v[1]*1.4,0],radius=.032,color=BLUE,fill_opacity=.65) for v in D['cloud']])
  pc=Line([28.8,-1.9,0],[35.2,2.1,0],color=GOLD,stroke_width=3)
  label=tx('데이터 분석 · 주성분 방향',32,2.7,29)
  self.add(ax,cloud,pc,label);self.play(self.cam(32,0),run_time=.7)
  self.wait(.65)
  energies=np.array([-1.7,-1.2,-1.01,-.3,.15,.95,1.22,1.75])
  levels=VGroup(*[Line([30.2,v,0],[33.8,v,0],color=BLUE,stroke_width=2.3) for v in energies])
  self.play(FadeOut(cloud),FadeOut(pc),Transform(ax,Line([32,-2.2,0],[32,2.25,0],color=MUTED,stroke_opacity=.5)),FadeIn(levels),Transform(label,tx('양자역학 · 에너지 준위',32,2.7,29)),run_time=.65)
  self.wait(.7)
  # First positive nontrivial zeta-zero ordinates, not fabricated spacing statistics.
  zeros=np.array([14.134725142,21.022039639,25.010857580,30.424876126,32.935061588,37.586178159,40.918719012,43.327073281])
  zdots=VGroup(*[Dot([32,(v-29)/8.5,0],radius=.052,color=BLUE) for v in zeros])
  self.play(ReplacementTransform(levels,zdots),Transform(label,tx('리만 제타함수 · 임계선 위의 영점',32,2.7,28)),FadeIn(eq(r'\operatorname{Re}s=\frac12',34.4,.8,29,w=3)),FadeIn(tx('간격 통계와 GUE의 연결은 추측',32,-2.35,20,MUTED,w=10)),run_time=.65)
  self.wait(.65)
  # Title completes within the supplied 51 seconds, with no extra end card.
  title=VGroup(tx('난수로 만든 행렬에서',32,.65,35,w=11),tx('발견하는 수학적 세계',32,-.15,43,w=11),tx('Random Matrix Theory',32,-1.1,24,BLUE,w=10))
  veil=Rectangle(width=13,height=5.5,stroke_width=0,fill_color=BG,fill_opacity=.96).move_to([32,.1,0])
  self.play(FadeIn(veil),FadeIn(title,shift=UP*.15),run_time=.65)
