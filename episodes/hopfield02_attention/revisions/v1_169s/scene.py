"""Modern Hopfield attention, 169 seconds."""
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
config.tex_dir=HERE.parents[1]/'media/hopfield02/tex'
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
class HopfieldBase(QCSScene):
 data=DATA
 def setup(self):
  super().setup();self.remove(self.mobjects[0]);self.add(txt('MATHEMATICS  /  MEMORY, ENERGY & ATTENTION',7.05,17,MUTED))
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

from episodes.hopfield02_attention.math_model import X,BETA,A,FLIPS,recover,trajectory,softmax,energy,e1,minimum
E=r'E(q)=\frac12\|q\|^2-\frac1\beta\log\sum_i e^{\beta x_i^Tq}'
def pixels(state,cell=.36):
 return VGroup(*[Square(cell,stroke_width=.6,stroke_color='#344258',fill_color=GREEN if v>0 else '#172130',fill_opacity=1).move_to([(i%7-3)*cell,(3-i//7)*cell,0]) for i,v in enumerate(state)])
class HopfieldFilm(HopfieldBase,MovingCameraScene):
 shot=0
 def heading(self,s):self.play(Transform(self.title,txt(s,5.5,33)),run_time=.3)
 def check(self):
  for m in self.mobjects:
   if m in [self.caption,self.caption_panel] or not m.width or not m.height:continue
   assert m.get_left()[0]>-4.38 and m.get_right()[0]<4.38,(self.time,m)
   assert m.get_bottom()[1]>-4.9 and m.get_top()[1]<7.9,(self.time,m)
 def s01(self):self.opening();self.memories();self.smoothmax();self.energy_design();self.bifurcation();self.derivative();self.vector_update();self.attention()
 def opening(self):
  self.heading('손상된 이미지가 기억으로 돌아온다')
  image=pixels(A).move_to(UP*1.6);self.show(image,txt('저장된 기억 · 고전 홉필드 모델',-.5,27,MUTED));self.to(3)
  hist,_=recover();self.play(Transform(image,pixels(hist[0]).move_to(UP*1.6)),run_time=1)
  self.to(5)
  for h in hist[1:]:self.play(Transform(image,pixels(h).move_to(UP*1.6)),run_time=3.5/(len(hist)-1))
  self.to(10);self.play(image.animate.scale(.65).move_to(UP*3),run_time=.6)
  self.show(txt('기억 복원',.5,35,GREEN),eq(r'\Downarrow',-.5,36),txt('에너지 함수',-1.5,35,PURPLE),eq(r'\Downarrow',-2.5,36),txt('Attention',-3.5,39,GOLD));self.check();self.to(19)
 def plane(self):
  ax=Axes(x_range=[-1.25,1.25,.5],y_range=[-1.25,1.25,.5],x_length=5.7,y_length=5.7,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(UP*.8)
  arrows=VGroup(*[Arrow(ax.c2p(0,0),ax.c2p(*x),buff=0,color=GREEN,stroke_width=3) for x in X.T])
  labels=VGroup(*[eq(fr'x_{i+1}',size=27,color=GREEN).move_to(ax.c2p(*(1.15*x))) for i,x in enumerate(X.T)])
  return ax,arrows,labels
 def memories(self):
  self.clear();self.heading('현재 상태와 기억 벡터의 내적')
  ax,arrows,labels=self.plane();self.show(ax,arrows,labels)
  q=Arrow(ax.c2p(0,0),ax.c2p(.7,.4),buff=0,color=GOLD);self.show(q,eq(r'q=(0.7,0.4)',-2.7,36,GOLD));self.to(26)
  self.show(DashedLine(ax.c2p(.7,.4),ax.c2p(.7,0),color=GOLD),eq(r'x_i^Tq=\|x_i\|\|q\|\cos\theta_i',-3.8,35,GREEN));self.to(32)
  self.clear();self.heading('잘 맞는 기억일수록 낮은 에너지')
  self.show(eq(r'X^Tq=(0.7,\ 0.4,\ -0.7,\ -0.4)^T',3.5,36,GREEN))
  for i,v in enumerate([.7,.4,-.7,-.4]):
   self.show(Rectangle(width=abs(v)*3,height=.3,stroke_width=0,fill_color=GOLD if i==0 else GREEN if v>0 else MUTED,fill_opacity=.9).move_to([v*1.5,2-i*.9,0]),eq(fr'x_{i+1}',2-i*.9,26,x=-2.7),eq(str(v),2-i*.9,26,x=2.7),run_time=.3)
  self.show(txt('내적이 커질수록 에너지는 낮아지도록',-3.5,30,PURPLE));self.check();self.to(38)
 def smoothmax(self):
  self.clear();self.heading('가장 큰 내적을 선택한다')
  self.show(eq(r'\max_i\ x_i^Tq',2,58,GREEN));self.to(43)
  self.clear();self.heading('선택이 바뀌는 경계에서는 미분 불가')
  ax=Axes(x_range=[-2,2,1],y_range=[0,2.4,1],x_length=6,y_length=3.5,tips=False,axis_config={'color':MUTED}).move_to(UP*.5)
  self.show(ax);self.play(Create(ax.plot(lambda x:abs(x),x_range=[-2,2],color=GREEN)),run_time=.8)
  self.show(Dot(ax.c2p(0,0),color=GOLD),eq(r'\max(-q,q)=|q|',-2.7,41),txt('이제부터 두 기억 -1, +1인 1차원 예시',-4.2,23,MUTED));self.to(49)
  self.clear();self.heading('최댓값을 매끄럽게 근사하기')
  self.show(eq(r'a_i=x_i^Tq',4,40,GREEN),eq(r'a_i\ \to\ \beta a_i\ \to\ e^{\beta a_i}',2.3,43),eq(r'\operatorname{LSE}_\beta(a)=\frac1\beta\log\sum_i e^{\beta a_i}',.3,43,PURPLE),eq(r'\beta>0',-1.1,37),txt('곱하기 → 지수함수 → 합 → 로그 → 나누기',-3.2,27,MUTED));self.to(56)
  self.clear();self.heading('β가 커지면 최댓값에 가까워진다')
  ax=Axes(x_range=[-2,2,1],y_range=[0,2.7,1],x_length=6,y_length=3.8,tips=False,axis_config={'color':MUTED}).move_to(UP*.6)
  beta=ValueTracker(.5);g=always_redraw(lambda:ax.plot(lambda x:np.logaddexp(beta.get_value()*x,-beta.get_value()*x)/beta.get_value(),x_range=[-2,2,.03],color=GREEN))
  self.show(ax,ax.plot(lambda x:abs(x),x_range=[-2,2],color=MUTED),g,eq(r'\frac1\beta\log(e^{-\beta q}+e^{\beta q})',-2.9,41,GREEN),txt('β : 0.5 → 10',-4.2,25,MUTED));self.play(beta.animate.set_value(10),run_time=4,rate_func=linear);self.to(62);g.clear_updaters()
 def energy_design(self):
  self.clear();self.heading('기억과 잘 맞으면 에너지는 낮아진다')
  self.show(eq(r'E_{\rm memory}(q)=-\operatorname{LSE}_\beta(X^Tq)',2.3,43,GREEN),txt('큰 내적 → 낮은 에너지',.3,35,GREEN));self.to(68)
  self.show(eq(r'\|q\|\to\infty\quad\Rightarrow\quad E_{\rm memory}\to-\infty',-1.8,37,RED),txt('벡터 크기만 키우는 문제',-3.5,30,RED));self.to(74)
  self.clear();self.heading('벡터의 크기를 제어하는 이차항')
  self.show(eq(r'\frac12\|q\|^2',2.9,63,PURPLE),eq(r'-\operatorname{LSE}_\beta(X^Tq)',.7,43,GREEN));self.to(78)
  self.show(eq(E,-1.5,39,GOLD),txt('Modern Hopfield Network',-3,31),txt('상태와 무관한 상수는 생략',-4.3,23,MUTED));self.check();self.to(82)
 def bifurcation(self):
  self.clear();self.heading('하나의 최소점이 두 개로 나뉜다')
  self.show(eq(r'x_1=-1,\quad x_2=1',4.3,34,GREEN))
  ax=Axes(x_range=[-2,2,1],y_range=[-.8,1.6,.4],x_length=6.4,y_length=3.9,tips=False,axis_config={'color':MUTED}).move_to(UP*.7)
  b=ValueTracker(.5);g=always_redraw(lambda:ax.plot(lambda q:e1(q,b.get_value()),x_range=[-2,2,.025],color=GREEN))
  mins=always_redraw(lambda:VGroup(*[Dot(ax.c2p(sign*minimum(b.get_value()),e1(sign*minimum(b.get_value()),b.get_value())),color=GOLD) for sign in [-1,1]]))
  val=DecimalNumber(.5,num_decimal_places=2,color=PURPLE,font_size=36).move_to([.4,-2.6,0]);val.add_updater(lambda o:o.set_value(b.get_value()))
  self.show(ax,g,mins,val,txt('β =',-2.6,29,PURPLE,x=-.7),eq(r'q=\tanh(\beta q)',-3.6,36),txt('E(q) - E(0) · β=1에서 분기',-4.4,22,MUTED));self.play(b.animate.set_value(5),run_time=7.5,rate_func=linear);self.to(92)
  for o in [g,mins,val]:o.clear_updaters()
 def derivative(self):
  self.clear();self.heading('에너지를 낮추는 상태 변화는?')
  self.show(eq(E,3.3,38,GOLD),eq(r'q_{\rm new}=q-\nabla E(q)',.9,52),txt('이 에너지에 대한 특수한 단위 갱신',-1,27,MUTED));self.to(97)
  self.show(eq(r'\nabla\frac12\|q\|^2=q',-2.8,45,PURPLE));self.to(101)
  self.clear();self.heading('미분에서 소프트맥스가 나타난다')
  self.show(eq(r'\nabla_q\frac1\beta\log\sum_i e^{\beta x_i^Tq}',3.8,43),eq(r'=\frac1\beta\frac{\sum_i e^{\beta x_i^Tq}\beta x_i}{\sum_j e^{\beta x_j^Tq}}',1.8,40),eq(r'=\sum_i\underbrace{\frac{e^{\beta x_i^Tq}}{\sum_j e^{\beta x_j^Tq}}}_{p_i\;:\;\mathrm{softmax}}x_i',-.8,43,GREEN),txt('로그의 미분과 지수함수의 미분이 결합한다',-3.7,27,MUTED));self.to(107)
  self.clear();self.heading('현재 상태에 해당하는 두 항이 상쇄된다')
  self.show(eq(r'\nabla E(q)=q-\sum_i p_i x_i',3.4,48),eq(r'q_{\rm new}=q-\left(q-\sum_i p_i x_i\right)',1.3,46),eq(r'=q-q+\sum_i p_i x_i',-.5,48,GOLD));self.to(113)
  self.clear();self.heading('기억 벡터의 소프트맥스 가중합')
  self.show(eq(r'q_{\rm new}=\sum_i p_i x_i',2.8,62,GREEN),eq(r'p=\operatorname{softmax}(\beta X^Tq)',.6,44,PURPLE),eq(r'q_{\rm new}=X\operatorname{softmax}(\beta X^Tq)',-1.6,43,GOLD),txt('각 기억을 얼마나 가져올지 결정한다',-3.7,29));self.check();self.to(121)
 def vector_update(self):
  self.clear();self.heading('실제 상태 갱신과 에너지의 변화')
  qs=trajectory();es=[energy(q) for q in qs]
  ax=Axes(x_range=[0,7,1],y_range=[min(es)-.015,max(es)+.015,.05],x_length=6.2,y_length=3.3,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(UP*1.4)
  self.show(ax);self.play(Create(VMobject(color=GREEN).set_points_as_corners([ax.c2p(i,e) for i,e in enumerate(es)])),run_time=1)
  self.show(txt('갱신 횟수 →',-.9,25,MUTED),txt('에너지는 증가하지 않는다',-2.4,33,GREEN),txt('고정점에서는 같음 · K=V인 이 모델의 갱신',-3.9,23,MUTED));self.to(126)
  self.clear();self.heading('벡터 공간에서 직접 수행하기')
  ax,arrows,labels=self.plane();self.show(ax,arrows,labels)
  qarrow=Arrow(ax.c2p(0,0),ax.c2p(*qs[0]),buff=0,color=GOLD);self.show(qarrow);self.to(129)
  w=softmax(BETA*(X.T@qs[0]));self.play(*[Transform(arrows[i],Arrow(ax.c2p(0,0),ax.c2p(*(X[:,i]*w[i])),buff=0,color=GREEN,stroke_width=4,max_tip_length_to_length_ratio=.25)) for i in range(4)],run_time=1.5)
  self.show(eq(r'p\approx(0.8142,0.1817,0.0007,0.0033)',-2.8,30,PURPLE),eq(r'q_1\approx(0.8135,0.1784)',-4,36,GOLD));self.play(Transform(qarrow,Arrow(ax.c2p(0,0),ax.c2p(*qs[1]),buff=0,color=GOLD)),run_time=1.5);self.to(136)
  for q in qs[2:]:self.play(Transform(qarrow,Arrow(ax.c2p(0,0),ax.c2p(*q),buff=0,color=GOLD)),run_time=.65)
  self.check();self.to(142)
 def attention(self):
  self.clear();self.heading('기억 복원에서 어텐션으로')
  self.show(eq(r'q_{\rm new}^{T}=\operatorname{softmax}(\beta q^TX)X^T',3.3,39,GREEN),eq(r'\operatorname{Attention}(Q,K,V)',1.6,43),eq(r'=\operatorname{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right)V',-.1,44,PURPLE),txt('내적 → 소프트맥스 → 가중합',-2.1,32,GOLD));self.to(149)
  self.show(eq(r'Q=q^T,\quad K=X^T,\quad V=X^T',-3.3,35,GREEN),txt('일반 어텐션에서는 K와 V를 분리할 수 있다',-4.4,23,MUTED));self.to(159)
  self.clear();self.heading('기억 복원의 에너지에서 발견한 구조')
  self.show(pixels(recover()[0][0],.22).move_to([-1.6,3.2,0]),pixels(A,.22).move_to([1.6,3.2,0]),Arrow([-.5,3.2,0],[.5,3.2,0],color=GOLD),eq(E,.9,37,GOLD),eq(r'\Downarrow',-.3,42),eq(r'q_{\rm new}=X\operatorname{softmax}(\beta X^Tq)',-1.7,40,GREEN),txt('관계의 계산과 정보의 결합',-3.6,34,PURPLE));self.check();self.to(169)
