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



def normal(x,y,w=3,h=1,c=BLUE):
 return VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1),VMobject(color=c,stroke_width=2.6).set_points_as_corners([[x+v/3*w/2,y+np.exp(-v*v/2)*h,0] for v in np.linspace(-3,3,91)]))
def matrix(a,x,y,size=2.7,numbers=True):
 a=np.asarray(a);g=VGroup();n=len(a);st=size/n
 for i in range(n):
  for j in range(n):
   p=[x+(j-(n-1)/2)*st,y+((n-1)/2-i)*st,0];v=float(a[i,j]);c=BLUE if v>=0 else ORANGE
   rect=Square(st*.96,stroke_color=MUTED,stroke_width=.4,fill_color=interpolate_color(ManimColor(BG),ManimColor(c),min(.15+abs(v)*.25,.95)),fill_opacity=1).move_to(p)
   g.add(VGroup(rect,tx(f'{v:.2f}',*p[:2],size=16 if n==5 else 18,w=st*.9)) if numbers else rect)
 return g
def plane(x=0,y=.2,scale=1.8,rx=2.2,ry=1.3,labels=True):
 g=VGroup(Line([x-rx*scale,y,0],[x+rx*scale,y,0],color=MUTED,stroke_width=1),Line([x,y-ry*scale,0],[x,y+ry*scale,0],color=MUTED,stroke_width=1))
 if labels:
  g.add(tx('Re',x+rx*scale+.22,y+.23,20,MUTED,w=.7),tx('Im',x+.3,y+ry*scale+.15,20,MUTED,w=.7))
  for t in [-2,-1,1,2]:
   if abs(t)<=rx:g.add(tx(str(t),x+t*scale,y-.25,17,MUTED,w=.5))
 return g
def cloud(vals,x=0,y=.2,scale=1.8,r=.017):return VGroup(*[Dot([x+v.real*scale,y+v.imag*scale,0],radius=r,color=BLUE,fill_opacity=.7) for v in vals])
def boundary(rho,x=0,y=.2,scale=1.8,c=GOLD):
 pts=[[x+(1+rho)*np.cos(t)*scale,y+(1-rho)*np.sin(t)*scale,0] for t in np.linspace(0,2*np.pi,181)]
 return VMobject(color=c,stroke_width=2.4).set_points_as_corners(pts)
def line_eigen(vals,x,y,w=9):
 return VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1),*[Dot([x+float(v)/4.4*w,y,0],radius=.02,color=BLUE) for v in vals])
