"""177-second geometric Bessel correction short; 13 replaceable scenes."""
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

class VarianceScene(Scene):
 shot=0
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.caption_index=-1;self.records=[];self.bounds=[]
  self.header=VGroup(txt('STATISTICS  /  GEOMETRY',7.15,17,MUTED),Line([-3.7,6.7,0],[3.7,6.7,0],color=MUTED,stroke_width=1,stroke_opacity=.3),txt(self.info['title'],5.85,34))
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

U=np.ones(3)/np.sqrt(3)
E1=np.array([-1.,1.,0.])/np.sqrt(2)
E2=np.array([-1.,-1.,2.])/np.sqrt(6)

def project(v,y=1.1,scale=.78,phi=.25):
 v=np.asarray(v);h=E1*np.cos(phi)+E2*np.sin(phi);q=-E1*np.sin(phi)+E2*np.cos(phi)
 return np.array([np.dot(v,h)*scale,y+np.dot(v,.8*U+.6*q)*scale,0.])

def surface(y=1.1,scale=.78,phi=.25,size=3.3):
 corners=[a*E1+b*E2 for a,b in [(-size,-size),(size,-size),(size,size),(-size,size)]]
 g=VGroup(Polygon(*[project(v,y,scale,phi) for v in corners],stroke_color=GREEN,stroke_width=1.3,fill_color=GREEN,fill_opacity=.10))
 for t in np.linspace(-size,size,7):
  for a,b in [(t*E1-size*E2,t*E1+size*E2),(t*E2-size*E1,t*E2+size*E1)]:g.add(Line(project(a,y,scale,phi),project(b,y,scale,phi),color=GREEN,stroke_opacity=.2,stroke_width=.7))
 return g

def axes(y=1.1,scale=.78,phi=.25,extent=3):
 g=VGroup()
 for i in range(3):
  v=np.eye(3)[i]*extent;p=project(v,y,scale,phi)
  g.add(Line(project(-v,y,scale,phi),p,color=MUTED,stroke_opacity=.4,stroke_width=1))
  g.add(eq(rf'x_{i+1}',p[1]+.18,24,MUTED,x=p[0],width=.65))
 return g

def mean_axis(y=1.1,scale=.78,phi=.25):
 return DashedLine(project(-U*4,y,scale,phi),project(U*4,y,scale,phi),color=GOLD,stroke_width=1.6)

def points(coords=None,y=1.1,scale=.78,phi=.25,color=BLUE):
 coords=D['cloud'] if coords is None else coords
 return VGroup(*[Dot(project(v,y,scale,phi),radius=.027,color=color,fill_opacity=.7) for v in coords])

def geom(coords=None,y=1.1,scale=.78,phi=.25,plane=True,color=BLUE):
 g=VGroup()
 if plane:g.add(surface(y,scale,phi))
 g.add(axes(y,scale,phi),mean_axis(y,scale,phi))
 if coords is not False:g.add(points(coords,y,scale,phi,color))
 return g

def triangle(y=.3,scale=1):
 o=np.array([-2.2,y-1.,0]);r=o+np.array([3.7*scale,0,0]);v=r+np.array([0,2.8*scale,0])
 return o,r,v

def decomposition(y=.3,scale=1):
 o,r,v=triangle(y,scale)
 g=VGroup(Arrow(o,v,buff=0,color=BLUE,stroke_width=3),Arrow(o,r,buff=0,color=GREEN,stroke_width=3),Arrow(r,v,buff=0,color=GOLD,stroke_width=3))
 g.add(VMobject(color=INK,stroke_width=1.3).set_points_as_corners([r+[-.22,0,0],r+[-.22,.22,0],r+[0,.22,0]]))
 return g

class Shot01(VarianceScene):
 shot=0
 def s01(self):
  self.show(txt('모집단 분산',4.35,28,MUTED),eq(r'\sigma^2=\frac1N\sum_{i=1}^N(x_i-\mu)^2',2.85,48))
  self.show(Line([-3.6,1.3,0],[3.6,1.3,0],color=MUTED,stroke_opacity=.25),txt('모집단 분산의 불편추정량',.55,27,MUTED),eq(r's^2=\frac{1}{n-1}\sum_{i=1}^n(x_i-\bar x)^2',-.85,49,GREEN));self.to(9)
  self.show(txt('왜 하나를 뺄까?',-2.8,39,GOLD),txt('평균을 추정하면서 사라지는 한 방향',-4.15,26,MUTED))

