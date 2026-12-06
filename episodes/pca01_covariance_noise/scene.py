"""175-second PCA covariance short; 15 replaceable scenes."""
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

class PCAScene(Scene):
 shot=0
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.caption_index=-1;self.records=[];self.bounds=[]
  self.header=VGroup(txt('PCA  /  COVARIANCE & NOISE',7.15,17,MUTED),Line([-3.7,6.7,0],[3.7,6.7,0],color=MUTED,stroke_width=1,stroke_opacity=.3),txt(self.info['title'],5.85,34))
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

PURPLE='#B39AD8'
def heat(a,y=1,w=5,h=None,mode='data',numbers=False):
 a=np.asarray(a);nr,nc=a.shape;h=w*nr/nc if h is None else h;dx=w/nc;dy=h/nr;g=VGroup()
 for i in range(nr):
  for j in range(nc):
   value=float(a[i,j]);c=BLUE if value>=0 else ORANGE
   strength=min(.95,.12+abs(value)*(.38 if mode=='data' else 3))
   if mode=='cov':c=BLUE if i==j else ORANGE;strength=min(.95,.15+abs(value if i==j else value*3)*.5)
   cell=Rectangle(width=dx*.95,height=dy*.95,stroke_width=0,fill_color=interpolate_color(ManimColor(BG),ManimColor(c),strength),fill_opacity=1).move_to([(j-(nc-1)/2)*dx,y+((nr-1)/2-i)*dy,0])
   if numbers:cell=VGroup(cell,txt(f'{value:.2f}' if abs(value)%1 else str(int(value)),cell.get_y(),size=22,x=cell.get_x(),width=dx*.83))
   g.add(cell)
 return g

def cloud(values=None,y=1,scale=.75):
 values=D['cloud'] if values is None else values
 return VGroup(*[Dot([v[0]*scale,y+v[1]*scale,0],radius=.026 if len(values)>100 else .047,color=BLUE,fill_opacity=.7) for v in values])
def plane(y=1):
 return VGroup(Line([-3.5,y,0],[3.5,y,0],color=MUTED,stroke_width=1,stroke_opacity=.45),Line([0,y-3.1,0],[0,y+3.1,0],color=MUTED,stroke_width=1,stroke_opacity=.45))
def direction(theta,y=1,length=2.6,color=GOLD):
 v=np.array([np.cos(theta),np.sin(theta),0]);return Arrow(np.array([0,y,0])-v*length,np.array([0,y,0])+v*length,buff=0,color=color,stroke_width=3)
def pc_angle(name='cloud20'):
 v=D[name+'_vec'][:,-1];return float(np.arctan2(v[1],v[0])%np.pi)
def ellipse(name='cloud20',y=1,color=GOLD):
 e=D[name+'_eig'];v=D[name+'_vec'];theta=np.linspace(0,2*np.pi,121)
 xy=v@np.diag(np.sqrt(e))@np.array([np.cos(theta),np.sin(theta)])*1.5
 return VMobject(color=color,stroke_width=2).set_points_as_corners(np.c_[xy[0],xy[1]+y,np.zeros(len(theta))])
def bell(x=0,y=2.4,w=2.5,h=1.4,color=BLUE):
 return VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_opacity=.5),VMobject(color=color,stroke_width=2.5).set_points_as_corners([[x+v*w/6,y+h*np.exp(-v*v/2),0] for v in np.linspace(-3,3,101)]))

def spectral(vals,y=0,w=6.7,lo=0,hi=4.4,color=GOLD):
 return VGroup(*[Dot([-w/2+(v-lo)/(hi-lo)*w,y+(i%5)*.065,0],radius=.022 if len(vals)>100 else .04,color=color) for i,v in enumerate(vals)])
def axis(y=-2.7,w=6.7,lo=0,hi=4.4,labels=(0,1,2,3,4)):
 g=VGroup(Line([-w/2,y,0],[w/2,y,0],color=MUTED,stroke_width=1))
 for v in labels:g.add(txt(str(v),y-.35,22,MUTED,x=-w/2+(v-lo)/(hi-lo)*w,width=.7))
 return g
