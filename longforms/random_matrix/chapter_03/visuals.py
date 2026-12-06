"""Real Gaussian symmetric experiments, normalized spectra, empirical densities."""
from pathlib import Path
import importlib.util,json,textwrap
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rm_common',R.parent/'chapter_00'/'visuals.py');common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
tx,eq,heat,arrow=common.tx,common.eq,common.heat,common.arrow
BG,BLUE,ORANGE,GOLD,INK,MUTED=common.BG,common.BLUE,common.ORANGE,common.GOLD,common.INK,common.MUTED
FW=128/9;config.frame_width=FW;config.frame_height=8;config.background_color=BG
D=np.load(R/'experiments.npz');BINS=D['bins'];DX=.2
def empty(x=2.5,y=.2,size=3):
 return VGroup(*[Square(side_length=size/5*.95,stroke_color=MUTED,stroke_width=.8,fill_color=MUTED,fill_opacity=.04).move_to([x+(j-2)*size/5,y+(2-i)*size/5,0]) for i in range(5) for j in range(5)])
def diag(x=2.5,y=.2,size=3):return DashedLine([x-size/2,y+size/2,0],[x+size/2,y-size/2,0],color=GOLD,stroke_width=1.5)
def normal(x=-3.5,y=-.9,w=3.6,h=1.7):
 xs=np.linspace(-3,3,101)
 return VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1.3),VMobject(color=BLUE,stroke_width=2.5).set_points_as_corners([[x+v*w/6,y+h*np.exp(-v*v/2),0] for v in xs]))
def rows(normalized=False,limit=22,ranges=False):
 g=VGroup()
 for i,n in enumerate([5,10,50,100]):
  y=2.05-i*1.28;v=D[f'e{n}']/np.sqrt(n) if normalized else D[f'e{n}'];x=18.1;w=8.8
  row=VGroup(tx(f'n = {n}',10.7,y,22,w=1.8),Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1.1,stroke_opacity=.5))
  if ranges:
   lo,hi=x+v[0]/limit*w/2,x+v[-1]/limit*w/2
   row.add(Line([lo,y,0],[hi,y,0],color=BLUE,stroke_width=5,stroke_opacity=.5),Dot([lo,y,0],radius=.05,color=BLUE),Dot([hi,y,0],radius=.05,color=BLUE),tx(f'{v[0]:.2f}',lo,y+.28,17,MUTED,w=1.5),tx(f'{v[-1]:.2f}',hi,y-.28,17,MUTED,w=1.5))
  else:row.add(VGroup(*[Dot([x+float(z)/limit*w/2,y,0],radius=.04 if n<11 else .025,color=BLUE) for z in v]))
  if not ranges:row.add(heat(D[f'm{n}'][:min(n,10),:min(n,10)],x=12.3,y=y,size=.85))
  g.add(row)
 return g
def ticks(limit=22):
 return VGroup(*[tx(str(v),18.1+v/limit*4.4,-2.3,19,MUTED,w=.9) for v in ([-20,0,20] if limit>5 else [-2,0,2])])
def chart_axes(x=35,y=-1.6,w=7,h=3.7):
 g=VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1.3),Line([x-w/2,y,0],[x-w/2,y+h,0],color=MUTED,stroke_width=1.3))
 for v in [-2,-1,0,1,2]:g.add(tx(str(v),x+v/5.2*w,y-.3,19,MUTED,w=.7))
 for v in [.1,.2,.3,.4]:
  yy=y+v/.45*h;g.add(Line([x-w/2,yy,0],[x+w/2,yy,0],color=MUTED,stroke_width=.6,stroke_opacity=.15),tx(f'{v:.1f}',x-w/2-.32,yy,17,MUTED,w=.6))
 return g
def bars(key='w100',x=35,y=-1.6,w=7,h=3.7,opacity=.55):
 vals=D[f'density_{key}'];g=VGroup()
 for j,d in enumerate(vals):
  height=max(.001,float(d)/.45*h)
  # Full bin width: the mathematical areas sum exactly to one.
  g.add(Rectangle(width=w/26,height=height,stroke_width=.6,stroke_color=BLUE,fill_color=BLUE,fill_opacity=opacity).move_to([x+(j-12.5)*w/26,y+height/2,0]))
 return g
