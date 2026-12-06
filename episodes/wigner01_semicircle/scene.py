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
def heat(a=None,y=1,size=5.5):
 a=D['matrix10'] if a is None else a;n=len(a);step=size/n
 g=VGroup()
 for i in range(n):
  for j in range(n):
   v=float(a[i,j]);c=BLUE if v>=0 else ORANGE
   g.add(Square(step*.94,stroke_width=0,fill_color=interpolate_color(ManimColor(BG),ManimColor(c),min(.95,.2+abs(v)*.32)),fill_opacity=1).move_to([(j-(n-1)/2)*step,y+((n-1)/2-i)*step,0]))
 return g
EDGES=np.linspace(-2.4,2.4,41)
def hist(vals,y=-2.8,w=6.9,h=4.3,color=BLUE,edges=EDGES):
 counts,_=np.histogram(vals,bins=edges);dens=counts/(len(vals)*np.diff(edges));g=VGroup()
 for i,d in enumerate(dens):
  bh=max(.003,d*h/.5);g.add(Rectangle(width=w/(len(edges)-1)*.92,height=bh,fill_color=color,fill_opacity=.6,stroke_width=0).move_to([-w/2+(i+.5)*w/(len(edges)-1),y+bh/2,0]))
 return g

def axis(y=-2.8,w=6.9,limit=2.4,labels=(-2,-1,0,1,2)):
 g=VGroup(Line([-w/2,y,0],[w/2,y,0],color=MUTED,stroke_width=1))
 for v in labels:g.add(txt(str(v),y-.35,23,MUTED,x=v*w/(2*limit),width=.7))
 return g

def curve(y=-2.8,w=6.9,h=4.3):
 return VMobject(color=GREEN,stroke_width=3).set_points_as_corners([[x*w/4.8,y+np.sqrt(max(0,4-x*x))/(2*np.pi)*h/.5,0] for x in np.linspace(-2,2,181)])
def dots(vals,y=0,w=6.9,limit=2.4):
 # Every computed eigenvalue is retained; vertical stacking only reduces occlusion.
 return VGroup(*[Dot([v*w/(2*limit),y+(i%4)*.075,0],radius=.023 if len(vals)>100 else .045,color=GOLD) for i,v in enumerate(vals)])

def small_matrix(a,y=3.3,size=1.5):return heat(a,y,size)

class WignerScene(Scene):
 shot=0
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.caption_index=-1;self.records=[];self.bounds=[]
  self.header=VGroup(txt('RANDOM MATRICES  /  WIGNER',7.15,17,MUTED),Line([-3.7,6.7,0],[3.7,6.7,0],color=MUTED,stroke_width=1,stroke_opacity=.3),txt(self.info['title'],5.85,34))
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

class Shot01(WignerScene):
 shot=0
 def s01(self):
  ax=axis(-.1,limit=3,labels=(-3,0,3));xs=np.linspace(-3,3,151)
  bell=VMobject(color=BLUE,stroke_width=3).set_points_as_corners([[x*6.9/6,-.1+np.exp(-x*x/2)/np.sqrt(2*np.pi)*5.2,0] for x in xs])
  self.show(eq(r'X\sim\mathcal N(0,1)',4.1,49),ax);self.play(Create(bell),run_time=1)
  vals=D['normal_samples'];nums=VGroup(*[txt(f'{v:.2f}',-2,29,BLUE if v>=0 else ORANGE,x=(i-2)*1.4,width=1.2) for i,v in enumerate(vals[:5])])
  for i in range(5):
   p=Dot([vals[i]*6.9/6,-.1,0],radius=.05,color=GOLD);self.play(FadeIn(p),FadeIn(nums[i]),run_time=.35)
  self.to(5);self.play(FadeOut(nums),run_time=.5)
  bars=hist(vals[:100],y=-.1,w=6.9,h=2.6,edges=np.linspace(-3,3,41));self.show(bars,run_time=.5)
  label=txt('표본 100개',-2.7,28,MUTED);self.show(label)
  for n in [1000,10000]:self.play(Transform(bars,hist(vals[:n],y=-.1,w=6.9,h=2.6,edges=np.linspace(-3,3,41))),Transform(label,txt(f'표본 {n:,}개',-2.7,28,MUTED)),run_time=1.1)