def marker(value=1,y=-2.7,top=1.8,w=6.7,hi=4.4,color=MUTED):
 x=-w/2+value/hi*w;return DashedLine([x,y,0],[x,top,0],color=color,stroke_width=1.4)
EDGES=np.linspace(0,4.4,45)
def hist(vals,y=-2.7,w=6.7,h=3.6,ymax=3.0,edges=EDGES,color=BLUE):
 counts,_=np.histogram(vals,edges);dens=counts/(len(vals)*np.diff(edges));g=VGroup()
 for i,d in enumerate(dens):
  bh=max(.003,min(d,ymax)*h/ymax)
  g.add(Rectangle(width=w/(len(edges)-1)*.92,height=bh,stroke_width=0,fill_color=color,fill_opacity=.6).move_to([-w/2+(i+.5)*w/(len(edges)-1),y+bh/2,0]))
 return g

def mp(gamma,y=-2.7,w=6.7,h=3.6,ymax=3.,hi=4.4):
 a=(1-np.sqrt(gamma))**2;b=(1+np.sqrt(gamma))**2
 x=np.linspace(max(a+1e-7,1e-6),b-1e-7,400)
 density=np.sqrt(np.maximum(0,(b-x)*(x-a)))/(2*np.pi*gamma*x)
 return VMobject(color=GREEN,stroke_width=2.7).set_points_as_corners([[-w/2+t/hi*w,y+min(float(f),ymax)*h/ymax,0] for t,f in zip(x,density)])

class Shot01(PCAScene):
 shot=0
 def s01(self):
  pts=cloud(D['cloud'][:20]);ax=plane();self.show(ax,pts,run_time=.8)
  line=direction(0);self.show(line,run_time=.4)
  angle=pc_angle();self.play(Rotate(line,angle=PI,about_point=[0,1,0]),run_time=1.5)
  self.play(Transform(line,direction(angle)),Create(ellipse()),run_time=1)
  self.show(txt('PC₁',3.8,32,GOLD),txt('의미 있는 정보일까?',-3.4,34,GOLD));self.play(pts.animate.set_opacity(.4),run_time=.6)

class Shot02(PCAScene):
 shot=1
 def s02(self):
  self.show(bell(-1.9,2.8),bell(1.9,2.8,color=GREEN),eq(r'X_1\sim N(0,1)',4.6,33,BLUE,x=-1.9,width=3),eq(r'X_2\sim N(0,1)',4.6,33,GREEN,x=1.9,width=3))
  v=D['cloud'][0];nums=VGroup(txt(f'{v[0]:.2f}',2.1,32,BLUE,x=-1.9),txt(f'{v[1]:.2f}',2.1,32,GREEN,x=1.9));self.show(nums)
  pair=txt(f'({v[0]:.2f}, {v[1]:.2f})',1,32,GOLD);self.play(ReplacementTransform(nums,pair),run_time=1.1)
  ax=VGroup(Line([-3.4,-1.6,0],[3.4,-1.6,0],color=MUTED,stroke_opacity=.4),Line([0,-4.1,0],[0,.5,0],color=MUTED,stroke_opacity=.4))
  p=Dot([v[0]*.7,-1.6+v[1]*.7,0],radius=.06,color=GOLD);self.show(ax);self.play(TransformFromCopy(pair,p),run_time=1);self.to(16)
  self.clear();pts=cloud(y=.9);self.show(plane(.9),run_time=.3)
  self.play(LaggedStart(*[FadeIn(c) for c in pts],lag_ratio=.001),run_time=2);self.show(txt('독립적인 표준정규 표본 1,000개',-3.6,27,MUTED),run_time=.4)

