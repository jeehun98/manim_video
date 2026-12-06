"""Chapter 1: one dataset, two ambient spaces; continuous absolute-time states."""
import sys,os,json,math,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from longforms.geometry_statistics.chapter_00.scene import tx,ln,arr,blend,INK,BLUE,GOLD,GREEN,PURPLE,DIM,POINTS
config.frame_width=16;config.frame_height=9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0B101A'
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
DATA=np.array([[1.,1.],[2.,3.],[3.,2.]])
X,Y=DATA.T
COLORS=[BLUE,GOLD,GREEN]
ANGLE=np.arccos(X@Y/np.linalg.norm(X)/np.linalg.norm(Y))
PROJ=(X@Y)/(X@X)*X
EX=X/np.linalg.norm(X);EY=(Y-PROJ)/np.linalg.norm(Y-PROJ)
RNG=np.random.default_rng(107)
EXTRA=RNG.uniform(.25,3.7,(97,2));ALL=np.vstack([DATA,EXTRA])

def fade(group,alpha):
 for mob in group.family_members_with_points():
  mob.set_fill(opacity=mob.get_fill_opacity()*alpha,family=False)
  mob.set_stroke(opacity=mob.get_stroke_opacity()*alpha,family=False)
 return group

def p2(a):return np.array([a[0],a[1],0.])
def mix(a,b,q):return (1-q)*np.array(a)+q*np.array(b)
def box(x,y,w,h,c,alpha=1):
 return RoundedRectangle(width=w,height=h,corner_radius=.08,stroke_color=c,stroke_width=1.4,stroke_opacity=alpha,fill_color=c,fill_opacity=.065*alpha).move_to([x,y,0])
def bracket(x,y,w,h,c=INK):
 return VGroup(*[ln([x+s*w/2-s*.13,y+h/2,0],[x+s*w/2,y+h/2,0],c,1.5) for s in [-1,1]],*[ln([x+s*w/2,y+h/2,0],[x+s*w/2,y-h/2,0],c,1.5) for s in [-1,1]],*[ln([x+s*w/2,y-h/2,0],[x+s*w/2-s*.13,y-h/2,0],c,1.5) for s in [-1,1]])
def table(t=33,offset=0,rows=0,cols=0,icons=False,reveal=False):
 g=VGroup();xs=[-1.15+offset,1.15+offset];ys=[1.8,.35,-1.1]
 g.add(tx('시험 X',xs[0],2.75,29,BLUE),tx('시험 Y',xs[1],2.75,29,GOLD))
 for i,y in enumerate(ys):
  alpha=blend(t,.5+i*.3,1.2+i*.3) if reveal else 1
  g.add(tx(chr(65+i),-3+offset,y,29,COLORS[i]).set_opacity(alpha))
  if icons:
   g.add(Circle(radius=.18,color=DIM,stroke_width=1.6).move_to([-4+offset,y+.17,0]).set_opacity(alpha),Arc(radius=.28,start_angle=0,angle=PI,color=DIM,stroke_width=1.6).move_to([-4+offset,y-.24,0]).set_opacity(alpha))
  if rows:g.add(box(offset,y,3.65,1.05,COLORS[i],rows))
  for j,x in enumerate(xs):
   if not rows:g.add(box(x,y,1.6,1.03,[BLUE,GOLD][j],.35*alpha))
   numalpha=blend(t,2+i*.22,2.65+i*.22) if reveal else 1
   g.add(tx(str(int(DATA[i,j])),x,y,37,COLORS[i] if rows>.5 else ([BLUE,GOLD][j] if cols else INK)).set_opacity(numalpha))
 if cols:
  for j,x in enumerate(xs):g.add(box(x,.35,1.72,4.05,[BLUE,GOLD][j],cols if not isinstance(cols,tuple) else cols[j]))
 return g

def pair_list(x=-4.9,ys=(1.7,.35,-1),alphas=(1,1,1)):
 return VGroup(*[tx(f'{chr(65+i)}  ({int(a)}, {int(b)})',x,ys[i],31,COLORS[i]).set_opacity(alphas[i]) for i,(a,b) in enumerate(DATA)])

