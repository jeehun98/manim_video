"""Poincare embeddings, exact 174 seconds."""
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
config.tex_dir=HERE.parents[1]/'media/poincare01/tex'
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
class PoincareBase(QCSScene):
 data=DATA
 def setup(self):
  super().setup();self.remove(self.mobjects[0]);self.add(txt('MATHEMATICS  /  HYPERBOLIC GEOMETRY',7.05,17,MUTED))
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

def hd(u,v):
 u,v=np.array(u),np.array(v)
 return np.arccosh(1+2*np.sum((u-v)**2)/((1-np.dot(u,u))*(1-np.dot(v,v))))
def pos(d,j,mode='flat',depth=5):
 if mode=='tree':return np.array([6.7*((j+.5)/2**d-.5),3.8-d*.9,0])
 angle=TAU*(j+.5)/2**d
 r=2.8*d/depth if mode=='flat' else 2.8*np.tanh(d/2)
 return np.array([r*np.cos(angle),.8+r*np.sin(angle),0])
def geodesic(u,v):
 # Mobius map sends u to 0; inverse maps the radial segment to the exact disk geodesic.
 a=complex(*u[:2]);b=complex(*v[:2]);w=(b-a)/(1-a.conjugate()*b)
 samples=[]
 for t in np.linspace(0,1,24):
  z=(t*w+a)/(1+a.conjugate()*t*w);samples.append([2.8*z.real,.8+2.8*z.imag,0])
 return VMobject(stroke_width=1,stroke_opacity=.65).set_points_as_corners(samples)