class Shot03(PCAScene):
 shot=2
 def s03(self):
  self.show(plane(1.4),cloud(y=1.4),Circle(radius=1.5,color=BLUE,stroke_opacity=.25).move_to([0,1.4,0]),run_time=.5)
  line=direction(0,y=1.4,length=2.3);self.show(line,run_time=.3)
  self.show(bell(0,-3.45,w=5,h=.8,color=GOLD),txt('모집단의 이론적 투영 분포',-2.1,25,MUTED),eq(r'\operatorname{Var}(v^{\mathsf T}X)=\cos^2\theta+\sin^2\theta=1',-4.25,33),run_time=.4)
  self.play(Rotate(line,PI,about_point=[0,1.4,0]),run_time=4.5,rate_func=linear)

class Shot04(PCAScene):
 shot=3
 def s04(self):
  allpts=cloud(y=1.8);circle=Circle(radius=1.5,color=MUTED,stroke_opacity=.45).move_to([0,1.8,0]);self.add(plane(1.8),allpts,circle)
  self.play(FadeOut(VGroup(*list(allpts)[20:])),run_time=2)
  self.remove(allpts);pts=cloud(D['cloud'][:20],y=1.8);self.add(pts);ell=ellipse(y=1.8);note=txt('순수한 잡음에서 얻은 표본 20개',-1,27,MUTED);self.show(ell,note);self.to(33)
  theta=ValueTracker(0);line=always_redraw(lambda:direction(theta.get_value(),1.8,length=2.5));self.add(line)
  s=D['cloud20_cov'];value=DecimalNumber(float(s[0,0]),num_decimal_places=3,font_size=33,color=GOLD).move_to([1.7,-3.55,0]);value.add_updater(lambda m:m.set_value(float(np.array([np.cos(theta.get_value()),np.sin(theta.get_value())])@s@np.array([np.cos(theta.get_value()),np.sin(theta.get_value())]))))
  def variance_plot():
   return VMobject(color=GOLD,stroke_width=2.5).set_points_as_corners([[-3+t/PI*6,-3.1+(np.array([np.cos(t),np.sin(t)])@s@np.array([np.cos(t),np.sin(t)])-1)*1.1,0] for t in np.linspace(0,max(.001,theta.get_value()),101)])
  plot=always_redraw(variance_plot);self.add(plot,value);self.show(eq(r'v_\theta^{\mathsf T}Sv_\theta=',-3.55,34,x=-.7,width=3.8),txt('既知'.replace('既知','알려진')+' 평균 0 기준의 투영 제곱 평균',-4.35,22,MUTED),run_time=.4)
  self.play(theta.animate.set_value(PI),run_time=3,rate_func=linear);self.play(theta.animate.set_value(pc_angle()),run_time=.7);self.to(38)
  self.remove(line,plot);value.clear_updaters();value.set_value(float(D['cloud2_eig'][-1]))
  old=direction(pc_angle(),1.8);self.add(old);newpts=cloud(D['cloud2'],y=1.8)
  self.play(Transform(pts,newpts),Transform(ell,ellipse('cloud2',1.8)),Transform(old,direction(pc_angle('cloud2'),1.8)),run_time=1.5)
  self.play(Transform(note,txt('표본을 새로 뽑으면 주성분도 달라집니다',-1,26,GOLD)),run_time=.5)

class Shot05(PCAScene):
 shot=4
 def s05(self):
  pair=eq(r'(x_1,x_2)',3.5,51);self.show(pair)
  self.play(Transform(pair,eq(r'(x_1,x_2,\ldots,x_p)',3.5,48)),run_time=1.3);self.to(47)
  m=heat(D['x_preview'],y=.2,w=3.2,h=4.3);self.play(TransformFromCopy(pair,m),run_time=1.1)
  self.show(eq(r'X\in\mathbb R^{n\times p}',-3.4,46),txt('n개의 관측값',.2,25,GOLD,x=-2.8,width=2),txt('p개의 변수',2.75,27,BLUE))