def plot(origin=(-2.3,-2.1),scale=1.15,points=DATA,point_alpha=None,labels=True,guides=False,axes_alpha=1,grid_alpha=.25,axis_names=('시험 X','시험 Y')):
 o=p2(origin);g=VGroup()
 def p(a):return o+scale*p2(a)
 for k in range(1,5):
  g.add(ln(p([k,0]),p([k,4]),DIM,.65,grid_alpha*axes_alpha),ln(p([0,k]),p([4,k]),DIM,.65,grid_alpha*axes_alpha))
 g.add(arr(o,p([4.25,0]),BLUE,1.8).set_opacity(axes_alpha),arr(o,p([0,4.25]),GOLD,1.8).set_opacity(axes_alpha))
 g.add(tx(axis_names[0],*(p([4.05,0])+DOWN*.38)[:2],size=21,color=BLUE).set_opacity(axes_alpha),tx(axis_names[1],*(p([0,4.3])+RIGHT*.45)[:2],size=21,color=GOLD).set_opacity(axes_alpha))
 for k in range(1,5):
  g.add(tx(str(k),*(p([k,0])+DOWN*.23)[:2],size=15,color=DIM).set_opacity(axes_alpha),tx(str(k),*(p([0,k])+LEFT*.23)[:2],size=15,color=DIM).set_opacity(axes_alpha))
 for i,a in enumerate(points):
  alpha=1 if point_alpha is None else point_alpha[i]
  col=COLORS[i] if i<3 else DIM
  if guides and i<3:
   g.add(DashedLine(p([a[0],0]),p(a),color=col,stroke_width=1,dash_length=.10).set_opacity(.5*alpha),DashedLine(p([0,a[1]]),p(a),color=col,stroke_width=1,dash_length=.10).set_opacity(.5*alpha))
  g.add(Dot(p(a),radius=.065 if i<3 else .035,color=col).set_opacity(alpha))
  if labels and i<3:g.add(tx(f'{chr(65+i)} ({int(a[0])}, {int(a[1])})',*(p(a)+np.array([.58,.25,0]))[:2],size=22,color=col).set_opacity(alpha))
 return g

def stage_table(t):
 if t<4:
  g=table(t,icons=True,reveal=True)
  # Receive the previous chapter's subdued scatter and let it recede.
  if t<1:
   back=VGroup(*[Dot([a*1.35,b*1.35,0],radius=.05,color=GOLD) for a,b in POINTS]).set_opacity(.22*(1-blend(t,0,1)))
   g.add_to_back(back)
  return g
 move=blend(t,4,4.8);g=table(t,offset=-2.1*move,rows=.8,icons=False)
 for i in range(3):
  q=blend(t,4+i,4.8+i)
  dest=np.array([4.1,1.8-i*1.45,0]);src=np.array([-2.1*move,1.8-i*1.45,0])
  g.add(arr(src+RIGHT*1.95,dest+LEFT*.95,DIM,1.5).set_opacity(q))
  g.add(tx(f'({int(DATA[i,0])}, {int(DATA[i,1])})',*mix(src,dest,q)[:2],size=34,color=COLORS[i]).set_opacity(q))
 return g

def stage_scatter(t):
 if t<16:
  alpha=[blend(t,11,12.4),blend(t,12.5,13.8),blend(t,13.8,15)]
  g=plot(origin=(-1.7-2.1*blend(t,15,16),-2.05),scale=1.12,point_alpha=alpha,guides=True,axes_alpha=blend(t,8,10.8))
  g.add(pair_list().set_opacity(1-blend(t,15,16)))
  return g
 g=plot(origin=(-3.8,-2.05),scale=1.12,guides=False)
 if t<22:
  q=blend(t,18,19)
  bp=np.array([-3.8+2*1.12,-2.05+3*1.12,0])
  g.add(Circle(radius=.24,color=GREEN,stroke_width=1.5,stroke_opacity=q,fill_opacity=0).move_to(bp),ln(bp+RIGHT*.25,[3.35,bp[1],0],GREEN,1,q),tx('관측 대상 B',4.7,bp[1],26,GREEN).set_opacity(q))
  g.add(tx('2개의 변수 → 2개의 좌표축',3.9,-.25,26,BLUE).set_opacity(blend(t,16,17.8)),tx('3명의 학생 → 3개의 점',3.9,-1.2,26,GREEN).set_opacity(blend(t,20,21.2)))
 else:
  q=blend(t,24,26)*(1-blend(t,27.5,29))
  for a in EXTRA[:30]:g.add(Dot([-3.8+a[0]*1.12,-2.05+a[1]*1.12,0],radius=.045,color=DIM).set_opacity(q*.8))
  g.add(tx('분포와 변수 사이의 관계',4.3,1.5,29),tx('관측 대상이 늘어나도\n좌표축은 두 개',4.3,.35,25,DIM))
  g.add(tx('추가 점은 설명을 위한 별도 예시',4.3,-1.4,18,DIM).set_opacity(q))
 return g

