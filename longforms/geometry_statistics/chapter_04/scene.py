"""Covariance as an inner product on the centered data plane."""
import sys,os,json,textwrap,math
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from longforms.geometry_statistics.chapter_00.scene import tx,ln,arr,blend,INK,BLUE,GOLD,GREEN,PURPLE,DIM
from longforms.geometry_statistics.chapter_01.scene import fade,box,bracket,mix
from longforms.geometry_statistics.chapter_02.scene import eq
config.frame_width=16;config.frame_height=9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#0B101A';config.tex_dir=str(ROOT/'media/geometry_statistics_04/Tex')
META=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
RED='#F08080';U=np.array([-1.,0,1]);V=np.array([-1.,1,0]);Q2=U/np.sqrt(2);Q3=np.array([1.,-2,1])/np.sqrt(6)
def pt(x,y):return np.array([x,y,0.])
def fmt(x):return '0' if abs(x)<1e-6 else f'{x:g}'
def vec(theta=60,a=1):
 r=np.deg2rad(theta);return a*np.sqrt(2)*(np.cos(r)*Q2-np.sin(r)*Q3)
def planar(v):return np.array([v@Q2,-v@Q3,0.])
def plane(o=(-3.5,-.6),scale=1.55,extent=(2.1,1.4),grid=True):
 o=pt(*o);g=VGroup();ex,ey=extent
 def p(v):return o+scale*planar(v)
 if grid:
  for x in np.arange(-ex,ex+.01,.5):g.add(ln(o+scale*pt(x,-ey),o+scale*pt(x,ey),GREEN,.65,.16))
  for y in np.arange(-ey,ey+.01,.5):g.add(ln(o+scale*pt(-ex,y),o+scale*pt(ex,y),GREEN,.65,.16))
  g.add(ln(o+scale*pt(-ex,0),o+scale*pt(ex,0),GREEN,1,.5))
 return g,p,o

def vectors(theta=60,a=1,o=(-3.5,-.6),scale=1.55,angle=False,projection=False,grid=True):
 g,p,origin=plane(o,scale,grid=grid);v=vec(theta,a);end=p(v);end_u=p(U)
 g.add(arr(origin,end_u,BLUE,3.8),arr(origin,end,GOLD,3.8),Dot(origin,radius=.055,color=INK))
 g.add(tx('u',*(end_u+pt(.25,-.15))[:2],size=27,color=BLUE),tx('v' if abs(a-1)<1e-8 else f'{a:.2f}v',*(end+pt(.25,.18))[:2],size=27,color=GOLD))
 if angle:
  g.add(Arc(radius=.6,start_angle=0,angle=np.deg2rad(theta),arc_center=origin,color=GREEN,stroke_width=2.4),tx(f'{theta:.0f}°',*(origin+pt(.85,.35))[:2],size=24,color=GREEN))
 if projection:
  foot=origin+RIGHT*(end-origin)[0];color=GREEN if np.cos(np.deg2rad(theta))>=0 else RED
  if np.linalg.norm(end-foot)>.01:g.add(DashedLine(end,foot,color=GOLD,stroke_width=1.3,dash_length=.08))
  if np.linalg.norm(foot-origin)>.01:g.add(ln(origin,foot,color,6,.85))
 return g,p,origin

def opening(t):
 g,p,o=vectors();g.add(tx('시험 X',4,2.2,26,BLUE),eq(r'\mathbf x=(1,2,3)^T',4,1.55,34,BLUE,width=7),eq(r'\mathbf u=(-1,0,1)^T',4,.75,34,BLUE,width=7),tx('시험 Y',4,-.2,26,GOLD),eq(r'\mathbf y=(1,3,2)^T',4,-.85,34,GOLD,width=7),eq(r'\mathbf v=(-1,1,0)^T',4,-1.65,34,GOLD,width=7),tx('동일한 편차 부분공간',-3.5,-2.55,25,GREEN))
 return g

def table(t):
 a=blend(t,11,12.5);w=(1-a)*U+a*V;prod=U*w;g=VGroup()
 g.add(tx('관측 대상',-5.8,2.65,23),tx('X의 편차',-3.6,2.65,25,BLUE),tx('X의 편차',.1,2.65,25,BLUE).set_opacity(1-a),tx('Y의 편차',.1,2.65,25,GOLD).set_opacity(a),tx('곱',4.8,2.65,25))
 for i,(u,v,z) in enumerate(zip(U,w,prod)):
  y=1.55-i*1.25;g.add(tx('ABC'[i],-5.8,y,27),box(-3.6,y,1.8,.85,BLUE),tx(fmt(u),-3.6,y,36,BLUE),tx('×',-1.8,y,28),box(.1,y,1.8,.85,BLUE if a<.5 else GOLD),tx(fmt(round(v,2)),.1,y,36,BLUE if a<.5 else GOLD),tx('=',2.3,y,28),tx(fmt(round(z,2)),4.8,y,36,GREEN if z>0 else INK))
 g.add(ln(pt(3.8,-1.75),pt(5.8,-1.75),DIM,1),tx('합',2.3,-2.2,25),tx(fmt(round(sum(prod),2)),4.8,-2.2,37,GREEN),tx('곱하는 두 번째 대상만 변경',-3,-2.25,23,DIM))
 return g