class Shot02(WignerScene):
 shot=1
 def s02(self):
  vals=D['matrix10'].flatten()[:20]
  nums=VGroup(*[txt(f'{v:.1f}',size=24,color=BLUE if v>=0 else ORANGE,width=.6) for v in vals]).arrange_in_grid(rows=4,cols=5,buff=.4).move_to([0,1,0]);self.show(nums,txt('숫자의 나열',-2.3,28,MUTED))
  target=heat(y=1,size=5)
  self.play(*[nums[k].animate.move_to(target[k].get_center()).scale(.68) for k in range(20)],run_time=2)
  tiles=VGroup(*list(target)[:20]);self.play(FadeIn(tiles),run_time=.7);self.show(eq(r'A=(a_{ij})',-3.5,47),txt('행과 열로 배치한 수학적 구조',-2.4,28,MUTED))
class Shot03(WignerScene):
 shot=2
 def s03(self):
  m=heat(y=.9);empty=VGroup(*[Square(.517,stroke_color=MUTED,stroke_opacity=.2,stroke_width=.7).move_to(c) for c in m]);self.show(empty,eq(r'n=10',4.5,37))
  upper=VGroup(*[m[i*10+j] for i in range(10) for j in range(i,10)])
  self.play(LaggedStart(*[FadeIn(c) for c in upper],lag_ratio=.035),run_time=4);self.to(26)
  diag=DashedLine(m[0].get_center()+[-.27,.27,0],m[-1].get_center()+[.27,-.27,0],color=GOLD,stroke_width=2);self.play(Create(diag),run_time=.6)
  i,j=1,5;a=m[i*10+j];b=m[j*10+i];box=SurroundingRectangle(a,buff=.025,color=GOLD);self.show(box,run_time=.3)
  self.play(TransformFromCopy(a,b,path_arc=-PI/2),run_time=1.1)
  self.play(LaggedStart(*[TransformFromCopy(m[i*10+j],m[j*10+i]) for i in range(10) for j in range(i+1,10) if (i,j)!=(1,5)],lag_ratio=.01),run_time=1.2);self.to(30)
  self.show(eq(r'A^{\mathsf T}=A',-3,47),eq(r'\lambda_1,\ldots,\lambda_n\in\mathbb R',-4,38));self.audit()
class Shot04(WignerScene):
 shot=3
 def s04(self):
  self.show(eq(r'B=\begin{pmatrix}2&1\\1&2\end{pmatrix}',4.25,40),txt('幾何'.replace('幾何','기하')+' 설명용 2×2 예시',3.1,22,MUTED))
  plane=NumberPlane(x_range=[-2,2,1],y_range=[-2,2,1],x_length=2.1,y_length=2.1,background_line_style={'stroke_color':MUTED,'stroke_opacity':.22},axis_config={'stroke_opacity':.4}).shift(DOWN*.3)
  circle=Circle(radius=.65,color=BLUE).move_to([0,-.3,0]);v1=Arrow([0,-.3,0],[.46,.16,0],buff=0,color=GOLD);v2=Arrow([0,-.3,0],[.46,-.76,0],buff=0,color=GREEN);v=Arrow([0,-.3,0],[.65,-.3,0],buff=0,color=ORANGE)
  group=VGroup(plane,circle);self.show(group,v1,v2,v)
  self.play(group.animate.apply_matrix([[2,1],[1,2]],about_point=[0,-.3,0]),v1.animate.put_start_and_end_on([0,-.3,0],[1.38,1.08,0]),v.animate.put_start_and_end_on([0,-.3,0],[1.3,.35,0]),run_time=2)
  # Clip the explanatory grid to keep its transformed extent in the body region.
  self.show(eq(r'\lambda_1=3',2.4,35,GOLD,x=2),eq(r'\lambda_2=1',-2.6,35,GREEN,x=2),eq(r'Bv=\lambda v',-3.8,45));self.to(42)
  self.show(txt('λ < 0이면 방향 반전',-4.5,25,MUTED));self.to(45);self.clear()
  matrix=heat(y=2.4,size=2.6);sp=dots(D['n10_eig'],y=-1,w=6.9,limit=7)
  self.show(matrix,axis(-1,limit=7,labels=(-6,0,6)));self.play(TransformFromCopy(matrix,sp),run_time=1.3)