class Shot02(VarianceScene):
 shot=1
 def s02(self):
  line=NumberLine(x_range=[0,7,1],length=7,include_numbers=True,font_size=24).move_to([0,3.4,0]);self.show(line)
  dots=VGroup(*[Dot(line.n2p(v),radius=.07,color=BLUE) for v in [2,4,6]]);labels=VGroup(*[eq(rf'x_{i+1}',4.15,27,BLUE,x=d.get_x()) for i,d in enumerate(dots)]);self.show(dots,labels);self.to(21)
  pair=eq(r'(2,4,6)',1.95,48,BLUE);self.play(TransformFromCopy(dots,pair),run_time=1.4);self.to(26)
  a=axes(y=-1.65,scale=.38,extent=6);v=project([2,4,6],y=-1.65,scale=.38);p=Dot(v,color=BLUE,radius=.075)
  self.show(a,run_time=.4);self.play(TransformFromCopy(pair,p),Create(Arrow(project([0,0,0],y=-1.65,scale=.38),v,buff=0,color=BLUE)),run_time=1.3)
  self.show(txt('세 관측값 → 하나의 3차원 벡터',-4.2,27,MUTED),run_time=.5)

class Shot03(VarianceScene):
 shot=2
 def s03(self):
  self.show(axes(),txt('반복 추출한 표본 벡터',4.35,28,MUTED),run_time=.4)
  p=points(D['cloud'][:1]);self.show(p,run_time=.3)
  for n in [30,480]:self.play(Transform(p,points(D['cloud'][:n])),run_time=1.3)
  self.show(txt('각 점은 세 번의 독립 관측값입니다',-3.9,26,MUTED),run_time=.4)

class Shot04(VarianceScene):
 shot=3
 def s04(self):
  # The concrete example uses its true 3D coordinates, at a smaller display scale.
  kw=dict(y=-.55,scale=.62);self.show(geom(False,**kw))
  x=np.array([2.,4.,6.]);r=x-x.mean();o=project([0,0,0],**kw);v=project(x,**kw);q=project(r,**kw)
  p=Dot(v,radius=.08,color=BLUE);arrow=Arrow(o,v,buff=0,color=BLUE);self.show(p,arrow,eq(r'\bar x=\frac{2+4+6}{3}=4',4.35,42));self.to(41)
  old=Dot(v,radius=.055,color=BLUE,fill_opacity=.25);trail=DashedLine(v,q,color=GOLD,stroke_width=2);self.add(old)
  self.show(trail,eq(r'(2,4,6)-4(1,1,1)=(-2,0,2)',-2.6,37),txt('평균 방향 (1, 1, 1)을 따라 이동',-3.75,27,GOLD))
  self.play(p.animate.move_to(q).set_color(GREEN),Transform(arrow,Arrow(o,q,buff=0,color=GREEN)),run_time=4)
  self.show(eq(r'\mathbf x-\bar x\mathbf1',2.65,40,GREEN,x=-2.3,width=2.8),run_time=.5)

class Shot05(VarianceScene):
 shot=4
 def s05(self):
  self.show(eq(r'(-2)+0+2=0',4.3,43),eq(r'(x_1-\bar x)+(x_2-\bar x)+(x_3-\bar x)=0',2.9,36));self.to(56)
  self.show(eq(r'y_1+y_2+y_3=0',1.65,42,GREEN))
  plane=surface(y=-1.6);self.play(Create(plane),run_time=1.2)
  self.show(axes(y=-1.6,extent=2.5),Dot(project([-2,0,2],y=-1.6),color=GREEN,radius=.07),txt('一つ'.replace('一つ','하나')+'의 선형 제약 → 2차원 평면',-4.25,26,MUTED))

class Shot06(VarianceScene):
 shot=5
 def s06(self):
  t=ValueTracker(0);phi=ValueTracker(.25);x=D['cloud'];r=D['residual']
  # All objects share the same orthographic camera; camera rotates around the mean axis.
  plane=always_redraw(lambda:surface(phi=phi.get_value()));a=always_redraw(lambda:axes(phi=phi.get_value()));normal=always_redraw(lambda:mean_axis(phi=phi.get_value()))
  p=points(x)
  for i,d in enumerate(p):d.add_updater(lambda m,dt,i=i:m.move_to(project((1-t.get_value())*x[i]+t.get_value()*r[i],phi=phi.get_value())).set_color(interpolate_color(ManimColor(BLUE),ManimColor(GREEN),t.get_value())))
  self.add(plane,a,normal,p);self.show(eq(r'\mathbf x(t)=\mathbf x-t\bar x\mathbf1',4.4,40),txt('평균 방향의 성분만 점진적으로 제거',-3.55,27,MUTED))
  self.play(t.animate.set_value(1),run_time=5,rate_func=smooth);self.to(70)
  self.play(phi.animate.set_value(.8),run_time=3)
  self.show(txt('3차원 공간 → 2차원 평면',-4.3,32,GREEN),run_time=.5)
  for d in p:d.clear_updaters()
  for m in [plane,a,normal]:m.clear_updaters()