def scatter(t):
 o=pt(-3.4,.15);s=1.22;g=VGroup();negative=t>=23
 for sx,sy in [(1,1),(-1,-1),(1,-1),(-1,1)]:
  col=GREEN if sx*sy>0 else RED;alpha=.07 if (sx*sy<0)==negative else .025
  g.add(Rectangle(width=2.4,height=2.4,stroke_width=0,fill_color=col,fill_opacity=alpha).move_to(o+pt(sx*1.2,sy*1.2)))
  g.add(tx('+' if sx*sy>0 else '−',*(o+pt(sx*1.95,sy*1.95))[:2],size=30,color=col))
 for i in [-1,1]:
  g.add(ln(o+pt(i*s,-2.5),o+pt(i*s,2.5),DIM,.6,.25),ln(o+pt(-2.5,i*s),o+pt(2.5,i*s),DIM,.6,.25))
 g.add(ln(o+LEFT*2.7,o+RIGHT*2.7,INK,1.4,.65),ln(o+DOWN*2.7,o+UP*2.7,INK,1.4,.65),tx('X의 편차',-1,-.2,22,BLUE),tx('Y의 편차',-3.25,3,22,GOLD),Dot(o,radius=.045,color=INK))
 pairs=[(-1,-1),(1,1)] if not negative else [(-1,1),(1,-1)]
 for x,y in pairs:
  col=GREEN if x*y>0 else RED;center=o+pt(x*s/2,y*s/2)
  g.add(Rectangle(width=s,height=s,stroke_color=col,stroke_width=1.5,fill_color=col,fill_opacity=.16).move_to(center),Dot(o+pt(x*s,y*s),radius=.075,color=col),tx('+1' if x*y>0 else '−1',*center[:2],size=27,color=col))
 g.add(tx('관측 대상별 편차 좌표',3.9,2.25,27),tx('두 편차의 부호',3.9,1.2,25,DIM),tx('같음' if not negative else '다름',3.9,.35,37,GREEN if not negative else RED),eq(r'(-1)(-1)=+1' if not negative else r'(-1)(+1)=-1',3.9,-.85,34,GREEN if not negative else RED,width=6),tx('면적 = 곱의 절댓값',3.9,-1.8,23,DIM),tx('색과 부호 = 양·음의 기여',3.9,-2.4,23,DIM))
 return g

def contributions(t):
 restore=blend(t,33.5,35);w=(1-restore)*np.array([-1.,2,-1])+restore*V;products=U*w;g=VGroup()
 g.add(tx('상쇄되는 예시' if restore<.999 else '기존 시험 데이터',0,2.75,28,GOLD if restore<.999 else INK),eq(r'\mathbf u=(-1,0,1)^T',-3.8,1.95,31,BLUE,width=6),eq(r'\mathbf v=(-1,2,-1)^T' if restore<.001 else r'\mathbf v=(-1,1,0)^T' if restore>.999 else r'\mathbf v\ \longrightarrow\ (-1,1,0)^T',3.8,1.95,31,GOLD,width=7))
 g.add(ln(pt(-6.2,0),pt(6.2,0),DIM,1.4))
 for i,z in enumerate(products):
  cancel=blend(t,30.5,32)*(1-restore);x=(-3.8+i*3.8)*(1-cancel);col=GREEN if z>0 else RED if z<0 else DIM;shown=z*(1-cancel)
  if abs(shown)>.001:g.add(Rectangle(width=.9,height=abs(shown)*1.35,stroke_width=0,fill_color=col,fill_opacity=.75).move_to([x,shown*.675,0]))
  g.add(tx('ABC'[i],-3.8+i*3.8,-2.05,24),tx(fmt(round(z,2)),x,(shown*1.35+.3 if z>=0 else shown*1.35-.3),27,col).set_opacity(1-cancel))
 if cancel>.99:g.add(tx('0',0,.4,39,INK))
 g.add(eq(r'1+0+(-1)=0' if restore<.001 else r'1+0+0=1' if restore>.999 else r'\text{ }',0,-2.5,37,GREEN,width=12))
 return g