def points(key='w100',x=35,y=-1.6,w=7):return VGroup(*[Dot([x+float(v)/5.2*w,y,0],radius=.025,color=BLUE) for v in D[key]])
def curve(x=35,y=-1.6,w=7,h=3.7):
 xs=np.linspace(-2,2,151);return VMobject(color=GOLD,stroke_width=3).set_points_as_corners([[x+v/5.2*w,y+np.sqrt(max(0,4-v*v))/(2*np.pi)/.45*h,0] for v in xs])
def panel(key='w1000',trial=None):
 matrix=D['m1000'] if trial is None else D[f'trial{trial}']
 return VGroup(heat(matrix[:10,:10],x=28.1,y=.3,size=2.4),chart_axes(),bars(key),tx('1000 × 1000',28.1,2.35,25),tx('히트맵: 행렬의 일부',28.1,-1.35,19,MUTED,w=4),arrow([29.7,.2,0],[30.7,.2,0]))
class Chapter(MovingCameraScene):
 index=1
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1];self.target_duration=self.rec['duration_seconds'];self.audit=[]
  getattr(self,f'shot{self.index}')()
  if self.time<self.target_duration-1e-6:
   # Static Wait truncates duration/dt; guard against a floating-point 17.999…
   # becoming 17 frames when precisely 18 remain.
   remaining=round((self.target_duration-self.time)*float(config.frame_rate))
   self.wait((remaining+1e-5)/float(config.frame_rate))
  assert abs(self.time-self.target_duration)<1/30+1e-6,(self.time,self.target_duration)
  (R/self.rec['directory']/'layout_audit.json').write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def cam(self,x=0,y=0,w=FW):return self.camera.frame.animate.set(width=w).move_to([x,y,0])
 def ui(self):
  line=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines'][self.index-1]
  cap=VGroup(*[tx(s,size=25,w=12.3) for s in textwrap.wrap(line['text'],width=54,break_long_words=False,break_on_hyphens=False)]).arrange(DOWN,buff=.1).move_to([0,-3.35,0])
  self.audit.append(dict(left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 03  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('위그너 반원 법칙',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  fixed=base.copy().set_z_index(100)
  def pin(m):m.become(base.copy().scale(self.camera.frame.width/FW,about_point=ORIGIN).shift(self.camera.frame.get_center())).set_z_index(100)
  fixed.add_updater(pin);pin(fixed);self.add(fixed)
 def shot1(self):
  self.ui();m=empty(x=0,size=3.3);self.play(FadeIn(m),run_time=.7);self.play(Create(diag(x=0,size=3.3)),FadeIn(tx('5 × 5',3,.2,32)),run_time=.7)
 def shot2(self):
  self.ui();m=empty(x=0,size=3.3);dl=diag(x=0,size=3.3);self.add(m,dl)
  target=empty();self.play(Transform(m,target),Transform(dl,diag()),FadeIn(normal()),run_time=1.1)
  self.play(FadeIn(eq(r'\mathcal N(0,1)',-3.5,1.7,35)),FadeIn(tx('평균 0 · 분산 1',-3.5,-1.45,23,MUTED,w=4)),run_time=.8)
  actual=heat(D['m5'],x=2.5,y=.2,size=3,numbers=True)
  uppers=[(i,j) for i in range(5) for j in range(i,5)]
  self.play(LaggedStart(*[Transform(m[5*i+j],actual[5*i+j]) for i,j in uppers],lag_ratio=.11),run_time=3.2)
  self.play(FadeIn(tx('15개 독립 추출',-3.5,-2.1,24,GOLD,w=4)),run_time=.5)
  self.play(LaggedStart(*[TransformFromCopy(m[5*i+j],actual[5*j+i]) for i,j in uppers if i<j],lag_ratio=.08),run_time=2.2)
  self.remove(m,*list(actual));self.add(actual,dl)
  self.play(Indicate(VGroup(actual[2],actual[10]),color=GOLD,scale_factor=1.03),FadeIn(eq(r'a_{ji}=a_{ij}',2.5,-2.1,32)),run_time=.9)
 def shot3(self):
  self.ui();self.add(heat(D['m5'],x=2.5,y=.2,size=3,numbers=True),diag())
  allrows=rows();self.add(allrows[0]);self.play(self.cam(16,0),run_time=.8)
  for i in range(1,4):self.play(FadeIn(allrows[i],shift=DOWN*.2),run_time=1.3)
  self.play(FadeIn(ticks()),FadeIn(tx('동일한 실수축 눈금 · 정규화 전',16,2.9,25,MUTED,w=11)),run_time=.7)
 def shot4(self):
  self.camera.frame.move_to([16,0,0]);self.ui();g=rows();self.add(g,ticks())
  ranges=rows(ranges=True);self.play(Transform(g,ranges),run_time=1.7)
  self.play(FadeIn(tx('실제로 계산한 최소·최대 고유값',16,2.9,26,w=12)),run_time=.6)
  self.play(LaggedStart(*[Indicate(ranges[i][2],color=GOLD,scale_factor=1.02) for i in range(4)],lag_ratio=.12),run_time=1)
 def shot5(self):
  self.camera.frame.move_to([16,0,0]);self.ui();g=rows(ranges=True);tk=ticks();self.add(g,tk)
  title=eq(r'W_n=\frac{A_n}{\sqrt n},\qquad \lambda_i(W_n)=\frac{\lambda_i(A_n)}{\sqrt n}',16,2.85,32,w=12)
  self.play(FadeIn(title),run_time=.8)
  # Show actual entry values as well as the operation on the spectrum.
  before=float(D['m5'][0,0]);sample=tx(f'a₁₁ = {before:.2f}  →  {before/np.sqrt(5):.2f}',16,-2.62,21,MUTED,w=9)
  self.play(FadeIn(sample),run_time=.6);self.wait(1)
  self.play(Transform(g,rows(normalized=True,limit=22,ranges=True)),run_time=2.4)
  self.wait(.8)
  self.play(Transform(g,rows(normalized=True,limit=2.6,ranges=True)),Transform(tk,ticks(2.6)),run_time=1.1)
  self.play(Transform(sample,tx('값을 먼저 정규화한 뒤, 눈금을 확대했습니다',16,-2.62,21,MUTED,w=11)),run_time=.5)
 def shot6(self):
  self.camera.frame.move_to([16,0,0]);self.ui();self.add(rows(True,2.6),ticks(2.6));p=points();ax=chart_axes();self.add(p,ax)
  self.play(self.cam(32,0),run_time=.8)
  boundaries=VGroup(*[Line([35+v/5.2*7,-1.6,0],[35+v/5.2*7,1.9,0],color=MUTED,stroke_width=.6,stroke_opacity=.18) for v in BINS])
  self.play(Create(boundaries),run_time=.7)
  vals=D['w100'];counters=np.zeros(26,dtype=int);stacked=VGroup()
  for v in vals:
   j=int(np.clip(np.searchsorted(BINS,v,side='right')-1,0,25));height=counters[j];counters[j]+=1
   stacked.add(Dot([35+(j-12.5)*7/26,-1.53+height*.105,0],radius=.026,color=BLUE))
  self.play(Transform(p,stacked),run_time=1.2)
  self.play(ReplacementTransform(p,bars('w100')),FadeOut(boundaries),run_time=1.1)
  self.play(FadeIn(eq(r'h_j=\frac{N_j}{n\Delta x}',28.3,1.25,35,w=4)),FadeIn(eq(r'\sum_jh_j\Delta x=1',28.3,-.15,34,w=4)),run_time=.8)
  self.play(FadeIn(tx('Δx = 0.2 · 전체 면적 = 1',32,-2.5,23,GOLD,w=12)),run_time=.5)
 def shot7(self):
  self.camera.frame.move_to([32,0,0]);self.ui();axes=chart_axes();b=bars('w100');m=heat(D['m100'][:10,:10],x=28.1,y=.3,size=2.4);nlabel=tx('n = 100',28.1,2.35,27)
  self.add(axes,b,m,nlabel,tx('히트맵: 행렬의 일부',28.1,-1.35,19,MUTED,w=4))
  for n in [500,1000]:
   self.play(Transform(m,heat(D[f'm{n}'][:10,:10],x=28.1,y=.3,size=2.4)),Transform(b,bars(f'w{n}')),Transform(nlabel,tx(f'n = {n}',28.1,2.35,27)),run_time=1.8)
  bounds=VGroup(*[DashedLine([35+v/5.2*7,-1.6,0],[35+v/5.2*7,1.3,0],color=GOLD,stroke_opacity=.5) for v in [-2,2]])
  self.play(Create(bounds),run_time=.8)
  self.play(FadeIn(tx('동일한 구간 너비와 밀도 눈금',32,-2.5,23,MUTED,w=12)),run_time=.6)
 def shot8(self):
  self.camera.frame.move_to([32,0,0]);self.ui();p=panel();self.add(p)
  self.play(Transform(p,panel('tspec0',0)),run_time=1.5)
  self.play(FadeIn(tx('n = 1000 고정 · 새로운 독립 표본',32,-2.45,23,MUTED,w=12)),run_time=.5)
 def shot9(self):
  self.camera.frame.move_to([32,0,0]);self.ui();p=panel('tspec0',0);self.add(p)
  for j in [1,2]:self.play(Transform(p,panel(f'tspec{j}',j)),run_time=1.25)
  # A separate magnified interval: true eigenvalues, not a fabricated wavy density.
  inset=VGroup(RoundedRectangle(width=3.4,height=.9,corner_radius=.1,color=MUTED,stroke_width=.8,fill_color=BG,fill_opacity=1).move_to([28.1,-2.08,0]))
  for j in range(3):
   vals=D[f'tspec{j}'];vals=vals[(vals>-.08)&(vals<.08)];yy=-1.85-j*.22
   inset.add(Line([26.65,yy,0],[29.55,yy,0],color=MUTED,stroke_opacity=.3,stroke_width=.6),*[Dot([28.1+float(v)/.16*2.9,yy,0],radius=.025,color=BLUE) for v in vals])
  self.play(FadeIn(inset),run_time=.6)
  self.play(FadeIn(tx('中央'.replace('中央','중앙')+' 구간 확대',28.1,-2.7,17,MUTED,w=4)),run_time=.4)
 def shot10(self):
  self.camera.frame.move_to([32,0,0]);self.ui();p=panel('tspec2',2);self.add(p);c=curve()
  self.play(Create(c),run_time=1.7)
  formula=eq(r'\rho(x)=\begin{cases}\dfrac{\sqrt{4-x^2}}{2\pi},&|x|\le2\\0,&|x|>2\end{cases}',28.1,.3,29,w=4.4)
  self.play(FadeOut(VGroup(p[0],p[3],p[4],p[5])),FadeIn(formula),run_time=1.1)
  self.play(FadeIn(tx('극한 밀도함수',35,2.65,28,GOLD,w=7)),run_time=.6)
  self.play(FadeIn(eq(r'\int_{-2}^{2}\rho(x)\,dx=1',32,-2.5,32,c=GOLD,w=12)),run_time=.8)
 def shot11(self):
  self.camera.frame.move_to([32,0,0]);self.ui();self.add(chart_axes(),curve());b=bars('w100',opacity=.35);nlabel=tx('n = 100',28.2,2.5,25,MUTED,w=4.8);self.add(b,nlabel)
  for n in [500,1000]:self.play(Transform(b,bars(f'w{n}',opacity=.35)),Transform(nlabel,tx(f'n = {n}',28.2,2.5,25,MUTED,w=4.8)),run_time=1.1)
  title=VGroup(tx('위그너 반원 법칙',28.2,1.5,31,GOLD,w=4.8),tx('Wigner Semicircle Law',28.2,.75,20,BLUE,w=4.8),eq(r'\mu_{W_n}\xrightarrow[n\to\infty]{}\mu_{\mathrm{sc}}',28.2,-.3,33,w=4.8))
  self.play(FadeIn(title),run_time=1)
  self.play(FadeIn(tx('평균 0 · 분산 1 · 대칭 쌍 외 독립 · 1/√n 정규화',32,-2.45,21,MUTED,w=12)),run_time=.7)
 def shot12(self):
  self.camera.frame.move_to([32,0,0]);self.ui();self.add(chart_axes(),bars('w1000',opacity=.35),curve())
  g=normal(x=44.3,y=-.7,w=3.3,h=1.8);m=heat(D['m5'],x=48,y=.3,size=2.4,numbers=True)
  c=curve(x=52,y=-.7,w=3.4,h=2.5)
  labels=VGroup(tx('원소의 정규분포',44.3,-1.4,22,w=3.8),tx('대칭행렬',48,-1.4,22,w=3.8),tx('고유값의 반원 분포',52,-1.4,22,w=4))
  links=VGroup(arrow([46.1,.2,0],[46.7,.2,0]),arrow([49.4,.2,0],[50.1,.2,0]))
  self.add(g,m,c,links,labels)
  self.play(self.cam(48,0),run_time=.9)
  question=tx('분포의 모양은 왜 달라질까?',48,2.6,30,w=12)
  self.play(FadeIn(question),run_time=.7)
  self.wait(1)
  self.play(FadeOut(labels),FadeOut(links),FadeOut(question),g.animate.set_opacity(.15),c.animate.set_opacity(.15),self.cam(48,.3,10.8),run_time=1.2)