class Shot05(WignerScene):
 shot=4
 def s05(self):
  for n,y in [(10,3),(100,.3),(1000,-2.4)]:
   m=small_matrix(D[f'n{n}_heat'],y,size=1.3).shift(LEFT*2.85);a=axis(y,w=4.9,limit=70,labels=(-60,0,60)).shift(RIGHT*.65);p=dots(D[f'n{n}_eig'],y,w=4.9,limit=70).shift(RIGHT*.65)
   self.show(m,a,txt(f'n = {n}',y+1,25,x=-2.7,width=2),run_time=.4);self.play(TransformFromCopy(m,p),run_time=.8)
  self.show(txt('正規'.replace('正規','정규')+'화 전 · 세 행에 동일한 수평 척도',-4.2,24,MUTED))
class Shot06(WignerScene):
 shot=5
 def s06(self):
  self.show(eq(r'A=\begin{pmatrix}2&1\\1&2\end{pmatrix}',3.9,50));self.to(65)
  self.show(eq(r'A^2=\begin{pmatrix}5&4\\4&5\end{pmatrix}',1.7,50),eq(r'\operatorname{tr}(A^2)=5+5=10',-.3,43,GREEN))
  self.show(eq(r'2^2+1^2+1^2+2^2=3^2+1^2',-2,39),eq(r'\sum_{i,j}a_{ij}^2=\sum_i\lambda_i^2',-3.65,46,GOLD))
class Shot07(WignerScene):
 shot=6
 def s07(self):
  cells=heat(y=2.7,size=2.7).shift(LEFT*1.9);bars=VGroup(*[Rectangle(width=.3,height=1.8,fill_color=GOLD,fill_opacity=.65,stroke_width=0) for _ in range(10)]).arrange(RIGHT,buff=.05).move_to([1.7,2.7,0]);self.show(cells,bars,eq(r'n^2',.7,44,BLUE,x=-1.9),eq(r'n',.7,44,GOLD,x=1.7))
  self.show(eq(r'\mathbb E[a_{ij}^2]=1',-.6,43));self.to(79)
  f=eq(r'\mathbb E\!\left[\frac1n\sum_i\lambda_i^2\right]=\frac{n^2}{n}=n',-2.3,43);self.show(f);self.to(85)
  self.show(eq(r'\text{RMS scale}\ \sim\sqrt n',-3.9,43,GOLD))
class Shot08(WignerScene):
 shot=7
 def s08(self):
  groups=[]
  for n,y in [(10,3.4),(100,1),(1000,-1.4)]:
   a=axis(y,w=6.5,limit=70,labels=(-60,0,60));p=dots(D[f'n{n}_eig'],y,w=6.5,limit=70)
   self.add(a,p);self.show(txt(f'n = {n}',y+.65,24,MUTED,x=-2.5,width=2),run_time=.2);groups.append((n,y,a,p))
  self.show(eq(r'A\longmapsto\frac A{\sqrt n}',-2.95,43));self.to(93)
  # Same actual eigenvalues move, with all three axes changing to the same normalized scale.
  self.play(*[Transform(p,dots(D[f'n{n}_norm'],y,w=6.5,limit=2.4)) for n,y,a,p in groups],*[Transform(a,axis(y,w=6.5,limit=2.4)) for n,y,a,p in groups],run_time=2.5)
  self.show(eq(r'\mathbb E\!\left[\frac1n\sum_i(\lambda_i/\sqrt n)^2\right]=1',-4.05,32,GOLD))
class Shot09(WignerScene):
 shot=8
 def s09(self):
  p=dots(D['n1000_norm'],y=2.9);ax=axis(-2.6);bars=hist(D['n1000_norm'],y=-2.6)
  self.show(p,txt('正規'.replace('正規','정규')+'화된 고유값 1,000개',4.2,29),ax)
  self.play(ReplacementTransform(p,bars),run_time=2);self.to(104)
  self.show(txt('원소: 정규분포',-3.6,27,BLUE),txt('고유값: 다른 분포',-4.35,27,GOLD))