def covariance(t):
 g=VGroup(eq(r'\sum_{i=1}^{n}(x_i-\bar x)(y_i-\bar y)',0,2.1,43,width=14),tx('관측값의 개수에서 1을 뺀 값으로 나누기',0,1.05,26,DIM))
 g.add(eq(r'\boxed{s_{xy}=\frac{\sum_{i=1}^{n}(x_i-\bar x)(y_i-\bar y)}{n-1}}',0,-.1,45,width=14).set_opacity(blend(t,39,40.5)),eq(r's_{xy}=\frac{1+0+0}{3-1}=\frac12=0.5',0,-1.65,41,GREEN,width=13).set_opacity(blend(t,41,42.5)),tx('표본공분산 · Sample Covariance',0,-2.6,25,GREEN).set_opacity(blend(t,42,43)))
 return g

def inner(t):
 g=VGroup();rows=[1.8,.65,-.5]
 g.add(bracket(-3.9,.65,1.7,3.5,BLUE),bracket(0,.65,1.7,3.5,GOLD),tx('u',-3.9,-1.5,29,BLUE),tx('v',0,-1.5,29,GOLD))
 for i,y in enumerate(rows):
  g.add(tx(fmt(U[i]),-3.9,y,37,BLUE),tx(fmt(V[i]),0,y,37,GOLD),tx('×',-1.95,y,27,GREEN))
 g.add(eq(r'u_1v_1+u_2v_2+\cdots+u_nv_n',4.5,1.6,31,width=6),eq(r'=\ \mathbf u\cdot\mathbf v',4.5,.35,42,GREEN,width=6).set_opacity(blend(t,48,50)),eq(r'\boxed{s_{xy}=\frac{\mathbf u\cdot\mathbf v}{n-1}}',3.9,-1.6,41,width=7).set_opacity(blend(t,50,52)),tx('성분별 곱의 합 = 내적',0,-2.6,25,DIM))
 return g

def unify(t):
 g=VGroup();g.add(ln(pt(0,-2.6),pt(0,2.8),DIM,1,.45),tx('분산',-3.8,2.8,28,BLUE),tx('공분산',3.8,2.8,28,GOLD))
 for x in [-5.4,2.2]:
  origin=pt(x,-.4);g.add(ln(origin+LEFT*.25,origin+RIGHT*3.4,DIM,1,.5),ln(origin+DOWN*.25,origin+UP*2.65,DIM,1,.5))
  if x<0:
   end=origin+pt(2.3,2.3);g.add(arr(origin,end,BLUE,3.5),tx('u',*(end+pt(.2,0))[:2],size=26,color=BLUE),eq(r'\|\mathbf u\|^2=\mathbf u\cdot\mathbf u',-3.8,-1.35,34,BLUE,width=7))
  else:
   g.add(arr(origin,origin+RIGHT*2.8,BLUE,3.5),arr(origin,origin+pt(1.4,2.425),GOLD,3.5),Arc(radius=.55,angle=PI/3,arc_center=origin,color=GREEN,stroke_width=2),eq(r'\mathbf u\cdot\mathbf v',3.8,-1.35,34,GOLD,width=7))
 g.add(eq(r's_x^2=\frac{\mathbf u\cdot\mathbf u}{n-1}=1',-3.8,-2.25,35,BLUE,width=7),eq(r's_{xy}=\frac{\mathbf u\cdot\mathbf v}{n-1}=0.5',3.8,-2.25,35,GOLD,width=7).set_opacity(blend(t,61,63)))
 return g

def turning(t):
 if t<78:theta=60-30*blend(t,75.5,77.5)
 elif t<81:theta=30+90*blend(t,78,80)
 else:theta=120-30*blend(t,81,82)
 g,p,o=vectors(theta,o=(-2.6,-.5),scale=1.6,angle=True,projection=True)
 cov=float(U@vec(theta)/2);col=GREEN if cov>1e-5 else RED if cov< -1e-5 else INK
 g.add(tx('길이 고정 · 편차 평면 안의 회전',-2.8,-2.65,23,DIM),tx('표본공분산',4.4,2.2,26),tx(f'{cov:.3f}',4.4,1.25,49,col),eq(r's_{xy}=\cos\theta',4.4,.15,37,width=6),tx('양수' if cov>1e-5 else '음수' if cov< -1e-5 else '직교 → 0',4.4,-1,30,col),tx('u의 방향 · 두 벡터의 길이 고정',4.1,-2,22,DIM,width=7))
 if abs(theta-90)<.01:g.add(tx('0은 독립을 뜻하지 않습니다',4.4,-2.65,20,DIM,width=6))
 return g