class Shot07(VarianceScene):
 shot=6
 def s07(self):
  kw=dict(y=1.1,scale=.78,phi=.8);plane=surface(**kw);o=project([0,0,0],**kw);x=np.array([.5,1.5,2.]);r=x-x.mean();v=project(x,**kw);q=project(r,**kw)
  pts=points(D['residual'],**kw,color=GREEN);a=axes(**kw);self.add(plane,mean_axis(**kw),pts,a)
  self.play(FadeOut(pts),FadeOut(a),run_time=.6)
  self.show(Arrow(o,v,buff=0,color=BLUE),Arrow(o,q,buff=0,color=GREEN),DashedLine(v,q,color=GOLD,stroke_width=2),Dot(q,color=GREEN,radius=.07))
  self.show(eq(r'P\mathbf x=\mathbf x-\bar x\mathbf1',4.3,43,GREEN),eq(r'P=I-\frac13\mathbf1\mathbf1^{\mathsf T}',-2.9,43),txt('평균 방향에 수직인 공간으로',-4.15,28,MUTED))

class Shot08(VarianceScene):
 shot=7
 def s08(self):
  self.show(eq(r'\mathbf z=\mathbf x-\mu\mathbf1',4.35,42,BLUE));self.to(87)
  o,r,v=triangle(y=.4);total=Arrow(o,v,buff=0,color=BLUE,stroke_width=4);self.show(total,txt('모집단 평균을 기준으로 한 전체 편차',3.2,26,MUTED));self.to(93)
  dec=decomposition(y=.4);self.play(Transform(total,dec[0]),Create(dec[1]),Create(dec[2]),Create(dec[3]),run_time=1.5)
  self.show(txt('남은 편차',-1.25,28,GREEN,x=-.4),txt('평균 추정\n성분',1.1,24,GOLD,x=2.8,width=1.8),eq(r'\mathbf z=P\mathbf z+(I-P)\mathbf z',-3.35,41),txt('두 성분은 실제 좌표 공간에서 직교합니다',-4.35,24,MUTED))

class Shot09(VarianceScene):
 shot=8
 def s09(self):
  # A Euclidean right triangle with true squares on its three edges.
  o=np.array([-1.8,1.,0]);r=o+[2.8,0,0];v=r+[0,2.1,0]
  triangle=Polygon(o,r,v,fill_opacity=0,stroke_color=INK,stroke_width=2)
  sq_a=Polygon(o,r,r+[0,-2.8,0],o+[0,-2.8,0],color=GREEN,fill_opacity=.12,stroke_width=2)
  sq_b=Polygon(r,v,v+[2.1,0,0],r+[2.1,0,0],color=GOLD,fill_opacity=.12,stroke_width=2)
  # Outside the hypotenuse, perpendicular offset is a 90-degree rotation of v-o.
  h=v-o;off=np.array([-h[1],h[0],0]);sq_c=Polygon(o,v,v+off,o+off,color=BLUE,fill_opacity=.12,stroke_width=2)
  picture=VGroup(triangle,sq_a,sq_b,sq_c).scale(.7).move_to([0,1.65,0])
  labels=VGroup(*[eq(code,square.get_y(),36,color,x=square.get_x(),width=square.width*.65) for code,square,color in [(r'a^2',sq_a,GREEN),(r'b^2',sq_b,GOLD),(r'c^2',sq_c,BLUE)]])
  self.show(picture,labels,eq(r'c^2=a^2+b^2',-1.4,48));self.to(104)
  self.show(eq(r'\|\mathbf x-\mu\mathbf1\|^2',-2.75,39,BLUE),eq(r'=\|\mathbf x-\bar x\mathbf1\|^2+n(\bar x-\mu)^2',-3.8,35))
  self.to(109);self.clear()
  self.show(txt('전체 제곱편차',4.4,27,BLUE),eq(r'\sum_{i=1}^n(x_i-\mu)^2',3.05,48,BLUE))
  self.show(eq(r'=\sum_{i=1}^n(x_i-\bar x)^2',1.1,48,GREEN),eq(r'+\ n(\bar x-\mu)^2',-.55,45,GOLD));self.to(114)
  self.show(decomposition(y=-2.35,scale=.45),txt('제곱 변동의 분해 = 피타고라스 정리',-4.35,27,MUTED))