def semi(x,y,w=3,h=1.05):
 pts=[[x+v*w/4,y+np.sqrt(max(0,4-v*v))/2*h,0] for v in np.linspace(-2,2,91)]
 return VGroup(Polygon(*[np.array(p) for p in pts],stroke_width=0,fill_color=BLUE,fill_opacity=.15),VMobject(color=GOLD,stroke_width=2.4).set_points_as_corners(pts),Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
def pairvals(rho):return D['pair_x'],rho*D['pair_x']+np.sqrt(max(0,1-rho*rho))*D['pair_z']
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
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 07  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('난수 사이의 관계와 스펙트럼',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  self.fixed_ui=base.set_z_index(100);self.add(self.fixed_ui)
 def shot1(self):
  self.ui();m=matrix(D['raw_1000'],.1,.45,3.1);self.add(normal(-4.5,.3,w=2.8,h=1.25),eq(r'N(0,1)',-4.5,2.25,34,BLUE),m,arrow([-2.9,.45,0],[-1.8,.45,0]),tx('각 위치에서 독립 추출',3.9,.8,28,GOLD,w=4))
  self.play(FadeIn(eq(r'a_{ij}\overset{\mathrm{iid}}{\sim}N(0,1)',0,-1.8,39)),FadeIn(tx('5×5 예시 · 25개 원소, 25개 독립 난수',0,-2.5,25,MUTED)),run_time=1)
 def shot2(self):
  self.ui();a=D['raw_1000'];s=np.triu(a)+np.triu(a,1).T;l=matrix(s,-3.6,.6,2.8);r=matrix(a,3.6,.6,2.8)
  self.add(l,r,tx('대칭 복사',-3.6,2.65,27,GOLD),tx('모든 위치를 독립 추출',3.6,2.65,27,BLUE))
  for mat in [l,r]:self.play(Create(SurroundingRectangle(mat[3],color=GOLD,buff=.02)),Create(SurroundingRectangle(mat[15],color=GOLD,buff=.02)),run_time=.6)
  self.add(eq(r'a_{14}=a_{41}',-3.6,-1.45,34,GOLD),eq(r'a_{14}\ \perp\!\!\!\perp\ a_{41}',3.6,-1.45,34,BLUE),tx('같은 주변분포 N(0,1) · 대칭 위치 사이의 관계만 변경',0,-2.5,25,MUTED))
 def shot3(self):
  self.ui();self.add(matrix(D['raw_100'],x=-4.5,y=.4,size=2.1,numbers=False),arrow([-3,.4,0],[-1.7,.4,0]),eq(r'W=\frac A{\sqrt n}',0,.4,48,GOLD),arrow([1.8,.4,0],[3,.4,0]),eq(r'\lambda_1,\ldots,\lambda_n',4.5,.4,38,w=4),tx('정규화 방식은 유지',0,-1.8,29,MUTED))
 def shot4(self):
  self.ui();self.add(plane(scale=1.8,rx=1.8,ry=1.2));e=D['circ_100'];v=e[np.argmax(e.imag)];reals=e[np.abs(e.imag)<1e-9]
  rp=cloud(reals,scale=1.8,r=.05);self.add(rp,tx('실수 고유값도 일부 남음',-4.7,1.8,24,MUTED,w=3.5))
  pair=cloud([v,np.conj(v)],scale=1.8,r=.065);self.play(FadeIn(pair),run_time=.8)
  for z in [v,np.conj(v)]:self.add(eq(r'a'+('+' if z.imag>0 else '-')+r'bi',float(z.real)*1.8+.85,.2+float(z.imag)*1.8,31,BLUE,w=2))
  self.add(DashedLine([v.real*1.8,.2-v.imag*1.8,0],[v.real*1.8,.2+v.imag*1.8,0],color=MUTED,stroke_width=1),eq(r'\lambda=a+bi\quad\longmapsto\quad(a,b)',0,-2.4,34,GOLD),tx('실수 행렬의 비실수 고유값은 켤레쌍',4.7,-1.35,24,MUTED,w=3.5))
 def shot5(self):
  self.ui()
  for n,x in zip([10,100,1000],[-4.5,0,4.5]):
   self.add(plane(x,.65,scale=1.2,rx=1.45,ry=1.45,labels=False),boundary(0,x,.65,1.2),tx(f'n = {n:,}',x,2.75,26,w=3))
   self.play(FadeIn(cloud(D[f'circ_{n}'],x,.65,1.2,r=.025 if n<1000 else .018)),run_time=.9)
  self.add(tx('원형 법칙  Circular Law',0,-1.45,29,GOLD),eq(r'\rho(z)=\frac1\pi\,\mathbf1_{\{|z|\leq1\}}',0,-2.1,30,GOLD),tx('원판 내부의 균등 면적밀도 · 유한 n에서는 경계 밖의 점도 존재',0,-2.7,18,MUTED))
 def shot6(self):
  self.ui();self.add(eq(r'a_{ij}=X,\qquad a_{ji}=\rho X+\sqrt{1-\rho^2}\,Z',0,2.55,37,GOLD),eq(r'X,Z\overset{\mathrm{iid}}{\sim}N(0,1)',0,1.55,30,BLUE))
  a=float(D['pair_x'][0]);z=float(D['pair_z'][0])
  def pair(rho):
   y=rho*a+np.sqrt(1-rho*rho)*z
   return VGroup(tx(f'ρ = {rho:g}',0,.5,32,GOLD),eq(f'a_{{ij}}={a:.2f}',-3.4,-.6,38,BLUE),eq(f'a_{{ji}}={y:.2f}',3.4,-.6,38,ORANGE))
  g=pair(1);self.add(g)
  for rho in [.5,0]:self.play(Transform(g,pair(rho)),run_time=1.15)
  self.add(tx('X와 Z는 고정 · 대칭 위치의 두 난수가 맺는 관계만 조절',0,-2,26,MUTED),tx('표시된 숫자는 한 쌍의 실제 표본',0,-2.6,20,MUTED))
 def shot7(self):
  self.ui();self.add(plane(-1.6,.2,scale=.66,rx=3.7,ry=3.25,labels=False),eq(r'X\sim N(0,1)',-1.6,2.95,29,BLUE),eq(r'Y_\rho\sim N(0,1)',-1.6,-2.25,29,ORANGE),tx('두 주변분포는 유지',4.3,1.5,25,GOLD,w=3.7),eq(r'\operatorname{Corr}(X,Y_\rho)=\rho',4.3,.6,28,GOLD,w=4))
  tracker=ValueTracker(1);x,z=D['pair_x'],D['pair_z'];points=VGroup(*[Dot([-1.6+v*.66,.2+v*.66,0],radius=.023,color=BLUE,fill_opacity=.55) for v in x]);self.add(points)
  def update(g):
   rho=tracker.get_value();ys=rho*x+np.sqrt(max(0,1-rho*rho))*z
   for dot,a,b in zip(g,x,ys):dot.move_to([-1.6+a*.66,.2+b*.66,0])
  points.add_updater(update)
  value=DecimalNumber(1,num_decimal_places=2,font_size=37,color=GOLD).move_to([4.3,-.4,0]);value.add_updater(lambda m:m.set_value(tracker.get_value()));self.add(value)
  self.play(tracker.animate.set_value(0),run_time=3.5,rate_func=linear);points.clear_updaters();value.clear_updaters()
  self.add(tx('320개 실제 Gaussian 쌍 · 표본 상관과 이론 ρ는 구분',0,-2.7,17,MUTED))
 def shot8(self):
  self.ui();self.add(plane(0,.15,scale=1.75,rx=2.25,ry=1.25))
  b=boundary(1,0,.15,1.75);g=cloud(D['ell_0'],0,.15,1.75,r=.018);label=tx('ρ = 1.00',4.9,2.5,29,GOLD,w=3);self.add(b,g,label)
  for j,rho in enumerate(D['rhos'][1:],1):
   new=cloud(D[f'ell_{j}'],0,.15,1.75,r=.018)
   self.play(FadeOut(g),FadeIn(new),Transform(b,boundary(float(rho),0,.15,1.75)),Transform(label,tx(f'ρ = {rho:.2f}',4.9,2.5,29,GOLD,w=3)),run_time=.65);g=new
  self.add(tx('반축: 1+ρ, 1−ρ',0,2.85,25,GOLD),tx('n = 1,000 · 실제 스펙트럼의 표본 갱신 · 개별 고유값 궤적 아님',0,-2.55,20,MUTED))
 def shot9(self):
  self.ui();self.add(plane(-2.8,.6,scale=1.25,rx=2.2,ry=1.2,labels=False))
  for rho in [0,.25,.5,.75]:self.add(boundary(rho,-2.8,.6,1.25,c=BLUE).set_stroke(opacity=.35))
  self.play(Create(boundary(.5,-2.8,.6,1.25)),run_time=.7)
  self.add(tx('타원 법칙  Elliptic Law',3.2,2.2,29,GOLD,w=6),eq(r'\frac{x^2}{(1+\rho)^2}+\frac{y^2}{(1-\rho)^2}\leq1',3.2,.65,34,GOLD,w=6),eq(r'0\leq\rho<1',3.2,-.4,29),tx('ρ = 0: 원판 / ρ = 1: 실수축의 반원',0,-1.8,26,MUTED),tx('타원 내부의 균등 면적밀도',0,-2.55,24,GOLD))
 def shot10(self):
  self.ui();self.add(tx('입력 분포를 변경 · 대칭성 유지',-3.4,2.85,25,MUTED,w=6),tx('입력은 정규분포 · 상관관계 변경',3.4,2.85,25,MUTED,w=6),Line([0,2.5,0],[0,-2.5,0],color=MUTED,stroke_opacity=.25))
  for j,(name,y) in enumerate(zip(['정규','균등','±1 이산'],[1.75,.2,-1.35])):
   self.add(tx(name,-5.6,y+.3,22,MUTED,w=1.8),semi(-3,y-.15,2.7,.85))
  for rho,x,y,j in [(1,3.4,1.75,0),(.5,3.4,.2,3),(0,3.4,-1.35,5)]:
   self.add(plane(x,y,scale=.9,rx=2.1,ry=.6,labels=False),cloud(D[f'ell_{j}'],x,y,.9,r=.013),boundary(rho,x,y,.9),tx(f'ρ = {rho:g}',5.8,y+.55,22,GOLD,w=1.6))
  self.add(tx('서로 다른 입력 → 같은 극한',-3.4,-2.55,23,GOLD,w=6),tx('같은 입력 → 다른 극한',3.4,-2.55,23,GOLD,w=6))
 def shot11(self):
  self.ui();e=D['ell_0'].real;overall=line_eigen(e,0,1.35,9);self.add(overall,semi(0,1.35,9,1.05),tx('대칭 끝점(ρ = 1)에서 이웃한 고유값으로',0,2.95,26,MUTED))
  self.play(Create(SurroundingRectangle(VGroup(Line([-.25,1.05,0],[.25,2.4,0])),color=GOLD,buff=.05)),run_time=.7)
  vals=D['central'];left=float(vals[0]);right=float(vals[-1]);locs=[-5+(float(v)-left)/(right-left)*10 for v in vals];local=VGroup(Line([-5.3,-.5,0],[5.3,-.5,0],color=MUTED,stroke_width=1),*[Dot([x,-.5,0],radius=.065,color=BLUE) for x in locs])
  self.play(FadeIn(local),run_time=.8)
  for i in [3,4,5]:
   br=BraceBetweenPoints([locs[i],-.8,0],[locs[i+1],-.8,0],direction=DOWN,color=GOLD,buff=.03);self.add(br)
  self.add(eq(r's_i=\lambda_{i+1}-\lambda_i',0,-1.9,36,GOLD),tx('실제 중앙의 연속한 고유값 10개 · 간격 사이에도 관계가 있을까?',0,-2.6,23,MUTED))