class Shot06(PCAScene):
 shot=5
 def s06(self):
  x=D['x_preview'];right=heat(x,y=2.1,w=2.0,h=2.8).shift(RIGHT*1.95);left=heat(x,y=2.1,w=2.0,h=2.8).shift(LEFT*1.95)
  self.show(right,left,eq('X',4.05,35,x=1.95),eq(r'X^{\mathsf T}',4.05,35,x=-1.95))
  trans=heat(x.T,y=2.1,w=2.8,h=2.0).shift(LEFT*1.95)
  self.play(*[Transform(left[i*5+j],trans[j*8+i]) for i in range(8) for j in range(5)],run_time=1.5)
  self.show(eq(r'\times',2.1,35));s=heat(D['s_preview'],y=-1.3,w=2.2,mode='cov');self.show(s)
  self.show(eq(r'S=\frac1n X^{\mathsf T}X',-3.25,45),txt('모집단 평균 0을 알고 있는 모형',-3.95,22,MUTED));self.to(56)
  self.play(Indicate(VGroup(*[left[i*5] for i in range(8)]),color=GOLD),Indicate(VGroup(*[right[i*5+1] for i in range(8)]),color=GREEN),run_time=1)
  self.show(eq(r'S_{ij}=\frac1n\sum_{k=1}^n x_{ki}x_{kj}',.35,34,GOLD),run_time=.6);self.to(61)
  self.play(LaggedStart(*[Indicate(s[i*5+i],color=BLUE) for i in range(5)],lag_ratio=.1),run_time=1.3)
  self.show(txt('대각선: 분산   /   나머지: 공분산',-4.55,25,MUTED));self.play(Indicate(s[1],color=ORANGE),Indicate(s[5],color=ORANGE),run_time=1.2)

class Shot07(PCAScene):
 shot=6
 def s07(self):
  ident=heat(np.eye(5),y=2,w=2.9,h=2.9,mode='cov',numbers=True).shift(LEFT*1.9)
  sample=heat(D['s_preview'],y=2,w=2.9,h=2.9,mode='cov',numbers=True).shift(RIGHT*1.9)
  self.show(ident,txt('모집단 공분산',4.3,26,x=-1.9,width=3.1),txt('표본 공분산',4.3,26,x=1.9,width=3.1),eq(r'\Sigma=I_p',-.1,38,x=-1.9,width=3))
  ax=axis(-2,lo=0,hi=4,labels=(0,1,2,3,4),w=6.6);self.show(ax)
  dots=spectral(np.ones(12),y=-2,w=6.6,hi=4);self.show(dots);eigenlabel=eq(r'\lambda_1=\cdots=\lambda_p=1',-3.4,37);self.show(eigenlabel);self.to(76)
  self.show(sample,eq(r'S=I+E',-.1,38,GOLD,x=1.9,width=3));self.play(Transform(eigenlabel,txt('표본의 고유값은 1에서 퍼져 있습니다',-3.4,27,GOLD)),run_time=.5);self.play(Transform(dots,spectral(np.linalg.eigvalsh(D['s_preview']),y=-2,w=6.6,hi=4)),run_time=1.3)
  self.show(txt('같은 모집단이어도 표본 추정값은 다릅니다',-4.35,24,MUTED))

class Shot08(PCAScene):
 shot=7
 def s08(self):
  self.show(eq(r'S_{ij}=\frac1n\sum_kx_{ki}x_{kj}\quad(i\ne j)',4.2,36))
  for n,y in [(10,2.9),(100,1.6),(1000,.3)]:
   a=axis(y,lo=-1,hi=1,labels=(-1,0,1));p=spectral(D[f'errors{n}'],y,lo=-1,hi=1)
   self.show(a,p,txt(f'n = {n}',y+.55,24,MUTED,x=-2.7,width=1.8),run_time=.6)
  self.show(eq(r'\operatorname{SD}(S_{ij})=\frac1{\sqrt n}',-1.35,43,ORANGE));self.to(90)
  for p,x in [(10,-2.6),(100,0),(1000,2.6)]:
   m=heat(D[f'p{p}_err'],y=-3.3,w=1.65,h=1.65,mode='error').shift(RIGHT*x)
   self.show(m,txt(f'p = {p}',-4.4,22,MUTED,x=x,width=2.1),run_time=.4)
  self.show(txt('비대각 원소 수: p(p−1)',-2.25,26,ORANGE),run_time=.5)