class Shot10(VarianceScene):
 shot=9
 def s10(self):
  note=txt('공통 평균 μ · 독립 · 동일 분산 σ²',4.4,25,MUTED);self.show(points(D['cloud'][:300]),axes(),note);self.to(126)
  origin=project([0,0,0]);basis=VGroup(*[Arrow(origin,project(b*3),buff=0,color=GOLD,stroke_width=2) for b in [E1,E2,U]])
  self.show(basis,eq(r'\operatorname{Cov}(\mathbf X-\mu\mathbf1)=\sigma^2I',-2.6,37))
  self.show(eq(r'\mathbb E[(\mathbf v^{\mathsf T}(\mathbf X-\mu\mathbf1))^2]=\sigma^2',-3.7,36,GOLD),txt('どの'.replace('どの','어느')+' 단위 방향에서나 같은 제곱 변동의 기댓값',-4.45,23,MUTED));self.to(131)
  self.play(Rotate(basis,angle=.5,about_point=origin),run_time=1.3)
  self.play(FadeOut(note),Transform(basis,eq(r'\mathbb E\|\mathbf X-\mu\mathbf1\|^2=3\sigma^2',4.4,43,GOLD)),run_time=1.3)

class Shot11(VarianceScene):
 shot=10
 def s11(self):
  p=points(D['cloud']);plane=surface();formula=eq(r'3\sigma^2',4.4,48,BLUE);self.show(plane,axes(),mean_axis(),p,formula,txt('제곱 변동의 기댓값',5.0,22,MUTED))
  self.play(Transform(p,points(D['residual'],color=GREEN)),run_time=2.5)
  self.play(Transform(formula,eq(r'3\sigma^2-\sigma^2=2\sigma^2',4.4,46,GREEN)),run_time=.8);self.to(145)
  self.show(eq(r'\mathbb E\!\left[\frac{\sum_{i=1}^3(X_i-\bar X)^2}{2}\right]=\sigma^2',-3.4,45,GREEN),txt('3이 아닌 2로 나누는 이유',-4.35,29,GOLD))

class Shot12(VarianceScene):
 shot=11
 def s12(self):
  self.show(eq(r'n=2:\quad\mathbb R^2\longrightarrow\{y_1+y_2=0\}',4.4,35))
  a=VGroup(Line([-2.2,2.3,0],[2.2,2.3,0],color=MUTED,stroke_opacity=.4),Line([0,.45,0],[0,4.15,0],color=MUTED,stroke_opacity=.4));self.show(a)
  x=D['cloud'][:100,:2];p=VGroup(*[Dot([v[0]*.5,2.3+v[1]*.5,0],radius=.03,color=BLUE) for v in x]);self.show(p)
  r=x-x.mean(axis=1,keepdims=True);target=VGroup(*[Dot([v[0]*.5,2.3+v[1]*.5,0],radius=.03,color=GREEN) for v in r]);self.play(Transform(p,target),run_time=1.4);self.to(154)
  self.show(eq(r'n\ \text{coordinates}\ -\ 1\ \text{constraint}',-.55,34),eq(r'\dim\{\mathbf y:\mathbf1^{\mathsf T}\mathbf y=0\}=n-1',-2,43,GREEN));self.to(162)
  self.show(txt('自由度'.replace('自由度','자유도')+' = 자유롭게 정할 수 있는 좌표의 수',-3.35,28,GOLD),txt('잔차 좌표들은 합이 0이라는 제약으로 연결됩니다',-4.4,23,MUTED))

class Shot13(VarianceScene):
 shot=12
 def s13(self):
  self.show(surface(y=2.35,scale=.58),mean_axis(y=2.35,scale=.58),points(D['residual'][:300],y=2.35,scale=.58,color=GREEN))
  self.show(eq(r'\mathbb E\!\left[\sum_{i=1}^n(X_i-\bar X)^2\right]=(n-1)\sigma^2',-.35,41),eq(r's^2=\frac{1}{n-1}\sum_{i=1}^n(x_i-\bar x)^2',-2.2,49,GREEN),txt('평균을 추정하면 한 방향이 사라집니다',-4.05,30,GOLD))
