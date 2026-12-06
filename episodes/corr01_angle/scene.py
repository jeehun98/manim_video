"""163-second Pearson correlation and vector angles short."""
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
D=np.load(HERE/'experiments.npz')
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
# Mathematical plotting helpers are defined below.

class CorrelationScene(Scene):
 shot=0
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.caption_index=-1;self.records=[];self.bounds=[]
  self.header=VGroup(txt('CORRELATION  /  GEOMETRY',7.15,17,MUTED),Line([-3.7,6.7,0],[3.7,6.7,0],color=MUTED,stroke_width=1,stroke_opacity=.3),txt(self.info['title'],5.85,34))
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
  if frames:self.wait(frames/30,frozen_frame=False)
 def clear(self):
  objs=[m for m in self.mobjects if m not in [self.header,self.panel,self.caption]]
  if objs:self.play(*[FadeOut(o) for o in objs],run_time=.4)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.audit();self.caption.clear_updaters()
  p=Path(os.environ.get('QCS_AUDIT_DIR',str(HERE/'audit')));p.mkdir(exist_ok=True,parents=True)
  # Deduplicate frame-wise bounds records.
  records=list({json.dumps(r,sort_keys=True):r for r in self.records}.values())
  (p/f'{self.shot+1:02}.json').write_text(json.dumps(dict(captions=records,body=self.bounds),indent=2),encoding='utf-8')

X=D['x'];Y=D['y'];XC=D['xc'];YC=D['yc'];U=np.ones(3)/np.sqrt(3);E=D['e'];F=D['f']
FORM=r'r=\frac{\sum_i(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum_i(x_i-\bar x)^2}\sqrt{\sum_i(y_i-\bar y)^2}}'
def projected(v,y=.2,scale=.6):
 return np.array([np.dot(v,E)*scale,y+np.dot(v,.8*U+.6*F)*scale,0.])
def plane3(y=.2,scale=.6,size=3.5):
 vs=[a*E+b*F for a,b in [(-size,-size),(size,-size),(size,size),(-size,size)]]
 g=VGroup(Polygon(*[projected(v,y,scale) for v in vs],stroke_color=MUTED,stroke_width=1.2,fill_color=GREEN,fill_opacity=.08))
 for t in np.linspace(-size,size,7):
  for a,b in [(t*E-size*F,t*E+size*F),(t*F-size*E,t*F+size*E)]:g.add(Line(projected(a,y,scale),projected(b,y,scale),color=MUTED,stroke_opacity=.17,stroke_width=.7))
 return g

def axes3(y=.2,scale=.6):
 g=VGroup()
 for i in range(3):
  a=np.eye(3)[i]*4;p=projected(a,y,scale)
  g.add(Line(projected(-a,y,scale),p,color=MUTED,stroke_opacity=.35,stroke_width=1),eq(rf'P_{i+1}',p[1]+.2,23,MUTED,x=p[0],width=.6))
 return g

def ytheta(t):return 4+np.sqrt(2)*(np.cos(t)*E+np.sin(t)*F)
def chart_point(x,y,cy=2.65,w=6.5,h=2.8):return np.array([(x-4)*w/8,cy+(y-4)*h/8,0.])
def chart_axes(cy=2.65,w=6.5,h=2.8,labels=True):
 g=VGroup(Line(chart_point(0,0,cy,w,h),chart_point(8,0,cy,w,h),color=MUTED,stroke_width=1),Line(chart_point(0,0,cy,w,h),chart_point(0,8,cy,w,h),color=MUTED,stroke_width=1))
 if labels:
  for v in [0,2,4,6,8]:
   p=chart_point(v,0,cy,w,h);q=chart_point(0,v,cy,w,h)
   g.add(txt(str(v),p[1]-.25,20,MUTED,x=p[0],width=.5),txt(str(v),q[1],20,MUTED,x=q[0]-.25,width=.5))
 return g