class Shot09(PCAScene):
 shot=8
 def s09(self):
  s=heat(D['s_preview'],y=2.7,w=2.3,mode='cov');self.show(s,eq(r'E=S-I',.8,47))
  self.play(Transform(s,heat(D['s_preview']-np.eye(5),y=2.7,w=2.3,mode='error')),run_time=1)
  self.show(eq(r'\frac1p\sum_{i,j}E_{ij}^2=\frac1p\sum_k(\lambda_k-1)^2',-.5,37,GOLD));self.to(102)
  form=eq(r'\frac1p\left(\frac{2p}{n}+\frac{p(p-1)}n\right)',-2.1,42);self.show(form)
  self.show(txt('대각선: 2/n     비대각선: 1/n',-3.2,26,MUTED));self.to(105)
  self.play(Transform(form,eq(r'\mathbb E\!\left[\frac1p\sum_k(\lambda_k-1)^2\right]=\frac{p+1}{n}',-2.1,43,GOLD)),run_time=1)
  self.show(txt('표준정규 · 평균 0을 알고 있는 조건',-4.35,22,MUTED),run_time=.5)

class Shot10(PCAScene):
 shot=9
 def s10(self):
  upper=spectral(D['fixed100'],y=2.6,color=BLUE);lower=spectral(D['grow100'],y=-.5)
  lab=txt('n = 100',4.4,29);self.show(lab,axis(2.6),axis(-.5),upper,lower,marker(1,2.6,3.6),marker(1,-.5,.5))
  self.show(txt('변수 고정: p = 50',1.65,27,BLUE),txt('변수도 증가: p = n/2',-1.5,27,GOLD))
  info=eq(r'p/n=0.5',-3.1,39,GOLD);self.show(info)
  for n in [400,1600]:
   self.play(Transform(upper,spectral(D[f'fixed{n}'],y=2.6,color=BLUE)),Transform(lower,spectral(D[f'grow{n}'],y=-.5)),Transform(lab,txt(f'n = {n}',4.4,29)),run_time=1.5)
  self.show(txt('표본 수와 차원의 비율을 함께 봐야 합니다',-4.2,26,MUTED))

class Shot11(PCAScene):
 shot=10
 def s11(self):
  m=heat(D['x_preview'],y=3.6,w=.3,h=1.5);label=txt('n = 1000 · p = 10',2.3,30)
  bars=hist(D['p10_eig']);self.show(m,label,bars,axis(),marker(1,y=-2.7,top=1.2))
  self.to(120)
  self.play(Transform(m,heat(D['x_preview'],y=3.6,w=.75,h=1.5)),Transform(label,txt('n = 1000 · p = 100',2.3,30)),Transform(bars,hist(D['p100_eig'])),run_time=1.2);self.to(123)
  self.play(Transform(m,heat(D['x_preview'],y=3.6,w=1.5,h=1.5)),Transform(label,txt('n = 1000 · p = 1000',2.3,30)),Transform(bars,hist(D['p1000_eig'])),run_time=1.5)
  self.show(txt('ヒート'.replace('ヒート','히트')+'맵: 데이터 일부 · 배치 모식도',1.25,22,MUTED),txt('실제 고유값의 밀도 히스토그램',-3.9,25,MUTED))

