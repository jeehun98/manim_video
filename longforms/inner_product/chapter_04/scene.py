"""124-second Chapter 4: from signed coordinate products to function geometry."""
import os,sys,json
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
from longforms.computation_structure.layout import ChapterCamera
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#10151F'
BG='#10151F';INK='#EEECE5';MUTED='#95A1B3';BLUE='#5089DB';GREEN='#209B88';GOLD='#DC9B32';PURPLE='#A18CDE';RED='#D97757'
@lru_cache(None)
def ct(s,size,color):return text(s,0,0,size,color)
def txt(s,x=0,y=0,size=30,color=INK,width=14):
 m=ct(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
@lru_cache(None)
def ce(s,size,color):return MathTex(s,font_size=size,color=color)
def eq(s,x=0,y=0,size=42,color=INK,width=14):
 m=ce(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def num(v,x,y,color=GOLD,size=36,sign=False):
 return DecimalNumber(v,num_decimal_places=2,font_size=size,color=color,include_sign=sign).move_to([x,y,0])
class ChapterScene(Scene):
 shot=0
 def __init__(self,**kwargs):super().__init__(camera_class=ChapterCamera,**kwargs)
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.records=[];self.body_bounds=[];self.key=None
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('함수를 벡터로 바라보기',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 4',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(123.999999,self.offset+self.time)
  i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now)-1);s=DATA['sentences'][i]
  j=min(len(s['cards'])-1,int((now-s['start'])/(s['end']-s['start'])*len(s['cards'])))
  if (i,j)==self.key:return
  self.key=(i,j);m.become(txt(s['cards'][j],y=-3.65,size=29,width=14)).set_z_index(60)
  self.records.append(dict(sentence=i+1,card=j,left=float(m.get_left()[0]),right=float(m.get_right()[0]),bottom=float(m.get_bottom()[1]),top=float(m.get_top()[1])))
 def audit(self):
  for m in self.mobjects:
   if m in [self.header,self.panel,self.cap] or not m.width or not m.height:continue
   b=dict(left=float(m.get_left()[0]*.86),right=float(m.get_right()[0]*.86),bottom=float(m.get_bottom()[1]*.86-.35),top=float(m.get_top()[1]*.86-.35))
   assert b['left']>-7.8 and b['right']<7.8 and b['top']<2.9 and b['bottom']>-3.06,b
   self.body_bounds.append(b)
 def show(self,*objs,duration=.6):
  self.play(*[FadeIn(o,shift=UP*.05) for o in objs],run_time=duration);self.audit()
 def to(self,t):
  n=round((t-self.offset-self.time)*30)
  if n<0:raise RuntimeError(f'overrun {self.offset+self.time}>{t}')
  if n:self.wait(n/30,frozen_frame=False)
 def clear_body(self,duration=.5):
  objs=[m for m in self.mobjects if m not in [self.header,self.panel,self.cap]]
  if objs:self.play(*[FadeOut(m) for m in objs],run_time=duration)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.audit();self.cap.clear_updaters()
  assert all(c['bottom']>-4.35 and c['top']<-3.05 for c in self.records)
  out=Path(os.environ.get('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/f'{self.shot+1:02}.json').write_text(json.dumps(dict(captions=self.records,body=self.body_bounds),indent=2),encoding='utf-8')



def partial(n,x):
 x=np.asarray(x);return sum((4/PI)*np.sin((2*k-1)*x)/(2*k-1) for k in range(1,n+1))
def coeff2(k):return 16/(PI*(2*k-1)**2)
def tail(n):return 2*PI-sum(coeff2(k) for k in range(1,n+1))
def ax(x=0,y=0,w=12,h=2.8,yr=(-1.4,1.4),xr=(0,TAU)):
 return Axes(x_range=[xr[0],xr[1],(xr[1]-xr[0])/4],y_range=[*yr,1],x_length=w,y_length=h,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([x,y,0])
def graph(a,fn,c=BLUE):
 return a.plot(fn,x_range=[a.x_range[0],a.x_range[1],.004],color=c,stroke_width=2.5)
def target(a):
 return VGroup(DashedLine(a.c2p(0,1),a.c2p(PI,1),color=GOLD,stroke_width=2),DashedLine(a.c2p(PI,-1),a.c2p(TAU,-1),color=GOLD,stroke_width=2),Dot(a.c2p(PI,0),color=GOLD,radius=.04))
def ticks(a):
 return VGroup(*[eq(s,x=a.c2p(v,0)[0],y=a.get_bottom()[1]-.22,size=22,color=MUTED) for v,s in [(0,'0'),(PI,r'\pi'),(TAU,r'2\pi')]])
def error_picture(a,n):
 fn=lambda x:(np.where(np.asarray(x)<PI,1.,-1.)-partial(n,x))**2
 xs=np.linspace(0,TAU,2401)
 area=Polygon(a.c2p(0,0),*[a.c2p(x,fn(x)) for x in xs],a.c2p(TAU,0),stroke_width=0,fill_color=RED,fill_opacity=.3)
 return VGroup(area,graph(a,fn,RED))
def wave_card(k,x,y,c=BLUE):
 a=ax(x,y,w=1.85,h=.62,yr=(-1.2,1.2))
 return VGroup(RoundedRectangle(width=2.15,height=1.2,corner_radius=.08,color=c,fill_color=c,fill_opacity=.1).move_to([x,y,0]),graph(a,lambda z:np.sin((2*k-1)*z),c),eq(str(2*k-1),x=x,y=y-.43,size=21,color=c))
def sequence(y=0,include=False):
 pts=[(-5,y-1),(-3.4,y-.3),(-1.5,y+.3),(0,y+.45),(1.1,y+.38),(1.9,y+.29),(2.5,y+.23),(2.9,y+.2)]
 g=VGroup(DashedVMobject(VMobject().set_points_smoothly([np.array([x,z,0]) for x,z in pts]),num_dashes=35,color=MUTED))
 g.add(*[Dot([x,z,0],radius=.065,color=BLUE) for x,z in pts])
 g.add(Circle(radius=.13,color=GREEN if include else GOLD,fill_color=GREEN,fill_opacity=1 if include else 0).move_to([3.3,y+.18,0]))
 return g
def frame_space(complete=False,y=.4):
 return RoundedRectangle(width=11,height=3.5,corner_radius=.25,color=GREEN if complete else BLUE,stroke_width=2,fill_color=GREEN if complete else BLUE,fill_opacity=.06).move_to([0,y,0])
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  a=ax(y=.9,h=3.1);q=target(a)
  self.show(a,q,ticks(a),eq('q(x)',x=4.9,y=-.9,size=30,color=GOLD));self.to(5)
  line=graph(a,lambda x:partial(1,x));label=eq('N=1',x=-5,y=2.9,size=30,color=BLUE);self.add(line,label)
  for n in [2,3,5,10,20,40]:
   self.play(Transform(line,graph(a,lambda x,n=n:partial(n,x))),Transform(label,eq(f'N={n}',x=-5,y=2.9,size=30,color=BLUE)),run_time=1.1)
  self.to(14)
  self.show(eq(r'S_N(x)=\frac4\pi\sum_{k=1}^{N}\frac{\sin((2k-1)x)}{2k-1}',y=-1.8,size=39),txt('부분합: 처음 N개의 항을 더한 함수',y=-2.8,size=27,color=MUTED),duration=.6)
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  rows=VGroup()
  for n,y in [(1,2.15),(3,.45),(10,-1.25)]:
   a=ax(y=y,h=1.3);rows.add(a,target(a),graph(a,lambda x,n=n:partial(n,x)),eq(fr'S_{{{n}}}',x=-6.6,y=y+.45,size=27,color=BLUE),txt('연속',x=6.5,y=y-.45,size=24,color=GREEN))
  self.show(rows);self.to(23)
  self.play(LaggedStart(*[Indicate(rows[i],color=BLUE,scale_factor=1.03) for i in [2,7,12]],lag_ratio=.4),run_time=2)
  self.show(txt('유한개의 연속함수를 더하면 연속함수',y=-2.65,size=28));self.to(30);self.clear_body(.4)
  a=ax(y=1.6,h=1.6);b=ax(y=-.6,h=1.6,yr=(0,1.1));line=graph(a,lambda x:partial(10,x));err=error_picture(b,10)
  val=DecimalNumber(tail(10),num_decimal_places=5,font_size=34,color=RED).move_to([4.6,-2.4,0])
  self.show(a,target(a),line,b,err,eq(r'\int_0^{2\pi}|q-S_N|^2dx=',x=-1.8,y=-2.4,size=34),val,duration=.4)
  for n in [20,40]:
   self.play(Transform(line,graph(a,lambda x,n=n:partial(n,x))),Transform(err,error_picture(b,n)),ChangeDecimalToValue(val,tail(n)),run_time=1)
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  box=frame_space().stretch_to_fit_width(8.6).stretch_to_fit_height(2.8).move_to([-1.2,.9,0]);g=sequence(y=.7)
  self.show(box,g,eq(r'C([0,2\pi]),\quad\|\cdot\|_2',x=-1.9,y=2.6,size=36,color=BLUE),txt('関数'.replace('関数','함수')+' 하나를 점 하나로 표현한 모식도',y=-2.95,size=23,color=MUTED))
  self.to(41)
  self.show(eq(r'S_N\in C([0,2\pi])\quad(N<\infty)',y=-1.5,size=33),eq('q',x=3.8,y=1.2,size=33,color=GOLD),txt('극한은 포함되지 않음',x=4.7,y=-.7,size=27,color=GOLD,width=4))
  # The box is a membership diagram, not a metric embedding.
  self.play(Circumscribe(g[-1],color=GOLD),run_time=1.5)
  self.show(eq(r'S_N\xrightarrow{L^2}q,\quad q\notin C([0,2\pi])',y=-2.2,size=31),duration=.5)
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  top=VGroup(*[wave_card(k,(k-3)*2.45,1.8,BLUE if k<=2 else GOLD) for k in range(1,6)])
  bottom=VGroup(*[wave_card(k,(k-3)*2.45,-.05,BLUE) for k in range(1,3)])
  self.show(top,bottom,eq('S_5',x=-6.7,y=1.8,size=32,color=PURPLE),eq('-S_2',x=-6.7,y=-.05,size=30,color=BLUE));self.to(51)
  marks=VGroup(*[Line([(k-3)*2.45-.85,2.25,0],[(k-3)*2.45+.85,-.45,0],color=RED,stroke_width=2) for k in [1,2]])
  self.show(marks);self.play(FadeOut(VGroup(*top[:2],bottom,marks)),run_time=1)
  remain=VGroup(*top[2:]);self.remove(*top[2:],top);self.add(remain)
  self.play(remain.animate.move_to([0,.6,0]),run_time=1.5)
  self.show(eq(r'S_5-S_2=\frac4\pi\left(\frac{\sin5x}{5}+\frac{\sin7x}{7}+\frac{\sin9x}{9}\right)',y=-1.65,size=38),txt('共通'.replace('共通','공통')+' 성분은 사라지고 새 성분만 남습니다',y=-2.65,size=27,color=GOLD))
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  self.show(eq(r'S_M-S_N=\sum_{k=N+1}^{M}c_ke_k',y=2.75,size=38))
  t=ValueTracker(0);areas=[4,2.25,1];cols=[BLUE,GREEN,GOLD]
  def shape():
   z=t.get_value();out=VGroup();left=-sum(areas)/3
   for i,(A,c) in enumerate(zip(areas,cols)):
    w=(1-z)*np.sqrt(A)+z*A/1.5;h=A/w
    final=left+A/3;cx=(1-z)*[-4,0,4][i]+z*final;left+=A/1.5
    out.add(Rectangle(width=w,height=h,color=c,fill_color=c,fill_opacity=.3).move_to([cx,.5,0]))
   return out
  rr=shape();self.show(rr);rr.add_updater(lambda m:m.become(shape()))
  self.play(t.animate.set_value(1),run_time=4,rate_func=smooth);rr.clear_updaters()
  self.show(eq(r'\|S_M-S_N\|^2=\sum_{k=N+1}^{M}|c_k|^2',y=-1.7,size=43),txt('正規'.replace('正規','정규')+'직교 성분의 제곱넓이를 합산',y=-2.7,size=27,color=MUTED))
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  def bars(n):
   out=VGroup()
   for k in range(1,26):
    h=2.3*coeff2(k)/coeff2(1);x=-6+(k-.5)*.48;c=BLUE if k<=n else GOLD
    out.add(Rectangle(width=.39,height=max(.008,h),color=c,stroke_width=1,fill_color=c,fill_opacity=.5).move_to([x,.4+h/2,0]))
   return out
  rr=bars(3);nlabel=eq('N=3',x=4.8,y=2.65,size=30,color=GOLD)
  self.show(rr,nlabel,eq(r'|c_k|^2=\frac{16}{\pi(2k-1)^2}',x=-3,y=2.7,size=32),eq(r'\|S_M-S_N\|^2\leq\sum_{k>N}|c_k|^2\longrightarrow0',y=-.45,size=37))
  a=DecimalNumber(sum(coeff2(k) for k in range(4,10)),num_decimal_places=5,font_size=34,color=GOLD).move_to([-2.7,-1.8,0])
  b=DecimalNumber(tail(3),num_decimal_places=5,font_size=34,color=PURPLE).move_to([3.1,-1.8,0])
  self.show(a,b,txt('M=N+6의 거리²',x=-2.7,y=-1.1,size=24),txt('이후 전체 꼬리 합',x=3.1,y=-1.1,size=24),txt('전체 제곱합 = 2π < ∞',y=-2.65,size=27,color=MUTED))
  for n in [11,20]:
   self.play(Transform(rr,bars(n)),Transform(nlabel,eq(f'N={n}',x=4.8,y=2.65,size=30,color=GOLD)),ChangeDecimalToValue(a,sum(coeff2(k) for k in range(n+1,n+7))),ChangeDecimalToValue(b,tail(n)),run_time=1.7)
  self.to(77);self.clear_body(.3)
  self.show(sequence(y=1),txt('코시 수열',y=-.6,size=36,color=GOLD),eq(r'\forall\varepsilon>0,\ \exists N_0:\ m,n\ge N_0\Rightarrow\|S_m-S_n\|<\varepsilon',y=-1.75,size=35),txt('충분히 뒤쪽의 모든 항이 서로 가까워집니다',y=-2.7,size=26),duration=.4)
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  box=frame_space(y=.7).stretch_to_fit_width(8.6).shift(LEFT*1.2);g=sequence(y=.6)
  lab=txt('내적 공간 V',x=-3.7,y=2.65,size=31,color=BLUE);missing=txt('극한 미포함',x=4.5,y=.2,size=28,color=GOLD,width=3.8)
  self.show(box,g,lab,missing,txt('공간의 포함 관계를 나타내는 모식도',y=-2.7,size=23,color=MUTED))
  self.to(87)
  new=frame_space(True,y=.7).stretch_to_fit_width(13)
  self.play(Transform(box,new),Transform(g,sequence(y=.6,include=True)),Transform(lab,txt('완비화된 공간 H',x=-3.7,y=2.65,size=31,color=GREEN)),Transform(missing,txt('극한 포함',x=4.5,y=.2,size=28,color=GREEN,width=3.8)),run_time=2)
  self.show(txt('극한을 포함하도록 완비화',y=-1.55,size=32,color=GREEN))
  self.to(93)
  self.clear_body(.4)
  self.show(frame_space(True,y=.8),sequence(y=.8,include=True),txt('완비성',y=2.9,size=35,color=GREEN),eq(r'\text{Cauchy sequence in }H\ \Longrightarrow\ S_N\to f\in H',y=-1.7,size=35),txt('공간 안의 모든 코시 수열이 공간 안에서 수렴',y=-2.7,size=28))
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  self.show(txt('내적 공간',y=2.6,size=35,color=BLUE),eq(r'\langle u,v\rangle',y=1.6,size=45),eq(r'\|u\|=\sqrt{\langle u,u\rangle}',x=-3.6,y=.4,size=37),eq(r'd(u,v)=\|u-v\|',x=3.6,y=.4,size=37))
  self.show(Line([-6,-.45,0],[6,-.45,0],color=MUTED,stroke_width=1),txt('이 거리에 대한 완비성',y=-1.1,size=31,color=GREEN),txt('힐베르트 공간',y=-2.1,size=41,color=GOLD),duration=.7)
  self.to(104);self.show(txt('유한차원 내적 공간도 힐베르트 공간입니다',y=-2.9,size=22,color=MUTED),duration=.4)
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  a=ax(y=1.65,h=1.5);b=ax(y=-.25,h=1.5)
  self.show(a,graph(a,np.sin),b,graph(b,np.sin,GREEN),eq('f',x=-6.6,y=1.9,size=31,color=BLUE),eq('g',x=-6.6,y=0,size=31,color=GREEN))
  hole=Circle(radius=.07,color=GREEN,fill_color=BG,fill_opacity=1).move_to(b.c2p(PI,0))
  dot=Dot(b.c2p(PI,1),color=RED,radius=.07)
  self.show(hole,dot,DashedLine(b.c2p(PI,0),b.c2p(PI,1),color=RED),txt('한 점에서만 다른 값',x=3.4,y=.8,size=26,color=RED),duration=.4)
  self.show(eq(r'\|f-g\|_2^2=\int_0^{2\pi}|f-g|^2dx=0',y=-1.85,size=37),txt('L²에서는 같은 원소  ·  f = g 거의 모든 곳에서',y=-2.8,size=27,color=GREEN),duration=.4)
class Shot10(ChapterScene):
 shot=9
 def s10(self):
  o=np.array([-3,-1,0]);p=np.array([1,-1,0]);f=np.array([1,2,0])
  plane=Polygon([-5,-.7,0],[-1,.65,0],[5,-.8,0],[1,-2.15,0],color=BLUE,fill_color=BLUE,fill_opacity=.15)
  self.show(plane,Arrow(o,f,buff=0,color=PURPLE),Arrow(o,p,buff=0,color=GREEN),DashedLine(p,f,color=GOLD),eq('f',x=1.4,y=2.2,size=32,color=PURPLE),eq('P_Vf',x=1.6,y=-1.3,size=29,color=GREEN))
  self.show(eq(r'f=P_Vf+(f-P_Vf),\quad f-P_Vf\perp V',y=-2.6,size=34),txt('닫힌 선형 부분공간 V로의 정사영',x=-2,y=2.8,size=28,color=MUTED),duration=.4)
class Shot11(ChapterScene):
 shot=10
 def s11(self):
  vals=[1,-.7,1.4,.8,-1,1.6]
  def rects(prob=False):
   g=VGroup()
   for i,v in enumerate(vals):
    c=BLUE if v>0 else RED;x=(i-2.5)*1.45
    g.add(Rectangle(width=1.45,height=abs(v),color=c,fill_color=c,fill_opacity=.3).move_to([x,v/2+.5,0]))
    if prob:g.add(eq(r'\frac16',x=x,y=-1.55,size=27,color=GOLD))
   return g
  rr=rects();self.add(rr)
  form=eq(r'\langle f,g\rangle=\int f(x)g(x)\,dx',y=2.8,size=37);self.show(form,duration=.4)
  self.play(Transform(rr,rects(True)),Transform(form,eq(r'\langle X,Y\rangle=\sum_i X_iY_i\,p_i',y=2.8,size=39)),run_time=1.3)
  self.show(txt('구간의 폭에서 확률 가중치로',y=-2.65,size=29,color=GOLD),duration=.4)