def stage_regroup(t):
 if t<33:
  q=blend(t,29,32.3)
  old=plot(origin=(-3.8,-2.05),scale=1.12,point_alpha=[1-q]*3).set_opacity(1-q)
  new=fade(table(33),q)
  g=VGroup(old,new)
  for i,(a,b) in enumerate(DATA):
   source=np.array([-3.8+a*1.12,-2.05+b*1.12,0]);dest=np.array([0,1.8-i*1.45,0])
   g.add(tx(f'({int(a)}, {int(b)})',*mix(source,dest,q)[:2],size=30,color=COLORS[i]).set_opacity(np.sin(PI*q)))
  return g
 row_alpha=blend(t,33,34)*(1-blend(t,34.5,36))
 g=table(t,rows=row_alpha,cols=(blend(t,36,37.5),blend(t,37.5,39)))
 g.add(tx('행: 한 사람의 두 시험 점수',-4.2,-2.3,22,DIM).set_opacity(row_alpha),tx('열: 한 시험의 세 사람 점수',3.2,-2.3,22,BLUE).set_opacity(blend(t,36,39)))
 return g

def column_vector(values,x,y=.55,color=BLUE,label='x',size=33):
 g=VGroup(tx(label,x,y+1.65,28,color),bracket(x,y,1.35,2.65,color))
 for i,value in enumerate(values):g.add(tx(str(int(value)),x,y+(.85-i*.85),size,color))
 return g

def stage_columns(t):
 q=blend(t,40,42.5)
 g=fade(table(40,cols=(1,1)),1-q)
 for j,values in enumerate(DATA.T):
  start=-1.15 if j==0 else 1.15;end=-3.4 if j==0 else 3.4
  x=(1-q)*start+q*end
  g.add(column_vector(values,x,color=[BLUE,GOLD][j],label=['시험 X · x','시험 Y · y'][j]).set_opacity(q))
 g.add(tx('x, y ∈ ℝ³',0,-2.35,30).set_opacity(blend(t,42,43.2)))
 return g

def camera(t,align=0):
 phi=(32+18*np.sin((t-44)/9))*DEGREES;el=22*DEGREES
 r=np.array([np.cos(phi),-np.sin(phi),0]);u=np.array([-np.sin(phi)*np.sin(el),-np.cos(phi)*np.sin(el),np.cos(el)])
 if align:
  r=mix(r,EX,align);r/=np.linalg.norm(r)
  u=mix(u,EY,align);u-=r*(u@r);u/=np.linalg.norm(u)
 return r,u

def observation(t,origin=(-.7,-1.35),scale=.95,alpha_x=1,alpha_y=1,reveal=False,align=0,labels=True,extras=False):
 r,u=camera(t,align);o=p2(origin);g=VGroup()
 def p(v):return o+scale*np.array([v@r,v@u,0])
 axis_op=(1-align)*.8
 for i,name in enumerate('ABC'):
  v=np.eye(3)[i]*3.8
  alpha=blend(t,44+i*.65,44.7+i*.65) if reveal else 1
  g.add(arr(o,p(v),DIM,1.7).set_opacity(alpha*axis_op),tx(name,*(p(v)+np.array([.15,.14,0]))[:2],size=22,color=DIM).set_opacity(alpha*axis_op))
 for k in range(1,5):
  g.add(ln(p(np.array([k,0.,0.])),p(np.array([k,3.8,0.])),DIM,.7,.22*axis_op),ln(p(np.array([0.,k,0.])),p(np.array([3.8,k,0.])),DIM,.7,.22*axis_op))
 for v,col,a,start in [(X,BLUE,alpha_x,46.2),(Y,GOLD,alpha_y,47.3)]:
  q=blend(t,start,start+1.05) if reveal else 1
  endpoint=v*q
  g.add(arr(o,p(endpoint),col,3.7).set_opacity(a))
  if labels and q>.8:
   label='X (1, 2, 3)' if col==BLUE else 'Y (1, 3, 2)'
   off=UP*.25 if col==BLUE else LEFT*.9+DOWN*.1
   g.add(tx(label,*(p(v)+off)[:2],size=23,color=col).set_opacity(a))
  if extras:
   foot=v.copy();foot[2]=0
   g.add(DashedLine(p(v),p(foot),color=col,stroke_width=1,dash_length=.12).set_opacity(.45*a*(1-align)))
 g.add(Dot(o,radius=.055,color=INK))
 return g,p

