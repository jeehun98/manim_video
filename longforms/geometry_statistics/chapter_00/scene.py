"""Continuous orthographic 3D geometry, rendered as replaceable absolute-time shots."""
import os,json,math
from pathlib import Path
from functools import lru_cache
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width=16;config.frame_height=9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0B101A'
INK='#E5E9F0'; BLUE='#60A5FA'; GOLD='#F59E0B'; GREEN='#34D399'; PURPLE='#A78BFA'; DIM='#64748B'
RAW=np.array([[3,1,2],[3,2,1],[-2,1,4],[1,-3,0],[-3,-1,2],[0,2,-3]],dtype=float)
CENT=RAW-RAW.mean(axis=1)[:,None]
E1=np.array([1,-1,0])/np.sqrt(2);E2=np.array([1,1,-2])/np.sqrt(6);N=np.ones(3)/np.sqrt(3)
@lru_cache(maxsize=256)
def template(s,size,color):return Text(s,font='Malgun Gothic',font_size=size,color=color,line_spacing=.85)
def tx(s,x=0,y=0,size=27,color=INK,width=14):
 m=template(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def blend(t,a,b):
 q=np.clip((t-a)/(b-a),0,1);return q*q*(3-2*q)
def ln(a,b,c=DIM,w=1,opacity=1):return Line(a,b,color=c,stroke_width=w).set_opacity(opacity)
def arr(a,b,c=BLUE,w=3):
 if np.linalg.norm(np.array(a)-b)<.01:return Dot(a,radius=.005,color=c)
 return Arrow(a,b,buff=0,color=c,stroke_width=w,max_tip_length_to_length_ratio=.13)
def basis(t):
 # Orthonormal camera frame: orbit around the fixed centering plane, then align to its normal.
 theta=.72+.10*np.sin(min(t,18)/8)
 alpha=(.78+.08*np.sin(t/7))*(1-blend(t,18,23))
 right=np.cos(theta)*E1+np.sin(theta)*E2
 up0=-np.sin(theta)*E1+np.cos(theta)*E2
 up=np.cos(alpha)*up0+np.sin(alpha)*N
 # Rotate within plane to make first centered vector horizontal at t=23.
 q=blend(t,18,23);phi=theta*(1-q)
 if t>=18:
  right=np.cos(phi)*E1+np.sin(phi)*E2
  up0=-np.sin(phi)*E1+np.cos(phi)*E2
  up=np.cos(alpha)*up0+np.sin(alpha)*N
 return right,up

def spatial(t):
 g=VGroup();r,u=basis(t)
 scale=.76+(1.50-.76)*blend(t,23,24.5)
 shift=np.array([-1.05,.35,0])
 def p(v):return shift+scale*np.array([np.dot(v,r),np.dot(v,u),0])
 o=p(np.zeros(3))
 plane_alpha=blend(t,8,11)
 if plane_alpha:
  corners=[p(a*E1+b*E2) for a,b in [(-4,-3),(4,-3),(4,3),(-4,3)]]
  g.add(Polygon(*corners,stroke_color=GREEN,stroke_width=1.1,fill_color=GREEN,fill_opacity=.055*plane_alpha,stroke_opacity=plane_alpha))
  for j in range(-3,4):g.add(ln(p(-4*E1+j*E2),p(4*E1+j*E2),GREEN,.65,.17*plane_alpha))
  for j in range(-4,5):g.add(ln(p(j*E1-3*E2),p(j*E1+3*E2),GREEN,.65,.17*plane_alpha))
 axes_op=(1-blend(t,18,23))*.65*blend(t,0,.8)
 if axes_op>.001:
  for i in range(3):
   v=np.eye(3)[i]*4.1
   g.add(ln(p(-v),p(v),DIM,1,axes_op),tx(f'x{i+1}',*p(v)[:2],size=19,color=DIM).set_opacity(axes_op))
 q=blend(t,8.5,11.5)
 allq=blend(t,12.3,17.4)
 for i,v in enumerate(RAW):
  if t>=24.5 and i>1:continue
  fade=1
  if t>=23 and i>1:fade=1-blend(t,23,24.5)
  if 4<t<8 and i>0:fade=.16
  if 8<=t<12 and i>0:fade=.12
  z=q if i==0 else allq
  vv=v-z*v.mean()*np.ones(3)
  if t>=23:vv=CENT[i]
  col=interpolate_color(ManimColor(BLUE),ManimColor(GREEN),z)
  if t>=23:col=BLUE if i==0 else GOLD
  if t>=28.5 and i==1:
   angle=(60+84*blend(t,28.5,31))*DEGREES
   vv=np.sqrt(2)*(np.cos(angle)*E1+np.sin(angle)*E2)
  if 12<t<18 and i>0:
   g.add(DashedLine(o,p(v),color=BLUE,stroke_width=1,dash_length=.09).set_opacity(.22))
   g.add(DashedLine(p(v),p(vv),color=GOLD,stroke_width=1,dash_length=.08).set_opacity(.35))
  g.add(arr(o,p(vv),col).set_opacity(fade*blend(t,1.1+i*.28,1.65+i*.28)))
 if 4<=t<8:
  a=np.array([3.,0,0]);b=np.array([3.,1,0]);c=RAW[0]
  for start,end,label,col in [(np.zeros(3),a,'3',BLUE),(a,b,'1',GREEN),(b,c,'2',GOLD)]:
   g.add(ln(p(start),p(end),col,3),tx(label,*(p((start+end)/2)+np.array([.25,.12,0]))[:2],size=23,color=col))
  g.add(tx('(3, 1, 2)',4.3,1.7,35,BLUE),tx('세 관측값 → 하나의 벡터',4.3,.8,24))
 if 8<=t<12:
  g.add(DashedLine(p(RAW[0]),p(CENT[0]),color=GOLD,stroke_width=2))
  g.add(tx('(3, 1, 2) − (2, 2, 2)',3.4,1.7,30,BLUE),tx('= (1, −1, 0)',3.4,.75,34,GREEN),tx('평균 2를 각 성분에서 빼기',3.4,-.05,22,GOLD))
 if 18<=t<23:
  g.add(tx('x₁ + x₂ + x₃ = 0',4.2,1.35,30,GREEN),tx('3D  →  2D',4.2,.3,37),tx('편차 벡터가 놓이는 부분공간',4.2,-.45,21,DIM))
 if t>=23:
  ang=(60+84*blend(t,28.5,31))*DEGREES
  g.add(Arc(radius=.64,start_angle=0,angle=ang,arc_center=o,color=GREEN,stroke_width=2.5))
  g.add(tx(f'{ang/DEGREES:.0f}°',*(o+np.array([.92,.42,0]))[:2],size=27,color=GREEN))
  g.add(tx('r = cos θ',4.65,1.5,36),tx(f'θ = {ang/DEGREES:.0f}°',4.65,.55,30,GOLD),tx(f'r = {np.cos(ang):.2f}',4.65,-.35,38,GREEN))
  g.add(tx('평균을 제거한 두 데이터',4.65,-1.2,21,DIM))
 g.add(Dot(o,radius=.055,color=INK))
 return g

def tools(t):
 # Continue the actual plane vectors from the previous shot; rotate back into an acute triangle.
 q=blend(t,31,34);ang=(144-112*q)*DEGREES
 move=blend(t,31,34)
 o=(1-move)*np.array([-1.05,.35,0])+move*np.array([-3.3,-1.3,0]);L=(1-move)*np.sqrt(2)*1.5+move*4.0
 b=o+L*np.array([np.cos(ang),np.sin(ang),0]);foot=np.array([b[0],o[1],0])
 g=VGroup()
 for x in np.arange(-6,6.1,1):g.add(ln([x,-2.4,0],[x,2.8,0],DIM,.65,.18))
 for y in np.arange(-2,3,.8):g.add(ln([-6,y,0],[6,y,0],DIM,.65,.18))
 g.add(arr(o,o+RIGHT*((1-move)*np.sqrt(2)*1.5+move*4.8),BLUE),arr(o,b,GOLD))
 # At t=31 this representation uses the same angle; the scale/layout transition is deliberate.
 if t>=32.5:g.add(tx('내적',3.8,2,27,GOLD),tx('u · v',3.8,1.25,30))
 g.add(tx('길이',-3.2,2.2,27,GOLD).set_opacity(blend(t,31,32.3)))
 if t>=34:
  g.add(DashedLine(b,foot,color=GREEN,stroke_width=2.5).set_opacity(blend(t,34,35)))
  g.add(tx('정사영',-.8,-1.95,27,BLUE).set_opacity(blend(t,34,35.4)))
 if t>=35.5:
  g.add(ln(foot+UP*.23,foot+UP*.23+LEFT*.23,INK,1.5),ln(foot+UP*.23+LEFT*.23,foot+LEFT*.23,INK,1.5),tx('직교',3.8,-.25,27,GREEN).set_opacity(blend(t,35.5,36.5)))
 return g

POINTS=np.array([[-2.8,-1.25],[-2.2,-.4],[-1.5,-.95],[-.8,.35],[-.2,-.1],[.5,.65],[1.1,.15],[1.7,1.3],[2.3,.9],[2.9,1.9]])
POINTS-=POINTS.mean(axis=0)
COV=POINTS.T@POINTS/(len(POINTS)-1)
vals,vecs=np.linalg.eigh(COV);PC=vecs[:,-1]
if PC[0]<0:PC=-PC
SLOPE=np.sum(POINTS[:,0]*POINTS[:,1])/np.sum(POINTS[:,0]**2)

def preview_tools(t):
 g=VGroup();o=np.array([-1.5,.25,0])
 if t<42:
  # A true 3D orthogonal decomposition projected from a fixed camera.
  r=E1;up=.65*E2+.76*N
  def p(v):return o+1.15*np.array([v@r,v@up,0])
  raw=np.array([3.,1,2]);mu=np.ones(3)*2;dev=raw-mu
  if t<40:
   g.add(arr(p(np.zeros(3)),p(raw),BLUE),arr(p(np.zeros(3)),p(mu),GOLD),arr(p(mu),p(raw),GREEN))
   g.add(tx('평균',4.3,1.4,35,GOLD),tx('상수 방향으로의 정사영',4.3,.5,25),tx('(1, 1, 1) 방향',4.3,-.25,23,DIM))
  else:
   g.add(arr(p(np.zeros(3)),p(dev),GREEN),ln(p(dev)+DOWN*.24,p(np.zeros(3))+DOWN*.24,GOLD,2))
   g.add(tx('분산',4.3,1.4,35,GREEN),tx('편차 벡터의 길이 제곱',4.3,.5,25),tx('‖u‖²',4.3,-.35,39,GREEN))
  return g
 # Explicit representation change: columns are variable vectors, rows become points.
 shift=np.array([.8,.4,0]);sc=1.35
 def p(a):return shift+sc*np.array([a[0],a[1],0])
 for y in range(-2,3):g.add(ln(p([-3.5,y]),p([3.5,y]),DIM,.6,.22))
 for x in range(-3,4):g.add(ln(p([x,-2]),p([x,2.4]),DIM,.6,.22))
 g.add(ln(p([-3.5,0]),p([3.5,0]),DIM,1),ln(p([0,-2]),p([0,2.4]),DIM,1))
 reveal=blend(t,42,43.4)
 for a in POINTS:g.add(Dot(p(a),radius=.065,color=GOLD).set_opacity(reveal))
 if t<46:
  g.add(tx('데이터 행렬',-5,2,24,DIM),tx('x       y\n−2.8  −1.25\n−2.2  −0.40\n   ⋮       ⋮',-5,.65,25),tx('열: 변수 벡터\n행: 산점도의 점',-5,-1.3,22,BLUE))
  if t>=43.5:
   g.add(ln(p([-3.3,-3.3*SLOPE]),p([3.3,3.3*SLOPE]),BLUE,3).set_opacity(blend(t,43.5,44.4)))
   for a in POINTS:g.add(DashedLine(p(a),p([a[0],a[0]*SLOPE]),color=GREEN,stroke_width=1.4).set_opacity(blend(t,44.2,45.2)))
  g.add(tx('회귀분석',4.9,2.7,28,BLUE))
 else:
  theta0=np.arctan(SLOPE);theta1=np.arctan2(PC[1],PC[0]);theta=theta0+(theta1-theta0)*blend(t,46,47.7)+.3*np.sin(PI*blend(t,46,47.7))
  v=np.array([np.cos(theta),np.sin(theta)]);w=np.array([-v[1],v[0]])
  g.add(ln(p(-v*3.6),p(v*3.6),BLUE,3))
  if t>47.7:g.add(DashedLine(p(-w*2),p(w*2),color=PURPLE,stroke_width=2).set_opacity(blend(t,47.7,48.6)))
  g.add(tx('주성분 분석',-5,1.8,30,PURPLE),tx('변동을 가장 많이\n보존하는 방향',-5,.6,24),tx('PC1',*p(v*3.2)[:2],size=23,color=BLUE))
 if t>=49:
  q=blend(t,49,50.2);g.scale(1-.08*q).set_opacity(1-.79*q)
  g.add(tx('기하학으로 바라보는 통계학',0,.35,48).set_opacity(q),tx('Geometry of Statistics',0,-.5,25,BLUE).set_opacity(q),tx('평균에서 주성분 분석까지',0,-1.15,24,DIM).set_opacity(q))
 return g

CAPS=[
'지금 보이는 것은 3차원 공간 위에 나타낸 여러 개의 벡터입니다.',
'각각의 벡터는 세 개의 관측값으로 이루어진 데이터를 나타냅니다.',
'이제 각각의 관측값에서 해당 데이터의 평균을 빼 보겠습니다.',
'흥미롭게도 서로 다른 방향과 크기를 가지고 있던 벡터들이\n모두 하나의 평면 위에 놓이게 됩니다.',
'단순한 통계적 계산이 데이터가 존재할 수 있는\n공간의 차원을 변화시킨 것입니다.',
'그리고 이렇게 만들어진 평면 위에서 두 벡터 사이의 각도를 측정하면,\n우리가 일반적으로 사용하는 상관계수와 연결되는 값을 얻을 수 있습니다.',
'그렇다면 데이터를 공간 위에 표현함으로써,\n통계학의 다른 개념들도 이해할 수 있지 않을까요?',
'이번 영상에서는 평균과 분산이라는 기본적인 통계적 개념에서 출발하여,\n회귀분석과 주성분 분석에 이르기까지, 통계학의 여러 연구 방법이\n어떠한 기하학적 구조를 통해 서로 연결되는지 살펴보겠습니다.'
]
class IntroScene(Scene):
 shot=0
 def construct(self):
  row=DATA['scenes'][self.shot];start,end=row['start'],row['end']
  clock=ValueTracker(float(start))
  def draw():
   t=clock.get_value()
   if t<31:return spatial(t)
   if t<37:return tools(t)
   if t<37.7:
    q=blend(t,37,37.7)
    return VGroup(tools(37).set_opacity(1-q),preview_tools(t).set_opacity(q))
   if 40<=t<40.5:
    q=blend(t,40,40.5)
    return VGroup(preview_tools(39.999).set_opacity(1-q),preview_tools(t).set_opacity(q))
   if 42<=t<42.6:
    q=blend(t,42,42.6)
    return VGroup(preview_tools(41.999).set_opacity(1-q),preview_tools(t).set_opacity(q))
   return preview_tools(t)
  content=always_redraw(draw)
  cap=tx(CAPS[self.shot],0,-3.65,25,width=14.5).set_z_index(30)
  if cap.height>1.18:cap.scale_to_fit_height(1.18)
  panel=Rectangle(width=16,height=1.65,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.675,0]).set_z_index(20)
  title=tx(row['title'],0,3.58,29).set_z_index(30)
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 0',0,4.15,15,DIM).set_z_index(30)
  top_panel=Rectangle(width=16,height=1.25,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,3.9,0]).set_z_index(20)
  self.add(content,top_panel,panel,cap,title,header)
  assert cap.get_bottom()[1]>-4.4 and cap.get_top()[1]<-2.85
  audit={'scene':row['id'],'start':start,'end':end,'caption_bottom':float(cap.get_bottom()[1]),'caption_top':float(cap.get_top()[1]),'caption_width':float(cap.width),'text':row['text']}
  audit_dir=Path(os.getenv('QCS_AUDIT_DIR',HERE/'audit'));audit_dir.mkdir(parents=True,exist_ok=True)
  (audit_dir/f'{row["id"]}.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
  self.play(clock.animate.set_value(float(end)),run_time=end-start,rate_func=linear)
class Shot01(IntroScene):shot=0
class Shot02(IntroScene):shot=1
class Shot03(IntroScene):shot=2
class Shot04(IntroScene):shot=3
class Shot05(IntroScene):shot=4
class Shot06(IntroScene):shot=5
class Shot07(IntroScene):shot=6
class Shot08(IntroScene):
 shot=7
 def get_moving_and_static_mobjects(self,animations):
  # Keep top-level containers live: flattening caches descendants from frame zero.
  return self.mobjects,[]
 def construct(self):
  global preview_tools,always_redraw
  original=preview_tools
  original_redraw=always_redraw
  def efficient_redraw(function):
   group=VGroup(function())
   group.add_updater(lambda mob: setattr(mob,"submobjects",[function()]))
   return group
  def adjusted(t):
   group=original(t)
   if t<40:
    # Keep the full mean/deviation triangle below the fixed chapter heading.
    VGroup(*list(group.submobjects[:3])).shift(DOWN*.55)
   if 42<=t<46:
    for mob in group:
     if isinstance(mob,Text) and mob.text.replace(' ','').replace('\n','').startswith('xy'):
      values=f"x        y\n{POINTS[0,0]:.2f}  {POINTS[0,1]:.2f}\n{POINTS[1,0]:.2f}  {POINTS[1,1]:.2f}\n   ⋮        ⋮"
      mob.become(tx(values,-5,.65,25))
   return group
  preview_tools=adjusted
  always_redraw=efficient_redraw
  try:super().construct()
  finally:
   preview_tools=original
   always_redraw=original_redraw
