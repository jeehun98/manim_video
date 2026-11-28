"""Eleven replaceable chapters with a persistent navigable concept map."""
import os,sys,json,textwrap
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from manim import *
import numpy as np
from quantum_series.shared.theme import FONT,BG,INK,MUTED,text
import episodes.energy01_force_gradient.tex_compat
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'script.json').read_text(encoding='utf-8'))
BLUE,PURPLE,GREEN,GOLD='#60A5FA','#C084FC','#34D399','#E9B66C'
config.frame_width,config.frame_height=9,16
config.pixel_width=int(os.environ.get('VIDEO_WIDTH','1080'))
config.pixel_height=int(os.environ.get('VIDEO_HEIGHT','1920'))
config.frame_rate=30;config.background_color=BG
def tx(s,x=0,y=0,size=27,color=INK,width=7.5):return text(s,x,y,size,color,width)
def eq(s,y=0,x=0,size=37,color=INK,width=7.4):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
NODES=[('고전역학',0,3,MUTED),('복소 파동함수',0,2,BLUE),('슈뢰딩거 방정식',0,1,BLUE),('작용소 · 교환자',-1.6,0,PURPLE),('고유함수 · 고윳값',1.6,0,GREEN),('하이젠베르크',-1.6,-1,PURPLE),('스펙트럼 이론',1.6,-1,GREEN),('에렌페스트',-1.6,-2,GOLD),('산란 · 역산란',1.6,-2,GREEN),('락스 방정식',-1.6,-3,PURPLE),('역산란 변환',1.6,-3,GREEN),('KdV 방정식',0,-4,BLUE),('적분가능계',0,-5,BLUE)]
EDGES=[(0,1),(1,2),(2,3),(2,4),(3,5),(4,6),(5,7),(6,8),(5,9),(8,10),(9,11),(10,11),(11,12)]
ACTIVE=[[2],[0],[1],[2],[3,5],[4,6],[7,0],[8],[11],[10,9,12],list(range(13))]
def concept_map(active,mini=False):
 nodes=VGroup();lines=VGroup()
 for i,(s,x,y,c) in enumerate(NODES):
  box=RoundedRectangle(width=2.65,height=.58,corner_radius=.1,stroke_width=1.3,color=c,fill_color=BG,fill_opacity=1).move_to([x,y,0])
  label=tx(s,x,y,19,c,2.42);n=VGroup(box,label)
  n.set_opacity(1 if i in active else .38);nodes.add(n)
 for a,b in EDGES:
  lines.add(Line(nodes[a].get_bottom(),nodes[b].get_top(),color=NODES[b][3],stroke_width=1.4).set_opacity(.9 if b in active else .22))
 # Ehrenfest returns to classical dynamics; a structural loop, not an implication.
 lines.add(DashedVMobject(VMobject().set_points_as_corners([nodes[7].get_left(),[-3.12,-2,0],[-3.12,3,0],nodes[0].get_left()]),num_dashes=28).set_color(GOLD).set_stroke(width=1.3).set_opacity(1 if 7 in active else .22))
 group=VGroup(lines,nodes)
 if mini:
  group.scale_to_fit_height(3.15).move_to([-2.98,5.82,0]);panel=RoundedRectangle(width=2.65,height=3.55,corner_radius=.12,color='#26344C',stroke_width=1,fill_color='#0C1424',fill_opacity=1).move_to(group)
  return VGroup(panel,group).set_z_index(20)
 return group
