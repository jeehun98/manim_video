"""177 seconds: correspondence, local length, concentration, sifting."""
import sys,json,math
from pathlib import Path
from manim import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from episodes.normal01_pi_statistics.scene import NormalScene,t,e
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
BLUE,GREEN,GOLD,PURPLE,INK,MUTED='#5796E8','#22A88A','#E2A33C','#A78BFA','#ECECE8','#8E99AA'
config.background_color='#10141C'
def sig(x,b=1):return 1/(1+np.exp(-np.clip(b*x,-700,700)))
def rho(x,b=1):
 z=np.exp(-np.abs(b*x));return b*z/(1+z)**2
def fun(x):return 1.6+.6*np.sin(1.2*x+.5)
def axis(y=0,h=2.7,top=1.1):
 return Axes(x_range=[-5,5,1],y_range=[0,top,top],x_length=7,y_length=h,tips=False,axis_config={'color':MUTED,'stroke_width':1.2,'include_ticks':False}).move_to([0,y,0])
def curve(a,f,c=GREEN,fill=False):
 xs=np.unique(np.r_[np.linspace(-5,5,251),np.linspace(-.65,.65,161)])
 g=VMobject(color=c,stroke_width=3).set_points_as_corners([a.c2p(float(x),float(f(x))) for x in xs])
 if fill:g=VGroup(Polygon(a.c2p(-5,0),*[a.c2p(float(x),float(f(x))) for x in xs],a.c2p(5,0),stroke_width=0,fill_color=c,fill_opacity=.19),g)
 return g
def numberline(y,c=BLUE,w=7):return Line([-w/2,y,0],[w/2,y,0],color=c,stroke_width=2)
def mapping(b=1,upper=3.6,lower=1.2,linear_map=False):
 xs=np.linspace(-5,5,31);g=VGroup(numberline(upper),numberline(lower,GREEN,w=3.5 if linear_map else 7))
 for i,x in enumerate(xs):
  p=np.array([x*.7,upper,0]);q=np.array([x*.35 if linear_map else (sig(x,b)-.5)*7,lower,0]);c=GOLD if abs(x)<=.5 else BLUE
  g.add(Line(p,q,color=c,stroke_width=1,stroke_opacity=.45),Dot(p,radius=.035,color=c),Dot(q,radius=.035,color=GOLD if abs(x)<=.5 else GREEN))
 return g
