"""Softmax chapter 5: exact 79-second independent scenes."""
import os,sys,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists():os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
import manim.utils.tex_file_writing as tex_writer
_compile_tex=tex_writer.compile_tex
def compile_checked(tex_file,compiler,output_format):
    try:return _compile_tex(tex_file,compiler,output_format)
    except ValueError:
        produced=tex_file.with_suffix(output_format)
        log=tex_file.with_suffix('.log').read_text(encoding='utf-8',errors='replace')
        if produced.exists() and produced.stat().st_size>0 and 'Output written on' in log and not any(line.startswith('!') for line in log.splitlines()):return produced
        raise
tex_writer.compile_tex=compile_checked
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#10151D'
BLUE='#7B9FCC';GOLD='#C7AC72';GREEN='#5EB5A0';INK='#ECEAE3';DIM='#93A0AE';RED='#D88D78'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def txt(s,x=0,y=0,size=28,color=INK):return text(s,x,y,size,color)
def tex(s,x=0,y=0,size=36,color=INK):
 obj=MathTex(s,font_size=size,color=color)
 limit=14.8-2*abs(x)
 if obj.width>limit:obj.scale_to_fit_width(limit)
 return obj.move_to([x,y,0])
def box(label,x,y,w=2.5,h=1.1,color=BLUE):
 return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.12,stroke_color=color,fill_color=color,fill_opacity=.07),txt(label,size=30,color=color)).move_to([x,y,0])
def bars(values,x=0,base=-.5,width=5,scale=.55,labels=None,percent=False,color=BLUE):
 g=VGroup(Line([x-width/2,base,0],[x+width/2,base,0],color=DIM,stroke_opacity=.5))
 for i,v in enumerate(values):
  xx=x+(i-1)*width/3;h=max(abs(v)*scale,.008)
  g.add(Rectangle(width=width/5,height=h,stroke_width=0,fill_opacity=1,fill_color=RED if v<0 else color).move_to([xx,base+np.sign(v)*h/2,0]))
  label=f'{100*v:.1f}%' if percent else f'{v:g}'
  g.add(txt(label,xx,base+v*scale+(.3 if v>=0 else -.3),27,RED if v<0 else INK))
  if labels:g.add(txt(labels[i],xx,base+2.9,23,DIM))
 return g

PURPLE='#A997CD'
SCORES=np.array([3.,2.,1.])
def entropy(p):return -sum(float(v)*np.log(float(v)) for v in p if v>0)
def optimum(T=1):
 z=SCORES/T;w=np.exp(z-z.max());return w/w.sum()
def value(p,kind='J',T=1):
 e=float(np.dot(p,SCORES));h=entropy(p)
 return e if kind=='E' else h if kind=='H' else float(np.dot(p,[0.,1.,2.]))-T*h if kind=='F' else e+T*h
def project(p,z=0,x=0,y=0,scale=1,height=.9):
 a,b,c=p;return np.array([x+scale*3*(c-b),y+scale*(.3*a-1.8*(b+c)+height*z),0])
def triangle(x=0,y=0,scale=1):
 pts=[project(p,x=x,y=y,scale=scale) for p in np.eye(3)]
 return Polygon(*pts,stroke_color=GREEN,stroke_width=1.3,fill_color=GREEN,fill_opacity=.035)
def flat(p,x=0,y=0,scale=1):
 a,b,c=p;return np.array([x+scale*3*(c-b),y+scale*(2.4*a-1.6*(b+c)),0])
def simplex(x=0,y=0,scale=1):
 return Polygon(*[flat(p,x,y,scale) for p in np.eye(3)],stroke_color=GREEN,fill_color=GREEN,fill_opacity=.05)