class MathWorld(Scene):
 shot=0
 def setup(self):
  self.spec=DATA['scenes'][self.shot];self.offset=self.spec['start'];self.audit=[]
  self.map=concept_map(ACTIVE[self.shot],True);self.add(self.map)
  self.add(tx('수학적 연결 지도',1.35,7.05,21,MUTED,4.7),tx(self.spec['title'],1.35,6.05,29,INK,4.65),tx(f"{self.shot+1:02} / 11",1.35,4.9,19,MUTED,4.5))
  self.caption=VGroup();self.caption_key=-1;self.add(self.caption)
 def update_mobjects(self,dt):
  super().update_mobjects(dt)
  t=self.offset+self.time
  index=next((i for i,s in enumerate(DATA['sentences']) if s['start']<=t<s['end']),len(DATA['sentences'])-1)
  if index!=self.caption_key:
   self.caption_key=index;s=DATA['sentences'][index]
   lines=textwrap.wrap(s['text'],width=26,break_long_words=False,break_on_hyphens=False)
   # A single sentence stays visible over its supplied interval, without invented sub-timings.
   label=tx('\n'.join(lines),0,-6,29,INK,7.35).set_z_index(31)
   panel=RoundedRectangle(width=8.05,height=max(1.0,label.height+.43),corner_radius=.14,stroke_width=0,fill_color='#111C30',fill_opacity=.98).move_to(label).set_z_index(30)
   assert label.get_bottom()[1]>-7.65 and panel.get_top()[1]<-4.65,(index,label.height)
   self.caption.become(VGroup(panel,label));self.audit.append(dict(sentence=index,bottom=float(label.get_bottom()[1]),top=float(panel.get_top()[1])))
 def to(self,t):
  delta=t-self.offset-self.time
  if delta<-.04:raise ValueError((t,self.offset+self.time))
  if delta>.001:self.wait(delta,frozen_frame=False)
 def show(self,*m,run_time=.6):self.play(*[FadeIn(x,shift=UP*.12) for x in m],run_time=run_time)
 def swap(self,old,new):self.play(FadeOut(old),FadeIn(new),run_time=.5);return new
 def graph(self,f,y=1,color=BLUE,amp=1):
  xs=np.linspace(-3.5,3.5,241)
  return VMobject(color=color,stroke_width=3).set_points_as_corners([[x,y+amp*f(x),0] for x in xs])
 def wave(self,y=1,color=BLUE,phase=0):return self.graph(lambda x:np.exp(-x*x/3)*np.cos(5*x+phase),y,color)
 def note(self,s,y=-3.7,color=MUTED,size=23):return tx(s,0,y,size,color)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.spec['end'])
  for m in self.mobjects:
   if m is self.caption or m is self.map or m.width<.001 or m.height<.001:continue
   assert m.get_left()[0]>=-4.35 and m.get_right()[0]<=4.35,('horizontal bounds',self.shot,str(m))
   assert m.get_bottom()[1]>=-4.75 and m.get_top()[1]<=7.9,('body bounds',self.shot,str(m))
  out=Path(os.environ.get('MAP_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/f'{self.shot+1:02}.json').write_text(json.dumps(self.audit),encoding='utf-8')
 def s01(self):
  m=concept_map([2]).scale_to_fit_height(7.5).move_to([0,-.1,0]);self.show(m,eq(r'i\hbar\partial_t\psi=\hat H\psi',y=-4.3,size=34,color=BLUE))
  self.to(4)
  for i in [0,1,3,4,6,8,11,12]:self.play(Indicate(m[1][i],color=NODES[i][3]),run_time=.55)
 def s02(self):
  axes=Axes(x_range=[-2,2,1],y_range=[-1.5,1.5,1],x_length=6.6,y_length=3.4,tips=False,axis_config={'color':MUTED}).move_to([0,1,0])
  dot=Dot(axes.c2p(1,.8),color=GOLD);labels=VGroup(tx('상공간',y=3.3,color=MUTED),eq(r'(q,p)',y=-1.3,color=GOLD),eq('q',x=3.6,y=.7,size=25),eq('p',x=.3,y=2.8,size=25));self.show(axes,dot,labels)
  self.play(MoveAlongPath(dot,Ellipse(width=4,height=2.2).move_to(axes)),run_time=3)
  self.to(18);self.play(FadeOut(axes),FadeOut(dot),FadeOut(labels),run_time=.5)
  slits=VGroup(*[Line([-1.5,a,0],[-1.5,b,0],color=MUTED) for a,b in [(-.8,.3),(.65,1.25),(1.6,2.8)]])
  bands=VGroup(*[Line([1.8,.3+i*.22,0],[3,.3+i*.22,0],stroke_width=6,color=BLUE).set_opacity(.15+.85*np.cos(i*.85)**2) for i in range(12)])
  self.show(slits,bands,tx('이중 슬릿 → 간섭무늬',y=-2.4,size=28,color=BLUE))
  self.show(self.note('고전적인 상태점만으로는 충분하지 않다',-3.7))
 def s03(self):
  real=self.wave(2,BLUE);imag=self.wave(2,PURPLE,PI/2);self.show(real,imag,tx('Re ψ',-2.3,3.55,24,BLUE),tx('Im ψ',2.3,3.55,24,PURPLE))
  self.to(30);c=np.array([-1.8,-1,0]);circle=Circle(radius=1.15,color=MUTED).move_to(c);arrow=Arrow(c,c+[.9,.6,0],buff=0,color=GOLD)
  self.show(circle,arrow,eq(r'\psi=Ae^{i\theta}',x=1.7,y=-.6,size=34,width=3.8),tx('A : 진폭\nθ : 위상',1.7,-1.7,25,GOLD,3.6))
  self.play(Rotate(arrow,angle=1.2,about_point=c),Transform(real,self.wave(2,BLUE,1.2)),Transform(imag,self.wave(2,PURPLE,PI/2+1.2)),run_time=2)
 def s04(self):
  w=self.wave(1);self.show(w,eq(r'\psi(x,0)\ \longrightarrow\ \psi(x,t)\;?',y=-1,color=BLUE))
  self.to(39);self.play(FadeOut(w),run_time=.4)
  a=VGroup(eq(r'H(q,p)=\frac{p^2}{2m}+V(q)',y=2.7),eq(r'\dot q=\partial_pH,\quad\dot p=-\partial_qH',y=1.4,size=31));self.show(a)
  self.to(43);self.show(eq(r'\hat H=-\frac{\hbar^2}{2m}\frac{d^2}{dx^2}+V(x)',y=.1,color=BLUE))
  self.to(49);self.show(eq(r'i\hbar\frac{\partial\psi}{\partial t}=\hat H\psi',y=-2.6,size=48,color=BLUE),self.note('시간 발전을 결정하는 구조',-3.8))
 def s05(self):
  self.show(eq(r'\hat X\psi=x\psi',y=2.7,x=-1.95,size=32,width=3.6),eq(r'\hat P\psi=-i\hbar\psi\prime',y=2.7,x=1.95,size=32,width=3.7))
  self.to(58);self.show(self.wave(.9,BLUE),tx('함수에 작용하는 연산',y=-.5,size=25))
  self.to(63);a=VGroup(eq(r'\hat X\hat P\psi=-i\hbar x\psi\prime',y=-1.5,size=34,color=PURPLE),eq(r'\hat P\hat X\psi=-i\hbar(x\psi\prime+\psi)',y=-2.5,size=34,color=PURPLE));self.show(a)
  self.to(68);self.play(FadeOut(a),run_time=.4);self.show(eq(r'[\hat X,\hat P]=i\hbar I',y=-1.4,color=PURPLE))
  self.to(71);self.show(eq(r'\Delta X\Delta P\geq\hbar/2',y=-2.4,color=GOLD))
  self.to(74);self.show(eq(r'\frac{d\hat A_H}{dt}=\frac{i}{\hbar}[\hat H_H,\hat A_H]',y=-3.4,size=32,color=PURPLE),self.note('관측량의 명시적 시간 의존성 없음',-4.25,size=19))
 def s06(self):
  f=eq(r'Av=\lambda v\quad\longrightarrow\quad\hat H\phi_n=E_n\phi_n',y=3,size=34,color=GREEN);self.show(f)
  combo=self.graph(lambda x:sum(np.sin(n*PI*(x+3.5)/7)/n for n in [1,2,3]),1.4);self.show(combo)
  self.to(85);self.play(FadeOut(combo),run_time=.4)
  parts=VGroup()
  for n,x in enumerate([-2.5,0,2.5],1):
   curve=VMobject(color=[BLUE,GREEN,PURPLE][n-1]).set_points_as_corners([[x+u,-.1+.6*np.sin(n*PI*(u+1)/2),0] for u in np.linspace(-1,1,81)])
   c=np.array([x,-1.75,0]);pointer=Line(c,c+RIGHT*.47,color=[BLUE,GREEN,PURPLE][n-1]);parts.add(pointer)
   self.show(curve,Circle(radius=.55,color=MUTED).move_to(c),pointer,eq(f'E_{n}',x=x,y=-2.7,size=27))
  self.to(88)
  self.play(*[Rotate(p,-(i+1)**2*.9,about_point=[[-2.5,0,2.5][i],-1.75,0]) for i,p in enumerate(parts)],run_time=3)
  self.to(92);self.show(eq(r'\psi(x,t)=\sum_n c_n\phi_n(x)e^{-iE_nt/\hbar}',y=-3.8,size=33,color=GREEN),self.note('예: 무한 퍼텐셜 우물',-4.4,size=19))
 def s07(self):
  self.show(self.graph(lambda x:.32*x*x,.0,MUTED),tx('조화 퍼텐셜 · 결맞음 상태',y=3.8,size=25,color=MUTED))
  tracker=ValueTracker(1.8)
  wave=always_redraw(lambda:self.graph(lambda x:1.5*np.exp(-5*(x-tracker.get_value())**2),0,BLUE))
  dot=always_redraw(lambda:Dot([tracker.get_value(),0,0],color=GOLD,radius=.1));line=always_redraw(lambda:DashedLine([tracker.get_value(),-.4,0],[tracker.get_value(),2,0],color=BLUE))
  self.show(wave,dot,line,tx('파동묶음의 평균 위치 = 고전 입자의 위치',y=-1.3,size=25,color=GOLD))
  self.play(tracker.animate.set_value(-1.8),run_time=4,rate_func=smooth);self.play(tracker.animate.set_value(1.8),run_time=4,rate_func=smooth)
  self.to(107);self.show(eq(r'\frac{d\langle X\rangle}{dt}=\frac{\langle P\rangle}{m}',y=-2.4,size=32,color=GOLD),eq(r'\frac{d\langle P\rangle}{dt}=-\langle V\prime(X)\rangle',y=-3.5,size=32,color=GOLD))
 def s08(self):
  self.to(113)
  barrier=Polygon([-.7,.1,0],[-.7,2.7,0],[.7,2.7,0],[.7,.1,0],color=MUTED,fill_opacity=.15)
  inc=self.graph(lambda x:.4*np.sin(8*x) if x<-.8 else 0,1.8,BLUE);ref=self.graph(lambda x:.25*np.sin(8*x) if x<-.8 else 0,.65,GOLD);out=self.graph(lambda x:.3*np.sin(8*x) if x>.8 else 0,1.8,GREEN)
  self.show(barrier,inc,tx('입사파',-2.2,3.25,24,BLUE))
  self.to(115);self.show(ref,out,Arrow([-3,-.6,0],[-1,-.6,0],color=BLUE),Arrow([-1,-1.15,0],[-3,-1.15,0],color=GOLD),Arrow([1,-.6,0],[3,-.6,0],color=GREEN),tx('반사파',-2.2,-1.55,19,GOLD),tx('투과파',2.2,3.25,24,GREEN),eq(r'V(x)\ \longrightarrow\ \mathcal S',y=-2.3,color=GREEN))
  self.to(118);self.play(barrier.animate.set_opacity(.12),run_time=.5);q=eq('?',y=1.4,color=GREEN,size=60);self.show(q)
  self.to(121);self.show(eq(r'\mathcal S\ \longrightarrow\ V(x)',y=-3,color=GREEN),self.note('여러 에너지의 산란 정보 + 결합상태 정보',-4.1,size=21))
  self.to(125);self.play(FadeOut(q),barrier.animate.set_opacity(1),run_time=2)
 def s09(self):
  phase=ValueTracker(0)
  # Physical elevation eta=-u: the chosen minus-sign KdV has negative solitons.
  wave=always_redraw(lambda:self.graph(lambda x:1.35/np.cosh(1.35*(x+1.5-phase.get_value()))**2,1.5,BLUE));self.show(wave,tx('수면 η(x,t)',y=3.4,color=BLUE))
  self.play(phase.animate.set_value(1),run_time=4,rate_func=linear)
  self.to(137);kdv=eq(r'u_t-6uu_x+u_{xxx}=0',y=-.4,color=GREEN);self.show(kdv)
  self.to(141);circles=VGroup(*[Circle(radius=.48,color=c).move_to([x,-2,0]) for x,c in zip([-2.4,0,2.4],[BLUE,GREEN,PURPLE])]);self.show(circles)
  self.to(145);links=VGroup(*[Line([a,-1.8,0],[b,-2.2,0],color=GOLD,stroke_width=1.4) for a,b in [(-2.4,0),(0,2.4),(-2.4,2.4)]]);self.show(links,self.note('비선형 항: 푸리에 성분의 시간 발전이 결합',-3.3,GOLD,22))
  self.to(150);self.play(FadeOut(circles),FadeOut(links),FadeOut(wave),run_time=.4)
  self.show(self.graph(lambda x:-1.35/np.cosh(1.35*(x+.5))**2,1.5,GREEN),tx('u = −η',2.3,2.5,25,GREEN))
  self.show(eq(r'L(t)=-\frac{d^2}{dx^2}+u(x,t)',y=-2,size=36,color=GREEN),self.note('부호 규약: u = −η (정규화된 물결 높이)',-4.2,size=20))
 def s10(self):
  cards=VGroup()
  for x,y,s,c in [(-2,2.5,r'u(x,0)',BLUE),(2,2.5,r'\mathcal S(0)',GREEN),(2,-.5,r'\mathcal S(t)',GREEN),(-2,-.5,r'u(x,t)',BLUE)]:
   content=VGroup(RoundedRectangle(width=3.1,height=1.8,corner_radius=.14,color=c,fill_color='#111C30',fill_opacity=1).move_to([x,y,0]),eq(s,x=x,y=y+.56,size=27,color=c,width=2.8))
   if x<0:
    shift=0 if y>0 else .65
    curve=VMobject(color=BLUE,stroke_width=2.5).set_points_as_corners([[x+z,y-.45+.7*np.exp(-18*(z+.65-shift)**2)+.36*np.exp(-12*(z-.55-shift/3)**2),0] for z in np.linspace(-1.3,1.3,100)])
    content.add(curve)
   else:
    for j in range(3):
     center=np.array([x+(j-1)*.84,y-.15,0]);angle=.3*j+(0 if y>0 else .8*(j+1))
     content.add(Circle(radius=.31,color=MUTED,stroke_width=1).move_to(center),Line(center,center+.28*np.array([np.cos(angle),np.sin(angle),0]),color=GREEN,stroke_width=2))
   cards.add(content)
  self.show(cards[0]);self.play(TransformFromCopy(cards[0],cards[1]),GrowArrow(Arrow([-.4,2.5,0],[.4,2.5,0],buff=0,color=GREEN)),run_time=1.5)
  self.to(160);self.show(cards[2],Arrow([2,1.4,0],[2,.6,0],buff=0,color=GREEN),tx('고윳값 보존 · 산란 데이터의 시간 발전',y=-2,size=23,color=GREEN))
  self.to(163);self.play(TransformFromCopy(cards[2],cards[3]),GrowArrow(Arrow([.4,-.5,0],[-.4,-.5,0],buff=0,color=GREEN)),run_time=1.4)
  self.to(165);self.show(tx('역산란 변환 → 적분가능계',y=3.85,size=29,color=GREEN))
  self.to(168);self.show(eq(r'\frac{dA_H}{dt}=\frac{i}{\hbar}[H_H,A_H]\qquad\frac{dL}{dt}=[B,L]',y=-3.05,size=29,color=PURPLE),self.note('서로 다른 이론에 나타나는 교환자 구조',-4.15,size=21))
 def s11(self):
  m=concept_map(list(range(13))).scale_to_fit_height(7.35).move_to([0,.1,0]);self.show(m)
  self.play(LaggedStart(*[Indicate(e,color=BLUE) for e in m[0]],lag_ratio=.12),run_time=3)
  self.to(176);self.show(tx('표현을 바꾸고, 구조를 발견하다.',y=-4.2,size=29,color=GOLD))
