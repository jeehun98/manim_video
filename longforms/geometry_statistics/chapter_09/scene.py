"""A geometric conclusion: representation -> structure -> analysis -> coordinates."""
import sys,os,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from longforms.geometry_statistics.chapter_00.scene import tx,ln,arr,blend,INK,BLUE,GOLD,GREEN,PURPLE,DIM,RAW,CENT,E1,E2,N
from longforms.geometry_statistics.chapter_01.scene import fade,box
from longforms.geometry_statistics.chapter_02.scene import eq
from longforms.geometry_statistics.chapter_07 import scene as c7
from longforms.geometry_statistics.chapter_08 import scene as c8
config.frame_width=16;config.frame_height=9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0B101A'
config.tex_dir=str(ROOT/'media/geometry_statistics_09/Tex'/next((a for a in sys.argv if a.startswith('Shot') and a[4:].isdigit()),'qa'))
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
CYAN=c8.CYAN
C=np.eye(3)-np.ones((3,3))/3

def pt(x,y):return np.array([x,y,0.])
def space(t=0,origin=(0,.15),scale=.65,remove=0,plane=0,axes=1,vectors=True):
 theta=.68+.08*np.sin(t/9);tilt=.7+.05*np.sin(t/7)
 r=np.cos(theta)*E1+np.sin(theta)*E2;u=np.cos(tilt)*(-np.sin(theta)*E1+np.cos(theta)*E2)+np.sin(tilt)*N
 o=pt(*origin)
 def p(v):return o+scale*pt(v@r,v@u)
 g=VGroup()
 if plane:
  g.add(Polygon(*[p(a*E1+b*E2) for a,b in [(-4,-3),(4,-3),(4,3),(-4,3)]],stroke_color=PURPLE,stroke_width=1,stroke_opacity=plane*.7,fill_color=PURPLE,fill_opacity=.035*plane))
  for j in [-2,-1,0,1,2]:g.add(ln(p(-4*E1+j*E2),p(4*E1+j*E2),PURPLE,.6,.2*plane),ln(p(j*E1-3*E2),p(j*E1+3*E2),PURPLE,.6,.2*plane))
 if axes:
  for i in range(3):
   z=np.eye(3)[i]*4;g.add(ln(p(-z),p(z),DIM,1,.55*axes),tx(f'x{i+1}',*(p(z)+pt(.1,.15))[:2],size=20,color=DIM).set_opacity(axes))
 if vectors:
  for z in RAW:
   cur=z-remove*z.mean()*np.ones(3)
   if 0<remove<1:g.add(DashedLine(p(z),p(z-z.mean()*np.ones(3)),color=GREEN,stroke_width=.9,dash_length=.07).set_opacity(.6))
   g.add(arr(o,p(cur),PURPLE if remove>.99 else BLUE,2.5))
 g.add(Dot(o,radius=.05,color=INK))
 return g,p

def opening(t):
 q=blend(t,2,8);g,p=space(t,origin=(-2.9,.05),scale=.65,remove=q,plane=blend(t,2,5))
 g.add(tx('평균 방향 성분 제거',4.1,2.35,29),eq(r'\mathbf x\longmapsto\mathbf x-\bar x\mathbf1',4.1,1.1,38,width=6),eq(r'\mathbb R^3\longrightarrow\mathbf1^\perp',4.1,-.25,39,PURPLE,width=6),tx('3차원 → 2차원',4.1,-1.35,29,PURPLE),eq(r'\dim(\mathbf1^\perp)=n-1',0,-2.45,36,width=14))
 return g

def structure(t):
 g,p=space(t,origin=(-2.8,.15),scale=.72,remove=1,plane=1,axes=.25,vectors=False)
 o=p(np.zeros(3));g.add(DashedLine(p(-2*N),p(3.2*N),color=GOLD,stroke_width=1.4,dash_length=.08),arr(o,p(CENT[0]*1.3),BLUE,3.5),arr(o,p(CENT[1]*1.3),CYAN,3.5),tx('평균 방향',*(p(3.2*N)+pt(.25,.1))[:2],size=23,color=GOLD))
 g.add(tx('데이터를 벡터로 표현한다는 것',3.7,2.05,29,width=7),tx('공간 · 차원 · 길이 · 방향 · 직교성',3.7,.65,27,PURPLE,width=7),eq(r'\mathbf1^T\mathbf u=\mathbf1^T\mathbf v=0',3.7,-.8,34,width=7),tx('관측 공간에서 드러나는 구조',0,-2.6,24,DIM))
 return g

