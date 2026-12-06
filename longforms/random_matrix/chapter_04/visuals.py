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
D=np.load(R/'experiments.npz');A=D['a'];A2=D['a2']
def hist(j=0,x=2.6,y=-1.7,w=6.6,h=3.6):
 vals=D[f'tspec{j}'];counts,_=np.histogram(vals,bins=D['bins']);density=counts/(len(vals)*.2);g=VGroup()
 for i,v in enumerate(density):
  hh=max(.001,float(v)/.45*h)
  g.add(Rectangle(width=w/26,height=hh,color=BLUE,stroke_width=.5,fill_color=BLUE,fill_opacity=.5 if v else 0,stroke_opacity=1 if v else 0).move_to([x+(i-12.5)*w/26,y+hh/2,0]))
 g.add(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1.2))
 for v in [-2,0,2]:g.add(tx(str(v),x+v/5.2*w,y-.3,18,MUTED,w=.8))
 return g
def curve(x=2.6,y=-1.7,w=6.6,h=3.6):
 return VMobject(color=GOLD,stroke_width=2.5).set_points_as_corners([[x+v/5.2*w,y+np.sqrt(max(0,4-v*v))/(2*np.pi)/.45*h,0] for v in np.linspace(-2,2,151)])
def matrix(a=A,x=-3.4,y=.7,size=2.25,symbolic=False):
 a=np.array(a);n=len(a);g=VGroup();step=size/n
 for i in range(n):
  for j in range(n):
   c=GOLD if i==j else MUTED;p=[x+(j-(n-1)/2)*step,y+((n-1)/2-i)*step,0]
   rect=RoundedRectangle(width=step*.94,height=step*.94,corner_radius=.05,stroke_color=c,stroke_width=.7,fill_color=c,fill_opacity=.18 if i==j else .07).move_to(p)
   s=str(a[i,j]) if symbolic else f'{a[i,j]:g}'
   g.add(VGroup(rect,eq(s,*p[:2],size=35 if n==2 else 25,c=c,w=step*.85)))
 return g
def symbolic3(x,y,size=2.2):return matrix(np.array([['a','b','c'],['b','d','e'],['c','e','f']]),x,y,size,True)
def axis(vals=(1,3),x=3.2,y=.5,w=5.3,maximum=4):
 g=VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1.2))
 for v in [0,maximum]:g.add(tx(str(v),x-w/2+v/maximum*w,y-.3,18,MUTED,w=.7))
 for v in vals:
  xx=x-w/2+v/maximum*w;g.add(Dot([xx,y,0],radius=.065,color=BLUE),tx(f'{v:g}',xx,y+.35,24,BLUE,w=1))
 return g
