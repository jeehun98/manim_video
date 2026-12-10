"""RoPE, exact 107-second narration."""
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
config.tex_dir=HERE.parents[1]/'media/rope01/tex'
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
class RopeBase(QCSScene):
 data=DATA
 def setup(self):
  super().setup();self.remove(self.mobjects[0]);self.add(txt('MATHEMATICS  /  ROTARY POSITION EMBEDDING',7.05,17,MUTED))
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

def dial(angle=0,r=1,color=PURPLE):
 return VGroup(Circle(radius=r,color=MUTED,stroke_width=1,stroke_opacity=.5),Line(LEFT*r*1.1,RIGHT*r*1.1,color=MUTED,stroke_width=1,stroke_opacity=.4),Line(DOWN*r*1.1,UP*r*1.1,color=MUTED,stroke_width=1,stroke_opacity=.4),Arrow(ORIGIN,r*np.array([np.cos(angle),np.sin(angle),0]),buff=0,color=color,stroke_width=4))
def token(s,c=MUTED,w=1.1):
 return VGroup(RoundedRectangle(width=w,height=.62,corner_radius=.08,color=c,stroke_width=1,fill_color=c,fill_opacity=.12),txt(s,size=24,color=INK,width=w-.12))
class RopeFilm(RopeBase,MovingCameraScene):
 shot=0
 def heading(self,s):
  self.play(Transform(self.title,txt(s,5.5,34)),run_time=.3)
 def body(self):return [m for m in self.mobjects if m not in [self.title,self.caption,self.caption_panel] and m.get_center()[1]<6.5]
 def check(self):
  for m in self.body():
   if m.width and m.height:
    assert m.get_left()[0]>-4.38 and m.get_right()[0]<4.38,(self.time,m)
    assert m.get_bottom()[1]>-4.9 and m.get_top()[1]<6.5,(self.time,m)
 def s01(self):
  self.intro();self.tokens();self.position();self.rotation();self.complex();self.inner();self.relative();self.formula();self.highdim();self.finish()
 def intro(self):
  self.heading('벡터 안에서 회전하는 좌표 쌍')
  grid=VGroup(*[dial(.3*(i+j),.32).move_to([(i-3)*.9,3.5-j*.9,0]) for j in range(5) for i in range(7)])
  self.show(grid,txt('고차원 벡터의 좌표 쌍',-2,28,MUTED))
  self.play(*[Rotate(d[3],angle=.6+(i%7)*.15,about_point=d[0].get_center()) for i,d in enumerate(grid)],run_time=4,rate_func=linear);self.to(7)
  chosen=grid[17].copy();self.show(chosen);self.play(grid.animate.set_opacity(.15),chosen.animate.scale(3).move_to(UP*.6),run_time=1.2)
  self.show(eq(r'z\longmapsto ze^{i\theta}',-3,49,PURPLE));self.check();self.to(11)
 def tokens(self):
  self.clear();self.heading('문장 → 토큰 → 벡터')
  self.words=VGroup(*[token(w) for w in ['오늘','나는','수학','공부','를','한다']]).arrange(RIGHT,buff=.12).move_to(UP*3.6)
  self.show(self.words,txt('설명을 위한 토큰 분할 예시',4.5,22,MUTED))
  emb=VGroup(*[VGroup(*[Square(.27,stroke_width=0,fill_color=BLUE,fill_opacity=.25+.15*((i+j)%4)).move_to([w.get_x(),2.6-j*.38,0]) for j in range(4)]) for i,w in enumerate(self.words)])
  self.play(LaggedStart(*[FadeIn(e,shift=DOWN*.1) for e in emb],lag_ratio=.1),run_time=1.2);self.to(16)
  self.play(self.words[1][0].animate.set_color(BLUE),self.words[3][0].animate.set_color(GOLD),run_time=.4)
  self.show(eq(r'q_m=W_Qx_m',-.1,38,BLUE,x=-1.9,width=3.4),eq(r'k_n=W_Kx_n',-.1,38,GOLD,x=1.9,width=3.4),Arrow([-1.9,-.6,0],[-.5,-1.7,0],color=BLUE),Arrow([1.9,-.6,0],[.5,-1.7,0],color=GOLD))
  self.show(eq(r'q_m^{T}k_n',-2.4,56,GREEN),txt('정보 사이의 관계를 나타내는 점수',-3.8,27,MUTED));self.check();self.to(24)
 def position(self):
  self.clear();self.heading('내적 자체에는 위치가 없다')
  row=VGroup(*[token(str(i),w=.78) for i in range(8)]).arrange(RIGHT,buff=.12).move_to(UP*3.2);self.show(row)
  q=SurroundingRectangle(row[1],color=BLUE,buff=.02);k=SurroundingRectangle(row[3],color=GOLD,buff=.02);self.show(q,k,txt('거리 2',1.8,32,PURPLE),eq(r'q^Tk=\mathrm{constant}',-.4,46,GREEN),txt('위치 정보 적용 전 · 동일한 q, k를 고정',-2.1,27,MUTED));self.to(27)
  self.play(k.animate.move_to(row[5]),run_time=1);self.show(txt('거리 4',.7,32,PURPLE));self.check();self.to(31)
 def rotation(self):
  self.clear();self.heading('위치 → 회전 각도')
  self.ds=VGroup(*[dial(0,.67).move_to([(i-1.5)*1.85,1,0]) for i in range(4)])
  self.show(self.ds,*[txt(f'Token {i}',2.8,24,x=(i-1.5)*1.85,width=1.6) for i in range(4)],txt('위치 번호는 0부터',-2.7,25,MUTED));self.to(36)
  self.play(*[Rotate(d[3],angle=i*PI/6,about_point=d[0].get_center()) for i,d in enumerate(self.ds)],run_time=2)
  self.show(*[eq(fr'{i*30}^\circ',-.4,31,PURPLE,x=(i-1.5)*1.85) for i in range(4)],eq(r'\theta=30^\circ',-2,36,PURPLE),txt('원리를 보여 주기 위한 회전량 예시',-3.7,24,MUTED));self.check();self.to(42)
 def complex(self):
  chosen=self.ds[1].copy();self.clear();self.heading('복소수의 곱셈 = 회전')
  self.add(chosen);self.play(chosen.animate.scale(2.7).move_to(UP*1.6),run_time=.8)
  self.show(txt('Re',1.3,23,MUTED,x=2.3),txt('Im',3.8,23,MUTED,x=.3),eq(r'(a,b)\longleftrightarrow a+bi',-.8,36),eq(r'e^{i\theta}=\cos\theta+i\sin\theta',-2,40,PURPLE))
  self.play(Rotate(chosen[3],angle=PI/3,about_point=chosen[0].get_center()),run_time=1.5)
  self.show(eq(r'z\longmapsto ze^{i\theta}',-3.5,45,PURPLE));self.check();self.to(49)
 def inner(self):
  self.clear();self.heading('두 벡터의 내적과 상대 각도')
  self.m=ValueTracker(1);self.n=ValueTracker(3)
  self.origin=np.array([0,.5,0]);self.radius=2.1
  self.plane=dial(0,self.radius).move_to(self.origin);self.plane.remove(self.plane[3]);self.show(self.plane)
  def arrow(v,c):return Arrow(self.origin,self.origin+self.radius*np.array([np.cos(v.get_value()*PI/6),np.sin(v.get_value()*PI/6),0]),buff=0,color=c,stroke_width=5)
  self.qa=always_redraw(lambda:arrow(self.m,BLUE));self.ka=always_redraw(lambda:arrow(self.n,GOLD))
  self.show(self.qa,self.ka)
  self.ql=always_redraw(lambda:txt('Q',size=27,color=BLUE).move_to(self.qa.get_end()+.25*normalize(self.qa.get_end()-self.origin)))
  self.kl=always_redraw(lambda:txt('K',size=27,color=GOLD).move_to(self.ka.get_end()+.25*normalize(self.ka.get_end()-self.origin)))
  self.arc=always_redraw(lambda:Arc(radius=.8,start_angle=self.m.get_value()*PI/6,angle=max(.001,(self.n.get_value()-self.m.get_value())*PI/6),arc_center=self.origin,color=PURPLE,stroke_width=3))
  self.show(self.ql,self.kl,self.arc);self.to(52)
  proj=DashedLine(self.ka.get_end(),self.origin+.5*(self.qa.get_end()-self.origin),color=GREEN)
  self.show(proj,eq(r'q' + "'"+r'\cdot k' + "'"+r'=\|q\|\|k\|\cos\alpha',-2.4,40),eq(r'\cos60^\circ=0.500',-3.7,40,GREEN),txt('길이 1인 두 벡터 예시',3.5,24,MUTED));self.check();self.to(57)
  self.play(FadeOut(proj),run_time=.2)
  # Keep the coordinate plane and both arrows alive through the relative-position comparison.
  obs=[o for o in self.body() if o not in [self.plane,self.qa,self.ka,self.ql,self.kl,self.arc]]
  self.play(*[FadeOut(o) for o in obs],run_time=.2)
 def relative(self):
  self.heading('함께 이동하면 내적이 보존된다')
  row=VGroup(*[token(str(i),w=.78) for i in range(8)]).arrange(RIGHT,buff=.12).move_to(UP*4);self.show(row)
  qm=always_redraw(lambda:RoundedRectangle(width=.79,height=.64,corner_radius=.08,color=BLUE,fill_opacity=.2,fill_color=BLUE).move_to([-3.15+self.m.get_value()*.9,4,0]))
  km=always_redraw(lambda:RoundedRectangle(width=.79,height=.64,corner_radius=.08,color=GOLD,fill_opacity=.2,fill_color=GOLD).move_to([-3.15+self.n.get_value()*.9,4,0]));self.show(qm,km)
  value=DecimalNumber(.5,num_decimal_places=3,font_size=47,color=GREEN).move_to(DOWN*3.5)
  value.add_updater(lambda o:o.set_value(np.cos((self.n.get_value()-self.m.get_value())*PI/6)))
  dist=DecimalNumber(2,num_decimal_places=0,font_size=28,color=PURPLE).move_to([.6,2.9,0]);dist.add_updater(lambda o:o.set_value(self.n.get_value()-self.m.get_value()))
  angle=DecimalNumber(60,num_decimal_places=0,font_size=29,color=PURPLE).move_to([-2.8,-1.8,0]);angle.add_updater(lambda o:o.set_value((self.n.get_value()-self.m.get_value())*30))
  self.show(value,dist,angle,txt('거리',2.9,24,PURPLE,x=-.3),txt('상대 각도 (°)',-2.5,22,PURPLE,x=-2.6),txt('내적',-2.7,26,GREEN),txt('회전 전 q, k 고정 · 단위벡터 예시',-4.4,21,MUTED))
  self.play(self.m.animate.set_value(2),self.n.animate.set_value(4),run_time=1.4);self.to(63)
  self.play(self.m.animate.set_value(3),self.n.animate.set_value(5),run_time=1.8);self.play(self.m.animate.set_value(4),self.n.animate.set_value(6),run_time=1.8);self.to(70)
  self.heading('거리가 달라지면 상대 각도도 변한다')
  self.play(self.m.animate.set_value(2),self.n.animate.set_value(4),run_time=.6)
  self.play(self.n.animate.set_value(5),run_time=2)
  self.check();self.to(75)
  for o in [self.qa,self.ka,self.ql,self.kl,self.arc,qm,km,value,dist,angle]:o.clear_updaters()
 def formula(self):
  self.clear();self.heading('절대 위치가 상대 위치로')
  self.show(eq(r'q e^{im\theta}',3.5,45,BLUE,x=-1.8,width=3.4),eq(r'k e^{in\theta}',3.5,45,GOLD,x=1.8,width=3.4),eq(r'\operatorname{Re}(q\overline{k}e^{im\theta}e^{-in\theta})',1.5,40))
  self.to(78);self.show(eq(r'=\operatorname{Re}(q\overline{k}e^{i(m-n)\theta})',-.1,43,PURPLE),eq(r'm,\ n\ \longrightarrow\ m-n',-2,55,PURPLE),txt('내용 벡터와 상대 위치가 함께 반영된다',-3.8,27,MUTED));self.check();self.to(84)
 def highdim(self):
  self.clear();self.heading('고차원 벡터의 좌표를 두 개씩')
  self.show(eq(r'(x_0,x_1)\quad(x_2,x_3)\quad(x_4,x_5)\quad(x_6,x_7)',3.7,31,BLUE))
  ds=VGroup(*[dial(.2,.65).move_to([(i-1.5)*1.85,1.6,0]) for i in range(4)]);self.show(ds)
  self.show(*[eq(fr'm\theta_{i}',.2,31,PURPLE,x=(i-1.5)*1.85) for i in range(4)],eq(r'z_j\longmapsto z_je^{im\theta_j}',-1.3,42,PURPLE),eq(r'\theta_j=10000^{-2j/d}',-2.7,35,MUTED),txt('표준 RoPE의 주파수 예시',-3.6,23,MUTED))
  self.play(*[Rotate(d[3],angle=a,about_point=d[0].get_center()) for d,a in zip(ds,[4,1.7,.6,.2])],run_time=3,rate_func=linear);self.check();self.to(91)
  self.clear();self.heading('서로 다른 거리 규모를 표현한다')
  for y,f,c,name in [(3,3,BLUE,'빠른 회전'),(.9,1,PURPLE,'중간 회전'),(-1.2,.2,GREEN,'느린 회전')]:
   wave=FunctionGraph(lambda x,f=f:np.cos(f*x)*.5,x_range=[-3.4,3.4],color=c).shift(UP*y)
   self.show(wave,txt(name,y+.8,24,c,x=-2.3,width=2.6),run_time=.4)
  self.show(txt('토큰 사이의 거리',-3.6,27,MUTED));self.to(96)
 def finish(self):
  self.clear();self.heading('RoPE · 회전 위치 임베딩')
  self.show(eq(r'Q\longrightarrow Q' + "'",3.5,42,BLUE,x=-1.8,width=3.3),eq(r'K\longrightarrow K' + "'",3.5,42,GOLD,x=1.8,width=3.3),txt('Rotary Position Embedding',2.2,29,PURPLE),eq(r'Q' + "'"+r'K' + "'"+r'{}^T',.9,55,GREEN))
  matrix=VGroup(*[Square(.31,stroke_width=0,fill_color=PURPLE,fill_opacity=.15+.12*((i*3+j)%6)).move_to([(j-2.5)*.36,-.7-i*.36,0]) for i in range(6) for j in range(6)]);self.show(matrix,txt('위치가 반영된 내적 점수',-3.5,27,MUTED));self.to(100)
  self.clear();self.heading('복소수의 회전이 언어 연산으로')
  d=dial(PI/6,1.3).move_to(UP*2.4);self.show(d,eq(r'z\longmapsto ze^{i\theta}',.2,48,PURPLE))
  words=VGroup(*[token(w,w=1.1) for w in ['오늘','나는','수학','공부','를','한다']]).arrange(RIGHT,buff=.12).move_to(DOWN*1.5);self.show(words)
  self.play(*[Create(ArcBetweenPoints(words[i].get_bottom(),words[j].get_bottom(),angle=.5,color=PURPLE,stroke_opacity=.5)) for i,j in [(0,3),(1,3),(1,5),(2,4),(0,5)]],Rotate(d[3],PI/3,about_point=d[0].get_center()),run_time=2)
  self.show(txt('회전으로 상대 위치를 표현하다',-3.7,32,GREEN));self.check();self.to(107)
