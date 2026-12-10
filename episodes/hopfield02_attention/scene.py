"""Modern Hopfield attention, 174 seconds."""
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
 replace=Scene.replace
 shot=0
 def heading(self,s):self.play(Transform(self.title,txt(s,5.5,33)),run_time=.3)
 def check(self):
   for m in self.mobjects:
    if m in [self.caption,self.caption_panel] or not m.width or not m.height:continue
    assert m.get_left()[0]>-4.38 and m.get_right()[0]<4.38,(self.time,m)
    assert m.get_bottom()[1]>-4.9 and m.get_top()[1]<7.9,(self.time,m)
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

 def s01(self):self.opening();self.image_vector();self.single_memory();self.combine();self.expand();self.motion();self.connect()
 def change(self,old,new,duration=.6):self.play(ReplacementTransform(old,new),run_time=duration);return new
 def image_vector(self):
  self.clear();self.heading('이미지의 픽셀을 벡터의 좌표로')
  image=pixels(A,.28).move_to([-1.9,1.7,0]);self.show(image)
  coords=eq(r'x=( -1,-1,+1,+1,+1,-1,-1,\ldots)^T',-1.6,35,GREEN)
  self.show(Arrow([-1.9,.4,0],[-.3,-1.2,0],color=MUTED),coords,txt('밝은 픽셀 +1 · 어두운 픽셀 -1',-3,26,MUTED),txt('7×7 이미지 → 49차원 벡터',-4.3,25));self.to(25)
  self.play(Transform(image,pixels(recover()[0][0],.28).move_to([-1.9,1.7,0])),run_time=.8)
  self.play(Transform(coords,eq(r'q=(-1,+1,+1,+1,-1,-1,-1,\ldots)^T',-1.6,35,GOLD)),run_time=.4);self.show(txt('손상된 픽셀 → 달라진 좌표',3.7,29,GOLD));self.to(30)
  # The state-space view is explicitly schematic; it is not a 49D isometry.
  self.clear();self.heading('기억 복원 = 상태 공간에서의 이동')
  ax=Axes(x_range=[-1,2,1],y_range=[-1,2,1],x_length=5.8,y_length=4,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(UP*1.1)
  x=Dot(ax.c2p(1.3,1.2),color=GREEN);q=Dot(ax.c2p(-.4,-.3),color=GOLD)
  self.show(ax,x,q,Arrow(q.get_center(),x.get_center(),buff=.12,color=GOLD),txt('현재 상태 q',-1.5,27,GOLD,x=-1.6,width=3),txt('저장된 기억 x',3.6,27,GREEN,x=1.2,width=3),txt('상태 공간의 개념도 · 49차원 좌표의 실제 투영은 아님',-4.2,21,MUTED))
  self.play(q.animate.move_to(x),run_time=3);self.to(39)
 def single_memory(self):
  self.clear();self.heading('하나의 기억과 현재 상태')
  self.ax,self.mem_arrows,self.mem_labels=self.plane()
  self.show(self.ax,self.mem_arrows[0],self.mem_labels[0])
  self.qdot=Dot(self.ax.c2p(.7,.4),color=GOLD,radius=.09)
  self.qline=Arrow(self.ax.c2p(0,0),self.qdot.get_center(),buff=0,color=GOLD)
  self.show(self.qdot,self.qline,eq(r'x_1=(1,0),\quad q_0=(0.7,0.4)',-2.7,34),txt('2차원 예시',-4.3,24,MUTED));self.to(45)
  self.remove(self.qline)
  self.contours=VGroup(*[Circle(radius=r,color=GREEN,stroke_width=1,stroke_opacity=.25).move_to(self.ax.c2p(1,0)) for r in [.4,.8,1.2]])
  self.show(self.contours)
  self.distance=always_redraw(lambda:DashedLine(self.qdot.get_center(),self.ax.c2p(1,0),color=GOLD))
  self.show(self.distance)
  self.energy_label=eq(r'E_1(q)=\frac12\|q-x_1\|^2',-3.4,43,GREEN);self.show(self.energy_label);self.to(50)
  self.play(self.qdot.animate.move_to(self.ax.c2p(.98,.02)),run_time=3.5)
  self.show(txt('거리 감소 → 에너지 감소',3.9,28,GOLD));self.to(56)
  self.heading('저장하고 싶은 기억이 여러 개라면?')
  self.play(self.qdot.animate.move_to(self.ax.c2p(.7,.4)),run_time=.6)
  self.show(self.mem_arrows[1],self.mem_labels[1]);self.to(60)
  self.distance.clear_updaters()
 def combine(self):
  self.clear();self.heading('각 기억이 만드는 에너지에서 최솟값을')
  self.ax1=Axes(x_range=[-2,2,1],y_range=[-.4,3,1],x_length=6.3,y_length=3.7,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(UP*.6)
  self.g1=self.ax1.plot(lambda u:.5*(u-1)**2,x_range=[-1.4,2],color=GREEN)
  self.g2=self.ax1.plot(lambda u:.5*(u+1)**2,x_range=[-2,1.4],color=BLUE)
  self.hard=self.ax1.plot(lambda u:.5*(abs(u)-1)**2,x_range=[-2,2,.02],color=GOLD,stroke_width=4)
  self.show(self.ax1,self.g1,self.g2,eq(r'E_1(u)=\frac12(u-1)^2,\ E_2(u)=\frac12(u+1)^2',4,34))
  self.play(Create(self.hard),run_time=1.5)
  self.formula=eq(r'E_{\min}(u)=\min(E_1(u),E_2(u))',-2.4,38,GOLD);self.show(self.formula,txt('두 기억 -1, +1 · 1차원 단면',-4.3,23,MUTED));self.to(66)
  self.play(self.g1.animate.set_stroke(opacity=.15),self.g2.animate.set_stroke(opacity=.15),run_time=.5)
  self.kink=Dot(self.ax1.c2p(0,.5),color=RED)
  self.kink_note=txt('기억의 선택이 바뀌는 지점 · 미분 불가',-3.5,27,RED)
  self.show(self.kink,self.kink_note);self.to(75)
  self.heading('최솟값을 매끄럽게 결합하기')
  self.formula=self.change(self.formula,eq(r'E_\beta(q)=-\frac1\beta\log\sum_i e^{-\beta E_i(q)}',-2.4,40,PURPLE))
  self.play(FadeOut(self.kink),FadeOut(self.kink_note),run_time=.3);self.to(80)
  self.play(FadeOut(self.g1),FadeOut(self.g2),self.hard.animate.set_stroke(opacity=.25),run_time=.4)
  self.beta=ValueTracker(.5)
  self.soft=always_redraw(lambda:self.ax1.plot(lambda u:.5*(u*u+1)-np.logaddexp(self.beta.get_value()*u,-self.beta.get_value()*u)/self.beta.get_value(),x_range=[-2,2,.025],color=GREEN))
  self.min_dots=always_redraw(lambda:VGroup(*[Dot(self.ax1.c2p(s*minimum(self.beta.get_value()),.5*(minimum(self.beta.get_value())**2+1)-np.logaddexp(self.beta.get_value()*minimum(self.beta.get_value()),-self.beta.get_value()*minimum(self.beta.get_value()))/self.beta.get_value()),color=GOLD) for s in [-1,1]]))
  # Make room for the low-beta soft minimum without clipping.
  self.ax1.y_range=[-1.2,3,1]
  self.show(self.soft,self.min_dots)
  self.play(self.beta.animate.set_value(8),run_time=5.6,rate_func=linear);self.to(88)
  for o in [self.soft,self.min_dots]:o.clear_updaters()
 def expand(self):
  graph=VGroup(self.ax1,self.hard,self.soft,self.min_dots)
  self.play(graph.animate.scale(.52).move_to(UP*3.5),FadeOut(self.formula),run_time=.7)
  # Remove only labels below the graph; preserve the energy landscape during algebra.
  for m in list(self.mobjects):
   if m not in [graph,self.title,self.caption,self.caption_panel] and m.get_center()[1]<6.5:self.remove(m)
  self.heading('거리 제곱을 전개하면 내적이 나타난다')
  self.show(eq(r'\frac12\|q-x_i\|^2',1.3,43,GREEN),eq(r'=\frac12\|q\|^2-x_i^Tq+\frac12\|x_i\|^2',-.1,40));self.to(93)
  self.show(eq(r'E_\beta(q)=\frac12\|q\|^2+\frac12-\frac1\beta\log\sum_i e^{\beta x_i^Tq}',-1.7,36,PURPLE),txt('기억 벡터들의 길이가 모두 1인 경우',-3,25,MUTED));self.to(101)
  self.show(eq(E,-4.1,36,GOLD));self.to(104)
  self.clear();self.heading('에너지를 줄이는 방향으로 상태 이동')
  self.show(eq(E,3.2,39,GOLD),eq(r'\Delta q=-\nabla E_\beta(q)',.7,55,GREEN),txt('이 에너지에 대한 특수한 단위 갱신',-1.7,26,MUTED));self.to(109)
 def motion(self):
  self.clear();self.heading('각 기억을 향하는 이동 벡터')
  self.ax,self.mem_arrows,self.mem_labels=self.plane();self.show(self.ax,self.mem_arrows,self.mem_labels)
  self.q=np.array([.7,.4]);self.qdot=Dot(self.ax.c2p(*self.q),color=GOLD,radius=.09);self.show(self.qdot)
  self.moves=VGroup(*[Arrow(self.ax.c2p(*self.q),self.ax.c2p(*x),buff=0,color=GREEN,stroke_width=2,stroke_opacity=.6) for x in X.T]);self.show(self.moves)
  self.eqmove=eq(r'-\nabla E_i(q)=x_i-q',-3.2,42,GREEN);self.show(self.eqmove);self.to(115)
  self.eqmove=self.change(self.eqmove,eq(r'-\nabla E_\beta(q)=\sum_i p_i(x_i-q)',-3.2,40,GREEN))
  self.show(eq(r'p_i=\frac{e^{-\beta E_i(q)}}{\sum_j e^{-\beta E_j(q)}}',-4.4,33,PURPLE));self.to(120)
  w=softmax(BETA*(X.T@self.q));self.weights=w
  self.play(*[Transform(self.moves[i],Arrow(self.ax.c2p(*self.q),self.ax.c2p(*(self.q+w[i]*(X[:,i]-self.q))),buff=0,color=GREEN,stroke_width=4,max_tip_length_to_length_ratio=.25)) for i in range(4)],run_time=2)
  self.show(eq(r'\beta=5,\quad p\approx(.8142,.0007,.1817,.0033)',3.9,30,PURPLE));self.to(128)
  self.heading('이동 벡터를 더해 새로운 상태로')
  qnew=X@w;sumarrow=Arrow(self.ax.c2p(*self.q),self.ax.c2p(*qnew),buff=0,color=GOLD,stroke_width=6)
  self.play(Transform(self.moves,sumarrow),run_time=.7);self.play(self.qdot.animate.move_to(self.ax.c2p(*qnew)),run_time=1.2);self.to(132)
  self.play(FadeOut(self.eqmove),run_time=.3)
  for m in list(self.mobjects):
   if m not in [self.caption,self.caption_panel] and -4.9<m.get_center()[1]<-4:self.remove(m)
  self.show(eq(r'q_{\rm new}=q+\sum_i p_i(x_i-q)',-2.9,40),eq(r'\sum_i p_i=1\quad\Rightarrow\quad q_{\rm new}=\sum_i p_ix_i',-4.2,36,GOLD))
  # Equivalent result vector now starts at the origin.
  result=Arrow(self.ax.c2p(0,0),self.ax.c2p(*qnew),buff=0,color=GOLD)
  self.play(Transform(self.moves,result),run_time=1);self.to(140)
  self.heading('반복 갱신으로 안정점에 가까워진다')
  qs=trajectory();energy_num=DecimalNumber(energy(qnew),num_decimal_places=4,color=PURPLE,font_size=30).move_to([2.4,3.4,0]);self.show(energy_num,txt('에너지',3.4,23,PURPLE,x=.8,width=1.5))
  for q in qs[2:]:
   self.play(self.qdot.animate.move_to(self.ax.c2p(*q)),Transform(self.moves,Arrow(self.ax.c2p(0,0),self.ax.c2p(*q),buff=0,color=GOLD)),ChangeDecimalToValue(energy_num,energy(q)),run_time=.7)
  self.to(147)
 def connect(self):
  self.clear();self.heading('기억 갱신과 어텐션은 같은 구조')
  self.show(eq(r'q_{\rm new}=X\operatorname{softmax}(\beta X^Tq)',3.5,40,GREEN),eq(r'q_{\rm new}^T=\operatorname{softmax}(\beta q^TX)X^T',1.9,39,GREEN),eq(r'\operatorname{Attention}(Q,K,V)',.2,43,PURPLE),eq(r'=\operatorname{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right)V',-1.4,44,PURPLE));self.to(154)
  self.show(eq(r'Q=q^T,\quad K=X^T,\quad V=X^T',-3,35,GOLD),txt('일반 어텐션에서는 K와 V를 분리할 수 있다',-4.3,24,MUTED));self.to(163)
  self.clear();self.heading('기억 복원을 공간의 이동으로 해석하면')
  self.show(pixels(recover()[0][0],.2).move_to([-1.6,3.6,0]),pixels(A,.2).move_to([1.6,3.6,0]),Arrow([-.5,3.6,0],[.5,3.6,0],color=GOLD))
  self.show(eq(r'q_{\rm new}=q+\sum_i p_i(x_i-q)',1.3,40,GREEN),eq(r'=\sum_i p_ix_i',-.2,49,GOLD),eq(r'\Downarrow',-1.5,37),txt('Attention',-2.6,45,PURPLE),txt('여러 기억이 만드는 움직임을 하나의 연산으로',-4,26));self.to(174)