def stage_observation(t):
 g,p=observation(t,reveal=True,extras=True)
 g.add(tx('좌표축 A · B · C',4.4,1.5,29),tx('세 학생이 좌표 성분을 결정',4.4,.55,24,DIM),tx('두 시험은 두 벡터가 됩니다',4.4,-.6,25))
 return g

def stage_compare(t):
 q=blend(t,49,50.6)
 g=plot(origin=(-6.4,-1.65),scale=.82,labels=False)
 h,_=observation(t,origin=(3.8,-.8),scale=.7,labels=False)
 g.add(h,tx('변수 공간',-4.5,2.6,29,BLUE),tx('관측 공간',4.1,2.6,29,GREEN),ln([0,-2.55,0],[0,2.8,0],DIM,.8,.4))
 g.add(tx('2D',-4.5,-2.25,33,BLUE),tx('3D',4.1,-2.25,33,GREEN))
 g.add(tx('2개의 변수 → 두 좌표축',-4.5,1.95,21,DIM),tx('3명의 학생 → 세 좌표축',4.1,1.95,21,DIM))
 g.add(tx('3개의 관측점',-4.5,-2.72,20),tx('2개의 변수 벡터',4.1,-2.72,20))
 return g

def stage_hundred(t):
 if t<58.5:n=3+int(7*blend(t,57,58.5))
 elif t<61:n=10+int(90*blend(t,58.5,61))
 else:n=100
 g=plot(origin=(-6.4,-1.65),scale=.82,points=ALL[:n],labels=False)
 g.add(tx('변수 공간 · 2D',-4.5,2.65,28,BLUE),tx(f'관측 공간 · {n}D',4,2.65,28,GREEN))
 # A complete component strip for each of the n coordinates; no fictitious spatial axes.
 height=3.75;unit=height/n
 for j,col in enumerate([BLUE,GOLD]):
  for i in range(n):
   value=ALL[i,j];opacity=.22+.6*value/4
   g.add(Rectangle(width=1.05,height=unit*.83,stroke_width=0,fill_color=col,fill_opacity=opacity).move_to([3.05+j*1.75,.25+height/2-(i+.5)*unit,0]))
  g.add(bracket(3.05+j*1.75,.25,1.35,height+.16,DIM),tx(['X','Y'][j],3.05+j*1.75,-2,26,col))
 g.add(tx(f'{n}개의 점 · ℝ²',-4.5,-2.45,24),tx(f'두 개의 {n}성분 벡터 · ℝ'+str(n).translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')),4,-2.5,23),tx('성분 배열을 나타낸 도식',4,-2.87,17,DIM))
 return g

def stage_general(t):
 g=VGroup();ox=-1.6;oy=.35;cw=.95;ch=.65
 for i in range(6):
  for j in range(4):g.add(box(ox+(j-1.5)*cw,oy+(2.5-i)*ch,.82,.55,DIM,.26))
 g.add(bracket(ox,oy,4.15,4.15,DIM),tx('p개의 변수',ox,2.9,27),tx('n개의 관측값',-5.35,.35,24,DIM))
 rowy=oy+.5*ch;colx=ox+.5*cw
 a=blend(t,64,65.5);b=blend(t,66,67.5)
 g.add(box(ox,rowy,3.8,.59,BLUE,a),box(colx,oy,.88,3.85,GOLD,b))
 g.add(ln([.5,rowy,0],[2.3,rowy,0],BLUE,1.4,a),tx('한 관측 대상의 모든 변수',4.25,1.55,25,BLUE).set_opacity(a),tx('행 벡터 rᵢ ∈ ℝᵖ',4.25,.85,29,BLUE).set_opacity(a))
 g.add(ln([colx,-1.7,0],[colx,-2.2,0],GOLD,1.4,b),ln([colx,-2.2,0],[2.3,-2.2,0],GOLD,1.4,b),tx('한 변수의 모든 관측값',4.25,-.65,25,GOLD).set_opacity(b),tx('열 벡터 cⱼ ∈ ℝⁿ',4.25,-1.4,29,GOLD).set_opacity(b))
 g.add(tx('D ∈ ℝⁿˣᵖ',-1.6,-2.55,28))
 return g

def stage_geometry(t):
 align=blend(t,72,74)
 g,p=observation(t,origin=(-3.0,-.5),scale=.95,align=align,labels=False)
 o=p(np.zeros(3))
 if t<74:
  g.add(tx('x = (1, 2, 3)',4.25,1.5,30,BLUE),tx('y = (1, 3, 2)',4.25,.5,30,GOLD))
 if t>=74:
  a=blend(t,74,75.2)
  g.add(ln(o+DOWN*.28,p(X)+DOWN*.28,BLUE,1.8,a),tx('길이  ‖x‖ = √14',4.2,1.9,29,BLUE).set_opacity(a))
 if t>=75.5:
  b=blend(t,75.5,76.6)
  g.add(Arc(radius=.72,start_angle=0,angle=ANGLE,arc_center=o,color=GREEN,stroke_width=2).set_opacity(b),tx(f'각도  θ ≈ {ANGLE/DEGREES:.1f}°',4.2,.7,29,GREEN).set_opacity(b))
 if t>=77:
  c=blend(t,77,78.3)
  g.add(arr(o,p(PROJ),GOLD,5).set_opacity(c),DashedLine(p(Y),p(PROJ),color=GREEN,stroke_width=2,dash_length=.1).set_opacity(c))
  f=p(PROJ);g.add(ln(f+UP*.17,f+UP*.17+LEFT*.17,INK,1,c),ln(f+UP*.17+LEFT*.17,f+LEFT*.17,INK,1,c))
  g.add(tx('정사영  projₓ y = (13/14)x',4.2,-.55,27,GOLD).set_opacity(c))
 return g

def stage_mean(t):
 g,p=observation(t,origin=(-2.5,-1.3),scale=1.06,alpha_y=1-blend(t,79,80.3),labels=False,extras=True)
 g.add(tx('x = (1, 2, 3)',3.65,1.5,34,BLUE),tx('평균을 구한다는 것은?',3.65,.35,29,GOLD),tx('세 관측값을 가진 하나의 벡터',3.65,-.65,23,DIM))
 return g

STAGES=[(0,stage_table),(8,stage_scatter),(29,stage_regroup),(40,stage_columns),(44,stage_observation),(49,stage_compare),(57,stage_hundred),(62,stage_general),(70,stage_geometry),(79,stage_mean)]
def draw(t):
 idx=max(i for i,(start,_) in enumerate(STAGES) if start<=t)
 start,fn=STAGES[idx]
 # A brief dissolve preserves the object/state handoff at representation changes.
 if idx and t<start+.55:
  q=blend(t,start,start+.55)
  return VGroup(fade(STAGES[idx-1][1](start-1e-5),1-q),fade(fn(t),q))
 return fn(t)

class ChapterScene(Scene):
 shot=0
 def get_moving_and_static_mobjects(self,animations):return self.mobjects,[]
 def construct(self):
  row=META['scenes'][self.shot];clock=ValueTracker(float(row['start']))
  content=VGroup(draw(clock.get_value()))
  content.add_updater(lambda mob:setattr(mob,'submobjects',[draw(clock.get_value())]))
  captext='\n'.join(textwrap.wrap(row['text'],width=49,break_long_words=False,break_on_hyphens=False))
  cap=tx(captext,0,-3.65,25,width=14.5).set_z_index(30)
  if cap.height>1.18:cap.scale_to_fit_height(1.18)
  bottom=Rectangle(width=16,height=1.65,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.675,0]).set_z_index(20)
  top=Rectangle(width=16,height=1.25,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,3.9,0]).set_z_index(20)
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 1',0,4.15,15,DIM).set_z_index(30)
  title=tx(row['title'],0,3.58,29).set_z_index(30)
  self.add(content,top,bottom,cap,header,title)
  assert cap.get_bottom()[1]>-4.4 and cap.get_top()[1]<-2.85
  audit=dict(scene=row['id'],start=row['start'],end=row['end'],caption_bottom=float(cap.get_bottom()[1]),caption_top=float(cap.get_top()[1]),caption_width=float(cap.width),text=row['text'])
  ad=Path(os.getenv('QCS_AUDIT_DIR',HERE/'audit'));ad.mkdir(parents=True,exist_ok=True)
  (ad/f'{row["id"]}.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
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
class Shot10(ChapterScene):shot=9
class Shot11(ChapterScene):
 shot=10
 def construct(self):
  global stage_hundred,STAGES
  original=stage_hundred
  previous_stages=STAGES
  def layout(t):
   group=original(t)
   group[-1].become(tx('성분 배열 도식\n100차원 공간의\n직접 그림이 아님',6.5,.35,17,DIM,width=2.3))
   return group
  stage_hundred=layout
  STAGES=[(start,layout if fn is original else fn) for start,fn in STAGES]
  try:super().construct()
  finally:
   stage_hundred=original
   STAGES=previous_stages
class Shot12(ChapterScene):shot=11
class Shot13(ChapterScene):shot=12
class Shot14(ChapterScene):shot=13
