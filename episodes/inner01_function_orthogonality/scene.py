"""163-second signed-area narrative; 11 replaceable continuous shots."""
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
  if frames:self.wait(frames/30, frozen_frame=False)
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
def ax(y=0,h=2,limit=TAU,yr=1):
 return Axes(x_range=[0,limit,limit/4],y_range=[-yr,yr,yr],x_length=7,y_length=2*h,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([0,y,0])
def curve(a,fn,c=INK,end=None):
 return a.plot(fn,x_range=[0,a.x_range[1] if end is None else max(.001,end),.012],color=c,stroke_width=3)
def waves(a):return VGroup(curve(a,np.sin,BLUE),curve(a,np.cos,ORANGE))
def labels(a,full=True):
 return VGroup(eq('0',a.c2p(0,0)[1]-.35,24,MUTED,x=a.c2p(0,0)[0]),eq(r'2\pi' if full else '2',a.c2p(a.x_range[1],0)[1]-.35,24,MUTED,x=a.c2p(a.x_range[1],0)[0]))
def box(w,h,x,y,c=TEAL):
 return Rectangle(width=w,height=h,color=c,stroke_width=2,fill_color=c,fill_opacity=.28).move_to([x,y,0])
def originals():
 return VGroup(box(1.35,2.7,-1.7,1),box(2.7,1.35,1.7,.325,RED))
def area_nums():
 return VGroup(eq('+2',1,45,TEAL,x=-1.7),eq('-2',.325,45,RED,x=1.7))
def terms():
 a=MathTex('1',r'\times','2',font_size=46,color=INK).move_to([-1.9,3.7,0]);b=MathTex('2',r'\times','(-1)',font_size=46,color=INK).move_to([1.8,3.7,0])
 a[0].set_color(BLUE);a[2].set_color(ORANGE);b[0].set_color(BLUE);b[2].set_color(ORANGE);return VGroup(a,b)
def signed_bars(a,n,fn,limit=None):
 limit=a.x_range[1] if limit is None else limit;dx=limit/n;g=VGroup()
 for i in range(n):
  h=float(fn((i+.5)*dx));c=TEAL if h>=0 else RED
  g.add(Polygon(a.c2p(i*dx,0),a.c2p((i+1)*dx,0),a.c2p((i+1)*dx,h),a.c2p(i*dx,h),stroke_color=c,stroke_width=1.2,fill_color=c,fill_opacity=.32))
 return g
def fill_areas(a,fn,edges):
 g=VGroup()
 for l,r in zip(edges,edges[1:]):
  mid=fn((l+r)/2);c=TEAL if mid>=0 else RED
  g.add(Polygon(a.c2p(l,0),*[a.c2p(x,fn(x)) for x in np.linspace(l,r,80)],a.c2p(r,0),stroke_width=0,fill_color=c,fill_opacity=.34))
 return g
F=lambda x:x+.5
G=lambda x:3.5-3*x
H=lambda x:F(x)*G(x)
S=lambda x:np.sin(x)*np.cos(x)
def step_stage():
 a=ax(.3,2.1,2,3);rr=signed_bars(a,2,lambda x:2 if x<1 else -2)
 return a,rr,VGroup(eq('+2',1,44,TEAL,x=-1.75),eq('-2',-.4,44,RED,x=1.75))
def product_stage():
 a=ax(2.6,1.05,2,4);b=ax(-.7,1.8,2,6)
 return a,b,VGroup(curve(a,F,BLUE),curve(a,G,ORANGE))
def split_rectangles(scene,rr,a,n,fn,duration=.8):
 # First split each parent at its exact midpoint without changing its height.
 dx=a.x_range[1]/n;daughter=VGroup()
 for i in range(n):
  parent_h=fn((i//2+.5)*2*dx)
  c=TEAL if parent_h>=0 else RED
  daughter.add(Polygon(a.c2p(i*dx,0),a.c2p((i+1)*dx,0),a.c2p((i+1)*dx,parent_h),a.c2p(i*dx,parent_h),stroke_color=c,stroke_width=1.2,fill_color=c,fill_opacity=.32))
 scene.remove(rr);scene.add(daughter)
 new=signed_bars(a,n,fn)
 scene.play(*[Transform(daughter[i],new[i]) for i in range(n)],run_time=duration)
 return daughter
class Shot01(InnerScene):
 shot=0
 def s01(self):
  a=ax(.7,1.7);w=waves(a);self.show(a,labels(a),run_time=.4)
  self.play(LaggedStart(Create(w[0]),Create(w[1]),lag_ratio=.18),run_time=3)
  names=VGroup(eq(r'\sin x',3.1,34,BLUE,x=-2),eq(r'\cos x',3.1,34,ORANGE,x=2))
  q=eq(r'\sin x\perp\cos x\;?',-2.4,48);self.show(names,q,run_time=.6);self.to(5)
  pt=a.c2p(PI/4,np.sqrt(.5));ring=Circle(.32,color=MUTED).move_to(pt)
  tangent=VGroup(Line(a.c2p(PI/4-.3,np.sqrt(.5)-.3/np.sqrt(2)),a.c2p(PI/4+.3,np.sqrt(.5)+.3/np.sqrt(2)),color=BLUE),Line(a.c2p(PI/4-.3,np.sqrt(.5)+.3/np.sqrt(2)),a.c2p(PI/4+.3,np.sqrt(.5)-.3/np.sqrt(2)),color=ORANGE))
  self.play(Create(ring),Create(tangent),run_time=1)
  self.play(Indicate(ring,scale_factor=1.35),run_time=1.2);self.play(FadeOut(ring),FadeOut(tangent),run_time=.5)
  self.to(9.5);self.play(VGroup(a,w,names).animate.scale(.65).move_to([0,3.7,0]),q.animate.scale(.7).move_to([0,2.3,0]),run_time=1.5)
class Shot02(InnerScene):
 shot=1
 def s02(self):
  a=ax(3.7,1.7);w=waves(a);small=VGroup(a,w,eq(r'\sin x',6.1,34,BLUE,x=-2),eq(r'\cos x',6.1,34,ORANGE,x=2))
  # Keep the same compact opening context during the downward visual transition.
  small.scale(.65).move_to([0,3.7,0]);small.set_opacity(.28);self.add(small)
  plane=NumberPlane(x_range=[-1,3,1],y_range=[-2,3,1],x_length=4.8,y_length=6,background_line_style={'stroke_opacity':.13},axis_config={'stroke_opacity':.6}).move_to([0,-.2,0])
  o=plane.c2p(0,0);u=Arrow(o,plane.c2p(1,2),buff=0,color=BLUE);v=Arrow(o,plane.c2p(2,-1),buff=0,color=ORANGE)
  self.show(plane,run_time=.4);self.play(GrowArrow(u),GrowArrow(v),run_time=1.4)
  right=RightAngle(Line(o,plane.c2p(1,2)),Line(o,plane.c2p(2,-1)),length=.28,quadrant=(1,1),color=INK)
  names=VGroup(eq(r'\mathbf u=(1,2)',1.85,34,BLUE,x=.6),eq(r'\mathbf v=(2,-1)',-2.65,34,ORANGE,x=1))
  self.show(right,names,run_time=.6);self.to(15)
  self.play(FadeOut(small),VGroup(plane,u,v,right,names).animate.scale(.66).move_to([0,2.6,0]),run_time=.8)
  t=terms().move_to([0,-.3,0]);self.play(TransformFromCopy(names[0],t[0]),TransformFromCopy(names[1],t[1]),run_time=1.4)
  self.play(Indicate(t[0],scale_factor=1.05),Indicate(t[1],scale_factor=1.05),run_time=.7);self.show(eq('+',-.3,42))
  self.to(20)
  result=eq(r'(+2)+(-2)=0',-2,48);self.play(TransformFromCopy(t,result),run_time=1)
  self.show(eq(r'\mathbf u\perp\mathbf v\iff\mathbf u\cdot\mathbf v=0',-3.6,38,TEAL))
  self.to(23.5);self.play(FadeOut(VGroup(plane,u,v,right,names)),FadeOut(result),FadeOut(self.mobjects[-1]),t.animate.move_to([0,3.7,0]),run_time=1.5)
class Shot03(InnerScene):
 shot=2
 def s03(self):
  t=terms();self.add(t)
  r=originals();r[1].set_color(INK)
  b1=Line(r[0].get_corner(DL),r[0].get_corner(DR),color=BLUE,stroke_width=5)
  h1=Line(r[0].get_corner(DL),r[0].get_corner(UL),color=ORANGE,stroke_width=5)
  n1=eq('1',-.75,34,BLUE,x=-1.7);n2=eq('2',1,34,ORANGE,x=-2.65)
  self.play(TransformFromCopy(t[0],n1),TransformFromCopy(t[0],n2),run_time=1.1)
  self.play(Create(b1),Create(h1),run_time=1.2);self.play(DrawBorderThenFill(r[0]),run_time=1.5)
  self.to(31)
  b2=Line(r[1].get_corner(DL),r[1].get_corner(DR),color=BLUE,stroke_width=5)
  h2=Line(r[1].get_corner(DL),r[1].get_corner(UL),color=ORANGE,stroke_width=5)
  n3=eq('2',-.75,34,BLUE,x=1.7);n4=eq(r'|-1|=1',1.6,30,ORANGE,x=1.7)
  self.play(TransformFromCopy(t[1],n3),TransformFromCopy(t[1],n4),run_time=1.4)
  self.play(Create(b2),Create(h2),run_time=1);self.play(DrawBorderThenFill(r[1]),run_time=1.5)
  nums=VGroup(eq('2',1,45,TEAL,x=-1.7),eq('2',.325,45,x=1.7));self.show(nums,eq(r'|1||2|=2\qquad |2||-1|=2',-2.3,36))
  self.to(39);self.play(r[1].animate.set_color(RED),Transform(nums,area_nums()),run_time=1.4)
  self.show(txt('부호 있는 넓이',-3.7,31))
  self.to(42.7);self.play(*[FadeOut(o) for o in [t,b1,h1,b2,h2,n1,n2,n3,n4]],run_time=.7)
class Shot04(InnerScene):
 shot=3
 def s04(self):
  r=originals();nums=area_nums();self.add(r,nums)
  self.show(txt('부호 있는 넓이',-3.7,31),run_time=.4)
  clone=r[1].copy();self.add(clone);self.play(Rotate(clone,PI/2),run_time=1.4)
  self.play(clone.animate.move_to(r[0]),run_time=1.6)
  self.to(48)
  self.play(clone.animate.set_fill(opacity=0),r[0].animate.set_fill(opacity=.05),run_time=1.2)
  self.show(eq(r'(+2)+(-2)=0',-2.1,48,TEAL),run_time=.6)
  self.play(FadeOut(clone),r[0].animate.set_fill(opacity=.28),run_time=.6)
class Shot05(InnerScene):
 shot=4
 def s05(self):
  r=originals();nums=area_nums();self.add(r,nums)
  self.show(eq(r'(+2)+(-2)=0',-2.1,48,TEAL),run_time=.3)
  t=ValueTracker(0);r[1].add_updater(lambda m:m.become(box(1.35*(2-t.get_value()),1.35*2/(2-t.get_value()),1.7,-.35+1.35/(2-t.get_value()),RED)))
  self.show(txt('각 직사각형의 넓이는 일정',3.9,30),eq(r'w\cdot h=2',-3.5,38,PURPLE))
  self.play(t.animate.set_value(1),nums[1].animate.move_to([1.7,1,0]),run_time=4,rate_func=smooth);r[1].clear_updaters()
  self.to(59);a,rr,nn=step_stage()
  other=[m for m in self.mobjects if m not in [self.header,self.caption,self.panel,r,nums]]
  self.play(Transform(r,rr),Transform(nums,nn),*[FadeOut(o) for o in other],Create(a),run_time=2)
  self.to(61);self.show(labels(a,False),eq(r'(+2)\cdot1+(-2)\cdot1=0',-3.5,40))
  self.to(65.5)
  top,b,curves=product_stage();target=signed_bars(b,2,H)
  self.play(Transform(a,b),Transform(r,target),FadeOut(nums),run_time=1.5)
class Shot06(InnerScene):
 shot=5
 def s06(self):
  top,b,curves=product_stage();rr=signed_bars(b,2,H);self.add(b,rr,labels(b,False),eq(r'(+2)\cdot1+(-2)\cdot1=0',-3.5,40))
  self.to(69);self.play(Create(top),Create(curves),run_time=2)
  self.show(eq(r'f(x)=x+\frac12',4.35,31,BLUE,x=-1.9,width=3.4),eq(r'g(x)=\frac72-3x',4.35,31,ORANGE,x=1.9,width=3.4),run_time=.5)
  ds=VGroup(*[Dot(top.c2p(x,fn(x)),color=c,radius=.065) for x in [.5,1.5] for fn,c in [(F,BLUE),(G,ORANGE)]])
  guides=VGroup(*[DashedLine(top.c2p(x,4),b.c2p(x,-5),color=PURPLE,stroke_width=1,stroke_opacity=.45) for x in [.5,1.5]])
  self.show(ds,guides,run_time=.6);self.to(77)
  self.play(FadeOut(ds),FadeOut(guides),run_time=.3)
  t=ValueTracker(.001)
  scan=always_redraw(lambda:VGroup(DashedLine(top.c2p(t.get_value(),4),b.c2p(t.get_value(),-6),color=PURPLE,stroke_width=1),Dot(top.c2p(t.get_value(),F(t.get_value())),color=BLUE),Dot(top.c2p(t.get_value(),G(t.get_value())),color=ORANGE),Dot(b.c2p(t.get_value(),H(t.get_value())),color=TEAL if H(t.get_value())>=0 else RED)))
  trail=always_redraw(lambda:curve(b,H,end=t.get_value()));self.add(trail,scan)
  self.play(t.animate.set_value(2),run_time=4.5,rate_func=linear);trail.clear_updaters();scan.clear_updaters();self.remove(scan)
class Shot07(InnerScene):
 shot=6
 def s07(self):
  top,b,curves=product_stage();rr=signed_bars(b,2,H);line=curve(b,H)
  old_labels=labels(b,False);self.add(top,curves,b,rr,line,old_labels)
  a=ax(.7,2.5,2,6);target=signed_bars(a,2,H)
  self.play(FadeOut(top),FadeOut(curves),FadeOut(old_labels),Transform(b,a),Transform(rr,target),Transform(line,curve(a,H)),run_time=1.1)
  self.show(eq(r'h(x)=f(x)g(x)',4.4,39),run_time=.4)
  rr=split_rectangles(self,rr,a,4,H,1.2)
  dx=eq(r'\Delta x=\frac{2}{n}',3.4,36,PURPLE);self.show(dx)
  self.to(89)
  focus=rr[1].copy();self.add(focus)
  self.play(focus.animate.scale(2).move_to([0,.6,0]),rr.animate.set_opacity(.12),line.animate.set_opacity(.18),run_time=.7)
  brace=Brace(focus,DOWN,color=PURPLE);height=Brace(focus,LEFT,color=MUTED)
  desc=eq(r'f(x_i)g(x_i)\,\Delta x',-3.8,40,TEAL)
  width_label=eq(r'\Delta x',brace.get_bottom()[1]-.4,34,PURPLE)
  self.show(brace,height,width_label,desc,run_time=.5)
  self.to(93);self.play(FadeOut(focus),FadeOut(brace),FadeOut(height),FadeOut(width_label),rr.animate.set_stroke(opacity=1).set_fill(opacity=.32),line.animate.set_stroke(opacity=1).set_fill(opacity=0),run_time=.6)
  self.to(94)
  for n in [8,16,32,64]:rr=split_rectangles(self,rr,a,n,H,.8)
  self.play(rr.animate.set_stroke(opacity=.18),Transform(desc,eq(r'\lim_{n\to\infty}\sum_i f(x_i)g(x_i)\Delta x',-3.8,37,TEAL)),run_time=.6)
  self.show(eq(r'\int_0^2 f(x)g(x)\,dx=-\frac12',-2.3,35),run_time=.5)
class Shot08(InnerScene):
 shot=7
 def s08(self):
  a=ax(.7,2.5,2,6);rr=signed_bars(a,64,H);line=curve(a,H)
  old_title=eq(r'h(x)=f(x)g(x)',4.4,39);old_integral=eq(r'\int_0^2 f(x)g(x)\,dx=-\frac12',-2.3,35)
  self.add(a,rr,line,old_title,old_integral)
  self.play(VGroup(a,rr,line).animate.scale(.65).move_to([0,-1.9,0]),FadeOut(old_title),old_integral.animate.move_to([0,-4,0]),run_time=1)
  aa=ax(2.65,1.25,2,3);bb=signed_bars(aa,2,lambda x:2 if x<1 else -2)
  self.show(aa,bb,eq(r'\sum_i u_i v_i',4.4,41),run_time=.8)
  mapping=eq(r'u_i\,v_i\quad\longrightarrow\quad f(x_i)g(x_i)\Delta x',.4,38)
  self.show(mapping)
  self.play(Indicate(bb,color=TEAL),Indicate(rr,color=TEAL),run_time=1.2)
  self.to(110)
  for m in list(self.mobjects):
   if m not in [self.header,self.caption,self.panel]:
    m.generate_target();m.target.set_opacity(.15)
    for original,target in zip(m.get_family(),m.target.get_family()):
     if isinstance(original,VMobject):target.set_fill(opacity=float(original.get_fill_opacity())*.15,family=False)
  body=[m for m in self.mobjects if m not in [self.header,self.caption,self.panel]]
  definition=eq(r'\langle f,g\rangle=\int_a^b f(x)g(x)\,dx',.5,46,TEAL)
  self.play(*[MoveToTarget(m) for m in body],TransformFromCopy(mapping,definition),run_time=1.6)
  self.show(SurroundingRectangle(definition,color=TEAL,buff=.25),txt('실수 연속함수  f, g ∈ C[a,b]',-1.3,26,MUTED))
class Shot09(InnerScene):
 shot=8
 def s09(self):
  definition=eq(r'\langle f,g\rangle=\int_a^b f(x)g(x)\,dx',.5,46,TEAL);self.add(definition)
  top=ax(2.6,1,TAU);b=ax(-.8,1.45,TAU);w=waves(top)
  self.play(definition.animate.scale(.72).move_to([0,-3.8,0]),FadeIn(top,shift=DOWN),FadeIn(w,shift=DOWN),run_time=1.8)
  self.show(eq(r'\sin x',4.2,32,BLUE,x=-2),eq(r'\cos x',4.2,32,ORANGE,x=2),labels(b),eq(r'\sin x\perp\cos x\;?',.9,32))
  self.to(121);self.show(b,run_time=.3)
  t=ValueTracker(.001);trail=always_redraw(lambda:curve(b,S,TEAL,end=t.get_value()))
  scan=always_redraw(lambda:VGroup(DashedLine(top.c2p(t.get_value(),1.15),b.c2p(t.get_value(),-1),color=PURPLE,stroke_width=1),Dot(top.c2p(t.get_value(),np.sin(t.get_value())),color=BLUE),Dot(top.c2p(t.get_value(),np.cos(t.get_value())),color=ORANGE),Dot(b.c2p(t.get_value(),S(t.get_value())),color=TEAL if S(t.get_value())>=0 else RED)))
  self.add(trail,scan);self.play(t.animate.set_value(TAU),run_time=5.4,rate_func=linear);scan.clear_updaters();trail.clear_updaters();self.remove(scan)
  self.to(127);rr=signed_bars(b,16,S);self.show(rr,run_time=.5)
  rr=split_rectangles(self,rr,b,32,S,.7);rr=split_rectangles(self,rr,b,64,S,.7)
  areas=fill_areas(b,S,[0,PI/2,PI,3*PI/2,TAU])
  self.play(ReplacementTransform(rr,areas),run_time=.8)
  nums=VGroup(*[eq(r'+\frac12' if i%2==0 else r'-\frac12',b.c2p(0,0)[1]+(.35 if i%2==0 else -.35),26,TEAL if i%2==0 else RED,x=b.c2p((i+.5)*PI/2,0)[0]) for i in range(4)])
  self.show(nums,run_time=.5)
  self.play(Transform(definition,eq(r'\int_0^{2\pi}\sin x\cos x\,dx=0',-3.8,41,TEAL)),run_time=.7)
class Shot10(InnerScene):
 shot=9
 def s10(self):
  a=ax(.2,1.6,TAU);areas=fill_areas(a,S,[0,PI/2,PI,3*PI/2,TAU]);line=curve(a,S)
  self.add(a,areas,line,eq(r'\int_0^{2\pi}\sin x\cos x\,dx=0',-3.8,41,TEAL))
  self.play(VGroup(a,areas,line).animate.scale(.85).move_to([0,-1.8,0]),run_time=1)
  aa=ax(2.8,1.2,2,3);rr=signed_bars(aa,2,lambda x:2 if x<1 else -2)
  self.show(aa,rr,eq(r'\langle u,v\rangle=2-2=0',4.4,36),run_time=.7)
  self.to(140)
  self.play(VGroup(aa,rr,a,areas).animate.set_opacity(.2),line.animate.set_stroke(opacity=.2),run_time=.7)
  self.show(eq(r'\langle u,v\rangle=0\iff u\perp v',2.2,41,TEAL),eq(r'\langle f,g\rangle=0\iff f\perp g',-.5,41,TEAL))
  self.show(txt('같은 내적 0의 조건',-2.6,30))
class Shot11(InnerScene):
 shot=10
 def s11(self):
  e=eq(r'\langle f,g\rangle=0\iff f\perp g',-.5,41,TEAL);self.add(e)
  a=ax(2.6,1.15);w=waves(a);self.show(a,w)
  o=np.array([-1.9,-1.2,0]);ar=VGroup(Arrow(o,[1.7,-1.2,0],color=BLUE,buff=0),Arrow(o,[-1.9,1.3,0],color=ORANGE,buff=0))
  mark=VMobject(color=INK).set_points_as_corners([[-1.9,-.8,0],[-1.5,-.8,0],[-1.5,-1.2,0]])
  self.play(e.animate.move_to([0,-3.7,0]),TransformFromCopy(w,ar),Create(mark),run_time=1.6)
  self.show(eq(r'\sin x',-1.7,31,BLUE,x=1.7),eq(r'\cos x',1.5,31,ORANGE,x=-1.9),txt('함수 공간에서의 개념도',-2.6,25,MUTED))
  self.to(155)
  body=[m for m in self.mobjects if m not in [self.header,self.caption,self.panel]]
  b=ax(2.8,1.05);c=ax(-.3,.8);d=ax(-2.5,.8)
  combo=curve(b,lambda x:np.sin(x)+.5*np.cos(2*x))
  self.play(*[FadeOut(m) for m in body],FadeIn(b),Create(combo),run_time=1)
  self.show(eq(r'F(x)=\sin x+\frac12\cos2x',4.4,36),c,d,run_time=.4)
  self.play(TransformFromCopy(combo,curve(c,np.sin,BLUE)),TransformFromCopy(combo,curve(d,lambda x:.5*np.cos(2*x),ORANGE)),run_time=2)
  self.show(eq(r'\sin x',.8,31,BLUE,x=-2.4),eq(r'\frac12\cos2x',-1.5,31,ORANGE,x=-2.4),eq(r'F(x)=1\cdot\sin x+\frac12\cdot\cos2x',-4,35))