def stage_trace():return VGroup(matrix(),axis(),eq(r'A=\begin{pmatrix}2&1\\1&2\end{pmatrix}',-3.4,2.55,31),tx('행렬 내부의 계산',-3.4,-1.05,23,MUTED,w=5),tx('고유값에서 계산',3.2,-1.05,23,MUTED,w=5))
def moment_formula(x=0,y=0,size=40):return eq(r'm_k(A)=\frac1n\operatorname{Tr}(A^k)=\frac1n\sum_{i=1}^n\lambda_i^k',x,y,size,w=12)
def spectrum(vals,x=51,y=.5,w=6,limit=22):return VGroup(*[Dot([x+float(v)/limit*w/2,y,0],radius=.026,color=BLUE) for v in vals])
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
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 04  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('대각합과 모멘트',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  fixed=base.copy().set_z_index(100)
  def pin(m):m.become(base.copy().scale(self.camera.frame.width/FW,about_point=ORIGIN).shift(self.camera.frame.get_center())).set_z_index(100)
  fixed.add_updater(pin);pin(fixed);self.add(fixed)
 def shot1(self):
  self.ui();h=hist();self.add(h,curve())
  def local(j):
   vals=D[f'tspec{j}'];vals=vals[(vals>-.1)&(vals<.1)]
   return VGroup(Line([-5.6,.65,0],[-1.1,.65,0],color=MUTED),*[Dot([-3.35+float(v)/.2*4.5,.65,0],radius=.035,color=BLUE) for v in vals])
  pts=local(0);self.add(pts,tx('중앙 구간의 고유값',-3.35,1.6,25,MUTED,w=4.8));self.play(Transform(pts,local(1)),Transform(h,hist(1)),run_time=1.3)
  self.play(Transform(pts,local(2)),Transform(h,hist(2)),run_time=1.3)
  self.play(FadeIn(tx('개별 위치에서 전체 분포로',0,-2.45,26,w=12)),run_time=.7)
 def shot2(self):
  self.ui();self.add(hist(),curve())
  self.play(FadeIn(eq(r'\frac1n\sum_i\lambda_i',-3.5,1.5,39)),FadeIn(tx('평균',-3.5,.65,27,GOLD)),run_time=.8)
  self.play(FadeIn(eq(r'\frac1n\sum_i\lambda_i^2',-3.5,-.35,39)),FadeIn(tx('제곱 평균',-3.5,-1.25,27,BLUE)),run_time=.8)
  self.play(FadeIn(tx('고유값을 구하지 않고 직접 계산할 수 있을까?',0,-2.45,27,w=12)),run_time=.8)
 def shot3(self):
  self.ui();m=heat(D['m5'],x=-3,y=.3,size=2.8,numbers=True);self.add(m)
  diag_indices=[0,6,12,18,24];highlight=VGroup(*[SurroundingRectangle(m[k],color=GOLD,buff=.02,stroke_width=2) for k in diag_indices])
  self.play(LaggedStart(*[Create(h) for h in highlight],lag_ratio=.12),run_time=.8)
  terms=VGroup(*[eq(r'a_{'+str(i)+str(i)+'}',size=28,c=GOLD) for i in range(1,6)]).arrange(RIGHT,buff=.2).move_to([2.6,.5,0])
  self.play(LaggedStart(*[TransformFromCopy(m[k],terms[j]) for j,k in enumerate(diag_indices)],lag_ratio=.1),run_time=1.1)
  self.play(ReplacementTransform(terms,eq(r'a_{11}+a_{22}+\cdots+a_{55}',2.6,.5,32,c=GOLD,w=6)),run_time=.5)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A)=a_{11}+a_{22}+\cdots+a_{nn}',0,-1.8,35)),FadeIn(tx('주대각선의 합 · Trace',0,2.65,29,GOLD)),run_time=.7)
 def shot4(self):
  self.ui();g=stage_trace();self.add(g)
  l=eq('2+2',-3.4,-1.8,39,c=GOLD);r=eq('1+3',3.2,-1.8,39,c=BLUE)
  self.play(TransformFromCopy(VGroup(g[0][0],g[0][3]),l),FadeIn(r),run_time=1.2)
  self.play(Transform(l,eq('4',-3.4,-1.8,45,c=GOLD)),Transform(r,eq('4',3.2,-1.8,45,c=BLUE)),run_time=.9)
  self.play(l.animate.move_to([-.35,-1.8,0]),r.animate.move_to([.35,-1.8,0]),run_time=.9)
  self.play(FadeOut(r),l.animate.move_to([0,-1.8,0]),run_time=.5)
  self.play(FadeOut(g[2]),run_time=.3)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A)=\sum_i\lambda_i',0,2.55,36)),run_time=.5)
 def shot5(self):
  self.ui();m=matrix();ax=axis(maximum=10);self.add(m,ax);self.play(Transform(m,matrix(A2)),run_time=1)
  self.play(FadeIn(eq(r'2\cdot2+1\cdot1=5',-3.4,-1.1,31,c=GOLD)),run_time=.6)
  self.play(Transform(ax,axis((1,9),maximum=10)),run_time=1.3)
  self.play(FadeIn(eq(r'5+5=10',-3.4,-1.9,36,c=GOLD)),FadeIn(eq('1+9=10',3.2,-1.9,36,c=BLUE)),run_time=.8)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A^2)=\sum_i\lambda_i^2',0,2.55,36)),run_time=.7)
 def shot6(self):
  self.ui();form=eq(r'\operatorname{Tr}(A^2)=\sum_i\lambda_i^2',0,.6,46);self.add(form)
  self.play(TransformMatchingTex(form,eq(r'\operatorname{Tr}(A^3)=\sum_i\lambda_i^3',0,.6,46)),run_time=.6)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A^k)=\sum_{i=1}^n\lambda_i^k',0,-1.2,43,c=GOLD)),run_time=.7)
 def shot7(self):
  self.ui();self.add(eq(r'\operatorname{Tr}(A^k)=\sum_i\lambda_i^k',0,2.5,38))
  l=eq(r'\operatorname{Tr}(A^k)',-3.5,.8,42,c=GOLD);r=eq(r'\sum_i\lambda_i^k',3.5,.8,42,c=BLUE);self.play(FadeIn(l),FadeIn(r),run_time=.8)
  self.play(Transform(l,eq(r'\frac1n\operatorname{Tr}(A^k)',-3.5,.8,42,c=GOLD)),Transform(r,eq(r'\frac1n\sum_i\lambda_i^k',3.5,.8,42,c=BLUE)),run_time=1.2)
  self.play(FadeIn(tx('행렬 내부의 계산',-3.5,-.35,26,MUTED)),FadeIn(tx('고유값의 거듭제곱 평균',3.5,-.35,26,MUTED)),run_time=.7)
  self.play(FadeIn(moment_formula(0,-1.65,38)),run_time=1)
  self.play(FadeIn(tx('모멘트 · Moment',0,1.75,31,GOLD)),run_time=.8)
 def shot8(self):
  self.ui();self.play(self.cam(16,0),run_time=.7)
  vals=D['spread'];base=Line([10.4,.25,0],[21.6,.25,0],color=MUTED,stroke_width=1.4);self.add(base,DashedLine([16,-.3,0],[16,2.1,0],color=GOLD,stroke_opacity=.5))
  def dots(scale):return VGroup(*[Dot([16+v*scale*2.3,.25,0],radius=.065,color=BLUE) for v in vals])
  pts=dots(.4);self.add(pts)
  self.play(FadeIn(tx('원점으로부터의 제곱 거리',16,2.6,29)),run_time=.5)
  stats=VGroup(eq(r'm_1=0',12.6,-1.55,35,c=MUTED),eq(f'm_2={np.mean((vals*.4)**2):.3f}',19.3,-1.55,35,c=GOLD));self.add(stats)
  self.play(Transform(pts,dots(1)),Transform(stats[1],eq(f'm_2={np.mean(vals**2):.3f}',19.3,-1.55,35,c=GOLD)),run_time=2)
  lines=VGroup(*[Line([16,-.3-i*.17,0],[16+v*2.3,-.3-i*.17,0],color=GOLD,stroke_width=1.2,stroke_opacity=.5) for i,v in enumerate(vals[:4])])
  self.play(Create(lines),run_time=.8)
  self.play(FadeIn(tx('평균이 같아도 원점 기준 제곱평균은 달라집니다',16,-2.5,24,MUTED,w=12)),run_time=.6)
 def shot9(self):
  self.camera.frame.move_to([16,0,0]);self.ui();m1=symbolic3(12.5,.5);m2=symbolic3(19.5,.5);self.add(m1)
  self.play(TransformFromCopy(m1,m2),FadeIn(tx('×',16,.5,39)),run_time=.8)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A^2)',16,2.6,39,c=GOLD)),run_time=.6)
  self.play(FadeIn(eq(r'(A^2)_{11}=a^2+b^2+c^2',16,-1.75,37)),run_time=.8)
 def shot10(self):
  self.camera.frame.move_to([16,0,0]);self.ui();left=symbolic3(12.5,.5);right=symbolic3(19.5,.5);self.add(left,right,tx('×',16,.5,39))
  row=SurroundingRectangle(VGroup(*list(left)[:3]),color=GOLD,buff=.04);col=SurroundingRectangle(VGroup(*[right[i] for i in [0,3,6]]),color=GOLD,buff=.04)
  self.play(Create(row),Create(col),run_time=.7)
  expr=eq(r'a\cdot a+b\cdot b+c\cdot c',16,-1.15,35,c=GOLD)
  self.play(FadeIn(expr),run_time=.6)
  self.play(Transform(expr,eq(r'a^2+b^2+c^2',16,-1.15,37,c=GOLD)),run_time=.6)
  self.play(FadeIn(eq(r'\operatorname{Tr}(A^2)=\sum_{i,j}a_{ij}a_{ji}=\sum_{i,j}a_{ij}^2',16,-2.3,32,w=12)),run_time=.8)
 def shot11(self):
  self.camera.frame.move_to([16,0,0]);self.ui();self.play(self.cam(32,0),run_time=.7)
  m=heat(D['m5'],x=28.3,y=.45,size=2.6,numbers=True);self.add(m)
  self.play(FadeIn(eq(r'\mathbb E[a_{ij}^2]=1',35.2,1.35,42,c=GOLD)),run_time=.7)
  self.play(FadeIn(eq(r'\sum_{i,j}\mathbb E[a_{ij}^2]=n^2',35.2,-.1,35,w=5.7)),run_time=.8)
  self.play(FadeIn(eq(r'\mathbb E[m_2(A)]=\frac{n^2}{n}=n',32,-1.8,41,c=GOLD)),run_time=.8)
  self.play(FadeIn(tx('평균 0 · 분산 1 / 총 n²개 위치 · 대칭 위치 모두 포함',32,2.65,25,w=12)),run_time=.5)
  self.play(FadeIn(tx('기댓값의 선형성: 모든 위치가 독립일 필요는 없습니다',32,-2.55,21,MUTED,w=12)),run_time=.5)
 def shot12(self):
  self.camera.frame.move_to([32,0,0]);self.ui();self.add(eq(r'\mathbb E[m_2(A)]=n',32,1,40,c=GOLD));self.play(self.cam(48,0),run_time=.7)
  mat=heat(D['m100'][:10,:10],x=44.1,y=.6,size=2.4);dots=spectrum(D['e100']);line=Line([48,.5,0],[54,.5,0],color=MUTED);self.add(mat,dots,line)
  f=eq(r'W=\frac{A}{\sqrt n}',44.1,-1.25,36);self.play(FadeIn(f),run_time=.6)
  formula=eq(r'\lambda_i^2\longmapsto\frac{\lambda_i^2}{n}',51,2.4,35,w=5)
  self.play(FadeIn(formula),run_time=.6)
  self.play(Transform(dots,spectrum(D['e100']/10)),Transform(mat,heat(D['m100'][:10,:10]/10,x=44.1,y=.6,size=2.4)),run_time=1.4)
  self.play(FadeIn(eq(r'\mathbb E[m_2(W)]=\frac1n\mathbb E[m_2(A)]=1',48,-2.25,37,c=GOLD,w=12)),run_time=.8)
  self.play(FadeIn(eq(r'n=10,50,100:\quad\mathbb E[m_2(W_n)]=1',51,-1.1,27,w=6)),run_time=.6)
  sample=float(np.sum(D['m100']**2)/10000)
  self.play(FadeIn(tx(f'n=100 · 표본 m₂(W)={sample:.3f} / 이론적 기댓값=1',48,2.9,20,MUTED,w=12)),run_time=.5)
 def shot13(self):
  self.camera.frame.move_to([48,0,0]);self.ui();self.add(moment_formula(48,2.6,32))
  self.play(FadeIn(eq(r'm_4(W)=\frac1n\operatorname{Tr}(W^4)',48,1.4,40,c=GOLD)),run_time=.6)
  terms=VGroup(*[eq(s,size=42,c=GOLD) for s in [r'w_{ij}',r'w_{jk}',r'w_{kl}',r'w_{li}']]).arrange(RIGHT,buff=.55).move_to([48,-.1,0])
  self.play(LaggedStart(*[FadeIn(t,shift=UP*.15) for t in terms],lag_ratio=.18),run_time=1.1)
  self.play(FadeIn(eq(r'\operatorname{Tr}(W^4)=\sum_{i,j,k,l}w_{ij}w_{jk}w_{kl}w_{li}',48,-1.75,31,w=12)),run_time=.7)
  self.play(self.cam(48,0,13.4),run_time=.6)