def statistics(t):
 g,o,end,foot=c7.single_picture(60,origin=(-5.2,-1.15),scale=1.75,length=np.sqrt(2))
 # Both centered data vectors have length sqrt(2), so theta = 60 deg gives r = 1/2.
 g.add(tx('같은 두 편차 벡터를 서로 다른 통계량으로 읽기',0,2.75,27))
 for x,y,label,formula,col in [(1.3,1.75,'공간의 차원 · 자유도',r'\dim(\mathbf1^\perp)=n-1',PURPLE),(5.1,1.75,'길이의 제곱 · 표본분산',r's_u^2=\frac{\|\mathbf u\|^2}{n-1}',BLUE),(1.3,-.25,'내적 · 표본공분산',r's_{uv}=\frac{\mathbf u^T\mathbf v}{n-1}',GOLD),(5.1,-.25,'두 벡터의 각도 · 상관계수',r'r=\cos\theta',CYAN)]:
  g.add(tx(label,x,y,23,col,width=3.7),eq(formula,x,y-.85,32,width=3.7))
 g.add(tx('평균을 제거한 동일한 두 벡터',0,-2.6,24,DIM))
 return g

def turn(t):
 g=VGroup(box(-4,0,6.3,4.1,BLUE),box(4,0,6.3,4.1,PURPLE),tx('기존 성질의 해석',-4,-1.35,31),tx('새로운 방법의 구성',4,-1.35,31,PURPLE),arr(pt(-.65,0),pt(.65,0),DIM,2.5))
 o=pt(-5,-.55);g.add(arr(o,o+pt(2.3,0),BLUE,3),arr(o,o+pt(1.3,1.9),GOLD,3),Arc(radius=.55,angle=55*DEGREES,arc_center=o,color=PURPLE,stroke_width=2))
 h,p,pr,oo=c7.spatial(c7.H,origin=(3.8,-.2),scale=1.3,phi=30,plane=1,residual=True);h.remove(*[m for m in h if isinstance(m,Text)]);g.add(h)
 return g

def projections(t):
 g=VGroup()
 # The first panel uses the exact decomposition of (3,1,2) onto span(1).
 x=RAW[0];mean=x.mean()*np.ones(3);z=x-mean
 r=np.array([1,-1,0])/np.sqrt(2);up=(np.ones(3)/np.sqrt(3)+np.array([1,1,-2])/np.sqrt(6))/np.sqrt(2);o=pt(-5.2,-.8)
 def p(v):return o+.55*pt(v@r,v@up)
 g.add(DashedLine(p(-mean*.25),p(mean*1.35),color=DIM,stroke_width=1),arr(o,p(x),BLUE,3),arr(o,p(mean),PURPLE,3),ln(p(mean),p(x),GREEN,2))
 h,*_=c7.single_picture(60,origin=(-.8,-.8),scale=1.3);h.remove(*[m for m in h if isinstance(m,Text)]);g.add(h)
 h,p,pr,oo=c7.spatial(c7.H,origin=(4.7,-.1),scale=1.15,phi=30,plane=1,residual=True);h.remove(*[m for m in h if isinstance(m,Text)]);g.add(h)
 for xx,label,s in [(-5.2,'평균',r'L=\operatorname{span}(\mathbf1)'),(0,'단순회귀',r'L=\operatorname{span}(\mathbf u)'),(5,'다중회귀',r'L=\operatorname{span}(\mathbf u_1,\mathbf u_2)')]:g.add(tx(label,xx,2.6,28),eq(s,xx,-1.6,29,width=4.8))
 g.add(eq(r'\widehat{\mathbf v}=\operatorname{proj}_L\mathbf v',0,-2.4,37,PURPLE,width=14))
 return g

def pca(t):
 theta=15+120*blend(t,43,46)
 if t>=46:theta=135-90*blend(t,46,50)
 g=c8.projection(theta,origin=(-3.8,.15),scale=.85,strip=False)
 g.add(tx('정사영할 방향 자체를 선택',3.7,2.2,28,PURPLE,width=7),tx(f'방향 θ = {theta:.0f}°',3.7,1.1,28),tx(f'정사영 후 표본분산 = {c8.direction(theta)@c8.S@c8.direction(theta):.3f}',3.7,-.15,27,PURPLE,width=7),eq(r'\max_{\|\mathbf w\|=1}\mathbf w^TS\mathbf w',3.7,-1.5,35,width=7),tx('변수 공간 · 8장에서 사용한 동일한 16개 관측점',0,-2.6,24,DIM))
 return g