def delta(a,x=0,height=2.7):return Arrow(a.c2p(x,0),a.c2p(x,0)+UP*height,buff=0,color=PURPLE,stroke_width=5)
def area_note(y=-3.8):return t('실수축 전체의 적분 = 1',y,27,GOLD)
class DeltaScene(NormalScene):
 data=DATA
 def setup(self):
  super().setup();self.remove(self.header)
  self.header=VGroup(t('MATHEMATICS  /  DIRAC DELTA',7.15,17,MUTED),Line([-3.8,6.65,0],[3.8,6.65,0],color=MUTED,stroke_width=1,stroke_opacity=.3));self.add(self.header)
 def s01(self):
  self.show(t('무한을 압축하면\n무엇이 남을까?',3.6,43),run_time=.6);self.to(2)
  line=DoubleArrow([-3.6,1.4,0],[3.6,1.4,0],buff=0,color=BLUE);dots=VGroup(*[Dot([x,1.4,0],radius=.045,color=BLUE) for x in np.linspace(-3.4,3.4,17)])
  self.show(line,dots);self.play(Transform(dots,VGroup(*[Dot([x,1.4,0],radius=.032,color=BLUE) for x in np.linspace(-3.4,3.4,41)])),run_time=1.5)
  self.show(numberline(-1.5,GREEN),e('0',-2,25,x=-3.5),e('1',-2,25,x=3.5))
  self.play(*[d.animate.move_to([(sig((i-20)/2)-.5)*7,-1.5,0]).set_color(GREEN) for i,d in enumerate(dots)],run_time=2)
  self.show(e(r'\mathbb R\longrightarrow(0,1)',-3.3,43))
 def s02(self):
  m=mapping(linear_map=True);self.show(m,t('길이 2',4.4,29,BLUE),t('길이 1',.4,29,GREEN));self.to(13)
  self.play(LaggedStart(*[Indicate(m[i],color=GOLD) for i in range(3,len(m),12)],lag_ratio=.15),run_time=3);self.to(19)
  self.show(e(r'y=\frac{x}{2}',-1.1,56),t('일대일 대응 ≠ 길이 보존',-3.1,34,GOLD))
 def s03(self):
  for y,scale in [(3.8,1),(1.6,.5),(-.6,.25)]:
   self.show(DoubleArrow([-3.6,y,0],[3.6,y,0],buff=0,color=BLUE),VGroup(*[Dot([x,y,0],radius=.035,color=BLUE) for x in np.arange(-3.4,3.41,.6*scale)]),e(r'x\mapsto '+('x' if scale==1 else r'\frac{x}{2}' if scale==.5 else r'\frac{x}{4}'),y+.6,32),run_time=.65)
  self.to(29);self.show(t('간격을 줄여도 수직선은 끝없이 이어진다',-2.2,29,MUTED),e(r'c\mathbb R=\mathbb R\quad(c>0)',-3.6,43))
 def s04(self):
  a=axis(.8,4);g=curve(a,sig);self.show(a,DashedLine(a.c2p(-5,1),a.c2p(5,1),color=MUTED),e('0',-1.7,25,x=-.35),e('1',3,25,x=-.35));self.play(Create(g),run_time=3)
  self.show(e(r'x\to-\infty:\ y\to0',-2.7,32,BLUE),e(r'x\to+\infty:\ y\to1',-3.6,32,GREEN));self.to(41)
  self.show(e(r'\sigma(x)=\frac{1}{1+e^{-x}}',4.4,43,GREEN))
 def s05(self):
  a=axis(1.5,3.8);g=curve(a,sig);self.add(a,g)
  xs=np.arange(-4,4.1,.5);dots=VGroup(*[Dot(a.c2p(x,0),radius=.05,color=[BLUE,GOLD,GREEN][i%3]) for i,x in enumerate(xs)])
  self.show(dots);self.play(*[d.animate.move_to(a.c2p(x,sig(x))) for d,x in zip(dots,xs)],run_time=2)
  proj=VGroup(*[DashedLine(a.c2p(x,0),a.c2p(x,sig(x)),color=d.get_color(),stroke_width=1) for x,d in zip(xs,dots)]);self.show(proj);self.to(51)
  self.play(*[d.animate.move_to(a.c2p(-5,sig(x))) for d,x in zip(dots,xs)],run_time=2)
  self.to(55);out=numberline(-2.1,GREEN);self.show(out,e('0',-2.65,25,x=-3.5),e('1',-2.65,25,x=3.5))
  self.play(*[d.animate.move_to([(sig(x)-.5)*7,-2.1,0]) for d,x in zip(dots,xs)],run_time=1.5)
  zoom=VGroup(numberline(-3.8,GREEN),t('확대: 0.9 < y < 1',-3.15,24,MUTED))
  zoom.add(*[Dot([-3.5+(sig(x)-.9)*70,-3.8,0],radius=.06,color=GOLD) for x in [2.5,3,3.5,4]])
  self.show(zoom,run_time=.6)
 def s06(self):
  self.add(numberline(3.2,GREEN),numberline(-.8,BLUE))
  for x in [-2,0,2]:
   y=sig(x);c=GOLD if x==0 else BLUE if x<0 else GREEN;p=Dot([(y-.5)*7,3.2,0],color=c)
   self.show(p,e(f'{y:.4f}',3.8,26,c,x=(y-.5)*7),run_time=.2)
   self.play(p.animate.move_to([x*.7,-.8,0]),run_time=.55);self.show(e(str(x),-1.4,29,c,x=x*.7),run_time=.15)
  self.show(e(r'x=\ln\frac{y}{1-y}',-3,49),t('길이는 달라도 원래 위치를 복원할 수 있다',.9,28))
 def s07(self):
  a=axis(1.6,3.4);self.add(a,curve(a,sig));bars=VGroup()
  for x,c in [(-4,BLUE),(-.5,GOLD),(3,PURPLE)]:
   p,q=sig(x),sig(x+1);yy=-1.2-len(bars)*.8;bars.add(VGroup(Line([-3,yy,0],[-3+7*(q-p),yy,0],color=c,stroke_width=9),e(f'{q-p:.4f}',yy,27,c,x=2.5)))
  self.show(bars,t('같은 입력 길이 1 → 서로 다른 출력 길이',4.2,27));self.to(72)
  self.play(FadeOut(bars),run_time=.4)
  d=ValueTracker(1.6)
  geo=always_redraw(lambda:VGroup(Dot(a.c2p(0,.5),color=GOLD),Dot(a.c2p(d.get_value(),sig(d.get_value())),color=GOLD),DashedLine(a.c2p(0,.5),a.c2p(d.get_value(),.5),color=GOLD),DashedLine(a.c2p(d.get_value(),.5),a.c2p(d.get_value(),sig(d.get_value())),color=GOLD),Line(a.c2p(-1,.5-(sig(d.get_value())-.5)/d.get_value()),a.c2p(2,.5+2*(sig(d.get_value())-.5)/d.get_value()),color=GOLD)))
  self.add(geo);self.play(d.animate.set_value(.06),run_time=3);self.show(e(r'\frac{\Delta y}{\Delta x}\longrightarrow\frac{dy}{dx}',-2.6,53,GOLD),t('미분 · 국소적인 길이 변환 비율',-3.9,27).set_color(INK));geo.clear_updaters()
 def coupled(self,b,der_top=5):
  a=axis(2.8,2.4);d=axis(-1.3,3,der_top)
  self.add(a,d,t('공간의 변환',4.45,25,GREEN),t('길이 변환 비율',.65,25,GOLD))
  graphs=always_redraw(lambda:VGroup(curve(a,lambda x:sig(x,b.get_value())),curve(d,lambda x:rho(x,b.get_value()),GOLD,True)))
  self.add(graphs);return a,d,graphs
 def s08(self):
  b=ValueTracker(1);a,d,g=self.coupled(b,.3);x=ValueTracker(-4.8)
  marker=always_redraw(lambda:VGroup(Dot(a.c2p(x.get_value(),sig(x.get_value())),color=GOLD),Dot(d.c2p(x.get_value(),rho(x.get_value())),color=GOLD),DashedLine(a.c2p(x.get_value(),0),d.c2p(x.get_value(),rho(x.get_value())),color=MUTED,stroke_width=1)))
  self.add(marker);self.play(x.animate.set_value(4.8),run_time=3,rate_func=linear);self.to(83)
  self.show(e(r'\int_{\mathbb R}\sigma\prime(x)\,dx=1-0=1',-3.6,42,GOLD),t('表示된 영역은 전체 적분의 일부'.replace('表示','표시'),-4.35,20,MUTED));marker.clear_updaters();g.clear_updaters()
 def s09(self):
  b=ValueTracker(1);m=always_redraw(lambda:mapping(b.get_value()));self.add(m)
  band=always_redraw(lambda:Polygon([-.35,3.6,0],[.35,3.6,0],[(sig(.5,b.get_value())-.5)*7,1.2,0],[(sig(-.5,b.get_value())-.5)*7,1.2,0],stroke_color=GOLD,stroke_width=1,fill_color=GOLD,fill_opacity=.15));self.add(band,t('입력 [-0.5, 0.5]의 출력 비중',.75,20,GOLD))
  a=axis(-1.25,2.7);self.add(a);g=always_redraw(lambda:curve(a,lambda x:sig(x,b.get_value())));self.add(g)
  self.show(e(r'\sigma_\beta(x)=\frac1{1+e^{-\beta x}}',-3.6,40,GREEN))
  n=DecimalNumber(1,num_decimal_places=1,font_size=34,color=GOLD).move_to([1.1,4.65,0]);n.add_updater(lambda o:o.set_value(b.get_value()));self.add(n,e(r'\beta=',4.65,34,GOLD,x=-.2));self.to(93)
  share=DecimalNumber(24.49,num_decimal_places=2,unit=r'\%',font_size=32,color=GOLD).move_to([0,.3,0]);share.add_updater(lambda o:o.set_value(100*np.tanh(b.get_value()/4)));self.add(share)
  self.play(b.animate.set_value(10),run_time=4.5);[o.clear_updaters() for o in [m,g,n,share,band]]
 def s10(self):
  self.add(numberline(3,GREEN));self.show(t('β = 10 · 두 출력은 여전히 다르다',4.3,29,GOLD))
  for y,c in [(sig(.5,10),BLUE),(sig(.7,10),GOLD)]:self.add(Dot([(y-.5)*7,3,0],color=c,radius=.065))
  self.show(numberline(-.2,GREEN),t('오른쪽 끝 확대',1.4,25,MUTED))
  for y,c in [(sig(.5,10),BLUE),(sig(.7,10),GOLD)]:self.show(Dot([-3.4+(y-.99)*680,-.2,0],color=c),e(f'{y:.6f}',-1.1,30,c,x=-1.8 if c==BLUE else 1.8),run_time=.35)
  self.show(e(r'0<\beta<\infty\quad\Rightarrow\quad\text{one-to-one}',-3.1,40))
 def s11(self):
  a=axis(2.3,3.1);self.add(a);g=curve(a,lambda x:sig(x,10));self.add(g)
  self.show(e(r'\beta\to\infty',4.6,42,GOLD));self.play(Transform(g,curve(a,lambda x:sig(x,35))),run_time=1.6)
  h=VGroup(Line(a.c2p(-5,0),a.c2p(0,0),color=GREEN),Line(a.c2p(0,1),a.c2p(5,1),color=GREEN),*[Circle(radius=.075,color=GREEN,fill_color=config.background_color,fill_opacity=1).move_to(a.c2p(0,y)) for y in [0,1]],Dot(a.c2p(0,.5),color=GREEN),e(r'\frac12',size=27,x=.5,y=a.c2p(0,.5)[1]))
  self.play(ReplacementTransform(g,h),run_time=.6);self.show(t('극한 함수로 전환',-.1,24,MUTED),run_time=.1)
  xs=np.linspace(-4,4,17);dots=VGroup(*[Dot([x*.8,-1,0],color=BLUE if x<0 else GREEN if x>0 else GOLD) for x in xs]);self.show(dots,numberline(-2.7,MUTED))
  self.play(*[dot.animate.move_to([-3.2 if x<0 else 3.2 if x>0 else 0,-2.7,0]) for x,dot in zip(xs,dots)],run_time=2)
  self.show(t('극한 함수: 일대일 대응이 사라진다',-3.9,29,PURPLE))
 def s12(self):
  b=ValueTracker(1);a,d,g=self.coupled(b);self.show(area_note(),run_time=.4)
  n=DecimalNumber(.25,num_decimal_places=2,font_size=29,color=GOLD).move_to([1.7,5.05,0]);n.add_updater(lambda o:o.set_value(b.get_value()/4));self.add(n,e(r'\max=\beta/4=',5.05,30,GOLD,x=-.7));self.to(114)
  self.play(b.animate.set_value(20),run_time=5.5);g.clear_updaters();n.clear_updaters()
 def s13(self):
  a=axis(.5,5,8);self.add(a)
  for b in [2,5,12]:self.add(curve(a,lambda x,b=b:rho(x,b),MUTED).set_opacity(.25))
  b=ValueTracker(2);g=always_redraw(lambda:curve(a,lambda x:rho(x,b.get_value()),GOLD,True));self.add(g)
  marks=always_redraw(lambda:VGroup(*[Dot(a.c2p(x,rho(x,b.get_value())),color=BLUE,radius=.06) for x in [-3,-2,-1,1,2,3]]));self.add(marks)
  self.play(b.animate.set_value(30),run_time=5);self.show(area_note(-3),e(r'x\ne0:\quad\sigma_\beta\prime(x)\to0',-4.1,37));g.clear_updaters();marks.clear_updaters()
 def s14(self):
  a=axis(.3,4,5);self.add(a);g=curve(a,lambda x:rho(x,20),GOLD,True);self.add(g)
  self.play(FadeOut(g),GrowArrow(delta(a)),run_time=1);self.show(e(r'\delta_0',3.1,65,PURPLE),t('디랙 델타 · 분포',4.6,34,PURPLE),t('화살표는 단위 질량의 상징',-2.6,25,MUTED),e(r'\sigma_\beta\prime\xrightarrow[\beta\to\infty]{\mathrm{distribution}}\delta_0',-3.8,40))
 def densities(self,k,decor=True):
  g=VGroup()
  for y,name,c,kind in [(3.4,'정규분포',BLUE,0),(.8,'로지스틱 분포',GREEN,1),(-1.8,'균일분포',GOLD,2)]:
   a=axis(y,1.65,4)
   if decor:g.add(a,t(name,y+1,24,c),t('전체 적분 = 1',y+.7,21,MUTED,x=2.2,width=2.4))
   if kind==2:
    w=1/k;g.add(Polygon(a.c2p(-w,0),a.c2p(-w,k/2),a.c2p(w,k/2),a.c2p(w,0),stroke_color=c,fill_color=c,fill_opacity=.18,stroke_width=2.5))
   else:g.add(curve(a,(lambda x:k/np.sqrt(2*PI)*np.exp(-.5*(k*x)**2)) if kind==0 else (lambda x:rho(x,k)),c,True))
  return g
 def s15(self):self.show(self.densities(1),run_time=1.2)
 def s16(self):
  k=ValueTracker(1);base=VGroup()
  for y,name,c in [(3.4,'정규분포',BLUE),(.8,'로지스틱 분포',GREEN),(-1.8,'균일분포',GOLD)]:base.add(axis(y,1.65,4),t(name,y+1,24,c),t('전체 적분 = 1',y+.7,21,MUTED,x=2.2,width=2.4))
  self.add(base)
  g=always_redraw(lambda:self.densities(k.get_value(),False));self.add(g)
  self.show(t('비음수 · 전체 적분 1 · 같은 점으로 집중',-3.8,24,MUTED));self.play(k.animate.set_value(7),run_time=6)
  g.clear_updaters();self.play(g.animate.set_opacity(.25),run_time=.5);self.show(e(r'\longrightarrow\delta_0',-3.05,45,PURPLE))
 def s17(self):
  self.show(t('구체적인 모양',4.2,28,MUTED),self.densities(1).scale(.6).move_to([0,1.8,0]),run_time=.5)
  self.to(149);self.show(e(r'\delta_0',-1.3,75,PURPLE),t('남는 정보: 전체량 1 · 집중 위치 0',-3.3,31,PURPLE))
 def fplot(self,top=3):
  a=axis(.7,4.6,top);self.add(a,curve(a,fun,BLUE),e('f(x)',4,37,BLUE,x=2.7));return a
 def s18(self):
  a=self.fplot();self.show(curve(a,lambda x:rho(x,2),GOLD,True),e(r'\rho_\beta(x)',-.9,36,GOLD,x=1.7),t('예시: 유계 연속함수 f',-3.5,26,MUTED))
 def s19(self):
  a=axis(3.1,2.3,3);d=axis(-.8,3,2);self.add(a,d,curve(a,fun,BLUE),curve(a,lambda x:rho(x,2),GOLD));self.show(curve(d,lambda x:fun(x)*rho(x,2),PURPLE,True),e(r'f(x)\rho_\beta(x)',.85,33,PURPLE),e(r'\int_{\mathbb R}f(x)\rho_\beta(x)\,dx',-3.5,45,PURPLE))
 def s20(self):
  a=self.fplot(6);b=ValueTracker(1);g=always_redraw(lambda:curve(a,lambda x:rho(x,b.get_value()),GOLD,True));self.add(g)
  # Analytic logistic characteristic function for this sinusoidal bounded f.
  def val():
   z=PI*1.2/b.get_value();return 1.6+.6*np.sin(.5)*z/np.sinh(z)
  n=DecimalNumber(val(),num_decimal_places=4,font_size=34,color=PURPLE).move_to([-1.8,-3.5,0]);n.add_updater(lambda o:o.set_value(val()));self.add(n,e(f'f(0)={fun(0):.4f}',-3.5,34,BLUE,x=1.8),t('곱한 함수의 전체 적분',-2.8,22,PURPLE,x=-1.8,width=3.4))
  self.add(Dot(a.c2p(0,fun(0)),color=BLUE),DashedLine(a.c2p(-5,fun(0)),a.c2p(0,fun(0)),color=BLUE))
  self.play(b.animate.set_value(6),run_time=2)
  inset=Axes(x_range=[-.25,.25,.25],y_range=[0,3,1],x_length=4.1,y_length=1.15,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([0,3.95,0])
  local=VGroup(inset,inset.plot(fun,x_range=[-.25,.25,.01],color=BLUE),t('원점 주변 확대: f(x) ≈ f(0)',4.95,23,BLUE),DashedLine(inset.c2p(-.25,fun(0)),inset.c2p(.25,fun(0)),color=GOLD,stroke_width=1))
  self.show(local,run_time=.4);self.play(b.animate.set_value(20),run_time=3.1)
  self.show(e(r'\int f\rho_\beta\longrightarrow f(0)',-4.1,34,PURPLE),run_time=.4);g.clear_updaters();n.clear_updaters()
 def s21(self):
  a=self.fplot();x=ValueTracker(-3.5)
  probe=always_redraw(lambda:VGroup(Arrow(a.c2p(x.get_value(),0),a.c2p(x.get_value(),fun(x.get_value())),buff=0,color=PURPLE,stroke_width=4),Dot(a.c2p(x.get_value(),fun(x.get_value())),color=GOLD),e('f(a)',size=30,color=GOLD).move_to(a.c2p(x.get_value(),fun(x.get_value()))+UP*.4)))
  self.add(probe);self.show(e(r'\int_{\mathbb R}f(x)\delta(x-a)\,dx=f(a)',-3.6,44,PURPLE),t('デルタ'.replace('デルタ','델타')+'가 놓인 위치의 값을 선택',-4.35,25,MUTED),run_time=.4)
  self.play(x.animate.set_value(2.7),run_time=4.7,rate_func=linear);probe.clear_updaters()

class Shot01(DeltaScene): shot=0
class Shot02(DeltaScene): shot=1
class Shot03(DeltaScene): shot=2
class Shot04(DeltaScene): shot=3
class Shot05(DeltaScene): shot=4
class Shot06(DeltaScene): shot=5
class Shot07(DeltaScene): shot=6
class Shot08(DeltaScene): shot=7
class Shot09(DeltaScene): shot=8
class Shot10(DeltaScene): shot=9
class Shot11(DeltaScene): shot=10
class Shot12(DeltaScene): shot=11
class Shot13(DeltaScene): shot=12
class Shot14(DeltaScene): shot=13
class Shot15(DeltaScene): shot=14
class Shot16(DeltaScene): shot=15
class Shot17(DeltaScene): shot=16
class Shot18(DeltaScene): shot=17
class Shot19(DeltaScene): shot=18
class Shot20(DeltaScene): shot=19
class Shot21(DeltaScene): shot=20
