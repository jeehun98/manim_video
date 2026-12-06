"""Eigenvectors discovered geometrically, then spectra observed statistically."""
import importlib.util,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('random_matrix_ch01_shared',R.parent/'chapter_01'/'visuals.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
tx,eq,arrow=shared.tx,shared.eq,shared.arrow
BG,BLUE,ORANGE,GOLD,INK,MUTED,GREEN=shared.BG,shared.BLUE,shared.ORANGE,shared.GOLD,shared.INK,shared.MUTED,shared.GREEN
heat=shared.shared.heat
FW=128/9;config.frame_width=FW;config.frame_height=8;config.background_color=BG
D=np.load(R/'experiments.npz');A=D['a'];ROT=D['rotation'];Q=D['q'];O=np.array([1.8,.2,0]);UNIT=.85
def ref(o=O,w=6.4,h=4.7):return shared.reference(o,w,h)
def ellipse(a=A,o=O,u=UNIT,color=BLUE,opacity=1):
 o=np.array(o);return VMobject(color=color,stroke_width=2.2,stroke_opacity=opacity).set_points_smoothly([o+np.r_[np.array(a)@np.array([np.cos(t),np.sin(t)])*u,0] for t in np.linspace(0,2*np.pi,151)])
def vec(v,o=O,u=UNIT,c=BLUE):
 o=np.array(o);delta=np.r_[np.array(v)*u,0]
 if np.linalg.norm(delta)<1e-5:delta=np.array([1e-5,0,0])
 return Arrow(o,o+delta,buff=0,color=c,stroke_width=3,tip_length=.14,max_tip_length_to_length_ratio=.24)
def fan(a=np.eye(2),o=O,c=BLUE):return VGroup(*[vec(np.array(a)@np.array([np.cos(t),np.sin(t)]),o,c=c) for t in np.linspace(0,2*np.pi,16,endpoint=False)])
def directions(o=O):
 o=np.array(o);return VGroup(*[DashedLine(o-np.r_[Q[:,i]*2.8,0],o+np.r_[Q[:,i]*2.8,0],color=c,stroke_opacity=.65,stroke_width=1.5) for i,c in enumerate([GOLD,GREEN])])
def mat(a=A,x=-4.3,y=1.55,size=36,name='A'):
 rows=[' & '.join(f'{v:g}' for v in row) for row in np.array(a)]
 return eq(name+r'=\begin{pmatrix}'+r'\\'.join(rows)+r'\end{pmatrix}',x,y,size,w=4)
def eigenaxis(center=(0,-2.2,0),points=(1,3),w=8):
 o=np.array(center);g=VGroup(Line(o+[-w/2,0,0],o+[w/2,0,0],color=MUTED,stroke_width=1.5))
 def pos(v):return o+[(v-2)*w/5,0,0]
 for v,c in zip(points,[GREEN,GOLD]):g.add(Dot(pos(v),radius=.065,color=c),tx(str(v),pos(v)[0],o[1]-.32,23,c,w=1))
 return g
def eigenview():return VGroup(ref(),ellipse(),directions(),vec(Q[:,0],c=BLUE),vec(3*Q[:,0],c=GOLD),vec(Q[:,1],c=GREEN),mat())
def complex_axes(x=19.3,y=.05):return VGroup(Line([x-2.1,y,0],[x+2.1,y,0],color=MUTED,stroke_opacity=.6),Line([x,y-1.8,0],[x,y+1.8,0],color=MUTED,stroke_opacity=.6),tx('Re',x+2.05,y-.3,18,MUTED,w=.6),tx('Im',x+.3,y+1.9,18,MUTED,w=.6))
def specdots(values,x=51,y=-.8,w=6,limit=22,c=BLUE):
 return VGroup(*[Dot([x+float(v)/limit*w/2,y,0],radius=.032 if len(values)<20 else .022,color=c) for v in values])
def spectral_rows():
 g=VGroup()
 for i in range(3):
  y=1.7-i*1.65;x=60.2
  g.add(VGroup(heat(D[f'trial{i}'][:10,:10],x,y,size=1.25),tx(f'행렬 {i+1}',x,y-.8,18,MUTED,w=2),arrow([x+1,y,0],[x+2,y,0]),Line([63,y,0],[69.8,y,0],color=MUTED,stroke_opacity=.6),specdots(D[f'spec{i}'],66.4,y,6.8),tx(f'고유값 집합 {i+1}',66.4,y-.35,18,MUTED,w=5)))
 return g
class Chapter(MovingCameraScene):
 index=1
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1];self.target_duration=self.rec['duration_seconds'];self.audit=[]
  getattr(self,f'shot{self.index}')()
  if self.time<self.target_duration-1e-6:self.wait(self.target_duration-self.time)
  assert abs(self.time-self.target_duration)<1/30+1e-6,(self.time,self.target_duration)
  (R/self.rec['directory']/'layout_audit.json').write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def cam(self,x=0,y=0,w=FW):return self.camera.frame.animate.set(width=w).move_to([x,y,0])
 def ui(self):
  line=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines'][self.index-1]
  cap=VGroup(*[tx(s,size=25,w=12.3) for s in textwrap.wrap(line['text'],width=54,break_long_words=False,break_on_hyphens=False)]).arrange(DOWN,buff=.1).move_to([0,-3.35,0])
  self.audit.append(dict(left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 02  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('행렬의 구조와 고유값',4.2,3.63,19,w=4.5),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  fixed=base.copy().set_z_index(100)
  def pin(m):m.become(base.copy().scale(self.camera.frame.width/FW,about_point=ORIGIN).shift(self.camera.frame.get_center())).set_z_index(100)
  fixed.add_updater(pin);pin(fixed);self.add(fixed)
 def shot1(self):
  self.ui();self.add(ref());self.play(FadeIn(mat()),run_time=.7)
  circle=ellipse(np.eye(2),color=MUTED,opacity=.55);self.play(Create(circle),run_time=.7)
  self.play(LaggedStart(*[GrowArrow(v) for v in fan()],lag_ratio=.04),run_time=1.3)
  self.play(FadeIn(tx('同じ'.replace('同じ','같은')+' 길이 · 여러 방향',1.8,-2.3,24,MUTED,w=6)),run_time=.5)
 def shot2(self):
  self.ui();f=fan();circle=ellipse(np.eye(2),color=MUTED,opacity=.55);self.add(ref(),mat(),f,circle)
  original=vec([1,0]);output=vec([1,0],c=ORANGE);self.add(original,output)
  self.play(f.animate.set_opacity(.15),run_time=.6)
  self.play(Transform(output,vec([2,1],c=ORANGE)),run_time=1.2)
  self.play(Create(Arc(radius=.53,start_angle=0,angle=np.arctan2(1,2),color=GOLD).shift(O)),FadeIn(eq(r'\begin{pmatrix}1\\0\end{pmatrix}\longmapsto\begin{pmatrix}2\\1\end{pmatrix}',-4.3,-.6,34,w=4)),run_time=.6)
  outfan=fan(A,c=ORANGE).set_opacity(.45)
  self.play(TransformFromCopy(f,outfan),TransformFromCopy(circle,ellipse(A,color=ORANGE)),run_time=1.3)
 def shot3(self):
  self.ui();self.add(ref(),mat(),ellipse(np.eye(2),color=MUTED,opacity=.25),ellipse(A,color=MUTED,opacity=.4))
  theta=ValueTracker(0)
  def pair():
   t=theta.get_value();v=np.array([np.cos(t),np.sin(t)])
   return VGroup(vec(A@v,c=ORANGE),vec(v))
  live=always_redraw(pair);self.add(live)
  angle=DecimalNumber(0,num_decimal_places=0,font_size=27,color=INK).move_to([-4.3,-.25,0]);angle.add_updater(lambda m:m.set_value(theta.get_value()*180/np.pi))
  self.add(tx('入力'.replace('入力','입력')+' 벡터의 각도',-4.3,.35,23,MUTED,w=4),angle,tx('°',-3.7,-.25,24));self.play(theta.animate.set_value(PI/4),run_time=3.1,rate_func=linear)
  ds=directions();self.play(Create(ds[0]),run_time=.6);self.wait(.7)
  self.play(theta.animate.set_value(3*PI/4),run_time=2.2,rate_func=linear)
  self.play(Create(ds[1]),FadeIn(tx('같은 직선 위에 남는 두 방향',-4.1,-1.65,24,GOLD,w=4.5)),run_time=.7)
 def shot4(self):
  self.ui();self.add(ref(),ellipse(A,color=MUTED,opacity=.3),directions(),vec(3*Q[:,0],c=GOLD),vec(Q[:,0]))
  formula=eq(r'Av=\lambda v',-3.8,1.5,47)
  self.play(FadeIn(formula),run_time=.9)
  self.play(FadeIn(tx('고유벡터',-3.8,.4,31,BLUE)),FadeIn(eq(r'v\ne0',-3.8,-.25,33,c=BLUE)),run_time=1)
  self.play(FadeIn(tx('고유값',-3.8,-1.15,31,GOLD)),FadeIn(eq(r'\lambda',-3.8,-1.8,36,c=GOLD)),run_time=1)
  self.play(Indicate(formula,color=GOLD,scale_factor=1.06),run_time=.8)
 def shot5(self):
  self.ui();self.add(ref(),mat(),ellipse(np.eye(2),color=MUTED,opacity=.3),directions())
  first=vec(Q[:,0]);second=vec(Q[:,1],c=GREEN);circle=ellipse(np.eye(2),color=BLUE);self.add(first,second,circle)
  self.play(Transform(first,vec(3*Q[:,0],c=GOLD)),Transform(circle,ellipse(A)),run_time=1.9)
  self.play(Indicate(second,color=GREEN,scale_factor=1.06),run_time=.8)
  # A tiny square marks the orthogonality of the two eigen-directions.
  p=[O,O+np.r_[Q[:,0]*.25,0],O+np.r_[(Q[:,0]+Q[:,1])*.25,0],O+np.r_[Q[:,1]*.25,0]]
  self.play(Create(VMobject(color=INK,stroke_width=1.2).set_points_as_corners(p[1:])),run_time=.5)
  l1=eq(r'\lambda_1=3',4.2,2.2,31,c=GOLD,w=2.5);l2=eq(r'\lambda_2=1',-.5,1.35,30,c=GREEN,w=2.5)
  self.play(FadeIn(l1),FadeIn(l2),run_time=.7)
  axis=eigenaxis();self.play(Create(axis[0]),run_time=.7)
  self.play(TransformFromCopy(l1,VGroup(axis[3],axis[4])),TransformFromCopy(l2,VGroup(axis[1],axis[2])),run_time=1.1)
  self.play(FadeIn(tx('행렬의 고유값',0,-1.7,22,MUTED,w=5)),run_time=.4)
 def shot6(self):
  self.ui();self.add(eigenview(),eigenaxis());o=np.array([12.5,.05,0]);self.add(ref(o,4.4,4.4),ellipse(np.eye(2),o,1.05,color=MUTED,opacity=.4),mat(ROT,12.5,2.65,33,'R'))
  self.play(self.cam(16,0),run_time=.8)
  th=ValueTracker(PI/6)
  def pair():
   v=np.array([np.cos(th.get_value()),np.sin(th.get_value())]);return VGroup(vec(v,o,1.05),vec(ROT@v,o,1.05,ORANGE))
  live=always_redraw(pair);self.add(live)
  self.play(FadeIn(tx('항상 90° 회전',12.5,-1.75,26,GOLD,w=4)),run_time=.6)
  self.play(th.animate.set_value(PI/6+TAU),run_time=3.1,rate_func=linear)
  self.play(FadeIn(complex_axes()),run_time=.8)
  dots=VGroup(Dot([19.3,1.2,0],radius=.07,color=GOLD),Dot([19.3,-1.2,0],radius=.07,color=GOLD),eq('i',19.7,1.2,31,c=GOLD,w=.5),eq('-i',19.75,-1.2,31,c=GOLD,w=.7))
  self.play(FadeIn(dots),FadeIn(tx('벡터의 실수 평면',12.5,-2.4,22,MUTED,w=5)),FadeIn(tx('고유값의 복소평면',19.3,-2.4,22,MUTED,w=5)),run_time=.8)
 def shot7(self):
  self.camera.frame.move_to([16,0,0]);self.ui();m=shared.cells(ROT,12.5,.4,2.25);axes=complex_axes();dots=VGroup(Dot([19.3,1.2,0],radius=.07,color=GOLD),Dot([19.3,-1.2,0],radius=.07,color=GOLD));self.add(m,axes,dots)
  diag=DashedLine([11.3,1.6,0],[13.7,-.8,0],color=MUTED,stroke_width=1.4)
  self.play(Create(diag),Indicate(m[1],color=ORANGE),Indicate(m[2],color=BLUE),run_time=1)
  self.play(Transform(m,shared.cells(A,12.5,.4,2.25)),run_time=1.1)
  self.play(Indicate(m[1],color=GOLD),Indicate(m[2],color=GOLD),run_time=.7)
  self.play(FadeIn(eq(r'A=A^{\mathsf T}',12.5,-1.6,35)),run_time=.6)
  target=eigenaxis((19.3,.05,0),w=4.5)
  self.play(FadeOut(axes),FadeOut(dots),FadeIn(target),run_time=1)
  self.play(FadeIn(eq(r'A\in\mathbb R^{n\times n},\quad A=A^{\mathsf T}\ \Longrightarrow\ \lambda_i\in\mathbb R',16,2.65,30,w=12)),run_time=.7)
 def shot8(self):
  self.camera.frame.move_to([16,0,0]);self.add(mat(A,12.5,.4),eigenaxis((19.3,.05,0),w=4.5));self.ui()
  o=np.array([33,.25,0]);basislines=directions(o);shape=ellipse(A,o,.72);circle=ellipse(np.eye(2),o,.72,color=MUTED,opacity=.4)
  group=VGroup(basislines,shape,circle,vec(3*Q[:,0],o,.72,GOLD),vec(Q[:,1],o,.72,GREEN))
  self.add(group);self.play(self.cam(32,0),run_time=.9)
  self.play(FadeIn(tx('고유벡터 방향을 좌표축으로',32,2.7,29)),run_time=.6)
  self.play(Rotate(group,-PI/4,about_point=o),run_time=1.6)
  formula=eq(r'A=Q\begin{pmatrix}3&0\\0&1\end{pmatrix}Q^{\mathsf T}',28.1,.5,30,w=4)
  self.play(FadeIn(formula),run_time=.6)
  # New eigenvalues represent genuinely different matrices, not just a new view.
  label=tx('같은 행렬 · 새로운 좌표 표현',32,-2.2,23,MUTED,w=11);self.play(FadeIn(label),run_time=.4)
  self.play(Transform(label,tx('고유값을 바꾸면 행렬 자체도 바뀝니다',32,-2.2,23,GOLD,w=11)),run_time=.5)
  for l1,l2 in [(2.5,1),(2.5,-.6)]:
   newa=Q@np.diag([l1,l2])@Q.T
   newgroup=VGroup(directions(o).rotate(-PI/4,about_point=o),ellipse(np.diag([l1,l2]),o,.72),circle.copy(),vec([l1,0],o,.72,GOLD),vec([0,l2],o,.72,GREEN))
   self.play(Transform(group,newgroup),Transform(formula,mat(newa,28.1,.5,30)),run_time=1.05)
  self.play(FadeIn(eq(r'D=\operatorname{diag}(2.5,-0.6)',35.2,-1.55,29,w=5)),run_time=.5)
 def shot9(self):
  self.camera.frame.move_to([32,0,0]);self.add(ellipse(np.diag([2.5,-.6]),(32,.25,0),.72));self.ui()
  self.play(self.cam(48,0),run_time=.7)
  m=heat(A,45,0,size=2.4,numbers=True);line=Line([47.5,-.6,0],[53.5,-.6,0],color=MUTED,stroke_width=1.4);dots=specdots([1,3],50.5,-.6);label=tx('2 × 2  →  2개 고유값',48,2.65,28)
  self.play(FadeIn(m),FadeIn(line),FadeIn(dots),FadeIn(label),run_time=.6)
  for n in [10,100]:
   self.play(Transform(m,heat(D[f'm{n}'][:10,:10],45,0,size=2.4)),Transform(dots,specdots(D[f'e{n}'],50.5,-.6)),Transform(label,tx(f'{n} × {n}  →  {n}개 실수 고유값',48,2.65,28)),run_time=.8)
  self.play(FadeIn(tx('중복을 포함해 n개 · 히트맵은 큰 행렬의 일부',48,-2.3,22,MUTED,w=12)),run_time=.6)
 def shot10(self):
  self.camera.frame.move_to([48,0,0]);self.add(heat(D['m100'][:10,:10],45,0,size=2.4),specdots(D['e100'],50.5,-.6));self.ui();rows=spectral_rows();self.add(rows)
  self.play(self.cam(64,0),run_time=.8)
  info=tx('10,000개 원소  →  100개 고유값',64,2.75,28,w=12);self.play(FadeIn(info),run_time=.7)
  self.play(LaggedStart(*[Indicate(row[4],color=INK,scale_factor=1.04) for row in rows],lag_ratio=.2),run_time=1.2)
  self.play(Transform(info,tx('스펙트럼: 중복을 포함한 고유값들의 모음',64,2.75,26,w=12)),run_time=.7)
  # Keep all three rows visible, without cropping matrix labels into the caption band.
  self.play(self.cam(65,0,14.8),run_time=.8)