def node(label,x,y,w=3.3,c=PURPLE,size=25):return VGroup(box(x,y,w,.75,c),tx(label,x,y,size,c,width=w-.2))
def connections(t):
 g=VGroup(node('데이터의 벡터 표현',0,2.5,5,BLUE))
 for x,a,b in [(-5,'차원','자유도'),(0,'내적과 각도','분산 · 공분산 · 상관계수'),(5,'정사영','평균 · 직교분해')]:
  g.add(ln(pt(0,2.1),pt(x,1.45),DIM,1),node(a,x,1.05),node(b,x,-.2,w=4.6,c=DIM,size=23),ln(pt(x,.65),pt(x,.2),DIM,1))
 for x,label,col in [(-3.1,'회귀분석 · 예측과 설명',PURPLE),(3.1,'주성분 분석 · 좌표와 차원 축소',CYAN)]:
  g.add(node(label,x,-1.8,5.8,col,25),ln(pt(5,-.6),pt(x,-1.4),col,1,.6))
 return g

def calculation(t):
 vals=c8.X[:8];g=VGroup(tx('행렬 · 벡터 · 수치 연산',0,2.65,29))
 for j,col in enumerate([BLUE,CYAN]):
  for i in range(8):g.add(tx(f'{vals[i,j]:+.2f}',-4+j*1.35,1.65-i*.38,25,col))
 g.add(tx('×',-.7,.2,40),eq(r'\begin{pmatrix}0.6\\0.8\end{pmatrix}',.8,.2,45,PURPLE,width=2),tx('=',2.4,.2,35))
 scores=vals@np.array([.6,.8])
 for i,val in enumerate(scores):
  g.add(ln(pt(3.4,1.65-i*.38),pt(3.4+val*.8,1.65-i*.38),PURPLE,8))
 g.add(eq(r'X_c\mathbf w\qquad X_c^TX_c\qquad Q^TSQ',0,-2.1,39,width=14),tx('수치 계산 안에 놓인 공간의 구조',0,-2.65,24,DIM))
 return g

def language(t):
 g=VGroup()
 h,p=space(t,origin=(-4,1),scale=.36,remove=1,plane=1,axes=0,vectors=False);g.add(h,eq(r'C=I-\frac1n\mathbf1\mathbf1^T',-4,2.65,28,width=6),tx('공간의 구조',-4,-.35,24,PURPLE))
 o=pt(2.7,.5);g.add(arr(o,o+RIGHT*2.1,BLUE,3),arr(o,o+pt(1.05,1.82),GOLD,3),Arc(radius=.5,angle=60*DEGREES,arc_center=o,color=PURPLE),eq(r'r=\cos\theta',4,2.65,30,width=6),tx('변수 사이의 관계',4,-.35,24,CYAN))
 h,p,pr,oo=c7.spatial(c7.H,origin=(-4,-1.7),scale=.7,phi=30,plane=1,residual=True);h.remove(*[m for m in h if isinstance(m,Text)]);g.add(h,tx('데이터를 설명하는 방법',-4,-2.6,24,PURPLE,width=7))
 h,p=c8.plot(origin=(4,-1.65),scale=.4,extent=2.7);g.add(h)
 for i,col in [(0,PURPLE),(1,CYAN)]:g.add(ln(p(-2.9*c8.Q[:,i]),p(2.9*c8.Q[:,i]),col,2))
 g.add(tx('데이터를 표현하는 방법',4,-2.6,24,CYAN,width=7))
 return g

def return_start(t):
 g,p=space(t,origin=(0,.1),scale=.65,remove=0,plane=0)
 g.add(tx('주어진 공간 위에 데이터를 표현하다',0,-2.6,28,BLUE))
 return g

def adapt(t):
 g,p=c8.plot(origin=(-4,.2),scale=.8,extent=2.7);h,pp=c8.plot(origin=(4,.2),scale=.8,extent=2.7);g.add(h)
 q=blend(t,81,85)
 for i,col in [(0,PURPLE),(1,CYAN)]:
  w=c8.direction(i*90+45*q);g.add(ln(pp(-2.9*w),pp(2.9*w),col,2.8),tx(f'PC{i+1}',*(pp(2.9*w)+pt(.1,.16))[:2],size=23,color=col))
 g.add(tx('주어진 좌표계',-4,2.75,27),tx('데이터에 적합한 좌표계',4,2.75,27,PURPLE),tx('데이터에 맞춰 공간을 구성하다',0,-2.6,28,PURPLE))
 return g