class Shot10(WignerScene):
 shot=9
 def s10(self):
  a=axis();bars=hist(D['n100_norm']);lab=txt('n = 100',4.25,32);c=curve();self.show(a,bars,lab);self.play(Create(c),run_time=1.2)
  for n in [500,1000]:self.play(Transform(bars,hist(D[f'n{n}_norm'])),Transform(lab,txt(f'n = {n}',4.25,32)),run_time=1.6)
  self.show(txt('同一'.replace('同一','동일')+'한 구간 · 전체 표본 수로 밀도 계산',-3.75,22,MUTED));self.to(119)
  self.show(eq(r'\rho(x)=\frac{1}{2\pi}\sqrt{4-x^2}',2.9,41,GREEN),eq(r'|x|\le2\quad(\rho(x)=0\ \text{otherwise})',1.95,25,MUTED))
class Shot11(WignerScene):
 shot=10
 def s11(self):
  m=heat(D['n1000_heat'],y=3.1,size=2.1);bars=hist(D['n1000_norm'],y=-3.1,h=3.4);c=curve(y=-3.1,h=3.4);ax=axis(-3.1);label=txt('시행 1 · n = 1000',1.45,28)
  self.show(m,bars,c,ax,label)
  self.to(125)
  self.play(Transform(m,heat(D['trial2_heat'],y=3.1,size=2.1)),Transform(bars,hist(D['trial2_norm'],y=-3.1,h=3.4)),Transform(label,txt('시행 2 · n = 1000',1.45,28)),run_time=2);self.to(128)
  self.play(Transform(m,heat(D['trial3_heat'],y=3.1,size=2.1)),Transform(bars,hist(D['trial3_norm'],y=-3.1,h=3.4)),Transform(label,txt('시행 3 · n = 1000',1.45,28)),run_time=2);self.to(134)
  self.play(Indicate(c,color=INK,scale_factor=1.025),run_time=1)
  self.show(txt('위그너 반원 법칙',-4.1,34,GREEN),txt('대칭 쌍 외 독립 · 평균 0 · 분산 1',.5,22,MUTED))
class Shot12(WignerScene):
 shot=11
 def s12(self):
  name=txt('정규분포  N(0, 1)',4.25,30,BLUE);m=heat(D['n1000_heat'],y=2.3,size=2.25);bars=hist(D['n1000_norm'],y=-3.1,h=3.3);c=curve(y=-3.1,h=3.3)
  self.show(name,m,bars,axis(-3.1),c,txt('평균 0 · 분산 1 · 대칭 쌍 외 독립',.55,23,MUTED))
  self.to(148)
  self.play(Transform(name,eq(r'\mathrm{Uniform}[-\sqrt3,\sqrt3]',4.25,37,BLUE)),Transform(m,heat(D['uniform_heat'],y=2.3,size=2.25)),Transform(bars,hist(D['uniform_norm'],y=-3.1,h=3.3)),run_time=1.6);self.to(153)
  self.play(Transform(name,txt('공정한 동전: −1 또는 +1',4.25,30,BLUE)),Transform(m,heat(D['binary_heat'],y=2.3,size=2.25)),Transform(bars,hist(D['binary_norm'],y=-3.1,h=3.3)),run_time=1.6)
  self.show(txt('다른 원소 분포 · 같은 극한 분포',-4.2,26,GREEN))
class Shot13(WignerScene):
 shot=12
 def s13(self):
  m=heat(D['n1000_heat'],y=1.5,size=2.7);c=curve(y=-3.2,w=6.9,h=4.1);ax=axis(-3.2)
  self.show(txt('무작위적인 값',4.25,31,MUTED),m,c,ax)
  self.show(Arrow([0,-.1,0],[0,-1,0],buff=.05,color=MUTED),txt('구조 안에서 결합하면',-.55,25,MUTED,x=1.75,width=3.2));self.to(166)
  self.show(txt('새로운 규칙이 나타납니다',-4.2,30,GREEN));self.to(170)
  self.play(m.animate.set_opacity(.12),run_time=1.3)