def mesh(kind='J',T=1,x=0,y=0,scale=1,height=.9):
 color=BLUE if kind=='E' else GOLD if kind=='H' else PURPLE
 g=VGroup()
 for axis in range(3):
  for fixed in np.linspace(0,1,13):
   pts=[]
   for t in np.linspace(0,1-fixed,36):
    p=np.zeros(3);p[axis]=fixed;p[(axis+1)%3]=t;p[(axis+2)%3]=max(0,1-fixed-t)
    pts.append(project(p,value(p,kind,T),x,y,scale,height))
   if np.linalg.norm(pts[-1]-pts[0])>.001:g.add(VMobject(color=color,stroke_width=1,stroke_opacity=.7).set_points_as_corners(pts))
 return g


ENERGY='#D4987E'
ENERGIES=np.array([0.,1.,2.])
def levels(x=0,y=0,scale=1,prob=None):
 g=VGroup()
 for i in range(3):
  yy=y+(i-1)*1.3*scale
  g.add(Line([x-1.5*scale,yy,0],[x+1.5*scale,yy,0],color=ENERGY),tex(['0',r'\varepsilon',r'2\varepsilon'][i],x-1.9*scale,yy,28,ENERGY),txt('ABC'[i],x+1.8*scale,yy,25,ENERGY))
  if prob is None:g.add(Dot([x,yy,0],radius=.07,color=ENERGY))
  else:
   w=max(.02,prob[i]*3*scale);g.add(Rectangle(width=w,height=.22*scale,stroke_width=0,fill_color=GREEN,fill_opacity=1).move_to([x-1.4*scale+w/2,yy+.28*scale,0]),txt(f'{100*prob[i]:.1f}%',x+2.65*scale,yy+.28*scale,22,GREEN))
 return g