def ending(t):
 # The same PCA cloud is embedded in a plane; camera rows remain orthonormal.
 a=-.55+.08*blend(t,86,94);tilt=.95;right=np.array([np.cos(a),np.sin(a),0]);up=np.array([-np.sin(a)*np.cos(tilt),np.cos(a)*np.cos(tilt),np.sin(tilt)])
 s=.85-.07*blend(t,86,94);o=pt(0,.8)
 def p(z):return o+s*pt(z@right,z@up)
 g=VGroup(Polygon(*[p(np.array([x,y,0])) for x,y in [(-4,-2.3),(4,-2.3),(4,2.3),(-4,2.3)]],stroke_color=PURPLE,stroke_width=1,fill_color=PURPLE,fill_opacity=.04))
 for k in [-2,-1,0,1,2]:g.add(ln(p(np.array([-4,k,0])),p(np.array([4,k,0])),PURPLE,.6,.25),ln(p(np.array([k,-2.3,0])),p(np.array([k,2.3,0])),PURPLE,.6,.25))
 for z in c8.T:g.add(Dot(p(np.r_[z,0]),radius=.055,color=BLUE))
 for i,col in [(0,PURPLE),(1,CYAN)]:
  v=np.eye(3)[i]*(3.5 if i==0 else 2.7);g.add(ln(p(-v),p(v),col,2.5),tx(f'PC{i+1}',*(p(v)+pt(.25,.18))[:2],size=24,color=col))
 g.add(tx('기하학으로 바라보는 통계학',0,-1.7,38),tx('A Geometric Perspective on Statistics',0,-2.4,23,DIM))
 # Fade only the visual in the final second; keep the exact narration subtitle intact.
 return fade(g,1-blend(t,93,94))

STAGES=[(0,opening),(10,structure),(17,statistics),(30,turn),(36,projections),(43,pca),(51,connections),(59,calculation),(66,language),(76,return_start),(81,adapt),(86,ending)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  a=blend(t,start,start+.5);return VGroup(fade(STAGES[i-1][1](start-1e-5),1-a),fade(fn(t),a))
 return fn(t)
CAP_LINES={}
class ChapterScene(Scene):
 shot=0
 def get_moving_and_static_mobjects(self,animations):return self.mobjects,[]
 def construct(self):
  row=META['scenes'][self.shot];clock=ValueTracker(float(row['start']))
  content=VGroup(draw(clock.get_value()));content.add_updater(lambda mob:setattr(mob,'submobjects',[draw(clock.get_value())]))
  captext=CAP_LINES.get(self.shot,'\n'.join(textwrap.wrap(row['text'],width=48,break_long_words=False,break_on_hyphens=False)))
  cap=tx(captext,0,-3.65,25,width=14.5).set_z_index(30)
  if cap.height>1.18:cap.scale_to_fit_height(1.18)
  bottom=Rectangle(width=16,height=1.65,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.675,0]).set_z_index(20)
  top=Rectangle(width=16,height=1.25,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,3.9,0]).set_z_index(20)
  self.add(content,top,bottom,cap,tx('GEOMETRY OF STATISTICS  /  CHAPTER 9',0,4.15,15,DIM).set_z_index(30),tx(row['title'],0,3.58,29).set_z_index(30))
  assert cap.get_bottom()[1]>-4.4 and cap.get_top()[1]<-2.85
  audit=dict(scene=row['id'],start=row['start'],end=row['end'],caption_bottom=float(cap.get_bottom()[1]),caption_top=float(cap.get_top()[1]),caption_width=float(cap.width),text=row['text'])
  ad=Path(os.getenv('QCS_AUDIT_DIR',HERE/'audit'));ad.mkdir(parents=True,exist_ok=True);(ad/f'{row["id"]}.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
  self.play(clock.animate.set_value(float(row['end'])),run_time=row['end']-row['start'],rate_func=linear)

class Shot01(ChapterScene):shot=0
class Shot02(ChapterScene):shot=1
class Shot03(ChapterScene):shot=2
class Shot04(ChapterScene):shot=3
class Shot05(ChapterScene):shot=4
class Shot06(ChapterScene):shot=5
class Shot07(ChapterScene):shot=6
class Shot08(ChapterScene):shot=7
class Shot09(ChapterScene):shot=8
class Shot10(ChapterScene):
 shot=9
 def construct(self):
  # Keep the upper-left plane clear of its caption throughout the camera orbit.
  original=STAGES[8]
  def spaced(t):
   group=original[1](t)
   group[0].scale(.30/.36,about_point=pt(-4,1)).shift(UP*.15)
   return group
  STAGES[8]=(66,spaced)
  try:super().construct()
  finally:STAGES[8]=original
class Shot11(ChapterScene):
 shot=10
 def construct(self):
  # Match the corrected preceding layout during the half-second dissolve.
  original=STAGES[8]
  def spaced(t):
   group=original[1](t)
   group[0].scale(.30/.36,about_point=pt(-4,1)).shift(UP*.15)
   return group
  STAGES[8]=(66,spaced)
  try:super().construct()
  finally:STAGES[8]=original
class Shot12(ChapterScene):shot=11
class Shot13(ChapterScene):shot=12