def factors(t):
 theta=90-30*blend(t,85,86);g,p,o=vectors(theta,o=(-3.7,-1.25),scale=1.45,angle=True)
 endu=p(U);endv=p(vec(theta));normal=pt(-np.sin(np.deg2rad(theta)),np.cos(np.deg2rad(theta)))
 g.add(ln(o+DOWN*.3,endu+DOWN*.3,BLUE,1.8),eq(r'\|\mathbf u\|',-2.7,-1.95,28,BLUE))
 g.add(ln(o+normal*.25,endv+normal*.25,GOLD,1.8),eq(r'\|\mathbf v\|',-4.4,.5,28,GOLD))
 g.add(eq(r'\mathbf u\cdot\mathbf v=\|\mathbf u\|\,\|\mathbf v\|\cos\theta',2.8,2.3,36,width=8),eq(r's_{xy}=\frac{\|\mathbf u\|\,\|\mathbf v\|\cos\theta}{n-1}',2.8,.7,42,width=8),tx('첫 번째 길이',.8,-1,24,BLUE),tx('두 번째 길이',4.8,-1,24,GOLD),tx('각도의 코사인',2.8,-2.1,26,GREEN))
 return g

def scaling(t):
 # Raw data doubles first; centered vector follows the same positive unit scale.
 a=1+blend(t,93,103);g,p,o=vectors(60,a,o=(-4,-1.55),scale=1.15,angle=True,projection=True)
 g.add(tx('X 고정 · 측정 단위만 변경',-3.5,2.75,26),tx(f'Y의 배율  {a:.2f}배',3.6,2.7,29,GOLD),tx('변환된 관측값',3.6,1.8,24,DIM),tx(f'y′ = ({a:.2f}, {3*a:.2f}, {2*a:.2f})',3.6,1.05,29,GOLD,width=7),tx(f'변환된 평균  {2*a:.2f}',3.6,.2,24,GOLD),tx(f'v′ = ({-a:.2f}, {a:.2f}, 0)',3.6,-.65,29,GOLD,width=7),tx(f'공분산  {a:.2f} × 0.5 = {a*.5:.2f}',3.6,-1.8,30,GREEN,width=7),tx('각도 60° 그대로 · 공분산은 배율만큼',0,-2.65,26,GREEN))
 return g

def compare(t):
 g=VGroup()
 for a,x,label in [(1,-5,'기존 데이터'),(2,1.6,'단위 변환 후')]:
  h,p,o=vectors(60,a,o=(x,-.55),scale=.95,angle=True,grid=False);g.add(h,tx(label,x+1.3,2.65,26),eq(r's_{xy}='+f'{a*.5:.1f}',x+1.3,-1.35,36,GREEN,width=5))
 g.add(eq(r's_{xy}=\frac{\|\mathbf u\|\,\|\mathbf v\|\cos\theta}{n-1}',0,-2.35,40,width=12))
 if t>=110:
  g.add(tx('길이는 두 배 · 각도는 60° 그대로',0,3.05,21,GREEN).set_opacity(blend(t,110,111)))
 return g

STAGES=[(0,opening),(4,table),(15,scatter),(29,contributions),(38,covariance),(45,inner),(54,unify),(75,turning),(85,factors),(92,scaling),(105,compare)]
def draw(t):
 i=max(i for i,(s,_) in enumerate(STAGES) if s<=t);start,fn=STAGES[i]
 if i and t<start+.5:
  a=blend(t,start,start+.5);return VGroup(fade(STAGES[i-1][1](start-1e-5),1-a),fade(fn(t),a))
 return fn(t)

CAP_LINES={3:'동일한 관측 대상에 대해 두 변수의 값이 모두 자신의 평균보다 크거나,\n모두 평균보다 작다면, 두 편차의 곱은 양수가 됩니다.',5:'이러한 곱들을 모두 더하면, 두 변수가 평균을 기준으로 같은 방향으로 변동하는 성분과\n반대 방향으로 변동하는 성분을 함께 고려할 수 있습니다.',11:'분산은 자기 자신과의 내적을 통해 하나의 변수가 가지는 변동의 크기를 측정하고,\n공분산은 서로 다른 벡터 사이의 내적을 통해 두 변수의 공동 변동을 측정합니다.'}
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
  header=tx('GEOMETRY OF STATISTICS  /  CHAPTER 4',0,4.15,15,DIM).set_z_index(30);title=tx(row['title'],0,3.58,29).set_z_index(30)
  self.add(content,top,bottom,cap,header,title)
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
class Shot10(ChapterScene):shot=9
class Shot11(ChapterScene):shot=10
class Shot12(ChapterScene):shot=11
class Shot13(ChapterScene):shot=12
class Shot14(ChapterScene):shot=13
class Shot15(ChapterScene):shot=14
class Shot16(ChapterScene):shot=15
class Shot17(ChapterScene):shot=16
class Shot18(ChapterScene):shot=17
class Shot19(ChapterScene):shot=18