class Tree(VGroup):
 def __init__(self,depth=5,mode='tree'):
  super().__init__();self.depth=depth;self.nodes={};self.edges={}
  for d in range(depth+1):
   for j in range(2**d):
    color=GOLD if d==0 else GREEN if j<2**(d-1) else BLUE
    point=pos(d,j,mode,depth)
    if d:
     parent=pos(d-1,j//2,mode,depth)
     if mode=='disk':
      u=(parent-np.array([0,.8,0]))/2.8;v=(point-np.array([0,.8,0]))/2.8;e=geodesic(u,v).set_color(color)
     else:e=Line(parent,point,color=color,stroke_width=1,stroke_opacity=.6)
     self.edges[d,j]=e;self.add(e)
    n=Dot(point,radius=.075 if d==0 else max(.022,.06-.006*d),color=color);self.nodes[d,j]=n;self.add(n)
 def morph(self,other):
  return [Transform(n,other.nodes[k]) for k,n in self.nodes.items()]+[Transform(e,other.edges[k]) for k,e in self.edges.items()]
def rings(d=5,mode='flat'):
 return VGroup(*[Circle(radius=2.8*i/d if mode=='flat' else 2.8*np.tanh(i/2),color=MUTED if mode=='flat' else PURPLE,stroke_width=1,stroke_opacity=.35).move_to(UP*.8) for i in range(1,d+1)])
class PoincareFilm(PoincareBase,MovingCameraScene):
 shot=0
 def heading(self,s):self.play(Transform(self.title,txt(s,5.5,33)),run_time=.3)
 def check(self):
  for m in self.mobjects:
   if m in [self.caption,self.caption_panel] or not m.width or not m.height:continue
   assert m.get_left()[0]>-4.38 and m.get_right()[0]<4.38,(self.time,m)
   assert m.get_bottom()[1]>-4.9 and m.get_top()[1]<7.9,(self.time,m)
 def s01(self):
  self.opening();self.relations();self.euclidean();self.growth();self.disk();self.embedding();self.ending()
 def opening(self):
  self.heading('끝없이 갈라지는 정보를 어디에 담을까?')
  self.tree=Tree(5);self.play(LaggedStart(*[FadeIn(m) for m in self.tree],lag_ratio=.012),run_time=3);self.add(self.tree);self.to(5)
  self.play(*self.tree.morph(Tree(5,'disk')),run_time=2)
  self.boundary=Circle(radius=2.8,color=PURPLE).move_to(UP*.8);self.show(self.boundary,rings(5,'disk'),eq(r'1\to2\to4\to8\to16\to32',-3.4,36));self.to(14)
  self.show(txt('정보의 구조  ↔  공간의 기하학',-4.4,29,PURPLE));self.check();self.to(18)
 def relations(self):
  self.clear();self.heading('정보 사이의 관계 → 점 사이의 거리')
  self.tree=Tree(3);self.play(LaggedStart(*[FadeIn(m) for m in self.tree],lag_ratio=.03),run_time=2);self.add(self.tree);self.to(23)
  self.show(eq(r'f:V\longrightarrow\mathbb R^2',-1,42,PURPLE),txt('정보를 점으로 · 관계를 거리로',-2.3,29));self.to(29)
  path1=VGroup(*[self.tree.edges[k].copy().set_color(GREEN).set_stroke(width=5) for k in [(2,0),(2,1)]])
  path2=VGroup(*[self.tree.edges[k].copy().set_color(GOLD).set_stroke(width=4) for k in [(2,0),(1,0),(1,1),(2,3)]])
  self.show(path1,eq(r'd_T(u,v)=2',-3.3,37,GREEN,x=-1.9,width=3.5));self.to(32)
  self.show(path2,eq(r'd_T(u,w)=4',-3.3,37,GOLD,x=1.9,width=3.5));self.check();self.to(37)
 def euclidean(self):
  self.clear();self.heading('깊이가 1 증가하면 반지름도 1 증가')
  self.tree=Tree(5);self.add(self.tree);self.play(*self.tree.morph(Tree(5,'flat')),run_time=2)
  self.show(rings(),eq(r'r_d=d',-2.7,43,GOLD),txt('깊이에 비례하는 거리 규모를 유지',-3.8,25,MUTED));self.to(45)
  self.heading('정보는 지수적으로, 둘레는 선형으로')
  self.show(eq(r'2^d',4.2,46,BLUE));self.to(50)
  self.show(eq(r'C_E(d)=2\pi d',-4.5,37,GOLD));self.to(54)
  # Replace the displayed depth while keeping the same branching rule and branch colors.
  self.clear();self.heading('같은 원 위의 정보가 밀집한다')
  self.tree=Tree(7,'flat');self.show(rings(7),self.tree,eq(r'\frac{2\pi d}{2^d}\longrightarrow0',-3,50,RED),txt('노드 한 개에 할당되는 평균 원호 길이',-4.3,24,MUTED));self.check();self.to(63)
  self.clear();self.heading('차원을 높여도, 고정 차원에서는')
  self.show(eq(r'V_1(r)\propto r',3.5,43,BLUE),eq(r'V_2(r)\propto r^2',2,43,BLUE),eq(r'V_3(r)\propto r^3',.5,43,BLUE),eq(r'V_D(r)\propto r^D',-1.3,53,GOLD),txt('D를 고정하면 다항식 증가',-3,31),txt('깊이·거리 규모와 최소 구별 간격을 유지할 때',-4.3,22,MUTED));self.to(73)
 def growth(self):
  self.clear();self.heading('정보처럼 확장되는 공간은 없을까?')
  self.show(eq(r'2^d\quad\longleftrightarrow\quad e^r',1.7,65,PURPLE),txt('정보의 성장                 공간의 성장',-.1,26));self.to(78)
  self.clear();self.heading('곡률이 달라지면 기하학도 달라진다')
  self.show(eq(r'K>0',2,43,BLUE,x=-2.4),eq(r'K=0',2,43,x=0),eq(r'K<0',2,43,PURPLE,x=2.4),txt('구면',.5,28,BLUE,x=-2.4),txt('유클리드',.5,28),txt('쌍곡공간',.5,28,PURPLE,x=2.4));self.to(82)
  self.clear();self.heading('쌍곡공간의 원은 더 빠르게 커진다')
  self.show(eq(r'C_E(r)=2\pi r',4,40,BLUE),eq(r'C_H(r)=2\pi\sinh r',2.8,43,PURPLE),txt('곡률 K = -1 · r은 기하학적 반지름',1.8,22,MUTED))
  ax=Axes(x_range=[0,4,1],y_range=[0,30,10],x_length=6.3,y_length=3.2,tips=False,axis_config={'color':MUTED,'stroke_width':1}).move_to(DOWN*.6)
  self.show(ax);self.play(Create(ax.plot(lambda x:x,x_range=[0,4],color=BLUE)),Create(ax.plot(lambda x:np.sinh(x),x_range=[0,4],color=PURPLE)),run_time=2);self.to(89)
  self.show(eq(r'\sinh r=\frac{e^r-e^{-r}}2\sim\frac{e^r}{2}',-3.5,38,PURPLE));self.to(94)
  self.clear();self.heading('두 성장 방식이 닮아진다')
  self.show(Tree(4,'tree').scale(.65).move_to(UP*1),eq(r'r=d\log2\quad\Rightarrow\quad e^r=2^d',-2.9,43,PURPLE),txt('계층 구조와 음의 곡률',-4.2,30));self.check();self.to(100)
 def disk(self):
  self.clear();self.heading('무한한 공간을 유한한 원판 안에')
  self.boundary=Circle(radius=2.8,color=PURPLE).move_to(UP*.8);self.show(self.boundary,rings(6,'disk'),Dot([0,.8,0],color=GOLD));self.to(104)
  self.show(txt('Poincaré Disk Model',-3.2,35,PURPLE));self.to(106)
  self.clear();self.heading('같은 쌍곡거리, 다른 화면 간격')
  self.show(self.boundary,Line([0,.8,0],[2.8,.8,0],color=GOLD),Dot([0,.8,0],color=GOLD),eq(r'\rho=\tanh(r/2)',-2.7,43,PURPLE))
  for r in range(1,5):
   x=2.8*np.tanh(r/2);self.show(Dot([x,.8,0],color=BLUE),run_time=.4)
  self.to(111)
  top=VGroup(*[Dot([-3+i,3.7,0],radius=.05,color=BLUE) for i in range(7)])
  self.show(top,txt('쌍곡거리 간격은 모두 1',2.9,27,GREEN),txt('원판의 경계는 공간에 포함되지 않는다',-4.3,22,MUTED))
  for r in range(5,9):self.show(Dot([2.8*np.tanh(r/2),.8,0],radius=.025,color=BLUE),run_time=.4)
  self.to(120)
  self.clear();self.heading('같은 좌표 간격도 더 큰 거리가 된다')
  self.show(self.boundary)
  x=ValueTracker(0)
  u=always_redraw(lambda:Dot([2.8*x.get_value(),.8,0],color=BLUE))
  v=always_redraw(lambda:Dot([2.8*x.get_value(),1.08,0],color=GOLD))
  value=DecimalNumber(hd([0,0],[0,.1]),num_decimal_places=3,color=PURPLE,font_size=46).move_to(DOWN*3.15)
  value.add_updater(lambda o:o.set_value(hd([x.get_value(),0],[x.get_value(),.1])))
  self.show(u,v,value,txt('좌표 간격 0.100을 유지',-2.4,27,MUTED),txt('쌍곡거리',-3.9,27,PURPLE));self.play(x.animate.set_value(.98),run_time=3.5,rate_func=linear);self.to(126)
  self.show(eq(r'\rho\to1\quad\Longrightarrow\quad r\to\infty',-4.5,34,PURPLE));self.to(131)
  for m in [u,v,value]:m.clear_updaters()
 def embedding(self):
  self.clear();self.heading('같은 계층을 다른 공간에 배치한다')
  self.tree=Tree(5,'flat');self.show(self.tree,self.boundary);self.play(*self.tree.morph(Tree(5,'disk')),run_time=2);self.to(136)
  self.show(txt('일반적인 정보',.1,26,GOLD),txt('구체적인 하위 정보',-3.2,28,BLUE),txt('동물 → 척추동물 → 포유류 → 고양이',-4.4,25,MUTED));self.to(143)
  self.clear();self.heading('화면의 간격 ≠ 공간에서 잰 거리')
  self.show(self.boundary,Tree(6,'disk'))
  r=ValueTracker(2)
  # Adjacent nodes at equal depth d have angular separation 2π/2^d.
  u=np.array([np.tanh(6/2),0]);angle=TAU/64;v=np.array([u[0]*np.cos(angle),u[0]*np.sin(angle)])
  e=6*2*np.sin(angle/2);h=hd(u,v)
  self.show(eq(fr'd_E={e:.3f}',-2.8,41,RED,x=-1.8,width=3.3),eq(fr'd_H={h:.3f}',-2.8,41,GREEN,x=1.8,width=3.3),txt('같은 깊이 6의 인접 노드 · 각도 차 2π/64',-3.7,23,MUTED),txt('유클리드 r=6 / 쌍곡 r=6 · 별도 거리 규칙',-4.5,21,MUTED));self.to(151)
  self.clear();self.heading('거리 구조를 이용해 관계를 학습한다')
  self.show(self.boundary,txt('학습 과정의 개념도 · 실험 결과 아님',-4.4,23,MUTED))
  rng=np.random.default_rng(7);initial=Tree(4,'disk');target=Tree(4,'disk')
  for n in initial.nodes.values():n.move_to([*rng.normal(0,.3,2),0])
  for (d,j),e in initial.edges.items():e.become(Line(initial.nodes[d-1,j//2].get_center(),initial.nodes[d,j].get_center(),color=BLUE,stroke_opacity=.25,stroke_width=1))
  self.show(initial);self.play(*initial.morph(target),run_time=4)
  self.show(eq(r'\mathrm{score}(u,v)=-d_H(u,v)',-2.9,35,GREEN));self.to(160)
  self.show(txt('Poincaré Embedding',4.3,36,PURPLE),txt('Nickel & Kiela · 2017',-3.7,24,MUTED));self.check();self.to(163)
 def ending(self):
  self.clear();self.heading('정보에 맞는 공간을 선택한다')
  left=Tree(4,'flat').scale(.52).move_to([-1.9,1.5,0]);right=VGroup(Tree(4,'disk'),Circle(radius=2.8,color=PURPLE).move_to(UP*.8)).scale(.52).move_to([1.9,1.5,0])
  self.show(left,txt('공간 안에서 정보를 배치',-.7,25,x=-1.9,width=3.3));self.to(168)
  self.show(right,Arrow([-.3,1.5,0],[.3,1.5,0],color=PURPLE),txt('정보의 구조에 맞는 공간',-.7,25,PURPLE,x=1.9,width=3.3),txt('정보의 구조를 이해하면',-2.6,33),txt('공간 자체를 선택할 수 있다',-3.8,36,PURPLE));self.check();self.to(174)
