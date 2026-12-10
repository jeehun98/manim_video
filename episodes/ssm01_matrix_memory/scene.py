"""State space memory, exact 175 seconds."""
import json,sys
from pathlib import Path
from bisect import bisect_right
from manim import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import longforms.qcs01_speed.direction as shared
from longforms.qcs01_speed.direction import QCSScene,label,FONT
shared.FPS=30
config.frame_rate=30
config.background_color='#0B1020'
config.tex_dir=HERE.parents[1]/'media/ssm01/tex'
import manim.utils.tex_file_writing as tex_writer
_compile_tex=tex_writer.compile_tex
def compile_checked(tex_file,compiler,output_format):
    try:return _compile_tex(tex_file,compiler,output_format)
    except ValueError:
        produced=tex_file.with_suffix(output_format)
        log=tex_file.with_suffix('.log').read_text(encoding='utf-8',errors='replace')
        if produced.exists() and produced.stat().st_size>0 and 'Output written on' in log and not any(line.startswith('!') for line in log.splitlines()):return produced
        raise
tex_writer.compile_tex=compile_checked
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
BLUE,GOLD,PURPLE,GREEN,RED,INK,MUTED='#61A6E8','#DFB957','#AC94E5','#53C8B3','#ED7E83','#E8EDF5','#8B9CB7'
def txt(s,y=0,size=32,color=INK,x=0,width=7.3):return label(s,x=x,y=y,size=size,color=color,width=width)
def eq(s,y=0,size=47,color=INK,x=0,width=7.3):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
class StateBase(QCSScene):
 data=DATA
 def setup(self):
  super().setup();self.remove(self.mobjects[0]);self.add(txt('MATHEMATICS  /  DIFFERENTIAL EQUATIONS & MEMORY',7.05,17,MUTED))
  self.caption_panel.move_to(DOWN*6)
 def clear(self):
  obs=[m for m in self.mobjects if m not in [self.title,self.caption,self.caption_panel] and m.get_center()[1]<6.5]
  if obs:self.play(*[FadeOut(m) for m in obs],run_time=.3)
 def update_caption(self,mob,dt=0):
  now=self.offset+self.time;i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1);s=DATA['sentences'][i]
  cards=s['cards']
  card=min(len(cards)-1,int((now-s['start']+1e-7)/(s['end']-s['start'])*len(cards)));key=(i,card)
  if self.caption_index==key:return
  self.caption_index=key
  c=Text(cards[card],font=FONT,font_size=30,color=INK,line_spacing=1.1)
  if c.width>7.3:c.scale_to_fit_width(7.3)
  c.move_to(DOWN*6)
  assert c.get_bottom()[1]>-7 and c.get_top()[1]<-5
  self.caption_records.append(dict(sentence=i+1,card=card,at=round(now,4),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
  mob.become(c).set_z_index(40)

from episodes.ssm01_matrix_memory.math_model import A,B,TIMES,thermal,components,discretize,expm
ORANGE='#EAA247'
def box(s,c=BLUE,w=1.7):return VGroup(RoundedRectangle(width=w,height=.8,corner_radius=.12,color=c,stroke_width=1.4,fill_color=c,fill_opacity=.1),txt(s,size=29,color=c,width=w-.15))
class StateSpaceFilm(StateBase,MovingCameraScene):
 replace=Scene.replace
 shot=0
 def heading(self,s):self.play(Transform(self.title,txt(s,5.5,33)),run_time=.3)
 def s01(self):self.opening();self.cooling();self.history();self.matrix();self.inputs();self.language();self.discrete();self.ending()
 def opening(self):
  self.heading('현재의 변화 안에 남아 있는 과거')
  self.object=RoundedRectangle(width=1.6,height=1.6,corner_radius=.15,color=ORANGE,fill_color=ORANGE,fill_opacity=.65).move_to(UP*2)
  self.show(self.object,eq(r'\frac{dT}{dt}',-.1,49,BLUE));self.to(4)
  self.timeline=NumberLine(x_range=[0,7,1],length=6.8,include_numbers=False).move_to(DOWN*2.2)
  self.show(self.timeline)
  for t in TIMES:self.show(Arrow(self.timeline.n2p(t),self.timeline.n2p(t)+UP*.65,color=ORANGE,buff=0),run_time=.3)
  self.show(Dot(self.timeline.n2p(6.5),color=BLUE),txt('과거 입력 → 현재 상태',-3.8,31));self.to(11)
 def cooling(self):
  self.heading('온도 차이로 표현하는 냉각')
  for m in list(self.mobjects):
   if m not in [self.object,self.title,self.caption,self.caption_panel] and m.get_center()[1]<6.5:self.remove(m)
  self.play(self.object.animate.scale(.65).move_to([-2.4,3.6,0]),run_time=.5)
  self.show(eq(r'x(t)=T(t)-T_e',3.6,42,BLUE,x=.7,width=4.7));self.to(14)
  self.show(eq(r'\dot x=-ax,\qquad a>0',1.9,47,PURPLE),txt('온도 차이가 클수록 빠르게 방출',.7,28,MUTED))
  self.ax=Axes(x_range=[0,7,1],y_range=[0,1.5,.5],x_length=6.3,y_length=2.7,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(DOWN*1.3);self.show(self.ax);self.to(22)
  self.decay=self.ax.plot(lambda t:np.exp(-.5*t),x_range=[0,7],color=BLUE)
  self.play(Create(self.decay),run_time=2)
  self.show(eq(r'x(t)=e^{-at}x(0)',-3.9,43,BLUE));self.to(27)
 def history(self):
  self.clear();self.heading('서로 다른 시점에 열을 공급한다')
  self.show(eq(r'\dot x=-ax+u(t)',4.1,42,PURPLE))
  self.ax=Axes(x_range=[0,7,1],y_range=[0,2,1],x_length=6.3,y_length=3.2,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(UP*.3)
  self.show(self.ax)
  self.curves=VGroup()
  for j,t in enumerate(TIMES):
   c=[GOLD,ORANGE,PURPLE][j];self.show(Arrow(self.ax.c2p(t,0),self.ax.c2p(t,1),color=c,buff=0),run_time=.3)
   self.curves.add(self.ax.plot(lambda x,t=t:np.exp(-.5*(x-t)),x_range=[t,7],color=c))
  self.play(Create(self.curves),run_time=1);self.to(31)
  self.show(DashedLine(self.ax.c2p(6,0),self.ax.c2p(6,1.8),color=BLUE))
  self.history_note=txt('각 입력이 현재까지 남긴 영향',-2.1,29)
  self.show(*[Dot(self.ax.c2p(6,np.exp(-.5*(6-t))),color=c) for t,c in zip(TIMES,[GOLD,ORANGE,PURPLE])],self.history_note);self.to(38)
  # Each discontinuous impulse response is drawn as its own continuous segment.
  total=VGroup()
  for lo,hi in [(0,1),(1,3),(3,5),(5,7)]:
   if lo:total.add(Line(self.ax.c2p(lo,thermal(lo)-1),self.ax.c2p(lo,thermal(lo)),color=BLUE,stroke_width=4))
   total.add(self.ax.plot(lambda t:thermal(t),x_range=[lo+1e-5,hi-1e-5,.025],color=BLUE,stroke_width=4))
  self.play(self.curves.animate.set_stroke(opacity=.3),Create(total),run_time=2)
  self.sum_eq=eq(r'x(t)=\sum_{t_j\le t}q_j e^{-a(t-t_j)}',-3.2,40,BLUE);self.show(self.sum_eq,txt('충격 형태의 열 공급 · 초기 온도 차이 0',-4.4,22,MUTED));self.to(44)
  self.play(ReplacementTransform(self.sum_eq,eq(r'x(t)=\int_0^t e^{-a(t-\tau)}u(\tau)\,d\tau',-3.2,39,BLUE)),run_time=.7);self.to(49)
  self.play(ReplacementTransform(self.history_note,txt('과거의 영향이 남는 비율',-2.1,29,PURPLE)),run_time=.4)
  self.show(eq(r'e^{-a(t-\tau)}',2.9,48,PURPLE));self.to(54)
 def matrix(self):
  self.clear();self.heading('여러 상태가 서로 영향을 주고받으면')
  left=box('x₁',ORANGE).move_to([-2,2.8,0]);right=box('x₂',BLUE).move_to([2,2.8,0]);self.show(left,right,DoubleArrow([-1,2.8,0],[1,2.8,0],color=PURPLE,buff=0),txt('열의 교환',4,28,MUTED));self.to(59)
  self.show(eq(r'h=\begin{bmatrix}x_1\\x_2\end{bmatrix}',.7,46,BLUE),eq(r'A=\begin{bmatrix}-a-b&b\\b&-a-b\end{bmatrix}',-1.2,41,PURPLE),eq(r'\dot h=Ah',-3.4,52),txt('a: 주변으로의 손실 · b: 두 물체의 열교환',-4.5,22,MUTED));self.to(66)
  self.clear();self.heading('지수함수에서 행렬 지수함수로')
  self.show(eq(r'e^{-at}\quad\longrightarrow\quad e^{At}',3.8,54,PURPLE),eq(r'h(t)=e^{At}h(0)',2.3,48,BLUE));self.to(71)
  # Two different linear systems: anisotropic decay and rotating decay.
  time=ValueTracker(0);self.clouds=[]
  for cx,kind in [(-1.9,0),(1.9,1)]:
   center=np.array([cx,-.4,0]);r=1.4
   self.show(Line(center+LEFT*1.55,center+RIGHT*1.55,color=MUTED,stroke_width=1),Line(center+DOWN*1.55,center+UP*1.55,color=MUTED,stroke_width=1))
   def cloud(cx=cx,kind=kind):
    t=time.get_value();M=np.diag(np.exp(-np.array([.2,1.2])*t)) if kind==0 else np.exp(-.3*t)*np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
    center=np.array([cx,-.4,0]);end=center+np.r_[M@np.array([.8,.6])*1.4,0]
    return VGroup(*[Dot(center+np.r_[M@np.array([np.cos(a),np.sin(a)])*1.4,0],radius=.035,color=BLUE) for a in np.linspace(0,TAU,32,endpoint=False)],Arrow(center,end,buff=0,color=GOLD,stroke_width=3),Dot(end,radius=.05,color=GOLD))
   g=always_redraw(cloud);self.clouds.append(g);self.show(g)
  self.show(txt('방향마다 다른 감쇠',-2.4,23,x=-1.9,width=3.4),txt('회전하며 감쇠',-2.4,23,x=1.9,width=3.4),txt('서로 다른 A의 예시 · 열교환 행렬과 구분',-4.3,22,MUTED))
  self.play(time.animate.set_value(3),run_time=6,rate_func=linear);self.to(83)
  for g in self.clouds:g.clear_updaters()
 def inputs(self):
  self.clear();self.heading('과거 입력은 변형되어 현재에 누적된다')
  self.show(eq(r'\dot h=Ah+Bu',4.1,45,PURPLE))
  ax=Axes(x_range=[0,1.7,.5],y_range=[0,.9,.3],x_length=5.8,y_length=3.2,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(UP*.3);self.show(ax)
  vectors=components(6);arrows=VGroup(*[Arrow(ax.c2p(0,0),ax.c2p(*v),buff=0,color=c) for v,c in zip(vectors,[GOLD,ORANGE,PURPLE])]);self.show(arrows);self.to(88)
  running=np.zeros(2)
  for i,v in enumerate(vectors):
   self.play(Transform(arrows[i],Arrow(ax.c2p(*running),ax.c2p(*(running+v)),buff=0,color=[GOLD,ORANGE,PURPLE][i])),run_time=.6);running+=v
  self.show(Arrow(ax.c2p(0,0),ax.c2p(*running),buff=0,color=BLUE,stroke_width=5),eq(r'h(t)=e^{At}h(0)+\int_0^t e^{A(t-\tau)}Bu(\tau)\,d\tau',-2.6,35,BLUE),txt('변형된 과거 입력들의 합',-4,29));self.to(95)
  self.clear();self.heading('현재 상태와 미래 입력이면 충분하다')
  self.show(box('h(t)',BLUE,w=2).move_to([0,2.7,0]),Arrow([0,2,0],[0,.4,0],color=PURPLE),box('h(t+s)',BLUE,w=2.5).move_to([0,-.3,0]),txt('미래 입력 u',1,28,ORANGE,x=2.2,width=3),txt('모델 A, B와 미래 입력이 주어진 경우',-2.2,27),txt('모든 과거 이력을 그대로 복원한다는 뜻은 아님',-4,23,MUTED));self.to(105)
  self.clear();self.heading('State Space Model · 상태 공간 모델')
  self.show(box('u(t)',ORANGE).move_to([-2.6,2.4,0]),box('h(t)',BLUE).move_to([0,2.4,0]),box('y(t)',GREEN).move_to([2.6,2.4,0]),Arrow([-1.7,2.4,0],[-.9,2.4,0],color=PURPLE),Arrow([.9,2.4,0],[1.7,2.4,0],color=PURPLE),eq(r'\dot h=Ah+Bu',.1,53),eq(r'y=Ch',-1.5,48,GREEN));self.to(111)
 def language(self):
  self.heading('물리적 입력에서 순차적인 정보로')
  self.show(txt('열의 공급 → 정보의 입력',-3.4,33,ORANGE));self.to(117)
  self.clear();self.heading('새로운 정보가 상태를 바꾼다')
  self.names=VGroup(*[box(s,MUTED,w=1.6) for s in ['철수','영희','민수']]).arrange(RIGHT,buff=.7).move_to(UP*1.8)
  self.info_text=txt('정보를 순서대로 입력',3.7,31,ORANGE)
  self.show(self.names,self.info_text,txt('상태 갱신의 개념 예시 · 실제 신경망 내부 표현 아님',-4.3,21,MUTED));self.to(122)
  self.apple=VGroup(Circle(radius=.18,fill_color=RED,fill_opacity=1,stroke_width=0).shift(LEFT*.1),Circle(radius=.18,fill_color=RED,fill_opacity=1,stroke_width=0).shift(RIGHT*.1)).move_to([-2.3,.6,0])
  self.state_eq=eq(r'h_{\rm example}=(1,0,0)^T',-2.4,42,BLUE)
  self.sentence=txt('철수는 사과를 가지고 있다.',3.7,29,ORANGE)
  self.play(ReplacementTransform(self.info_text,self.sentence),FadeIn(self.apple),FadeIn(self.state_eq),run_time=.6);self.to(128)
  self.play(self.apple.animate.shift(RIGHT*4.6),ReplacementTransform(self.state_eq,eq(r'h_{\rm example}=(0,0,1)^T',-2.4,42,BLUE)),ReplacementTransform(self.sentence,txt('철수는 사과를 민수에게 건네주었다.',3.7,29,ORANGE)),run_time=2);self.to(134)
 def discrete(self):
  self.clear();self.heading('연속적인 시간을 이산적인 갱신으로')
  self.show(eq(r'\dot h=Ah+Bu',4,42))
  chain=VGroup(*[box(fr'h{i}',BLUE,w=1.3) for i in range(4)]).arrange(RIGHT,buff=.6).move_to(UP*.8)
  self.show(chain,*[Arrow(chain[i].get_right(),chain[i+1].get_left(),buff=.08,color=PURPLE) for i in range(3)])
  self.show(eq(r'\bar A=e^{A\Delta}',2.7,43,PURPLE),eq(r'h_k=\bar A h_{k-1}+\bar B u_k',-1.4,46,BLUE),eq(r'\bar B=\int_0^\Delta e^{As}B\,ds',-3,37,PURPLE),txt('구간마다 입력을 일정하게 두는 이산화',-4.4,22,MUTED));self.to(144)
  self.clear();self.heading('무엇을 유지하고 바꿀지 학습한다')
  self.show(txt('학습 가능한 상태 갱신 규칙',3.9,31,PURPLE),eq(r'h_k=\bar A_k h_{k-1}+\bar B_k u_k',2.5,42,BLUE),eq(r'y_k=C_kh_k',1.2,42,GREEN))
  values=[[.8,.15,.55,.2,.6,.3],[.75,.2,.55,.65,.5,.25],[.15,.1,.8,.6,.35,.85]]
  bars=VGroup(*[Rectangle(width=.55,height=v*1.6,stroke_width=0,fill_color=BLUE if i%2==0 else GREEN,fill_opacity=.8).move_to([(i-2.5)*.9,-1.5+v*.8,0]) for i,v in enumerate(values[0])]);self.show(bars,txt('정보 보존 · 상태 변경 · 필요한 출력 추출',-2.7,28),txt('입력에 따른 선택적 SSM의 개념도 · 실험값 아님',-4.3,22,MUTED))
  for vals in values[1:]:self.play(*[Transform(b,Rectangle(width=.55,height=v*1.6,stroke_width=0,fill_color=BLUE if i%2==0 else GREEN,fill_opacity=.8).move_to([(i-2.5)*.9,-1.5+v*.8,0])) for i,(b,v) in enumerate(zip(bars,vals))],run_time=2)
  self.to(156)
  self.clear();self.heading('현재 상태에서 필요한 정보를 추출한다')
  self.show(box('h',BLUE,w=2).move_to([0,2.2,0]),txt('지금 사과를 가진 사람은?',3.9,32,ORANGE),Arrow([0,1.5,0],[0,.2,0],color=PURPLE),txt('민수',-.7,53,GREEN),txt('현재 상태에 반영된 소유 관계의 예시',-2.4,27,MUTED));self.to(163)
 def ending(self):
  self.clear();self.heading('미분방정식에서 인공지능의 기억으로')
  self.show(RoundedRectangle(width=1.25,height=1.25,corner_radius=.15,color=ORANGE,fill_color=ORANGE,fill_opacity=.5).move_to([-2.2,3,0]),txt('물리적 시스템',1.9,26,ORANGE,x=-2.2,width=3.3),txt('정보 처리 시스템',1.9,26,GREEN,x=2.2,width=3.3))
  self.show(VGroup(*[Rectangle(width=.3,height=v,stroke_width=0,fill_color=GREEN,fill_opacity=.9).move_to([1.5+i*.45,2.5+v/2,0]) for i,v in enumerate([.4,1,.6,.85])]),eq(r'\dot h=Ah+Bu',.1,55,PURPLE),eq(r'h_k=\bar A h_{k-1}+\bar B u_k',-1.4,44,BLUE),txt('과거의 영향을 현재 상태에 축적하고',-3.1,30),txt('새로운 입력으로 갱신한다',-4.2,33,GREEN));self.to(175)
