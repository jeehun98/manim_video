"""Changing curves and lattices, exact 112-second supplied narration."""
import json,os,textwrap
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
from longforms.prime_geometry_00.scene import Intro
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_04_assets'/os.environ.get('PRIME_ASSET','default')
ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts')
config.frame_width=16;config.frame_height=9;config.background_color=BG

def solutions(p,d):return [(a,b) for a in range(-6,7) for b in range(-6,7) if a*a+d*b*b==p]
def lattice(x=0,y=.3,s=.4,stretch=np.sqrt(5),ideal=False):
 o=np.array([x,y,0]);g=VGroup()
 for a in range(-6,7):
  for b in range(-2,3):
   g.add(Dot(o+[a*s,b*s*stretch,0],radius=.035 if ideal and (a-b)%2==0 else .022,color=MINT if ideal and (a-b)%2==0 else '#475569'))
 g.add(Line(o+[-2.65,0,0],o+[2.65,0,0],color='#64748B',stroke_width=1),Line(o+[0,-2.15,0],o+[0,2.15,0],color='#64748B',stroke_width=1))
 return g

def picture(d=5,p=29,x=0,y=.25,s=.35,stretch=1,cell=True,counts=False):
 o=np.array([x,y,0]);g=lattice(x,y,s,stretch)
 g.add(ParametricFunction(lambda t:o+np.array([s*np.sqrt(p)*np.cos(t),s*stretch*np.sqrt(p/d)*np.sin(t),0]),t_range=[0,TAU],color=PURPLE,stroke_width=2.5))
 pts=solutions(p,d)
 for a,b in pts:g.add(Dot(o+[a*s,b*s*stretch,0],color=MINT,radius=.055))
 if cell:g.add(Polygon(o,o+[s,0,0],o+[s,s*stretch,0],o+[0,s*stretch,0],color=GOLD,stroke_width=1.5,fill_color=GOLD,fill_opacity=.12))
 if d==5 and p==29 and not counts:g.add(Arrow(o,o+[3*s,2*s*stretch,0],buff=0,color=GOLD,stroke_width=2))
 if counts:g.add(txt(f'{len(pts)}개',x,-2.35,26,MINT if pts else RED,width=2))
 return g

def triple(stretch=0,p=29):
 g=VGroup()
 for d,x in zip([1,2,5],[-5,0,5]):
  sy=1+(np.sqrt(d)-1)*stretch
  g.add(picture(d,p,x,.25,.32,sy,counts=True),eq(rf'x^2+{d if d!=1 else ""}y^2={p}',x,-1.8,28,width=4.3),eq(r'\mathbb Z[i]' if d==1 else rf'\mathbb Z[\sqrt{{-{d}}}]',x,2.55,27,width=4))
 return g

def cell(o,s=.48,stretch=np.sqrt(5)):
 o=np.array(o);a=np.array([2*s,0,0]);b=np.array([s,s*stretch,0])
 return VGroup(Polygon(o,o+a,o+a+b,o+b,color=MINT,fill_color=MINT,fill_opacity=.1),Arrow(o,o+a,buff=0,color=GOLD),Arrow(o,o+b,buff=0,color=PURPLE))

def arrow(a,b,color=GOLD):return Arrow(a,b,buff=0,color=color,stroke_width=3)