def scatter(yvals=Y,cy=2.65,w=6.5,h=2.8):
 g=VGroup()
 for i,(x,y) in enumerate(zip(X,yvals)):
  p=chart_point(x,y,cy,w,h);g.add(Dot(p,radius=.07,color=INK),txt(f'P{i+1}',p[1]+.3,22,MUTED,x=p[0],width=.65))
 return g

def angle_vectors(t=PI/3,oy=-2.15,ox=-.6,labels=True,unit=False):
 o=np.array([ox,oy,0]);lx=2.9;ly=lx if unit else 1.45
 g=VGroup(Arrow(o,o+[lx,0,0],buff=0,color=BLUE,stroke_width=3),Arrow(o,o+[ly*np.cos(t),ly*np.sin(t),0],buff=0,color=GREEN,stroke_width=3))
 if t>1e-5:g.add(Arc(radius=.58,start_angle=0,angle=t,arc_center=o,color=GOLD,stroke_width=2))
 if labels:g.add(eq(r'\mathbf x_c',oy-.4,27,BLUE,x=ox+lx,width=.8),eq(r'\mathbf y_c',oy+ly*np.sin(t)+.3,27,GREEN,x=ox+ly*np.cos(t),width=.8))
 return g

def scores(y=3.7):
 return VGroup(txt('사람       시험 A       시험 B',y+.55,27,MUTED),*[txt(f'{i+1}             {int(x)}               {int(z)}',y-i*.57,30,INK) for i,(x,z) in enumerate(zip(X,Y))])

def bar_panel(valuesx,valuesy,base=1,scale=.36):
 g=VGroup(Line([-3.2,base,0],[3.2,base,0],color=MUTED,stroke_width=1))
 for i,(a,b) in enumerate(zip(valuesx,valuesy)):
  for dx,v,c in [(-.2,a,BLUE),(.2,b,GREEN)]:
   h=max(.005,abs(v)*scale);g.add(Rectangle(width=.33,height=h,stroke_width=0,fill_color=c,fill_opacity=.8).move_to([(i-1)*2+dx,base+np.sign(v)*h/2,0]))
 return g

class Shot01(CorrelationScene):
 shot=0
 def s01(self):
  data=[D['intro_pos'],D['intro_zero'],D['intro_neg']]
  for j,(vals,label,c) in enumerate(zip(data,['r > 0','r = 0','r < 0'],[BLUE,MUTED,GREEN])):
   x0=(j-1)*2.5;g=VGroup(Line([x0-1.05,1.7,0],[x0+1.05,1.7,0],color=MUTED,stroke_opacity=.4),Line([x0-1.05,1.7,0],[x0-1.05,4.15,0],color=MUTED,stroke_opacity=.4))
   g.add(*[Dot([x0+v*.44,2.9+z*.43,0],radius=.035,color=c) for v,z in zip(D['intro_x'],vals)])
   self.show(g,txt(label,1.1,28,c,x=x0,width=2.2),run_time=.5)
  self.to(5);self.show(eq(r'-1\le r\le1',-.5,46,GOLD));self.to(13)
  self.show(angle_vectors(PI/3,oy=-3.2,ox=-1.2),txt('상관계수와 각도는 어떻게 연결될까?',-4.35,28,GOLD))

class Shot02(CorrelationScene):
 shot=1
 def s02(self):
  self.show(scores(),run_time=.6);self.to(22)
  self.show(chart_axes(cy=-1.25,w=5.6,h=3.7),txt('시험 A',-3.6,24,BLUE,x=2.6,width=1.3),txt('시험 B',1.05,24,GREEN,x=-2.55,width=1.5))
  p=scatter(cy=-1.25,w=5.6,h=3.7);self.play(LaggedStart(*[FadeIn(m) for m in p],lag_ratio=.1),run_time=1.4);self.to(28)
  self.show(txt('각 점은 한 사람의 두 시험 점수',-4.4,26,MUTED))

