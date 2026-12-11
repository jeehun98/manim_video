"""Softmax chapter 8: exact 116-second independent scenes."""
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
 return e if kind=='E' else h if kind=='H' else e+T*h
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


def lse(scores,T=1):return float(T*np.logaddexp.reduce(np.asarray(scores)/T))
def soft(scores,T=1):
 z=np.asarray(scores)/T;w=np.exp(z-z.max());return w/w.sum()
def score_mesh(scores,x=0,y=0,scale=1,height=.5):
 g=VGroup()
 for axis in range(3):
  for fixed in np.linspace(0,1,13):
   points=[]
   for t in np.linspace(0,1-fixed,36):
    p=np.zeros(3);p[axis]=fixed;p[(axis+1)%3]=t;p[(axis+2)%3]=max(0,1-fixed-t)
    z=float(p@np.asarray(scores))+entropy(p);points.append(project(p,z,x,y,scale,height))
   if np.linalg.norm(points[-1]-points[0])>.001:g.add(VMobject(color=PURPLE,stroke_width=1,stroke_opacity=.7).set_points_as_corners(points))
 return g

class Chapter(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row;self.audit=[]
  self.add(txt('SOFTMAX  /  CHAPTER 8',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  nodes=[]
  for x,ys in [(-5,[-1.2,0,1.2]),(-3.4,[-1.6,-.5,.5,1.6]),(-1.8,[-1.2,0,1.2])]:nodes.append(VGroup(*[Circle(radius=.14,color=BLUE).move_to([x,y+.7,0]) for y in ys]))
  self.add(VGroup(*[Line(a.get_center(),b.get_center(),color=DIM,stroke_opacity=.25) for l,r in zip(nodes,nodes[1:]) for a in l for b in r]),*nodes,txt('신경망',-3.4,-1.8,29,BLUE))
  self.to(4)
  self.play(FadeIn(box('Softmax',.8,.7,w=2.3,color=GOLD)),run_time=.7)
  self.add(tex(r'T=1',.8,-.3,30,GOLD),tex(r'\mathbf s=(3,2,1)',0,2.8,38,BLUE),Arrow([-1.3,.7,0],[-.5,.7,0],color=DIM))
  self.play(FadeIn(bars(optimum(),x=4.7,base=-.7,width=4.3,scale=4,percent=True,color=GREEN)),run_time=1)
  self.add(txt('A             B             C',4.7,-1.25,24,DIM),tex(r'\mathbf p=\operatorname{Softmax}(\mathbf s)',0,-2.5,38,GREEN))
 def s2(self):
  self.add(txt('예측 분포 p',-3.7,2.8,32,GREEN),bars(optimum(),x=-3.7,base=-.3,width=5.4,scale=3.5,percent=True,color=GREEN),txt('A               B               C',-3.7,-.85,25,DIM))
  self.to(3)
  self.play(FadeIn(txt('정답 분포 q',3.7,2.8,32,BLUE)),FadeIn(bars([0,1,0],x=3.7,base=-.3,width=5.4,scale=2.4,percent=True)),run_time=.7)
  self.add(txt('A               B               C',3.7,-.85,25,DIM),tex(r'\mathbf q=(0,1,0)',3.7,-1.8,42,BLUE),txt('두 번째 후보 B에 확률 1',0,-2.65,28))
 def s3(self):
  info=-np.log(optimum());self.add(tex(r'L=-\sum_i q_i\log p_i=\sum_i q_i(-\log p_i)',0,2.9,40,GOLD),txt('높이: −log pᵢ       너비: 정답 확률 qᵢ',0,1.95,27,DIM))
  rects=VGroup()
  for i,v in enumerate(info):
   x=(i-1)*4.3;h=v*1.3
   rects.add(Rectangle(width=2.5,height=h,stroke_color=GOLD,fill_color=GOLD,fill_opacity=.35).move_to([x,-1.6+h/2,0]))
   self.add(txt(f'{v:.3f}',x,-1.6+h+.25,28,GOLD),txt('ABC'[i],x,-2,27),txt('× '+str([0,1,0][i]),x,-2.6,27,BLUE))
  self.play(FadeIn(rects),run_time=.7);self.to(5)
  self.play(rects[0].animate.stretch(.005,0),rects[2].animate.stretch(.005,0),run_time=1.2)

 def s4(self):
  ax=Axes(x_range=[0,1,.2],y_range=[0,4,1],x_length=7.8,y_length=4.5,axis_config={'color':DIM,'include_numbers':True,'font_size':23}).move_to([-2.4,.35,0]);self.add(ax,ax.plot(lambda p:-np.log(p),x_range=[.02,1,.01],color=GOLD))
  self.add(tex(r'L=-\log p_B',3.9,2.3,48,GOLD),txt('정답 B의 예측 확률',-2.4,-2.55,26,DIM))
  v=ValueTracker(float(optimum()[1]))
  self.add(always_redraw(lambda:VGroup(Dot(ax.c2p(v.get_value(),-np.log(v.get_value())),color=GREEN,radius=.09),txt(f'pB = {100*v.get_value():.1f}%',3.9,.6,32,GREEN),txt(f'L = {-np.log(v.get_value()):.3f}',3.9,-.5,32,GOLD))))
  self.to(6);self.play(v.animate.set_value(.8),run_time=3)
 def s5(self):
  a=tex(r'L=-\log p_B',0,2.6,45,GOLD);self.add(a)
  self.to(3)
  b=tex(r'L=-\log\frac{e^{s_B}}{\sum_j e^{s_j}}',0,1,44);self.play(FadeIn(b),run_time=.7)
  self.to(5)
  self.play(FadeIn(tex(r'L=\underbrace{\log\sum_j e^{s_j}}_{F_1(\mathbf s)}-s_B',0,-.8,48,PURPLE)),run_time=1)
  self.add(txt('3.408   −   2.000   =   1.408',0,-2.5,35,GOLD))
 def s6(self):
  self.add(tex(r'L(\mathbf s)=F_1(\mathbf s)-\mathbf q^{\mathsf T}\mathbf s',0,2.8,43),txt('각 점수 sA, sB, sC를 독립 변수로 미분',0,1.85,28,DIM))
  self.to(5)
  self.play(FadeIn(tex(r'\nabla F_1=\mathbf p',-3.6,.8,45,GREEN)),FadeIn(bars(optimum(),x=-3.6,base=-1.6,width=5.2,scale=2.4,percent=True,color=GREEN)),run_time=.7)
  self.to(10)
  self.play(FadeIn(tex(r'\nabla(\mathbf q^{\mathsf T}\mathbf s)=\mathbf q',3.6,.8,43,BLUE)),FadeIn(bars([0,1,0],x=3.6,base=-1.6,width=5.2,scale=1.6,percent=True)),run_time=.7)
  self.add(txt('예측 분포',-3.6,-2.5,28,GREEN),txt('정답 분포',3.6,-2.5,28,BLUE))
 def s7(self):
  g=optimum()-np.array([0,1,0]);self.add(tex(r'\nabla_{\mathbf s}L=\mathbf p-\mathbf q',0,2.8,52,GOLD))
  for i,v in enumerate(g):
   x=(i-1)*4.4;h=abs(v)*2
   self.add(Line([x-1.5,.1,0],[x+1.5,.1,0],color=DIM),Rectangle(width=1.5,height=h,stroke_width=0,fill_color=BLUE if v<0 else RED,fill_opacity=1).move_to([x,.1+np.sign(v)*h/2,0]),txt(f'{v:+.3f}',x,.1+v*2+(.35 if v>0 else -.35),31,BLUE if v<0 else RED),txt('ABC'[i],x,-2.4,28))
  self.to(7)
  self.add(txt('양수: 점수를 낮추면 손실 감소',-3.6,2.25,24,RED),txt('음수: 점수를 높이면 손실 감소',3.6,2.25,24,BLUE))
 def s8(self):
  self.add(tex(r'\mathbf s_{\rm new}=\mathbf s-\eta(\mathbf p-\mathbf q)',0,2.9,43,GOLD),txt('점수를 직접 갱신하는 설명용 모형 · η = 1',0,2,26,DIM))
  old=bars([3,2,1],base=-1.8,width=10,scale=.85);self.add(old)
  self.to(6)
  new=3*np.ones(3);new=SCORES-(optimum()-np.array([0,1,0]))
  target=bars([round(v,3) for v in new],base=-1.8,width=10,scale=.85)
  self.play(Transform(old,target),run_time=2)
  self.add(txt('A ↓                     B ↑                     C ↓',0,-2.6,30,GREEN))
 def s9(self):
  p=optimum();sn=SCORES-(p-np.array([0,1,0]));pn=soft(sn)
  self.add(txt('갱신 전',-3.7,2.9,30,DIM),txt('갱신 후 · η = 1',3.7,2.9,30,GREEN),bars(p,x=-3.7,base=-.7,width=5.3,scale=3.7,percent=True,color=GREEN),bars(pn,x=3.7,base=-.7,width=5.3,scale=3.7,percent=True,color=GREEN))
  self.add(txt('A               B               C',-3.7,-1.25,24,DIM),txt('A               B               C',3.7,-1.25,24,DIM),Arrow([-.6,1,0],[.6,1,0],color=GOLD))
  self.play(FadeIn(txt('정답 B: 24.5% → 55.1%',0,-2,32,GREEN)),run_time=.8)
  self.add(txt('손실: 1.408 → 0.596',0,-2.7,29,GOLD))
 def s10(self):
  for label,x,c in [('신경망 θ',-5,BLUE),('점수 s',-1.8,BLUE),('Softmax',1.4,GREEN),('손실 L',4.8,GOLD)]:self.add(box(label,x,1.7,w=2.5,color=c))
  for x in [-3.7,-.5,2.8]:self.add(Arrow([x,1.7,0],[x+.65,1.7,0],color=DIM,buff=0,stroke_width=2))
  self.add(Arrow([5,-.1,0],[-5,-.1,0],color=GOLD),txt('역전파: p − q',0,.45,30,GOLD),tex(r'\frac{\partial L}{\partial\theta_j}=\sum_i(p_i-q_i)\frac{\partial s_i}{\partial\theta_j}',0,-1.25,43),tex(r'\theta_{\rm new}=\theta-\eta\nabla_\theta L',0,-2.6,40,BLUE))
 def s11(self):
  self.add(txt('점수 → 확률',-4.2,2.65,31,GREEN),tex(r'\mathbf p=\operatorname{Softmax}(\mathbf s)',-4.2,1.4,35,GREEN),txt('최적값 → 미분',4.2,2.65,31,PURPLE),tex(r'F_1(\mathbf s)=\log\sum_j e^{s_j}',4.2,1.4,35,PURPLE),tex(r'\nabla F_1=\mathbf p',0,.1,46,GREEN))
  self.play(FadeIn(tex(r'L=F_1-\mathbf q^{\mathsf T}\mathbf s',0,-1.1,43)),run_time=.8)
  self.to(3)
  self.play(FadeIn(tex(r'\boxed{\nabla_{\mathbf s}L=\mathbf p-\mathbf q}',0,-2.45,48,GOLD)),run_time=1)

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