class Chapter(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row;self.audit=[]
  self.add(txt('SOFTMAX  /  CHAPTER 5',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
  caps=[]
  for s in DATA['sentences']:
   if not row['start']<=s['start']<row['end']:continue
   width=49
   while True:
    c=txt('\n'.join(textwrap.wrap(s['text'],width=width,break_long_words=False)),0,-3.65,26)
    if c.width<14.7:break
    width-=1
   assert c.width<14.7 and c.get_bottom()[1]>-4.32
   self.audit.append(dict(start=s['start'],end=s['end'],text=s['text'],bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]))
   c.set_z_index(51);caps.append((s,c))
  self.add(Rectangle(width=16,height=1.5,stroke_width=0,fill_color='#10151D',fill_opacity=1).move_to([0,-3.75,0]).set_z_index(50))
  for s,c in caps:
   c.add_updater(lambda m,dt,s=s:m.set_opacity(1 if s['start']<=row['start']+self.time<s['end'] else 0));self.add(c);c.update(0)
  getattr(self,'s'+str(self.shot))();self.to(row['end']-row['start'])
  out=Path(os.getenv('SD_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(row['id']+'.json')).write_text(json.dumps(self.audit,ensure_ascii=False),encoding='utf-8')
 def s1(self):
  self.add(txt('인공지능의 후보',-3.8,3,28,BLUE),txt('물리계의 세 미시상태',3.8,3,28,ENERGY),bars([3,2,1],x=-3.8,base=-1.3,width=5,scale=.85))
  self.play(FadeIn(levels(3.8,.5)),run_time=.8)
  self.add(Arrow([-1.1,.3,0],[1.1,.3,0],color=DIM),txt('서로 다른 에너지: 0, ε, 2ε',0,-2.6,28,ENERGY))
 def s2(self):
  bath=RoundedRectangle(width=12.5,height=5,corner_radius=.2,stroke_color=ENERGY,fill_color=ENERGY,fill_opacity=.03).move_to([0,.3,0]);system=RoundedRectangle(width=5.7,height=3.7,corner_radius=.15,stroke_color=BLUE,fill_color='#10151D',fill_opacity=1).move_to([0,.15,0])
  rng=np.random.default_rng(5);dots=VGroup(*[Dot([x,y,0],radius=.045,color=ENERGY,fill_opacity=.45) for x,y in rng.uniform([-6,-1.9],[6,2.5],(85,2)) if abs(x)>3.2])
  self.add(bath,dots,system,levels(0,.1,.75),txt('열저장고 · 일정한 절대온도 T_phys',0,3.1,28,ENERGY),txt('작은 물리계',0,2.3,24,BLUE))
  left=Arrow([-4.8,.3,0],[-3,.3,0],color=ENERGY);right=Arrow([3,-.2,0],[4.8,-.2,0],color=ENERGY)
  self.play(GrowArrow(left),GrowArrow(right),run_time=.8);self.play(left.animate.shift(RIGHT*.4),right.animate.shift(LEFT*.4),run_time=.7)
  self.add(txt('에너지 교환 · 열평형 상태',0,-2.7,29,DIM))
 def s3(self):
  self.add(levels(-4,.4),txt('관측되는 미시상태',-4,3,27,ENERGY),txt('반복 관측 예시',3.4,3,27,GREEN))
  sample='ABAACABAABABCAAA';cells=VGroup(*[box(c,1.4+(i%4)*1.15,1.8-(i//4)*.85,w=.85,h=.65,color=GREEN) for i,c in enumerate(sample)])
  self.play(LaggedStart(*[FadeIn(c) for c in cells],lag_ratio=.04),run_time=1)
  self.add(tex(r'P=(p_A,p_B,p_C)',0,-2,38,GREEN),txt('각 미시상태에서 관측될 확률은?',0,-2.75,28),txt('관측 빈도를 보여주는 개념적 예시',3.4,-1.6,20,DIM))
 def s4(self):
  x=-3.7;scale=.8;p=optimum();u=float(p@ENERGIES)
  self.add(simplex(x,.15,scale))
  points=[np.array([1-u+t,u-2*t,t]) for t in [0,u/2]];line=Line(flat(points[0],x,.15,scale),flat(points[1],x,.15,scale),color=ENERGY,stroke_width=5)
  self.play(Create(line),run_time=.8);loc=flat(p,x,.15,scale);self.add(Dot(loc,color=GOLD,radius=.1))
  self.add(tex(r'\max_P H(P)',3.5,2.7,45,GOLD),tex(r'\sum_i p_i=1,\quad p_i\geq0',3.5,1.45,34),tex(r'\sum_i p_i E_i=U',3.5,.2,39,ENERGY),txt('平均エネルギーが同じ分布'.replace('平均エネルギーが同じ分布','평균 에너지가 같은 분포들'),3.5,-1,26,DIM),txt('선분 위에서 엔트로피 최대화',0,-2.65,28,GOLD))
 def s5(self):
  self.add(tex(r'\mathcal L=-\sum_i p_i\log p_i-\alpha(\sum_i p_i-1)-\beta(\sum_i p_iE_i-U)',0,2.65,32))
  equation=tex(r'\log p_i=-\beta E_i+C',0,1,48,ENERGY);self.play(FadeIn(equation),run_time=.8)
  self.to(3)
  self.play(FadeIn(tex(r'p_i\propto e^{-\beta E_i},\qquad\beta=\frac{1}{k_BT_{\mathrm{phys}}}',0,-.5,45,GOLD)),run_time=.9)
  self.to(6.5)
  self.play(FadeIn(tex(r'p_i=\frac{e^{-E_i/(k_BT_{\mathrm{phys}})}}{\sum_j e^{-E_j/(k_BT_{\mathrm{phys}})}}',0,-2.1,44,GREEN)),run_time=.8)
 def s6(self):
  self.add(levels(-3.8,.5),bars(optimum(),x=3.8,base=-1.15,width=5,scale=3.5,percent=True,color=GREEN),txt('볼츠만 분포',0,3.05,32,GREEN),txt('낮은 에너지의 개별 미시상태일수록 높은 확률',0,-2.15,27,DIM),tex(r'k_BT_{\mathrm{phys}}=\varepsilon',0,-2.75,28,ENERGY))
 def s7(self):
  p=optimum();u=float(p@ENERGIES);x=-3.8
  self.add(simplex(x,.3,.7))
  ends=[np.array([1-u+t,u-2*t,t]) for t in [0,u/2]]
  self.add(Line(flat(ends[0],x,.3,.7),flat(ends[1],x,.3,.7),color=ENERGY,stroke_width=4),Dot(flat(p,x,.3,.7),radius=.09,color=GREEN))
  self.play(Create(mesh('F',x=3.7,y=.6,scale=.8,height=1.4)),run_time=1.4)
  top=project(p,value(p,'F'),x=3.7,y=.6,scale=.8,height=1.4);self.add(Dot(top,color=GREEN,radius=.09))
  self.add(txt('평균 에너지 제약',-3.8,3,27,ENERGY),txt('고정 온도 · 자유에너지',3.7,3,27,PURPLE),txt('엔트로피 최대화',-3.8,-1.75,27,GOLD),txt('자유에너지 최소화',3.7,-1.75,27,PURPLE))
  self.play(FadeIn(txt('동일한 평형 확률분포',0,-2.65,31,GREEN)),run_time=.6)
 def s8(self):
  self.add(tex(r'F=U-T_{\mathrm{phys}}S',0,2.65,48,PURPLE))
  self.play(FadeIn(tex(r'U=\sum_i p_iE_i',-3.6,.9,43,ENERGY)),FadeIn(tex(r'S=k_BH(P)',3.6,.9,43,GOLD)),run_time=.7)
  self.add(txt('평균 에너지',-3.6,-.1,28,ENERGY),txt('물리적 엔트로피',3.6,-.1,28,GOLD))
  self.play(FadeIn(tex(r'F(P)=\sum_i p_iE_i-k_BT_{\mathrm{phys}}H(P)',0,-1.6,44,PURPLE)),run_time=.7)
  self.add(txt('H: 무차원 정보 엔트로피 · S: 물리적 엔트로피',0,-2.65,25,DIM))
 def s9(self):
  self.add(txt('인공지능 · 최대화',-3.7,2.8,30,BLUE),txt('물리학 · 최소화',3.7,2.8,30,ENERGY))
  self.play(FadeIn(tex(r'\max_P\big(\mathbb E[s]+T_{\mathrm{AI}}H(P)\big)',-3.7,1,37,BLUE)),FadeIn(tex(r'\min_P\big(\mathbb E[E]-k_BT_{\mathrm{phys}}H(P)\big)',3.7,1,35,ENERGY)),run_time=.8)
  self.add(txt('점수의 기댓값',-3.7,-.7,27,BLUE),txt('에너지의 기댓값',3.7,-.7,27,ENERGY),txt('선호를 나타내는 항 + 엔트로피의 영향',0,-2.4,30,DIM))
 def s10(self):
  self.add(bars([3,2,1],x=-3.8,base=-1.3,width=5,scale=.85),levels(3.8,.5),txt('높은 점수를 선호',-3.8,3,28,BLUE),txt('낮은 에너지를 선호',3.8,3,28,ENERGY))
  self.add(Arrow([-6.6,-1.1,0],[-6.6,1.6,0],color=BLUE),Arrow([6.5,1.8,0],[6.5,-1.2,0],color=ENERGY))
  self.play(FadeIn(txt('양쪽 모두 미시상태 A에 높은 확률',0,-2.2,30,GREEN)),run_time=.7)
  self.add(txt('수치 예시: sᵢ = 3 − Eᵢ/ε · 공통 상수는 확률을 바꾸지 않음',0,-2.8,22,DIM))
 def s11(self):
  for x,label,col in [(-3.8,'AI · 점수 선호',BLUE),(3.8,'물리학 · 낮은 에너지 선호',ENERGY)]:
   self.add(simplex(x,.2,.65),txt(label,x,3,27,col),Dot(flat([1,0,0],x,.2,.65),color=col),Dot(flat([1/3]*3,x,.2,.65),color=GOLD,radius=.08))
  p=optimum();a=Dot(flat([.95,.03,.02],-3.8,.2,.65),color=GREEN,radius=.1);b=Dot(flat([.95,.03,.02],3.8,.2,.65),color=GREEN,radius=.1)
  self.add(a,b);self.play(a.animate.move_to(flat(p,-3.8,.2,.65)),b.animate.move_to(flat(p,3.8,.2,.65)),run_time=1.4)
  self.add(txt('엔트로피를 함께 고려하면 최적점이 내부로 이동',0,-2.55,29,GREEN))
 def s12(self):
  self.add(tex(r'\min_P F(P)\quad\longleftrightarrow\quad\max_P[-F(P)]',0,2.55,40))
  ax1=Axes(x_range=[-1,1,1],y_range=[0,1.3,.5],x_length=4.8,y_length=2.5,axis_config={'color':DIM}).move_to([-3.7,.1,0]);ax2=Axes(x_range=[-1,1,1],y_range=[-1.3,0,.5],x_length=4.8,y_length=2.5,axis_config={'color':DIM}).move_to([3.7,.1,0])
  self.add(ax1,ax2,ax1.plot(lambda t:t*t+.15,x_range=[-1,1],color=PURPLE),ax2.plot(lambda t:-t*t-.15,x_range=[-1,1],color=PURPLE),Dot(ax1.c2p(0,.15),color=GREEN),Dot(ax2.c2p(0,-.15),color=GREEN))
  self.add(tex(r'-F=\mathbb E[-E]+k_BT_{\mathrm{phys}}H(P)',0,-1.8,39),tex(r's_i\longleftrightarrow-E_i',0,-2.65,35,GREEN))
 def s13(self):
  self.add(tex(r'\mathbb E[s]+T_{\mathrm{AI}}H(P)',-3.7,2.55,35,BLUE),tex(r'\mathbb E[-E]+k_BT_{\mathrm{phys}}H(P)',3.7,2.55,35,ENERGY))
  self.play(FadeIn(tex(r'T_{\mathrm{AI}}\longleftrightarrow k_BT_{\mathrm{phys}}',0,.8,51,GOLD)),run_time=.8)
  self.add(txt('엔트로피 가중치',-3.7,-.25,28,BLUE),txt('온도 × 볼츠만 상수',3.7,-.25,28,ENERGY),tex(r'p_i\propto e^{s_i/T_{\mathrm{AI}}}',-3.7,-1.5,37,GREEN),tex(r'p_i\propto e^{-E_i/(k_BT_{\mathrm{phys}})}',3.7,-1.5,37,GREEN),txt('형식의 대응 · AI의 조절값은 켈빈 단위의 온도와 구분',0,-2.65,24,DIM))
 def s14(self):
  theta=ValueTracker(1)
  self.add(txt('물리학: 미시상태의 관측 확률',-3.7,3,26,ENERGY),txt('AI: 후보의 선택 확률',3.7,3,26,BLUE))
  def state():
   t=theta.get_value();p=optimum(t)
   return VGroup(levels(-3.7,.55,.85,prob=p),bars(p,x=3.7,base=-1,width=5,scale=3.4,percent=True,color=GREEN),txt(f'공통 조절값 θ = {t:.1f}',0,-1.9,29,GOLD))
  self.add(always_redraw(state),tex(r'\theta=\frac{k_BT_{\mathrm{phys}}}{\varepsilon}=T_{\mathrm{AI}}',0,-2.65,32),txt('에너지 단위를 ε로 정한 수치 예시',0,2.45,21,DIM))
  self.to(.6);self.play(theta.animate.set_value(3.2),run_time=2.6)
class Shot01(Chapter):shot=1
class Shot02(Chapter):shot=2
class Shot03(Chapter):shot=3
class Shot04(Chapter):shot=4
class Shot05(Chapter):shot=5
class Shot06(Chapter):shot=6
class Shot07(Chapter):shot=7
class Shot08(Chapter):shot=8
class Shot09(Chapter):shot=9
class Shot10(Chapter):shot=10
class Shot11(Chapter):shot=11
class Shot12(Chapter):shot=12
class Shot13(Chapter):shot=13
class Shot14(Chapter):shot=14