class Shot03(CorrelationScene):
 shot=2
 def s03(self):
  table=scores(y=3.8);self.show(table)
  matrix=eq(r'D=\begin{pmatrix}2&3\\4&5\\6&4\end{pmatrix}',1.1,44);self.play(TransformFromCopy(table,matrix),run_time=1.2)
  a=eq(r'\mathbf x=(2,4,6)^{\mathsf T}',-.55,37,BLUE,x=-1.8,width=3.4);b=eq(r'\mathbf y=(3,5,4)^{\mathsf T}',-.55,37,GREEN,x=1.8,width=3.4);self.play(TransformFromCopy(matrix,a),TransformFromCopy(matrix,b),run_time=1.2);self.to(40)
  kw=dict(y=-3.45,scale=.32);o=projected(np.zeros(3),**kw)
  self.show(axes3(**kw),run_time=.3);self.play(Create(Arrow(o,projected(X,**kw),buff=0,color=BLUE)),Create(Arrow(o,projected(Y,**kw),buff=0,color=GREEN)),run_time=1.5)
  self.show(txt('세 좌표축 = 세 사람의 관측값',-4.4,25,MUTED),run_time=.5)

class Shot04(CorrelationScene):
 shot=3
 def s04(self):
  kw=dict(y=-.4,scale=.63);o=projected(np.zeros(3),**kw);a=Arrow(o,projected(X,**kw),buff=0,color=BLUE);b=Arrow(o,projected(Y,**kw),buff=0,color=GREEN)
  self.show(plane3(**kw),axes3(**kw),a,b,eq(r'\bar x=\bar y=4',4.4,42,GOLD));self.to(52)
  paths=VGroup(DashedLine(projected(X,**kw),projected(XC,**kw),color=GOLD,stroke_width=1.5),DashedLine(projected(Y,**kw),projected(YC,**kw),color=GOLD,stroke_width=1.5));self.show(paths,run_time=.5)
  self.play(Transform(a,Arrow(o,projected(XC,**kw),buff=0,color=BLUE)),Transform(b,Arrow(o,projected(YC,**kw),buff=0,color=GREEN)),run_time=2.2)
  self.play(FadeOut(paths),run_time=.3)
  self.show(eq(r'\mathbf x_c=(-2,0,2)',-2.75,36,BLUE),eq(r'\mathbf y_c=(-1,1,0)',-3.55,36,GREEN));self.to(57)
  self.show(eq(r'\sum_i(x_c)_i=\sum_i(y_c)_i=0',2.8,36),txt('同一'.replace('同一','동일')+'한 평균 0 평면 위의 두 벡터',-4.4,26,MUTED))

class Shot05(CorrelationScene):
 shot=4
 def s05(self):
  self.show(txt('원래 시험 점수 · 평균 4',4.45,27,MUTED),bar_panel(X,Y,base=1.25,scale=.4))
  lower=bar_panel(XC,YC,base=-1.8,scale=.55);self.show(txt('평균을 제거한 점수',.4,27,MUTED),lower,eq(r'\mathbf x_c=(-2,0,2)\quad\mathbf y_c=(-1,1,0)',-4.1,31));self.play(Circumscribe(lower,color=GOLD),run_time=1.1)

class Shot06(CorrelationScene):
 shot=5
 def s06(self):
  self.show(eq(FORM,3.8,44));self.to(72)
  terms=VGroup()
  for i,(a,b) in enumerate(zip(XC,YC)):
   x=(i-1)*2.5
   terms.add(eq(str(int(a)),1.35,41,BLUE,x=x),eq(r'\times',.5,30,MUTED,x=x),eq(str(int(b)),-.35,41,GREEN,x=x))
  self.show(terms);self.to(77)
  self.show(eq(r'(-2)(-1)+0(1)+2(0)=2',-1.6,40,GOLD),eq(r'\sum_i(x_i-\bar x)(y_i-\bar y)=\mathbf x_c\cdot\mathbf y_c',-3,39),txt('대응하는 좌표의 곱을 더하는 연산',-4.35,26,MUTED))

