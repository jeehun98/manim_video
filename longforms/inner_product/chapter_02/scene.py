"""139-second Chapter 2: from signed coordinate products to function geometry."""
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
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('함수를 벡터로 바라보기',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 2',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(138.999999,self.offset+self.time)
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

U=np.array([2.,-1.,3.]);V=np.array([1.,2.,1.]);PRODUCT=U*V
F=lambda x:1+x/2
G=lambda x:x-1
H=lambda x:F(x)*G(x)
S=lambda x:np.sin(x)*np.cos(x)
MID=np.array([.25,.75,1.25,1.75])
def columns():
 u=Matrix([[2],[-1],[3]],v_buff=.5,element_to_mobject_config={'font_size':35}).set_color(BLUE).move_to([-1.8,1.7,0])
 v=Matrix([[1],[2],[1]],v_buff=.5,element_to_mobject_config={'font_size':35}).set_color(GREEN).move_to([1.8,1.7,0])
 return VGroup(u,v)
def rects(t=0,signed=True,base=.3):
 g=VGroup()
 for i,(u,v,cx) in enumerate(zip(U,V,[-4.5,0,4.5])):
  w=(1-t)*abs(u)+t;h=abs(u*v)/w;sign=-1 if signed and u*v<0 else 1
  x=(1-t)*cx+t*(i-1)*.8;col=RED if sign<0 else BLUE
  g.add(Rectangle(width=.8*w,height=.8*h,color=col,stroke_width=2,fill_color=col,fill_opacity=.27).move_to([x,base+sign*.4*h,0]))
 return g
def area_numbers(t=0,signed=True,base=.3):
 return VGroup(*[eq(('+' if val>0 else '-')+str(int(abs(val))) if signed else str(int(abs(val))),x=(1-t)*cx+t*(i-1)*.8,y=base+(-1 if signed and val<0 else 1)*.4*abs(val)/((1-t)*abs(U[i])+t),size=34,color=RED if signed and val<0 else BLUE) for i,(val,cx) in enumerate(zip(PRODUCT,[-4.5,0,4.5]))])
def axis(x=0,y=0,w=12,h=3.3,limit=2,yr=(-1.2,2.2)):
 return Axes(x_range=[0,limit,limit/4],y_range=[yr[0],yr[1],1],x_length=w,y_length=h,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([x,y,0])
def curve(a,fn,color=PURPLE,end=None):
 return a.plot(fn,x_range=[0,a.x_range[1] if end is None else max(.001,end),.012],color=color,stroke_width=3)
def bars(a,n,fn=H):
 dx=a.x_range[1]/n;out=VGroup()
 for i in range(n):
  v=float(fn((i+.5)*dx));col=BLUE if v>=0 else RED
  out.add(Polygon(a.c2p(i*dx,0),a.c2p((i+1)*dx,0),a.c2p((i+1)*dx,v),a.c2p(i*dx,v),stroke_color=col,stroke_width=1.1,fill_color=col,fill_opacity=.3))
 return out
def fill(a,fn,edges):
 g=VGroup()
 for l,r in zip(edges,edges[1:]):
  col=BLUE if fn((l+r)/2)>=0 else RED
  g.add(Polygon(a.c2p(l,0),*[a.c2p(x,fn(x)) for x in np.linspace(l,r,90)],a.c2p(r,0),stroke_width=0,fill_color=col,fill_opacity=.28))
 return g
def ends(a,full=False):
 y=a.c2p(0,0)[1]-.32
 return VGroup(eq('0',x=a.c2p(0,0)[0],y=y,size=21,color=MUTED),eq(r'2\pi' if full else '2',x=a.c2p(a.x_range[1],0)[0],y=y,size=21,color=MUTED))
def function_axes():
 a=axis(y=.8,w=11.5,h=2.8,yr=(-1.2,2.2))
 return a,VGroup(curve(a,F,BLUE),curve(a,G,GREEN))
def sample_vectors():
 return VGroup(eq(r'\begin{pmatrix}f(x_1)\\f(x_2)\\f(x_3)\\f(x_4)\end{pmatrix}',x=-2.3,y=-1.75,size=29,color=BLUE),eq(r'\begin{pmatrix}g(x_1)\\g(x_2)\\g(x_3)\\g(x_4)\end{pmatrix}',x=2.3,y=-1.75,size=29,color=GREEN))
def input_rows():
 g=VGroup()
 for i,x in enumerate([-4.5,-1.5,1.5,4.5]):
  g.add(eq(fr'f(x_{i+1})',x=x,y=2.7,size=28,color=BLUE),eq(r'\times',x=x,y=2.05,size=24,color=GOLD),eq(fr'g(x_{i+1})',x=x,y=1.4,size=28,color=GREEN))
 return g
def product_axis():return axis(y=-.3,h=2.65,w=12)
def sum_formula():return eq(r'S_N=\sum_{i=1}^N f(x_i)g(x_i)\Delta x',y=-2.5,size=37)
def split(scene,rr,a,n,fn=H):
 dx=a.x_range[1]/n;daughter=VGroup();cuts=VGroup()
 for i in range(n):
  old=fn((i//2+.5)*2*dx);col=BLUE if old>=0 else RED
  daughter.add(Polygon(a.c2p(i*dx,0),a.c2p((i+1)*dx,0),a.c2p((i+1)*dx,old),a.c2p(i*dx,old),stroke_color=col,stroke_width=1.1,fill_color=col,fill_opacity=.3))
  if i%2:cuts.add(Line(a.c2p(i*dx,0),a.c2p(i*dx,old),color=GOLD,stroke_width=1.4))
 scene.play(Create(cuts),run_time=.2);scene.remove(rr,cuts);scene.add(daughter)
 new=bars(a,n,fn);scene.play(*[Transform(daughter[i],new[i]) for i in range(n)],run_time=.7)
 return daughter
def sine_stack():
 aa=[axis(y=y,w=12,h=1.3,limit=TAU,yr=(-1,1)) for y in [2.15,.35,-1.45]]
 return aa,VGroup(curve(aa[0],np.sin,BLUE),curve(aa[1],np.cos,GREEN))
def big_sine():
 a=axis(y=.45,w=12,h=3,limit=TAU,yr=(-.65,.65));line=curve(a,S,PURPLE)
 return a,line
def orthogonal_picture():
 o=np.array([-5.7,.7,0]);p=lambda i,j:o+np.array([1.15*i,1.15*j,0])
 return VGroup(Line(p(-.6,0),p(1.7,0),color=MUTED,stroke_width=1),Line(p(0,-1.25),p(0,1.25),color=MUTED,stroke_width=1),Arrow(p(0,0),p(1,1),color=BLUE,buff=0),Arrow(p(0,0),p(1,-1),color=GREEN,buff=0),RightAngle(Line(p(0,0),p(1,1)),Line(p(0,0),p(1,-1)),length=.22,color=GOLD),eq(r'u=(1,1)',x=-4.3,y=2.3,size=25,color=BLUE),eq(r'v=(1,-1)',x=-3.6,y=-.4,size=25,color=GREEN))
def compare_state():
 left=orthogonal_picture()
 b1=Square(.75,color=BLUE,fill_color=BLUE,fill_opacity=.27).move_to([-5.2,-1.05,0])
 b2=Square(.75,color=RED,fill_color=RED,fill_opacity=.27).move_to([-3.6,-1.8,0])
 a=axis(x=3.25,y=.5,w=6,h=2.7,limit=TAU,yr=(-.65,.65));line=curve(a,S)
 areas=fill(a,S,[0,PI/2,PI,3*PI/2,TAU])
 return VGroup(left,b1,b2,eq('+1',x=-5.2,y=-1.05,size=28,color=BLUE),eq('-1',x=-3.6,y=-1.8,size=28,color=RED),eq('1-1=0',x=-4.4,y=-2.6,size=35),a,line,areas,eq(r'\int_0^{2\pi}\sin x\cos x\,dx=0',x=3.25,y=-2.1,size=32,width=6.8),txt('함수의 내적',x=3.25,y=2.6,size=27,color=MUTED))
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  vec=columns();self.add(vec)
  self.show(eq(r'u',x=-1.8,y=2.9,size=30,color=BLUE),eq('v',x=1.8,y=2.9,size=30,color=GREEN),duration=.4)
  self.to(4)
  rr=rects(signed=False,base=-1.45)
  for i in range(3):
   bottom=Line(rr[i].get_corner(DL),rr[i].get_corner(DR),color=BLUE,stroke_width=4)
   side=Line(rr[i].get_corner(DL),rr[i].get_corner(UL),color=GREEN,stroke_width=4)
   wlabel=eq(str(int(abs(U[i]))),x=rr[i].get_center()[0],y=-1.8,size=27,color=BLUE)
   hlabel=eq(str(int(abs(V[i]))),x=rr[i].get_left()[0]-.35,y=rr[i].get_center()[1],size=27,color=GREEN)
   self.play(TransformFromCopy(vec[0].get_entries()[i],wlabel),TransformFromCopy(vec[1].get_entries()[i],hlabel),Create(bottom),Create(side),run_time=1)
   self.play(DrawBorderThenFill(rr[i]),run_time=.7)
   self.show(eq(str(int(abs(PRODUCT[i]))),x=rr[i].get_center()[0],y=rr[i].get_center()[1],size=32,color=BLUE),duration=.3)
  self.show(eq(r'|u_iv_i|=|u_i||v_i|',y=-2.7,size=34),duration=.5)
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  rr=rects(signed=False,base=-1.45);nums=area_numbers(signed=False,base=-1.45);vec=columns();self.add(rr,nums,vec)
  self.play(Transform(rr,rects()),Transform(nums,area_numbers()),FadeOut(vec),run_time=1.4)
  self.show(Line([-6,.3,0],[6,.3,0],color=MUTED,stroke_width=1),eq(r'2-2+3=3',y=2.7,size=46))
  clone=rr[0].copy();self.add(clone)
  self.play(Rotate(clone,PI/2),run_time=.9);self.play(clone.animate.move_to(rr[1]),run_time=.9);self.play(FadeOut(clone),run_time=.6)
  self.show(eq(r'\langle u,v\rangle=2-2+3=3',y=-2.35,size=42,color=GOLD),duration=.7)
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  rr=rects();nums=area_numbers();self.add(rr,nums,Line([-6,.3,0],[6,.3,0],color=MUTED,stroke_width=1))
  self.show(txt('각 직사각형의 넓이는 일정',y=3.05,size=28,color=MUTED))
  t=ValueTracker(0);rr.add_updater(lambda m:m.become(rects(t.get_value())));nums.add_updater(lambda m:m.become(area_numbers(t.get_value())))
  self.play(t.animate.set_value(1),run_time=5,rate_func=smooth);rr.clear_updaters();nums.clear_updaters();self.to(29)
  self.show(eq(r'1',x=-.8,y=-1.9,size=27,color=GOLD),eq('1',x=0,y=-1.9,size=27,color=GOLD),eq('1',x=.8,y=-1.9,size=27,color=GOLD),eq(r'\sum_i u_iv_i=\sum_i(u_iv_i)\cdot1=3',y=-2.65,size=35))
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  rr=rects(1);nn=area_numbers(1);self.add(rr,nn)
  self.play(VGroup(rr,nn).animate.scale(.6).move_to([-4,1.3,0]),run_time=.8)
  a=axis(x=2.7,y=1.3,w=5,h=1.5,yr=(-1,1));bb=bars(a,12,lambda x:np.sin(PI*x))
  self.play(TransformFromCopy(rr,bb),Create(a),run_time=1)
  self.show(txt('유한개의 좌표',x=-4,y=-.1,size=27,color=MUTED),txt('더 많은 좌표',x=2.7,y=-.1,size=27,color=MUTED))
  b=axis(y=-1.5,w=12,h=1.7,yr=(-1,1));c=curve(b,lambda x:np.sin(PI*x))
  self.play(TransformFromCopy(bb,c),Create(b),run_time=1)
  self.show(txt('연속적인 함수',y=-2.8,size=27,color=PURPLE),duration=.5)
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  a,curves=function_axes()
  self.show(a,curves,eq(r'f(x)=1+\frac{x}{2}',x=-3.3,y=3.05,size=33,color=BLUE),eq(r'g(x)=x-1,\quad 0\le x\le2',x=3.3,y=3.05,size=33,color=GREEN))
  ds=VGroup(*[Dot(a.c2p(x,fn(x)),color=c,radius=.055) for fn,c in [(F,BLUE),(G,GREEN)] for x in MID])
  guides=VGroup(*[DashedLine(a.c2p(x,-1),a.c2p(x,2),color=GOLD,stroke_width=1,stroke_opacity=.5) for x in MID])
  self.play(LaggedStart(*[FadeIn(m) for m in ds],lag_ratio=.1),Create(guides),run_time=1.4)
  self.show(ends(a));self.to(46)
  vec=sample_vectors();self.play(TransformFromCopy(ds[:4],vec[0]),TransformFromCopy(ds[4:],vec[1]),run_time=1.6)
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  a=product_axis();row=input_rows();self.show(row,duration=.5)
  rr=bars(a,4)
  self.play(Create(a),*[TransformFromCopy(VGroup(*row[3*i:3*i+3]),rr[i]) for i in range(4)],run_time=1.6)
  self.to(56)
  brace=Brace(rr[1],DOWN,color=GOLD)
  self.show(brace,eq(r'\Delta x=\frac24=\frac12',x=0,y=-1.8,size=33,color=GOLD),sum_formula(),duration=.7)
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  a=product_axis();rr=bars(a,4);row=input_rows();formula=sum_formula();self.add(a,rr,row,formula)
  line=curve(a,H)
  self.play(FadeOut(row),Create(line),run_time=.8)
  title=eq(r'h(x)=f(x)g(x)',y=3,size=38,color=PURPLE);self.show(title,duration=.4)
  stats=txt('N=4   ·   Δx=0.5000   ·   S=0.312500',y=2.2,size=27,color=GOLD)
  self.show(stats,duration=.3)
  for n in [8,16,32,64]:
   rr=split(self,rr,a,n)
   dx=2/n;total=1/3-1/(3*n*n)
   self.play(Transform(stats,txt(f'N={n}   ·   Δx={dx:.4f}   ·   S={total:.6f}',y=2.2,size=27,color=GOLD)),run_time=.2)
  self.to(66)
  body=VGroup(a,rr,line)
  focus=Rectangle(width=1.5,height=1.7,color=BLUE,fill_color=BLUE,fill_opacity=.3).move_to([4.2,.4,0])
  self.play(body.animate.scale(.65).move_to([-2.8,.1,0]),FadeIn(focus),run_time=.7)
  self.show(eq(r'f(x_i)g(x_i)',x=4.2,y=1.75,size=28,color=BLUE),eq(r'\Delta x',x=4.2,y=-.9,size=32,color=GOLD),eq(r'N\to\infty,\quad\Delta x\to0',y=-1.8,size=34,color=GOLD),duration=.6)
  self.to(70);self.clear_body(.5)
  definition=eq(r'\sum_{i=1}^{n}u_iv_i',y=.4,size=51)
  self.show(definition,duration=.6);self.to(72)
  forms=[(r'\sum_{i=1}^N f(x_i)g(x_i)',74),(r'\sum_{i=1}^N f(x_i)g(x_i)\Delta x',76),(r'\int_a^b f(x)g(x)\,dx',78)]
  for form,target in forms:
   new=eq(form,y=.4,size=51,color=PURPLE);self.play(TransformMatchingTex(definition,new),run_time=1);definition=new;self.to(target)
  self.show(eq(r'\int_0^2(1+x/2)(x-1)\,dx=\frac13',y=-1.8,size=37,color=GOLD));self.to(80)
  new=eq(r'\langle f,g\rangle=\int_a^b f(x)g(x)\,dx',y=.4,size=48,color=PURPLE)
  self.play(TransformMatchingTex(definition,new),run_time=1)
  self.show(txt('실수 연속함수  f,g ∈ C[a,b]',y=2.4,size=27,color=MUTED),SurroundingRectangle(new,color=PURPLE,buff=.2),duration=.5)
class Shot08(ChapterScene):
 shot=7
 def s08(self):
  definition=eq(r'\langle f,g\rangle=\int_a^b f(x)g(x)\,dx',y=.4,size=48,color=PURPLE);self.add(definition)
  squared=eq(r'\langle f,f\rangle=\int_a^b f(x)^2\,dx',y=-1.15,size=43,color=PURPLE)
  self.play(TransformMatchingTex(definition,squared),run_time=1)
  a=axis(x=-3.5,y=.8,w=5.7,h=2.1,limit=TAU,yr=(-1,1))
  b=axis(x=3.5,y=.8,w=5.7,h=2.1,limit=TAU,yr=(0,1))
  f=curve(a,np.sin,BLUE);fs=curve(b,lambda x:np.sin(x)**2,PURPLE);area=fill(b,lambda x:np.sin(x)**2,[0,PI,TAU]).set_fill(PURPLE,opacity=.28)
  self.show(a,f,eq(r'f(x)=\sin x',x=-3.5,y=2.7,size=30,color=BLUE),b,duration=.5)
  self.play(TransformFromCopy(f,fs),FadeIn(area),run_time=1.2)
  self.show(eq(r'\|f\|=\sqrt{\int_0^{2\pi}\sin^2x\,dx}=\sqrt\pi',y=-2.4,size=39,color=PURPLE),duration=.6)
  self.to(92);self.clear_body(.6)
  a=axis(x=-3.5,y=.8,w=5.7,h=2.1,limit=TAU,yr=(-1,1));b=axis(x=3.5,y=.8,w=5.7,h=2.1,limit=TAU,yr=(0,1))
  line=curve(a,np.sin,BLUE);square=curve(b,lambda x:np.sin(x)**2,PURPLE)
  self.show(a,line,b,square,fill(b,lambda x:np.sin(x)**2,[0,PI,TAU]).set_fill(PURPLE,opacity=.28),txt('그래프의 곡선 길이',x=-3.5,y=2.8,size=28,color=GOLD),txt('함수 공간에서의 크기',x=3.5,y=2.8,size=28,color=PURPLE))
  self.play(Create(curve(a,np.sin,GOLD)),run_time=1.7)
  self.show(eq(r'\int_0^{2\pi}\sqrt{1+\cos^2x}\,dx',x=-3.5,y=-1.35,size=33,color=GOLD,width=6.5),eq(r'\sqrt{\int_0^{2\pi}\sin^2x\,dx}=\sqrt\pi',x=3.5,y=-1.35,size=33,color=PURPLE,width=6.5),txt('그래프를 따라 측정',x=-3.5,y=-2.55,size=25,color=MUTED),txt('함수 원소가 가지는 크기',x=3.5,y=-2.55,size=25,color=MUTED))
class Shot09(ChapterScene):
 shot=8
 def s09(self):
  aa,w=sine_stack();self.show(*aa,w,eq(r'\sin x',x=6.6,y=2.7,size=26,color=BLUE),eq(r'\cos x',x=6.6,y=.9,size=26,color=GREEN),eq(r'\sin x\cos x',x=5.9,y=-.9,size=25,color=PURPLE))
  self.show(*[ends(a,True) for a in aa],duration=.4);self.to(106)
  t=ValueTracker(.001)
  trace=always_redraw(lambda:curve(aa[2],S,PURPLE,end=t.get_value()))
  dots=always_redraw(lambda:VGroup(DashedLine(aa[0].c2p(t.get_value(),1),aa[2].c2p(t.get_value(),-1),color=GOLD,stroke_width=1),*[Dot(a.c2p(t.get_value(),fn(t.get_value())),color=c,radius=.055) for a,fn,c in zip(aa,[np.sin,np.cos,S],[BLUE,GREEN,PURPLE])]))
  self.add(trace,dots);self.play(t.animate.set_value(TAU),run_time=5.7,rate_func=linear);trace.clear_updaters();dots.clear_updaters();self.remove(dots)
class Shot10(ChapterScene):
 shot=9
 def s10(self):
  aa,w=sine_stack();prod=curve(aa[2],S)
  self.add(*aa,w,prod)
  a,line=big_sine()
  self.play(FadeOut(aa[0]),FadeOut(aa[1]),FadeOut(w),Transform(aa[2],a),Transform(prod,line),run_time=1)
  areas=fill(a,S,[0,PI/2,PI,3*PI/2,TAU]);self.show(areas,duration=.8)
  nums=VGroup(*[eq(r'+\frac12' if i%2==0 else r'-\frac12',x=a.c2p((i+.5)*PI/2,0)[0],y=a.c2p(0,0)[1]+(.45 if i%2==0 else -.45),size=30,color=BLUE if i%2==0 else RED) for i in range(4)])
  self.show(nums,ends(a,True))
  self.show(eq(r'\int_0^{2\pi}\sin x\cos x\,dx=\frac12-\frac12+\frac12-\frac12=0',y=-2.4,size=36,color=PURPLE))
  self.to(119);self.clear_body(.7)
  self.show(compare_state(),duration=1)
class Shot11(ChapterScene):
 shot=10
 def s11(self):
  comp=compare_state();self.add(comp)
  self.play(comp.animate.set_stroke(opacity=.25).set_fill(opacity=0),run_time=.7)
  self.show(eq(r'\langle u,v\rangle=0\quad\Longleftrightarrow\quad u\perp v',y=1.6,size=44,color=BLUE))
  self.show(eq(r'\langle f,g\rangle=0\quad\Longleftrightarrow\quad f\perp g',y=-.4,size=44,color=PURPLE))
  self.show(txt('동일한 내적 0의 조건',y=-2.2,size=30,color=MUTED))
class Shot12(ChapterScene):
 shot=11
 def s12(self):
  components=VGroup()
  for i,(n,amplitude,col) in enumerate([(1,3,BLUE),(2,2,GREEN),(3,1,GOLD)]):
   a=axis(x=-3.8,y=1.8-i*1.4,w=5.3,h=.9,limit=TAU,yr=(-3,3))
   c=curve(a,lambda x,n=n,amplitude=amplitude:amplitude*np.sin(n*x),col)
   components.add(VGroup(a,c,eq([r'3\sin x',r'2\sin2x',r'\sin3x'][i],x=-6.3,y=2.25-i*1.4,size=25,color=col,width=3)))
  self.show(components,duration=.6)
  b=axis(x=3.3,y=.4,w=6.2,h=3.4,limit=TAU,yr=(-6,6));combined=curve(b,lambda x:3*np.sin(x)+2*np.sin(2*x)+np.sin(3*x),PURPLE)
  self.play(Create(b),TransformFromCopy(components,combined),run_time=1.5)
  self.show(eq(r'F(x)=3\sin x+2\sin2x+\sin3x',y=-2.4,size=37,color=PURPLE),txt('여러 직교 성분의 결합',x=3.3,y=2.65,size=28,color=MUTED,width=7))
  self.play(Circumscribe(components[1],color=GREEN,buff=.12),run_time=.8)