class Shot12(PCAScene):
 shot=11
 def s12(self):
  g=1.;bars=hist(D['p1000_eig']);self.show(axis(),bars,txt('고유값 λ',-3.5,24,MUTED),txt('확률밀도 · 세로축 표시 상한 3',1.75,22,MUTED))
  c=mp(g);self.play(Create(c),run_time=1.2)
  label=eq(r'\gamma=p/n=1.00',4.4,39);self.show(label)
  self.show(eq(r'\rho_\gamma(x)=\frac{\sqrt{(\lambda_+-x)(x-\lambda_-)}}{2\pi\gamma x}',3.35,32,GREEN))
  bounds=eq(r'\lambda_\pm=(1\pm\sqrt\gamma)^2',2.4,35,GREEN);self.show(bounds)
  left=marker(0,top=1.3,color=GREEN);right=marker(4,top=1.3,color=GREEN);self.show(left,right);self.to(137)
  self.play(FadeOut(bars),run_time=.3)
  for gamma in [.1,.3,.6,1.]:
   self.play(Transform(c,mp(gamma)),Transform(label,eq(rf'\gamma=p/n={gamma:.2f}',4.4,39)),Transform(left,marker((1-np.sqrt(gamma))**2,top=1.3,color=GREEN)),Transform(right,marker((1+np.sqrt(gamma))**2,top=1.3,color=GREEN)),run_time=1.)
  self.to(142)
  self.show(eq(r'\gamma=1:\quad[\lambda_-,\lambda_+]=[0,4]',-4.25,36,GOLD),txt('γ=1에서는 0 부근의 밀도가 발산',.95,23,MUTED))

class Shot13(PCAScene):
 shot=12
 def s13(self):
  self.show(txt('모집단: 모든 방향의 분산 = 1',4.35,28,BLUE),spectral(np.ones(24),y=3,hi=4.4,color=BLUE),axis(3),marker(1,3,3.8,color=BLUE))
  self.show(txt('0 부근 밀도는 표시 범위를 초과',.85,20,MUTED),txt('순수한 잡음에서 추정한 공분산',1.45,27,MUTED),hist(D['p1000_eig'],y=-2.7,h=3.4,ymax=1.8),mp(1,y=-2.7,h=3.4,ymax=1.8),axis(-2.7))
  actual=float(D['p1000_eig'][-1]);line=marker(actual,-2.7,.9,color=GOLD);self.play(Create(line),run_time=.8)
  self.show(eq(r'\lambda_{\max}(S)\approx '+f'{actual:.3f}',-3.65,43,GOLD),txt('n = p = 1000의 실제 계산값',-4.4,22,MUTED))

class Shot14(PCAScene):
 shot=13
 def s14(self):
  # A separate actual spiked experiment, clearly identified, not an edited null sample.
  hi=8.;vals=D['signal_eig'];edges=np.linspace(0,8,65)
  bars=hist(vals,y=-2.4,ymax=1.6,edges=edges);c=mp(.3,y=-2.4,ymax=1.6,hi=hi)
  self.show(txt('比較'.replace('比較','비교')+' 예시: 한 방향에 신호를 추가한 표본',4.4,25,MUTED),bars,c,axis(-2.4,hi=8,labels=(0,2,4,6,8)))
  edge=(1+np.sqrt(.3))**2;self.show(marker(edge,-2.4,1.6,hi=8,color=GREEN),txt('잡음 모형의 극한 상단',1.9,25,GREEN))
  x=-3.35+float(vals[-1])/8*6.7;point=Dot([x,-2.2,0],radius=.08,color=PURPLE);self.show(point,txt('신호 후보',-.6,29,PURPLE,x=1.8,width=2.8));self.play(Indicate(point,color=PURPLE),run_time=1)
  self.show(txt('경계 밖이라는 사실만으로 정보가 확정되지는 않습니다',-3.6,24,MUTED),txt('모형 조건 · 유한 표본 변동도 함께 확인',-4.35,23,MUTED))

class Shot15(PCAScene):
 shot=14
 def s15(self):
  self.show(plane(1.8),cloud(D['cloud'][:20],y=1.8),direction(pc_angle(),y=1.8),ellipse(y=1.8))
  self.show(txt('구조의 발견',-.8,35,GOLD));self.play(FadeIn(eq(r'\ne',-2.1,54)),run_time=.6)
  self.show(txt('의미 있는 정보의 발견',-3.5,35,INK));self.to(173)