class Shot07(CorrelationScene):
 shot=6
 def s07(self):
  self.show(eq(r'\|\mathbf x_c\|=\sqrt{(-2)^2+0^2+2^2}=\sqrt8',3.5,41,BLUE),eq(r'\|\mathbf y_c\|=\sqrt{(-1)^2+1^2+0^2}=\sqrt2',1.7,41,GREEN));self.to(87)
  self.show(eq(r'r=\frac{\mathbf x_c\cdot\mathbf y_c}{\|\mathbf x_c\|\,\|\mathbf y_c\|}',-.7,55),eq(r'=\frac2{\sqrt8\sqrt2}=0.5',-2.75,49,GOLD),txt('두 중심 벡터의 길이가 0보다 클 때',-4.35,24,MUTED))

class Shot08(CorrelationScene):
 shot=7
 def s08(self):
  self.show(angle_vectors(PI/3,oy=1,ox=-1.65),eq(r'60^\circ',1.3,30,GOLD,x=-.55,width=1.2),txt('평균 0 평면의 정규직교 좌표로 표현',4.4,24,MUTED))
  self.show(eq(r'\mathbf x_c\cdot\mathbf y_c=\|\mathbf x_c\|\,\|\mathbf y_c\|\cos\theta',-1.2,40),eq(r'r=\frac{\mathbf x_c\cdot\mathbf y_c}{\|\mathbf x_c\|\,\|\mathbf y_c\|}=\cos\theta',-3.1,51,GOLD),txt('예시: r = 0.5 = cos 60°',-4.35,27,MUTED))

class Shot09(CorrelationScene):
 shot=8
 def s09(self):
  theta=ValueTracker(PI/3)
  ax=chart_axes(cy=2.9,w=6.2,h=2.6);self.add(ax)
  pts=always_redraw(lambda:scatter(ytheta(theta.get_value()),cy=2.9,w=6.2,h=2.6))
  reg=always_redraw(lambda:DashedLine(chart_point(1,4+.5*np.cos(theta.get_value())*(1-4),2.9,6.2,2.6),chart_point(7,4+.5*np.cos(theta.get_value())*(7-4),2.9,6.2,2.6),color=GOLD,stroke_width=1.3))
  vecs=always_redraw(lambda:angle_vectors(theta.get_value(),oy=-2.05,ox=-.6))
  number=DecimalNumber(.5,num_decimal_places=3,font_size=35,color=GOLD).move_to([1.9,-4.05,0]);number.add_updater(lambda m:m.set_value(np.cos(theta.get_value())))
  degrees=DecimalNumber(60,num_decimal_places=0,font_size=32,color=GOLD).move_to([-1.9,-4.05,0]);degrees.add_updater(lambda m:m.set_value(theta.get_value()*180/PI))
  self.add(pts,reg,vecs,number,degrees);self.show(txt('同じ'.replace('同じ','같은')+' 좌표값에서 산점도와 벡터를 동시에 계산',4.65,23,MUTED),txt('각도 θ',-3.45,23,MUTED,x=-1.9),txt('상관계수 r',-3.45,23,MUTED,x=1.9));self.to(106)
  self.play(theta.animate.set_value(0),run_time=1.2);self.to(108)
  self.play(theta.animate.set_value(PI),run_time=2);self.to(112)
  self.play(theta.animate.set_value(PI/2),run_time=1.2)
  for m in [pts,reg,vecs,number,degrees]:m.clear_updaters()

