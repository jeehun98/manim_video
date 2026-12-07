"""174-second Wigner semicircle short; 13 replaceable scenes."""
import os,sys,json,textwrap
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from quantum_series.shared.theme import text
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('QCS_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30;config.background_color='#10151F'
BG='#10151F';INK='#EEECE5';MUTED='#95A1B3';BLUE='#609AD2';ORANGE='#CC9369';GOLD='#EAC66E';GREEN='#38B5A3'
@lru_cache(None)
def _txt(s,size,color):return text(s,0,0,size,color)
def txt(s,y=0,size=30,color=INK,x=0,width=7.5):
 m=_txt(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
@lru_cache(None)
def _eq(s,size,color):return MathTex(s,font_size=size,color=color)
def eq(s,y=0,size=44,color=INK,x=0,width=7.5):
 m=_eq(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
class InnerScene(Scene):
 shot=0
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.caption_index=-1;self.records=[];self.bounds=[]
  self.header=VGroup(txt('INNER PRODUCT  /  FUNCTION SPACE',7.15,17,MUTED),Line([-3.7,6.7,0],[3.7,6.7,0],color=MUTED,stroke_width=1,stroke_opacity=.3),txt(self.info['title'],5.85,34))
  self.caption=VGroup().set_z_index(40)
  self.panel=Rectangle(width=8.7,height=2.7,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-6.05,0]).set_z_index(39)
  self.add(self.header,self.panel,self.caption);self.caption.add_updater(self.update_caption);self.update_caption(self.caption)
 def update_caption(self,m,dt=0):
  i=max(0,bisect_right([s['start'] for s in DATA['sentences']],self.offset+self.time+1e-7)-1)
  if i==self.caption_index:return
  self.caption_index=i;s=DATA['sentences'][i]
  # Long sentences use consecutive readable subtitle cards; original sentence endpoints stay exact.
  lines=textwrap.wrap(s['text'],width=25,break_long_words=False,break_on_hyphens=False)
  chunks=['\n'.join(part) for part in np.array_split(lines,int(np.ceil(len(lines)/3)))]
  self.current_chunks=(s,chunks)
  self.set_caption(m,i,s,chunks)
 def set_caption(self,m,i,s,chunks):
  j=min(len(chunks)-1,int((self.offset+self.time-s['start'])/(s['end']-s['start'])*len(chunks)))
  key=(i,j)
  if getattr(self,'caption_card',None)==key:return
  self.caption_card=key
  c=txt(chunks[j],-6.0,29,width=7.25)
  assert c.get_bottom()[1]>-7.15 and c.get_top()[1]<-4.85
  m.become(c).set_z_index(40)
  self.records.append(dict(sentence=i+1,card=j,left=float(c.get_left()[0]),right=float(c.get_right()[0]),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
 def update_mobjects(self,dt):
  super().update_mobjects(dt)
  if hasattr(self,'current_chunks'):
   s,chunks=self.current_chunks;self.set_caption(self.caption,self.caption_index,s,chunks)
 def audit(self):
  for m in self.mobjects:
   if m in [self.caption,self.panel,self.header] or not m.width or not m.height:continue
   box=dict(left=float(m.get_left()[0]),right=float(m.get_right()[0]),bottom=float(m.get_bottom()[1]),top=float(m.get_top()[1]))
   assert box['left']>-4.4 and box['right']<4.4,box
   assert box['bottom']>-4.8 and box['top']<5.2,box
   self.bounds.append(box)
 def show(self,*objs,run_time=.6):
  self.play(*[FadeIn(o,shift=UP*.06) for o in objs],run_time=run_time);self.audit()
 def to(self,target):
  frames=round((target-self.offset-self.time)*30)
  if frames<0:raise RuntimeError(f'overrun {self.offset+self.time} > {target}')
  if frames:self.wait(frames/30)
 def clear(self):
  objs=[m for m in self.mobjects if m not in [self.header,self.panel,self.caption]]
  if objs:self.play(*[FadeOut(o) for o in objs],run_time=.4)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.audit();self.caption.clear_updaters()
  p=Path(os.environ.get('QCS_AUDIT_DIR',str(HERE/'audit')));p.mkdir(exist_ok=True,parents=True)
  # Deduplicate frame-wise bounds records.
  records=list({json.dumps(r,sort_keys=True):r for r in self.records}.values())
  (p/f'{self.shot+1:02}.json').write_text(json.dumps(dict(captions=records,body=self.bounds),indent=2),encoding='utf-8')


TEAL='#38B5A3';RED='#C9757D';PURPLE='#A79ACA'
X=np.array([PI/12,PI/4,5*PI/12]);U=np.sin(X);V=np.cos(X)
def axes(y=0,h=2,limit=PI/2):
 return Axes(x_range=[0,limit,limit/3],y_range=[-1,1,1],x_length=7,y_length=h*2,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([0,y,0])
def graph(ax,fn,col=TEAL):return ax.plot(fn,x_range=[0,ax.x_range[1],.015],color=col,stroke_width=3)
def bars(ax,n,fn=lambda x:np.sin(x)*np.cos(x),limit=PI/2):
 dx=limit/n
 return VGroup(*[Polygon(ax.c2p(i*dx,0),ax.c2p((i+1)*dx,0),ax.c2p((i+1)*dx,fn((i+.5)*dx)),ax.c2p(i*dx,fn((i+.5)*dx)),stroke_color=TEAL,stroke_width=1,fill_color=TEAL,fill_opacity=.3) for i in range(n)])
def pair(ax):return VGroup(graph(ax,np.sin,BLUE),graph(ax,np.cos,ORANGE))
def vector(col,values,x,y=-1.6):
 return eq(r'\begin{pmatrix}'+r'\\'.join(values)+r'\end{pmatrix}',y,38,col,x=x,width=2.8)
def baseline(y):return Line([-3.7,y,0],[3.7,y,0],color=MUTED,stroke_width=1)
def rect(w,h,x,y=-1.8):
 return Rectangle(width=w,height=h,stroke_color=TEAL,stroke_width=2,fill_color=TEAL,fill_opacity=.3).move_to([x,y+h/2,0])
class Shot01(InnerScene):
 shot=0
 def s01(self):
  ax=axes(.6,1.55,TAU);curves=pair(ax)
  self.show(ax,eq(r'\sin x',3.6,38,BLUE,x=-2),eq(r'\cos x',3.6,38,ORANGE,x=2))
  self.play(Create(curves),run_time=2.4);self.to(5)
  self.show(eq(r'\sin x\perp\cos x\;?',-2.6,48))
  self.show(SurroundingRectangle(VGroup(Dot(ax.c2p(0,-1.1)),Dot(ax.c2p(PI/2,1.1))),color=PURPLE,buff=.05))
class Shot02(InnerScene):
 shot=1
 def s02(self):
  ax=axes(2.8,1.1);curves=pair(ax);self.show(ax,curves,run_time=.4)
  dots=VGroup(*[Dot(ax.c2p(x,fn(x)),color=c,radius=.07) for fn,c in [(np.sin,BLUE),(np.cos,ORANGE)] for x in X])
  self.show(dots,run_time=.6)
  u=vector(BLUE,[r'\sin x_1',r'\sin x_2',r'\sin x_3'],-1.8);v=vector(ORANGE,[r'\cos x_1',r'\cos x_2',r'\cos x_3'],1.8)
  self.play(TransformFromCopy(dots[:3],u),TransformFromCopy(dots[3:],v),run_time=1.6)
  self.to(12);self.show(eq(r'\mathbf u\cdot\mathbf v',.1,40))
  self.show(eq(r'u_1v_1+u_2v_2+u_3v_3',-3.8,40))
class Shot03(InnerScene):
 shot=2
 def s03(self):
  self.show(eq(r'u_1\times v_1',3.6,50))
  w,h=U[0]*4,V[0]*4;r=rect(w,h,0,-1.7)
  bottom=Line(r.get_corner(DL),r.get_corner(DR),color=BLUE,stroke_width=6)
  left=Line(r.get_corner(DL),r.get_corner(UL),color=ORANGE,stroke_width=6)
  self.play(Create(bottom),Create(left),run_time=1.8)
  self.show(eq(r'u_1',-2.2,35,BLUE),eq(r'v_1',.1,35,ORANGE,x=-1.2))
  self.to(24);self.play(FadeIn(r),run_time=2);self.show(eq(r'A_1=u_1v_1=\frac14',-3.6,41,TEAL))
  self.to(28);self.clear()
  rr=VGroup(*[rect(float(u*2),float(v*2),x,-.8) for u,v,x in zip(U,V,[-2.6,0,2.6])])
  self.show(rr,run_time=1.5)
  for i,x in enumerate([-2.6,0,2.6]):
   r=rr[i];self.show(Line(r.get_corner(DL),r.get_corner(DR),color=BLUE,stroke_width=5),Line(r.get_corner(DL),r.get_corner(UL),color=ORANGE,stroke_width=5),eq(fr'u_{i+1}',-1.3,30,BLUE,x=x),eq([r'\frac14',r'\frac12',r'\frac14'][i],2.4,36,TEAL,x=x),run_time=.4)
  self.to(35);self.show(eq(r'\mathbf u\cdot\mathbf v=\frac14+\frac12+\frac14=1',-3.4,40))
class Shot04(InnerScene):
 shot=3
 def s04(self):
  t=ValueTracker(0)
  def shape():
   return VGroup(*[rect(float(2*((1-t.get_value())*u+t.get_value())),float(2*u*v/((1-t.get_value())*u+t.get_value())),x,-.8) for u,v,x in zip(U,V,[-2.6,0,2.6])])
  rr=always_redraw(shape);self.show(rr,txt('각 넓이는 변하지 않습니다',3.8,30),eq(r'A_1=\frac14,\quad A_2=\frac12,\quad A_3=\frac14',2.8,35,TEAL))
  self.to(41);self.play(t.animate.set_value(1),run_time=4,rate_func=smooth)
  rr.clear_updaters()
  self.show(eq(r'w_i=1,\qquad h_i=u_iv_i',-2.4,40))
  self.play(*[rr[i].animate.shift(RIGHT*(-2+i*2-[-2.6,0,2.6][i])) for i in range(3)],run_time=2)
  self.show(eq(r'\sum_{i=1}^{3}(u_iv_i)\cdot1',-3.8,42))
class Shot05(InnerScene):
 shot=4
 def s05(self):
  ax=axes(2.4,1.15);curves=pair(ax);self.show(ax,curves,eq(r'0\leq x\leq\frac{\pi}{2}',-.2,40))
  self.to(55);self.show(eq(r'f(x)=\sin x,\quad g(x)=\cos x',4.4,34))
  self.to(59)
  ds=VGroup(*[Dot(ax.c2p(x,fn(x)),color=c,radius=.07) for fn,c in [(np.sin,BLUE),(np.cos,ORANGE)] for x in X])
  self.show(ds)
  lines=VGroup(*[DashedLine(ax.c2p(x,0),ax.c2p(x,1),color=MUTED,stroke_width=1) for x in X]);self.show(lines)
  self.to(65)
  self.play(TransformFromCopy(ds[:3],vector(BLUE,[r'f(x_1)',r'f(x_2)',r'f(x_3)'],-1.9,-2.3)),TransformFromCopy(ds[3:],vector(ORANGE,[r'g(x_1)',r'g(x_2)',r'g(x_3)'],1.9,-2.3)),run_time=2)
class Shot06(InnerScene):
 shot=5
 def s06(self):
  a=axes(3.3,.65);b=axes(.7,.65);c=axes(-2.1,.65)
  self.show(a,b,c,bars(a,3,np.sin),bars(b,3,np.cos),eq(r'f(x_i)',4.4,33,BLUE),eq(r'g(x_i)',1.8,33,ORANGE))
  product=bars(c,3);self.play(TransformFromCopy(VGroup(bars(a,3,np.sin),bars(b,3,np.cos)),product),run_time=2)
  self.show(eq(r'f(x_i)g(x_i)',-3.2,36,TEAL))
  self.to(78);self.clear()
  r=rect(4,2.5,0,-.3);self.show(r,eq(r'f(x_i)g(x_i)',1,35,TEAL),eq(r'\Delta x',-1,42,PURPLE),txt('高さ × 幅'.replace('高さ × 幅','높이 × 폭'),3.8,35))
  self.show(eq(r'A_i=f(x_i)g(x_i)\Delta x',-2.8,43,TEAL),eq(r'\Delta x=\frac{b-a}{n}',-4,36,PURPLE))
class Shot07(InnerScene):
 shot=6
 def s07(self):
  ax=axes(.4,2.4);curve=graph(ax,lambda x:np.sin(x)*np.cos(x),INK)
  self.show(ax,curve,eq(r'h(x)=\sin x\cos x',4.4,38))
  rr=bars(ax,3);lab=eq(r'n=3,\quad\Delta x=\frac{\pi}{6}',-2.6,38,PURPLE)
  val=eq(r'S_3=0.52360',-3.8,40,TEAL);self.show(rr,lab,val)
  for n,target in [(6,92),(12,97),(24,102),(48,107)]:
   self.to(target)
   dx=(PI/2)/n;total=sum(np.sin((i+.5)*dx)*np.cos((i+.5)*dx)*dx for i in range(n))
   # Every old interval splits into two daughter rectangles.
   daughters=VGroup(*[rr[i//2].copy() for i in range(n)])
   self.remove(rr);self.add(daughters)
   new=bars(ax,n)
   self.play(*[Transform(daughters[i],new[i]) for i in range(n)],Transform(lab,eq(fr'n={n},\quad\Delta x=\frac{{\pi}}{{{2*n}}}',-2.6,38,PURPLE)),Transform(val,eq(fr'S_{{{n}}}={total:.5f}',-3.8,40,TEAL)),run_time=1.5)
   rr=daughters
  self.to(110);self.play(rr.animate.set_fill(opacity=.12),run_time=1)
  self.show(eq(r'\int_0^{\pi/2}\sin x\cos x\,dx=\frac12',3.4,37))
class Shot08(InnerScene):
 shot=7
 def s08(self):
  a=eq(r'\lim_{n\to\infty}\sum_{i=1}^n f(x_i)g(x_i)\Delta x',2.5,42)
  b=eq(r'\int_a^b f(x)g(x)\,dx',.2,50,TEAL)
  self.show(a);self.play(TransformFromCopy(a,b),run_time=2)
  self.show(eq(r'\langle f,g\rangle=\int_a^b f(x)g(x)\,dx',-2.3,42),txt('실수 연속함수  f, g ∈ C[a,b]',-3.7,25,MUTED))
class Shot09(InnerScene):
 shot=8
 def s09(self):
  top=axes(2.6,.95,TAU);bottom=axes(-.7,1.35,TAU)
  self.show(top,pair(top),eq(r'\sin x',4.1,30,BLUE,x=-2),eq(r'\cos x',4.1,30,ORANGE,x=2))
  self.to(129);self.show(bottom)
  t=ValueTracker(.001)
  trail=always_redraw(lambda:bottom.plot(lambda x:np.sin(x)*np.cos(x),x_range=[0,max(.002,t.get_value()),.02],color=TEAL,stroke_width=3))
  ds=always_redraw(lambda:VGroup(Dot(top.c2p(t.get_value(),np.sin(t.get_value())),color=BLUE),Dot(top.c2p(t.get_value(),np.cos(t.get_value())),color=ORANGE),Dot(bottom.c2p(t.get_value(),np.sin(t.get_value())*np.cos(t.get_value())),color=TEAL)))
  self.add(trail,ds);self.play(t.animate.set_value(TAU),run_time=7.2,rate_func=linear);trail.clear_updaters();ds.clear_updaters();self.remove(ds)
  self.to(137)
  areas=VGroup()
  for i in range(4):
   a=i*PI/2;b=(i+1)*PI/2;pts=[bottom.c2p(a,0)]+[bottom.c2p(x,np.sin(x)*np.cos(x)) for x in np.linspace(a,b,50)]+[bottom.c2p(b,0)]
   areas.add(Polygon(*pts,stroke_width=0,fill_color=TEAL if i%2==0 else RED,fill_opacity=.4))
  self.show(areas)
  self.show(eq(r'\frac12-\frac12+\frac12-\frac12=0',-3.1,41))
  self.to(144);self.show(eq(r'\langle\sin x,\cos x\rangle=0',-4.1,40,TEAL))
class Shot10(InnerScene):
 shot=9
 def s10(self):
  ax=axes(2.7,.8,TAU);self.show(ax,pair(ax),txt('그래프의 교차각이 아니라',4.3,28,MUTED))
  arrows=VGroup(Arrow([-2,-1.5,0],[2,-1.5,0],buff=0,color=BLUE),Arrow([-2,-1.5,0],[-2,1.3,0],buff=0,color=ORANGE))
  mark=VMobject(color=INK).set_points_as_corners([[-2,-1.1,0],[-1.6,-1.1,0],[-1.6,-1.5,0]])
  self.show(arrows,mark,eq(r'\sin x',-2,34,BLUE,x=2),eq(r'\cos x',1.6,34,ORANGE,x=-1.8),txt('함수 자체를 벡터로 보는 개념도',-2.8,25,MUTED))
  self.to(157);self.clear()
  self.show(eq(r'\|f\|=\sqrt{\langle f,f\rangle}',3.5,44),txt('길이',4.5,27,MUTED))
  self.show(eq(r'\cos\theta=\frac{\langle f,g\rangle}{\|f\|\|g\|}',.7,44),txt('각도  ·  f, g ≠ 0',2,27,MUTED))
  self.show(eq(r'f\perp g\iff\langle f,g\rangle=0',-2.2,43,TEAL),txt('직교성',-3.5,28,MUTED))
class Shot11(InnerScene):
 shot=10
 def s11(self):
  a=axes(2.7,1.1,TAU);b=axes(-.3,.8,TAU);c=axes(-2.5,.8,TAU)
  combo=graph(a,lambda x:np.sin(x)+.5*np.cos(2*x),INK)
  self.show(a,combo,eq(r'F(x)=\sin x+\frac12\cos2x',4.4,37))
  self.show(b,c)
  self.play(TransformFromCopy(combo,graph(b,np.sin,BLUE)),TransformFromCopy(combo,graph(c,lambda x:.5*np.cos(2*x),ORANGE)),run_time=2.2)
  self.show(eq(r'\sin x',.9,30,BLUE,x=-2.5),eq(r'\frac12\cos2x',-1.5,30,ORANGE,x=-2.5))
  self.show(eq(r'\frac{\langle F,\sin x\rangle}{\langle\sin x,\sin x\rangle}=1',-4,37,TEAL))
