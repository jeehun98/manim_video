"""Analytic number theory, Chapter 7. 130s, 16:9, native landscape layout."""
import os,sys,json,math
from pathlib import Path
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists():os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
PREVIEW=os.getenv('QCS_PREVIEW')=='1'
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if PREVIEW else (1920,1080)
config.frame_rate=60
config.background_color='#101218'
config.tex_dir=str(ROOT/'media/analytic_number_theory_07/tex')
BLUE,RED,GOLD,GREEN,INK,MUTED,DIM='#58C4DD','#FC6255','#F5D76E','#83C167','#ECECE6','#A0A6B0','#343A45'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def t(s,y=0,size=30,color=INK,x=0,width=14.4):return text(s,x,y,size,color,width)
def e(s,y=0,size=47,color=INK,x=0,width=14.4):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
TEAL='#55BBA8'
BLUE='#71A7E8'
PURPLE="#B29AD9"
DIV=[sum(n%d==0 for d in range(1,n+1)) for n in range(1,13)]
PRIME=[int(n>1 and all(n%d for d in range(2,int(n**.5)+1))) for n in range(1,13)]

class IntroScene(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 7',4.12,16,MUTED)
  self.title=t(self.info['title'],3.42,30)
  self.panel=Rectangle(width=15.7,height=1.15,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.65,0]).set_z_index(30)
  self.caption=VGroup().set_z_index(40)
  self.caption.add_updater(self.caption_update)
  self.add(self.header,self.title,self.panel,self.caption)
  for hud in [self.header,self.title,self.panel]:
   template=hud.copy();center=hud.get_center().copy()
   hud._last_frame=None
   def fixed(m,dt=0,template=template,center=center):
    scale=self.camera.frame.width/16;position=self.camera.frame.get_center();key=(scale,*position)
    if m._last_frame==key:return
    m.become(template.copy().scale(scale).move_to(position+center*scale));m._last_frame=key
   hud.add_updater(fixed)
  self.caption._hudscale=1
  def follow(m,dt=0):
   scale=self.camera.frame.width/16;m.scale(scale/m._hudscale);m._hudscale=scale
   m.move_to(self.camera.frame.get_center()+np.array([0,-3.65,0])*scale)
  self.caption.add_updater(follow)
  self.caption_update(self.caption)
 def caption_update(self,mob,dt=0):
  now=self.offset+self.time;idx=bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1
  if idx==self.cap_index:return
  self.cap_index=idx;s=DATA['sentences'][idx]['text'];lines=[];line=''
  for w in s.split():
   if line and len(line)+len(w)+1>53:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  lines.append(line);cap=t('\n'.join(lines),-3.65,25,x=0,width=14.2)
  if cap.height>1:cap.scale_to_fit_height(1)
  assert cap.height<1.05,(idx,cap.height)
  mob.become(cap).set_z_index(40);mob._hudscale=1
  self.audit.append(dict(sentence=idx+1,at=now,left=cap.get_left()[0],right=cap.get_right()[0],bottom=cap.get_bottom()[1],top=cap.get_top()[1]))
 def to(self,target):
  while True:
   now=self.offset+self.time;frames=round((target-now)*60)
   if frames<0:raise RuntimeError(f'overrun {now} > {target}')
   if frames==0:
    self.caption_update(self.caption);return
   boundary=min([target]+[s['start'] for s in DATA['sentences'] if now+1/120<s['start']<target])
   self.caption_update(self.caption);self.wait(round((boundary-now)*60)/60-1e-9,frozen_frame=True)
 def show(self,*m,run_time=.65):self.play(*[FadeIn(x) for x in m],run_time=run_time)
 def clear(self):
  keep=[self.header,self.title,self.panel,self.caption]
  objs=[m for m in self.mobjects if m not in keep]
  if objs:self.play(*[FadeOut(m) for m in objs],run_time=.35)
 def construct(self):
  getattr(self,'s'+self.info['id'])();self.to(self.info['end']);self.caption.clear_updaters()
  for hud in [self.header,self.title,self.panel]:hud.clear_updaters()
  for m in self.mobjects:
   if m in [self.caption,self.panel,self.camera.frame] or not m.width or not m.height:continue
   assert m.get_left()[0]>=-7.7 and m.get_right()[0]<=7.7,(self.shot,'horizontal',m)
   assert m.get_bottom()[1]>=-2.95 and m.get_top()[1]<=4.4,(self.shot,'vertical',m)
  out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def s01(self):
  a=zero_plane(0,10,33);pts=zero_dots(a,3);pole=Dot(a.c2p(1,0),color=RED,radius=.09);rho=Dot(a.c2p(.5,zeros[0].imag),color=GOLD,radius=.11)
  self.show(a,pts,pole,e(r's=1',size=25,color=RED).next_to(pole,RIGHT),run_time=.7);self.play(Indicate(rho,color=GOLD),run_time=.8);self.add(rho,e(r'\rho_1=\tfrac12+14.1347\ldots i',2.6,37,GOLD));self.play(self.camera.frame.animate.set_width(14.5),run_time=.8);self.to(4)
  self.play(self.camera.frame.animate.set_width(16),run_time=.6);self.show(e(r'\zeta(\rho)=0\quad\Longrightarrow\quad-\frac{\zeta\prime(s)}{\zeta(s)}=-\frac1{s-\rho}+\text{analytic part}',-2.45,31,PURPLE),t('단순 영점 ρ 주변',-1.9,23,MUTED),run_time=.8)
 def s02(self):
  for x,symbol,col in [(-3.6,'1',GOLD),(3.6,r'\rho',PURPLE)]:
   c=np.array([x,1.3,0]);self.show(Circle(radius=.6,color=col).move_to(c),Dot(c,color=RED),e(symbol,size=35,color=col).move_to(c+RIGHT*.9),run_time=.4)
  self.show(e(r'\frac1{s-1}\frac{x^s}{s}',.0,44,GOLD,x=-3.6),e(r'-\frac1{s-\rho}\frac{x^s}{s}',.0,44,PURPLE,x=3.6),run_time=.7);self.to(15)
  self.show(e(r'\underset{s=1}{\operatorname{Res}}=x',-1.5,44,GOLD,x=-3.6,width=6.5),e(r'\underset{s=\rho}{\operatorname{Res}}=-\frac{x^\rho}{\rho}',-1.5,44,PURPLE,x=3.6,width=6.5),t('단순 영점의 계산 · 중복도가 m이면 이 기여에 m을 곱함',-2.65,23,MUTED),run_time=1)
 def s03(self):
  xv=ValueTracker(3);c=np.array([-4.6,.8,0]);scale=1.8;circle=Circle(radius=1.1,color=DIM).move_to(c)
  self.show(Line(c+LEFT*2,c+RIGHT*2,color=MUTED),Line(c+DOWN*1.5,c+UP*1.5,color=MUTED),circle,e(r'-\frac{x^\rho}{\rho}-\frac{x^{\bar\rho}}{\bar\rho}=-2\operatorname{Re}\!\left(\frac{x^\rho}{\rho}\right)',2.5,39,PURPLE),run_time=.7)
  v1=Line(c,c+RIGHT,color=PURPLE,stroke_width=4);v2=Line(c,c+RIGHT,color=BLUE,stroke_width=4);vs=Line(c,c+RIGHT,color=GOLD,stroke_width=4)
  def vectors(m):
   z=-xv.get_value()**zeros[0]/zeros[0]*scale;v1.put_start_and_end_on(c,c+[z.real,z.imag,0]);v2.put_start_and_end_on(c,c+[z.real,-z.imag,0]);vs.put_start_and_end_on(c,c+[2*z.real,0,0])
  v1.add_updater(vectors);self.add(v1,v2,vs,t('허수 성분 상쇄 → 실수 진동',-1.1,25,GOLD,x=-4.6,width=5.4))
  a=axes([2,40,10],[-1,1,.5],7.4,3.1,2.5,.1);curve=polyline(a,X,W[0],PURPLE);dot=Dot(color=GOLD);dot.add_updater(lambda m:m.move_to(a.c2p(xv.get_value(),float(pair(xv.get_value(),zeros[0])))))
  self.show(a,curve,t('첫 번째 켤레 영점 쌍의 기여',-2.15,24,PURPLE,x=2.5,width=8),run_time=.6);self.add(dot);self.play(xv.animate.set_value(37),run_time=5,rate_func=linear)
  v1.clear_updaters();dot.clear_updaters();self.show(e(r'\rho=\beta+i\gamma,\quad x^\rho=x^\beta e^{i\gamma\ln x}',-2.7,30,INK),run_time=.6)
 def s04(self):
  beta=ValueTracker(.25);gamma=ValueTracker(14.1347);a=axes([0,np.log(40),1],[-2.5,2.5,1],11.6,3.2,0,.1);u=np.linspace(np.log(2.05),np.log(40),900)
  def values():
   z=complex(beta.get_value(),gamma.get_value());amp=2*np.exp(beta.get_value()*u)/abs(z);return -amp*np.cos(gamma.get_value()*u-np.angle(z)),amp
  curve=VMobject(color=PURPLE,stroke_width=3);up=VMobject(color=BLUE,stroke_width=1);down=up.copy()
  def upd(m):
   yy,amp=values();m.set_points_as_corners(points(a,u,yy));up.set_points_as_corners(points(a,u,amp));down.set_points_as_corners(points(a,u,-amp))
  curve.add_updater(upd);self.show(a,t('가상 위치 비교 · 가로축은 ln x',2.6,26,MUTED),run_time=.5);self.add(curve,up,down)
  bv=DecimalNumber(.25,num_decimal_places=2,font_size=27,color=BLUE).move_to([-2.6,2.05,0]);gv=DecimalNumber(14.1347,num_decimal_places=2,font_size=27,color=PURPLE).move_to([3.2,2.05,0]);bv.add_updater(lambda m:m.set_value(beta.get_value()));gv.add_updater(lambda m:m.set_value(gamma.get_value()));self.add(t('β =',2.05,24,BLUE,x=-3.6),bv,t('γ =',2.05,24,PURPLE,x=2.2),gv)
  self.show(e(r'\text{amplitude}=\frac{2x^\beta}{|\rho|}\qquad\text{phase}=\gamma\ln x-\arg\rho',-2.2,34),run_time=.6)
  self.play(beta.animate.set_value(.75),run_time=2.2);self.play(gamma.animate.set_value(25),run_time=2.2);curve.clear_updaters();bv.clear_updaters();gv.clear_updaters();self.show(t('β : 진폭의 성장률   ·   γ : ln x에 대한 각주파수',-2.75,23,PURPLE),run_time=.5)
 def s05(self):
  a=axes([2,40,10],[0,42,10],12,4.2,0,.05);base=polyline(a,X,X,GOLD);curve=VMobject(color=PURPLE,stroke_width=3);weight=ValueTracker(0);p0=points(a,X,X);p1=points(a,X,X+W[0]);curve.add_updater(lambda m:m.set_points_as_corners(p0+(p1-p0)*weight.get_value()))
  self.show(a,base,e(r'x\quad+\quad\left[-2\operatorname{Re}\frac{x^{\rho_1}}{\rho_1}\right]',2.65,38,PURPLE),run_time=.7);self.add(curve);self.play(weight.animate.set_value(.45),run_time=2);self.to(42);self.play(weight.animate.set_value(1),run_time=2);curve.clear_updaters();self.show(t('금색 직선 y=x에 첫 번째 진동을 더한 곡선',-2.55,24,MUTED),run_time=.6)
 def s06(self):
  z=zero_plane(-5.6,2.6,250);z.remove(z.submobjects[3]);dots=zero_dots(z,100,False);self.show(z,dots,t('실제 영점',2.65,23,BLUE,x=-5.6),t('Re ρ = 1/2',2.2,21,MUTED,x=-5.6),run_time=.5)
  a=axes([2,40,10],[0,40,10],9.6,2.25,1.8,1.1);b=axes([2,40,10],[-6,4,2],9.6,1.35,1.8,-1.65)
  truth=step_curve(a,40,TEAL);errtruth=error_curve(b,40,TEAL);self.show(a,b,truth,errtruth,t('체비쇼프 함수 ψ(x)',2.65,24,TEAL,x=1.8),t('청록 : 실제 함수 · 보라 : 영점의 유한 합',2.34,17,MUTED,x=1.8),t('직선에서 벗어난 오차',-.45,20,MUTED,x=1.8),run_time=.4)
  pp=np.array([points(a,X,row) for row in APPROX]);pe=np.array([points(b,X,row-X) for row in APPROX]);n=ValueTracker(0);curve=VMobject(color=PURPLE,stroke_width=2);err=curve.copy();num=Integer(0,font_size=30,color=GOLD).move_to([-5.6,-2,0])
  def upd(m):
   v=min(n.get_value(),100);k=min(int(v),99);q=v-k;m.set_points_as_corners((1-q)*pp[k]+q*pp[k+1]);err.set_points_as_corners((1-q)*pe[k]+q*pe[k+1]);num.set_value(round(v)).move_to([-5.6,-2,0])
   for j,d in enumerate(dots):d.set_color(PURPLE if j//2<v else DIM)
  curve.add_updater(upd);self.add(curve,err,num,t('사용한 켤레 영점 쌍',-2.45,18,MUTED,x=-5.6),t('보정항 C(x) 포함 · 유한 합은 근사, 점프 근처에는 오버슈트',-2.8,18,MUTED,x=1.8,width=10.5))
  for k,rt in [(1,.9),(5,1),(20,1.3),(100,2.2)]:self.play(n.animate.set_value(k),run_time=rt,rate_func=linear)
  curve.clear_updaters()
 def s07(self):
  self.show(e(r'\psi_0(x)=x-\lim_{T\to\infty}\sum_{|\operatorname{Im}\rho|<T}\frac{x^\rho}{\rho}',1.35,48),e(r'-\ln(2\pi)-\frac12\ln(1-x^{-2})',-.2,42,MUTED),t('리만의 명시적 공식',-1.45,34,GOLD),t('x>1 · 영점은 중복도만큼 합산 · ψ₀는 점프의 좌우 평균값',-2.55,22,MUTED),run_time=.8)
 def s08(self):
  self.show(e(r's=1\quad\longrightarrow\quad x',2.15,48,GOLD,x=-3.6,width=6.5),e(r'\rho\quad\longrightarrow\quad-\frac{x^\rho}{\rho}',2.15,48,PURPLE,x=3.6,width=6.5),run_time=.7)
  a=axes([2,40,10],[0,40,10],5.6,2.4,-3.6,0);b=axes([2,40,10],[-1.6,1.6,.8],5.6,2.4,3.6,0)
  self.show(a,polyline(a,X,X,GOLD),b,polyline(b,X,W[0]+W[1],PURPLE),t('전체적인 성장률',-1.95,27,GOLD,x=-3.6),t('세부적인 변동의 주요 성분',-1.95,27,PURPLE,x=3.6,width=6.5),e(r'\psi_0(x)=x+\text{zero contributions}+C(x)',-2.65,24),run_time=1)
 def s09(self):
  a=axes([0,4,1],[0,4,1],11,3.8,0,.1);self.show(a,t('가상의 β 비교 · 성장 인자 xᵝ만 표시',2.65,26,MUTED),run_time=.6)
  for beta,col in [(.5,TEAL),(.75,PURPLE),(.95,RED)]:
   self.play(Create(Line(a.c2p(0,0),a.c2p(4,4*beta),color=col,stroke_width=3)),run_time=.65);self.add(e(rf'\beta={beta}',size=28,color=col).next_to(a.c2p(3,3*beta),UP,buff=.1))
  self.show(t('가로축 log₁₀ x · 세로축 log₁₀(xᵝ) = β log₁₀ x',-2.35,25,MUTED),t('실제 영점의 존재를 주장하는 비교가 아니다',-2.8,20,MUTED),run_time=.5)
 def s10(self):
  a=zero_plane(0,10,55);line=Line(a.c2p(.5,-55),a.c2p(.5,55),color=GOLD,stroke_width=3);self.show(a,zero_dots(a,10),line,e(r'\operatorname{Re}\rho=\frac12',2.65,43,GOLD),run_time=.8)
  self.show(t('리만 가설 : 모든 비자명 영점이 이 직선 위에 있을까?',-2.2,29),t('표시된 영점은 계산한 일부 · 가설은 미해결',-2.8,22,MUTED),run_time=.7)
 def s11(self):
  a=zero_plane(-3.7,5.6,55);b=axes([2,40,10],[-6,4,2],6.3,3.4,3.6,.1);self.show(a,zero_dots(a,10),Line(a.c2p(.5,-55),a.c2p(.5,55),color=GOLD),b,error_curve(b,40,TEAL),e(r'\operatorname{Re}\rho=\tfrac12',2.6,37,GOLD,x=-3.7,width=6),e(r'E(x)=\psi(x)-x',2.6,37,TEAL,x=3.6,width=7),run_time=.9)
  self.show(DoubleArrow([-2.2,-2.3,0],[2.2,-2.3,0],color=GOLD),t('영점의 위치 ↔ 산술적 오차의 정밀도',-2.7,23),run_time=.7)
 def s12(self):
  self.show(e(r'2\times6=12',1.6,70,BLUE),run_time=.6);self.show(e(r'2^{-s}6^{-s}=12^{-s}',.05,52,PURPLE),e(r'F(s)=\sum_{n=1}^{\infty}\frac{a(n)}{n^s}',-1.7,45,TEAL),run_time=.8)
 def s13(self):
  for y,formula,label,col in [(2,r'\zeta(s)^2',r'\sum d(n)n^{-s}',BLUE),(.1,r'\log\zeta(s)',r'\sum_p\sum_{k\ge1}\frac1{k p^{ks}}',PURPLE),(-1.85,r'-\zeta\prime(s)/\zeta(s)',r'\sum\Lambda(n)n^{-s}',RED)]:
   self.show(e(formula,y,38,col,x=-4,width=5),e(r'\longrightarrow',y,36,MUTED),e(label,y,38,col,x=3.2,width=7),run_time=.55)
  self.show(t('급수는 Re(s)>1 · 곱셈 → 약수 · 로그 → 소수 · 미분 → 로그 가중치',-2.75,21,MUTED),run_time=.5)
 def s14(self):
  a=zero_plane(-4,5.4,33);self.show(a,zero_dots(a,3),Dot(a.c2p(1,0),color=RED,radius=.1),t('함수의 해석학적 구조',2.65,28,PURPLE,x=-4),run_time=.6)
  self.show(e(r'\frac1{2\pi i}\int F(s)\frac{x^s}{s}\,ds',.3,39,PURPLE,x=2.8,width=7),e(r'\psi_0(x)=x-\sum_\rho\frac{x^\rho}{\rho}+C(x)',-1.45,34,TEAL,x=2.8,width=8),run_time=.8)
  self.show(t('극점과 영점 → 성장률과 변동',-2.65,29,GOLD),run_time=.6)
 def s15(self):
  boxes=VGroup(box('정수 · 산술함수',-4,1.6,BLUE),box('무한급수 F(s)',4,1.6,PURPLE),box('미적분 · 복소함수',4,-1.2,PURPLE),box('정수에 관한 새로운 이해',-4,-1.2,TEAL))
  arrows=VGroup(Arrow([-1.2,1.6,0],[1.2,1.6,0],color=GOLD),Arrow([4,.7,0],[4,-.3,0],color=GOLD),Arrow([1.2,-1.2,0],[-1.2,-1.2,0],color=GOLD),Arrow([-4,-.3,0],[-4,.7,0],color=GOLD))
  self.show(boxes,run_time=.8);self.play(LaggedStart(*[GrowArrow(a) for a in arrows],lag_ratio=.4),run_time=2);self.show(e(r'\pi(x)\sim x/\ln x\qquad\frac{D(x)}x\sim\ln x',-2.55,28,TEAL),run_time=.7)
 def s16(self):
  positions=[(-4,1.6),(4,1.6),(4,-1.2),(-4,-1.2)];labels=['산술적 세계','표현의 변환','해석학적 분석','산술 정보의 복원'];cols=[BLUE,PURPLE,PURPLE,TEAL]
  boxes=VGroup(*[box(label,*pos,col) for label,pos,col in zip(labels,positions,cols)]);self.show(boxes,run_time=.6)
  for a,b in [([-1.2,1.6,0],[1.2,1.6,0]),([4,.7,0],[4,-.3,0]),([1.2,-1.2,0],[-1.2,-1.2,0]),([-4,-.3,0],[-4,.7,0])]:self.play(GrowArrow(Arrow(a,b,color=GOLD)),run_time=.45)
  self.show(t('표현 → 분석 → 복원',.2,31,GOLD),t('새로운 표현에서 원래 정수의 성질을 발견한다',-2.65,26,TEAL),run_time=.6);self.play(Indicate(boxes[0],color=GOLD),Indicate(boxes[3],color=GOLD),run_time=1)
 def s17(self):
  line=Line([-7,.5,0],[7,.5,0],color=MUTED);dots=VGroup()
  for n in range(1,21):
   xx=-6.65+(n-1)*.7;col=RED if n in [2,3,5,7,11,13,17,19] else BLUE;dots.add(Dot([xx,.5,0],radius=.07 if col==RED else .035,color=col),t(str(n),.05,18,MUTED,x=xx))
  self.show(line,dots,t('처음부터 우리가 연구하고자 했던 대상',2.2,29,MUTED),t('해석적 정수론',-1.4,43,INK),t('Analytic Number Theory',-2.3,23,MUTED),run_time=1)

D=np.load(HERE/'math_values.npz');zeros=D['zeros'];X=D['x'];W=D['wave'];APPROX=D['approx']
def pair(x,rho):return -2*np.real(np.exp(rho*np.log(x))/rho)
def points(a,x,y):return a.c2p(0,0)+np.asarray(x)[:,None]*(a.c2p(1,0)-a.c2p(0,0))+np.asarray(y)[:,None]*(a.c2p(0,1)-a.c2p(0,0))
def polyline(a,x,y,col):return VMobject(color=col,stroke_width=2).set_points_as_corners(points(a,x,y))
def axes(xr,yr,w,h,x=0,y=0):
 a=Axes(x_range=xr,y_range=yr,x_length=w,y_length=h,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([x,y,0]);g=VGroup()
 for v in ([2,10,20,30,40] if xr[0]==2 and xr[1]==40 else np.arange(xr[0],xr[1]+1e-5,xr[2])):g.add(t(f'{v:g}',size=17,color=MUTED).move_to(a.c2p(v,yr[0])+DOWN*.22))
 for v in np.arange(yr[0],yr[1]+1e-5,yr[2]):g.add(t(f'{v:g}',size=17,color=MUTED).move_to(a.c2p(xr[0],v)+LEFT*.28))
 a.add(g);return a

def zero_plane(x=0,w=6,T=33):
 a=Axes(x_range=[-.2,1.2,.5],y_range=[-T,T,T],x_length=w,y_length=3.5,tips=False,axis_config=dict(color='#59616E',stroke_width=1)).move_to([x,.1,0])
 for v in [0,.5,1]:a.add(t(str(v),size=18,color=MUTED).move_to(a.c2p(v,0)+DOWN*.24))
 for v in [-T,T]:a.add(t(str(v),size=16,color=MUTED).move_to(a.c2p(0,v)+LEFT*.26))
 return a

def zero_dots(a,count=3,active=True):
 return VGroup(*[Dot(a.c2p(z.real,sgn*z.imag),radius=.06 if count<40 else .025,color=BLUE if active else DIM) for z in zeros[:count] for sgn in [1,-1]])
def step_curve(a,N,col):
 xx=[2.05];yy=[D['psi'][2]]
 for n in range(3,N+1):xx.extend([n,n]);yy.extend([D['psi'][n-1],D['psi'][n]])
 return polyline(a,np.array(xx),np.array(yy),col)
def error_curve(a,N,col):
 xx=[2.05];yy=[D['psi'][2]-2.05]
 for n in range(3,N+1):xx.extend([n,n]);yy.extend([D['psi'][n-1]-n,D['psi'][n]-n])
 return polyline(a,np.array(xx),np.array(yy),col)
def box(label,x,y,col):return VGroup(RoundedRectangle(width=5.4,height=1.7,corner_radius=.12,color=col,fill_color=col,fill_opacity=.06),t(label,size=29,color=col,width=4.8)).move_to([x,y,0])

for i in range(17):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