class Chapter(Intro):
 def construct(self):
  row=DATA['lines'][self.index-1];self.target_end=row['end']-row['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('04 · 곡선과 격자, 달라지는 산술',4.9,4.05,21,MINT,width=6),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(DATA['scenes'][self.index-1]['title'],0,3.17,30))
  cap=VGroup(*[txt(s,size=26,width=13.7) for s in textwrap.wrap(row['text'],width=62,break_long_words=False)]).arrange(DOWN,buff=.12).move_to([0,-3.77,0]);assert cap.width<14 and cap.height<1.12
  self.add(RoundedRectangle(width=14.7,height=1.25,corner_radius=.1,stroke_width=0,fill_color='#080D14',fill_opacity=.95).move_to([0,-3.77,0]),cap)
  self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps({'scene':self.index,'frames_checked':self.audit_frames,'caption_width':cap.width,'caption_height':cap.height,'duration':self.time}),encoding='utf-8')
 def show(self,*m,rt=.65):self.play(*[FadeIn(a) for a in m],run_time=rt)
 def playpart(self):
  i=self.index
  if i in [1,2,3]:
   g=triple();self.show(g)
   if i==1:self.show(eq('p=29',y=-2.9,size=27,color=GOLD),rt=.4)
   if i==2:
    self.at(2);self.show(eq(r'29=5^2+2^2',-4.1,-2.9,30,color=MINT),eq(r'x^2+2y^2\ne29\quad(x,y\in\mathbb Z)',3.1,-2.9,27,color=RED,width=7),rt=.7)
    self.play(Indicate(g[0],color=MINT,scale_factor=1),run_time=1)
   if i==3:
    self.show(eq(r'29=3^2+5\cdot2^2',y=-2.9,size=32,color=MINT),rt=.7);self.play(Indicate(g[6],color=MINT,scale_factor=1),run_time=1)
  elif i==4:
   primes=[3,5,7,11,13,17,19,23,29];g=VGroup()
   for j,p in enumerate(primes):g.add(txt(str(p),-4.8+j*1.2,1.6,27,GOLD,width=.7))
   for k,d in enumerate([1,2,5]):
    y=.6-k*1.05;g.add(eq(rf'd={d}',-6.2,y,28,width=1.4))
    for j,p in enumerate(primes):
     ok=bool(solutions(p,d));x=-4.8+j*1.2
     g.add(RoundedRectangle(width=.85,height=.7,corner_radius=.08,stroke_width=0,fill_color=MINT if ok else RED,fill_opacity=.18).move_to([x,y,0]),txt('✓' if ok else '×',x,y,32,MINT if ok else RED,width=.7))
   self.show(g,rt=1);self.show(txt('係数 d가 달라지면, 표현 가능한 소수의 집합도 달라진다'.replace('係数','계수'),y=-2.6,size=27,color=MUTED,width=13),rt=.6)
  elif i==5:
   self.show(picture(x=-3.5,s=.4),eq(r'z=x+y\sqrt{-5}',3.4,1.6,40,width=6))
   left=Square(side_length=.8,color=GOLD,fill_opacity=.1).move_to([2,.05,0]);right=Rectangle(width=.8,height=.8*np.sqrt(5),color=MINT,fill_opacity=.1).move_to([5,.55,0])
   self.show(left,right,arrow([2.7,.4,0],[4.3,.4,0]),txt('계수 좌표',2,-1.1,24,MUTED,width=2.7),txt('복소평면',5,-1.1,24,MUTED,width=2.7),eq(r'1\longmapsto\sqrt5',3.5,-2.3,33,color=GOLD,width=6))
  elif i==6:
   tracker=ValueTracker(1)
   g=always_redraw(lambda:picture(x=-3.3,s=.4,stretch=tracker.get_value()))
   self.add(g);self.show(eq(r'(X,Y)=(x,\sqrt5\,y)',3.4,1.5,37,width=6),eq(r'x^2+5y^2=29',3.4,.3,35,width=6),txt('格子 · 曲線 · 格子点'.replace('格子点','격자점').replace('格子','격자').replace('曲線','곡선')+' · 기저를 함께 변환',3.4,-1,25,MINT,width=6),eq(r'X^2+Y^2=29',3.4,-2,36,color=PURPLE,width=6))
   self.play(tracker.animate.set_value(np.sqrt(5)),run_time=5,rate_func=smooth);g.clear_updaters()
  elif i==7:
   t=ValueTracker(0);g=always_redraw(lambda:triple(t.get_value()));self.add(g)
   self.show(txt('동일한 격자, 다른 곡선',y=-2.9,size=25,color=MUTED),rt=.5)
   self.play(t.animate.set_value(1),run_time=4.5);g.clear_updaters()
   self.show(txt('격자점의 개수는 변하지 않는다',y=2,size=24,color=MINT),rt=.5)
  elif i==8:
   self.show(eq(r'\mathbb Z[i]',-4,1.8,41,color=BLUE),eq(r'R=\mathbb Z[\sqrt{-5}]',3.8,1.8,38,color=PURPLE,width=6),arrow([-1.9,1.8,0],[.4,1.8,0]))
   self.show(txt('유일 인수분해 성립',-4,.7,26,MINT,width=6),txt('같은 논리가 성립할까?',3.8,.7,26,GOLD,width=6),eq(r't^2\equiv-d\pmod p',y=-.6,size=38),eq(r'p\mid(t+\sqrt{-d})(t-\sqrt{-d})',y=-1.8,size=38,width=13),rt=.8)
  elif i in [9,14]:
   self.show(lattice(-3.4,.3,.52),Circle(radius=np.sqrt(7)*.52,color=PURPLE if i==9 else RED).move_to([-3.4,.3,0]))
   self.show(eq(r'R=\mathbb Z[\sqrt{-5}]',3.4,1.6,37,width=6),eq(r'|z|^2=x^2+5y^2=7',3.4,.2,33,width=6),eq('p=7' if i==9 else '0',3.4,-1.2,58,color=GOLD if i==9 else RED,width=6),txt('分解の可能性'.replace('分解の可能性','분해 가능성?') if i==9 else '원의 둘레 위 격자점',3.4,-2.3,25,MUTED,width=6))
   if i==14:self.play(Indicate(self.mobjects[-4],color=RED),run_time=1)
  elif i==10:
   self.show(eq(r'3^2\equiv2\equiv-5\pmod7',y=1.6,size=46,color=GOLD,width=13))
   self.show(eq(r'3^2+5=14=7\times2',y=.2,size=49,width=13),rt=1)
   self.show(eq(r'7\mid(3+\sqrt{-5})(3-\sqrt{-5})',y=-1.5,size=39,color=MINT,width=13),rt=.7)
  elif i==11:
   o=np.array([-5.8,.2,0]);s=.4;z=3+1j*np.sqrt(5);w=z.conjugate()
   plane=VGroup(*[Dot(o+[a*s,b*s*np.sqrt(5),0],radius=.022,color='#475569') for a in range(16) for b in range(-2,3)],Line(o+[-.1,0,0],o+[6.2,0,0],color=MUTED,stroke_width=1))
   self.show(plane,eq(r'\alpha=3+\sqrt{-5}',3.7,2,33,color=MINT,width=6),eq(r'\bar\alpha=3-\sqrt{-5}',3.7,1.2,33,color=PURPLE,width=6))
   tr=ValueTracker(0);v=always_redraw(lambda:arrow(o,o+s*np.array([(z*abs(w)**tr.get_value()*np.exp(1j*np.angle(w)*tr.get_value())).real,(z*abs(w)**tr.get_value()*np.exp(1j*np.angle(w)*tr.get_value())).imag,0])))
   conj=arrow(o,o+s*np.array([3,-np.sqrt(5),0]),PURPLE)
   self.add(v,conj);self.play(tr.animate.set_value(1),run_time=2);v.clear_updaters()
   self.show(eq(r'\alpha\bar\alpha=14',3.7,.1,35,width=6),eq(r'\frac{14}{7}=2\in R',3.7,-1,34,color=MINT,width=6),eq(r'\frac{3\pm\sqrt{-5}}7\notin R',3.7,-2.2,33,color=RED,width=6),rt=.8)
   self.play(v.animate.scale(1/7,about_point=o),conj.animate.scale(1/7,about_point=o),run_time=1.2)
  elif i==12:
   self.show(eq(r'\mathbb Z[i]',-3.7,2.1,35,color=BLUE),eq(r'\mathbb Z[\sqrt{-5}]',3.7,2.1,35,color=PURPLE))
   for x,p,f in [(-3.7,13,r'(5+i)(5-i)'),(3.7,7,r'(3+\sqrt{-5})(3-\sqrt{-5})')]:
    self.show(eq(rf'{p}\mid {f}',x,1,29,width=6.5),eq(rf'{p}\nmid '+(r'(5\pm i)' if p==13 else r'(3\pm\sqrt{-5})'),x,.1,28,width=6.5),rt=.4)
   self.show(txt('유일 인수분해 성립',-3.7,-1,26,MINT,width=6),txt('유일 인수분해? 아직 확인하지 않음',3.7,-1,25,GOLD,width=6.5),eq(r'N(\alpha)=13',-3.7,-2.2,36,color=MINT),eq(r'N(\alpha)\stackrel{?}=7',3.7,-2.2,36,color=GOLD))
  elif i==13:
   self.show(txt('비자명한 인수분해를 가정하면',y=2.3,size=25,color=GOLD),eq(r'7=\alpha\beta',y=1.2,size=48),eq(r'49=N(\alpha)N(\beta)',y=.1,size=40),eq(r'N(\alpha)>1,\quad N(\beta)>1',y=-1,size=35),eq(r'N(\alpha)=N(\beta)=7',y=-2.3,size=43,color=GOLD))
  elif i==15:
   self.show(lattice(-3.6,.1,.47),Circle(radius=np.sqrt(7)*.47,color=PURPLE).move_to([-3.6,.1,0]),eq(r'x^2+5y^2=7',3.3,2.1,38,width=6))
   self.show(eq(r'5y^2\le7\ \Rightarrow\ y=0,\pm1',3.3,1,32,width=6))
   for j,b in enumerate([0,1,-1]):
    yy=.1+b*.47*np.sqrt(5);line=Line([-6.25,yy,0],[-.95,yy,0],color=GOLD,stroke_width=2)
    self.play(Create(line),run_time=.45);self.show(eq(rf'y={b}\ \Rightarrow\ x^2={7-5*b*b}',3.3,-.1-j*.7,31,color=GOLD,width=6),rt=.35)
   self.show(txt('7과 2는 정수의 제곱이 아니다',3.3,-2.55,25,RED,width=6),rt=.5)
  elif i==16:
   self.show(txt('곱은 나눌 수 있다',-3.7,2.1,29,MINT,width=6),txt('자신은 더 분해되지 않는다',3.7,2.1,29,RED,width=6),eq(r'7\mid\alpha\bar\alpha',-3.7,.8,44,color=MINT),eq(r'7\nmid\alpha,\quad7\nmid\bar\alpha',-3.7,-.4,35,width=6.6),eq(r'7\ne\beta\gamma',3.7,.8,43,color=RED),txt('두 비단위 원소의 곱으로',3.7,-.4,25,MUTED,width=6),eq(r'\alpha=3+\sqrt{-5}',-3.7,-1.5,31,width=6))
   self.show(txt('7은 기약원이지만 소원소는 아니다',y=-2.6,size=33,color=GOLD,width=13),rt=.8)
  elif i==17:
   o=np.array([-3.7,.3,0]);s=.8
   geom=VGroup(Rectangle(width=s,height=s*np.sqrt(5),color=MINT).move_to(o),Circle(radius=s,color=RED,stroke_width=1.5).move_to(o),arrow(o,o+[s/2,s*np.sqrt(5)/2,0]),eq(r'\frac14+\frac54=\frac32>1',3.3,.7,39,color=RED,width=6),txt('기존 노름 감소 논리가 막힌다',3.3,-.6,26,MUTED,width=6),txt('이 관찰만으로 유일성 실패가 증명되지는 않는다',y=-2.3,size=24,color=MUTED,width=13))
   self.show(geom);self.at(2.8)
   factors=VGroup(eq(r'14=2\cdot7=(3+\sqrt{-5})(3-\sqrt{-5})',y=1.2,size=42,width=14),txt('서로 다른 두 기약인수분해',y=.1,size=31,color=RED),eq(r'N(2)=4,\quad N(7)=49,\quad N(3\pm\sqrt{-5})=14',y=-1,size=31,width=14),txt('노름 2·7인 원소 없음 · 단위는 ±1',y=-2.2,size=25,color=MUTED))
   self.cross(geom,factors,1)
  elif i==18:
   self.show(eq('14',y=2,size=55,color=GOLD),eq(r'2\cdot7',-3.7,.8,48,color=BLUE),eq(r'(3+\sqrt{-5})(3-\sqrt{-5})',3.7,.8,36,color=PURPLE,width=7))
   self.show(arrow([-3.7,.1,0],[0,-1.2,0],MUTED),arrow([3.7,.1,0],[0,-1.2,0],MUTED),txt('개별 원소보다 더 세밀한 산술적 구조',y=-1.9,size=32,color=MINT,width=13),txt('두 인수분해에 공통으로 담긴 관계는?',y=-2.65,size=25,color=GOLD,width=13),rt=1)
  elif i==19:
   o=np.array([-3.5,.1,0]);s=.48
   self.show(lattice(*o[:2],s),eq(r'R=\mathbb Z[\sqrt{-5}]',3.3,2,36,width=6))
   self.show(arrow(o,o+[2*s,0,0]),eq('2',-2.8,-.4,30,color=GOLD),eq(r'2m\quad(m\in\mathbb Z)',3.3,.9,33,color=GOLD,width=6),rt=.5)
   self.show(arrow(o,o+[s,s*np.sqrt(5),0],PURPLE),eq(r'1+\sqrt{-5}',-1.8,1.4,27,color=PURPLE,width=3),eq(r'n(1+\sqrt{-5})\quad(n\in\mathbb Z)',3.3,-.1,30,color=PURPLE,width=6),rt=.5)
   selected=lattice(*o[:2],s,ideal=True);self.play(FadeIn(selected),Create(cell(o,s)),run_time=1.3)
   self.show(eq(r'I=\{2m+n(1+\sqrt{-5}):m,n\in\mathbb Z\}',3.3,-1.4,29,color=MINT,width=6.5),txt('기존 격자는 고정 · 도달 가능한 점만 선택',y=-2.7,size=25,color=MUTED,width=13),rt=.6)
  elif i==20:
   self.show(lattice(-3.8,.2,.42),lattice(3.7,.2,.42,ideal=True),eq(r'R=\mathbb Z[\sqrt{-5}]',-3.8,2.65,31,color=BLUE,width=6),eq(r'I=(2,1+\sqrt{-5})',3.7,2.65,31,color=MINT,width=6))
   s=.42;o=np.array([3.7,.2,0]);left=np.array([-3.8,.2,0]);self.add(Polygon(left,left+[s,0,0],left+[s,s*np.sqrt(5),0],left+[0,s*np.sqrt(5),0],color=BLUE,fill_opacity=.12,stroke_width=1.5));self.show(cell(o,s),arrow(o,o+[3*s,s*np.sqrt(5),0]),eq(r'3+\sqrt{-5}',5.2,1.65,28,color=GOLD,width=3.8),rt=.7)
   self.show(txt('기본 영역의 넓이: √5',-3.8,-2.25,24,MUTED,width=6),txt('기본 영역의 넓이: 2√5',3.7,-2.25,24,MUTED,width=6),eq(r'\frac{N(3+\sqrt{-5})}{[R:I]}=\frac{14}{2}=7',y=-2.72,size=28,color=GOLD,width=13),rt=.8)
   self.play(Indicate(cell(o,s),color=MINT),run_time=1)
for _i in range(1,21):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