class Shot10(CorrelationScene):
 shot=9
 def s10(self):
  o=np.array([-2.8,-1.4,0]);w=5.6;h=2.1
  ax=VGroup(Line(o,o+[w,0,0],color=MUTED),Line(o+[0,-h,0],o+[0,h,0],color=MUTED,stroke_opacity=.4))
  curve=VMobject(color=GOLD,stroke_width=3).set_points_as_corners([o+[t/PI*w,np.cos(t)*h,0] for t in np.linspace(0,PI,151)])
  self.show(ax,curve,eq(r'-1\le\cos\theta\le1',4.35,44,GOLD),*[txt(str(v),-1.4+v*2.1,22,MUTED,x=-3.2,width=.5) for v in [1,0,-1]])
  for t in [0,90,180]:self.show(txt(f'{t}°',-4.05,23,MUTED,x=-2.8+t/180*w,width=.8),run_time=.2)
  t=ValueTracker(0);dot=always_redraw(lambda:Dot(o+[t.get_value()/PI*w,np.cos(t.get_value())*h,0],color=GREEN,radius=.07));self.add(dot)
  self.show(txt('각도 θ',3.3,24,MUTED,x=-1.8),txt('상관계수 r',3.3,24,MUTED,x=1.8))
  deg=DecimalNumber(0,num_decimal_places=0,font_size=36,color=GOLD).move_to([-1.8,2.5,0]);deg.add_updater(lambda m:m.set_value(t.get_value()*180/PI))
  number=DecimalNumber(1,num_decimal_places=2,font_size=36,color=GREEN).move_to([1.8,2.5,0]);number.add_updater(lambda m:m.set_value(np.cos(t.get_value())))
  self.add(number,deg);self.play(t.animate.set_value(PI),run_time=4,rate_func=linear)
  dot.clear_updaters();number.clear_updaters();deg.clear_updaters()

class Shot11(CorrelationScene):
 shot=10
 def s11(self):
  self.show(txt('상관계수가 놓칠 수 있는 관계',4.4,30,MUTED));self.to(128)
  ax=Axes(x_range=[-2.5,2.5,1],y_range=[0,5,1],x_length=6.4,y_length=4.2,tips=False,axis_config={'stroke_color':MUTED,'stroke_opacity':.5}).move_to([0,.2,0])
  parab=ax.plot(lambda x:x*x,x_range=[-2,2],color=GREEN,stroke_width=3);pts=VGroup(*[Dot(ax.c2p(x,y),color=INK,radius=.07) for x,y in zip(D['q'],D['z'])]);self.show(ax);self.play(Create(parab),FadeIn(pts),run_time=1.5);self.to(133)
  self.show(eq(r'y=x^2',3.2,47,GREEN),txt('観測'.replace('観測','관측')+'값 5개: x = −2, −1, 0, 1, 2',-3.5,25,MUTED),txt('명확한 함수 관계가 존재합니다',-4.35,28,INK))

class Shot12(CorrelationScene):
 shot=11
 def s12(self):
  self.show(eq(r'\mathbf x_c=(-2,-1,0,1,2)',4.4,36,BLUE),eq(r'\mathbf y_c=(2,-1,-2,-1,2)',3.3,36,GREEN))
  terms=VGroup(*[eq(s,1.8,42,GOLD,x=(i-2)*1.4,width=1.2) for i,s in enumerate(['-4','+1','0','-1','+4'])]);self.show(terms)
  self.play(Indicate(VGroup(terms[0],terms[4]),color=BLUE),Indicate(VGroup(terms[1],terms[3]),color=GREEN),run_time=1)
  self.show(eq(r'\mathbf x_c\cdot\mathbf y_c=-4+1+0-1+4=0',.45,38));self.to(144)
  self.show(angle_vectors(PI/2,oy=-2.2,ox=-1.3,unit=True).scale(.68,about_point=[-1.3,-2.2,0]),txt('단위벡터의 방향',-1.2,23,MUTED,x=1.8,width=2.5),eq(r'90^\circ',-1.2,32,GOLD,x=-.6),txt('5次元'.replace('5次元','5차원')+'의 두 벡터가 만드는 평면에서 표현',-3.4,23,MUTED),txt('상관계수 0 ≠ 관계가 없음',-4.35,32,GOLD))

class Shot13(CorrelationScene):
 shot=12
 def s13(self):
  self.show(chart_axes(cy=2.4,w=5.8,h=2.6),scatter(cy=2.4,w=5.8,h=2.6),txt('통계: 두 변수의 선형적인 관계',4.4,27,MUTED))
  self.show(angle_vectors(PI/3,oy=-1.55,ox=-1.3),eq(r'r=\cos\theta',.15,43,GOLD,x=2.1,width=2.8),txt('기하학: 평균을 제거한 벡터의 방향 비교',-3.4,27,MUTED),txt('상관계수는 변동 방향을 비교합니다',-4.35,30,INK))
