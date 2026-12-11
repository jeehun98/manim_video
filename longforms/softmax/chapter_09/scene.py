"""Softmax chapter 9: exact 37-second independent scenes."""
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
  self.add(txt('SOFTMAX  /  CHAPTER 9',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  self.add(txt('점수',-4.2,2.8,31,BLUE),txt('확률분포',4.2,2.8,31,GREEN),bars([3,2,1],x=-4.2,base=-1.3,width=5.2,scale=1),bars(optimum(),x=4.2,base=-1.3,width=5.2,scale=4.5,percent=True,color=GREEN),txt('A             B             C',-4.2,-1.9,24,DIM),txt('A             B             C',4.2,-1.9,24,DIM))
  self.to(2)
  self.play(FadeIn(Arrow([-1.1,.3,0],[1.1,.3,0],color=GOLD,buff=0)),FadeIn(tex(r'\exp',0,1.1,39,GOLD)),run_time=.6)
  self.add(txt('왜 지수함수를 사용할까?',0,-2.65,32,GOLD))
 def s2(self):
  shift=ValueTracker(0)
  line=NumberLine(x_range=[0,7,1],length=11,include_numbers=True,font_size=24,color=DIM).move_to([0,1.7,0]);self.add(line,txt('점수의 차이',-5.5,2.8,27,BLUE))
  def dots():
   c=shift.get_value();g=VGroup()
   for s,label in [(1,'C'),(2,'B'),(3,'A')]:
    pos=line.n2p(s+c);g.add(Dot(pos,color=BLUE),txt(label,pos[0],2.15,25,BLUE))
   for s in [1,2]:
    a=line.n2p(s+c)+UP*.8;b=line.n2p(s+c+1)+UP*.8;g.add(Line(a,b,color=GOLD),txt('+1',(a[0]+b[0])/2,2.8,24,GOLD))
   return g
  self.add(always_redraw(dots),tex(r'\frac{p_A}{p_B}=e^{(s_A-s_B)/T}=e\quad(T=1)',0,.4,43,GOLD),bars(optimum(),base=-2,width=8,scale=2.1,percent=True,color=GREEN),txt('A                         B                         C',0,-2.65,25,DIM))
  self.to(2);self.play(shift.animate.set_value(3),run_time=2.3)
 def s3(self):
  self.add(triangle(x=-3.7,y=.2,scale=.85),mesh('J',x=-3.7,y=.2,scale=.85,height=.9))
  p=optimum();base=project(p,x=-3.7,y=.2,scale=.85);top=project(p,value(p),x=-3.7,y=.2,scale=.85)
  self.add(DashedLine(base,top,color=GREEN),Dot(top,color=GREEN,radius=.09),Dot(base,color=GREEN,radius=.07),txt('期待 점수 + 엔트로피'.replace('期待','기대'),-3.7,3,29,PURPLE),tex(r'\max_{\mathbf p\in\Delta}\left(\mathbf p^{\mathsf T}\mathbf s+T H(\mathbf p)\right)',3.6,2,37,PURPLE))
  self.play(FadeIn(tex(r'p_i^*=\frac{e^{s_i/T}}{\sum_j e^{s_j/T}}',3.6,.15,45,GREEN)),run_time=.8)
  self.add(txt('높은 점수 선호 · 불확실성 유지',3.6,-1.3,27,DIM),tex(r'\mathbf p^*\simeq(0.665,0.245,0.090)',0,-2.6,35,GREEN))
 def s4(self):
  physics=VGroup(txt('물리학: 에너지와 엔트로피',0,3,30,RED),tex(r'\min_{\mathbf p}\left(U-T_{\rm phys}S\right)',-3.5,1.9,39,RED),tex(r'p_i\propto e^{-E_i/(k_B T_{\rm phys})}',3.5,1.9,37,GREEN))
  for i,(e,label) in enumerate([(0,'A'),(1,'B'),(2,'C')]):
   y=-1.8+i*.8;physics.add(Line([-5.4,y,0],[-2.1,y,0],color=RED),Dot([-3.75,y,0],color=RED),txt(f'{label}: '+['0','ε','2ε'][i],-6.1,y,25,RED))
  physics.add(bars(optimum(),x=3.5,base=-1.8,width=5,scale=3.2,percent=True,color=GREEN),tex(r's_i\leftrightarrow C-E_i,\quad T_{\rm AI}\leftrightarrow k_B T_{\rm phys}',0,-2.65,31,DIM))
  physics.add(tex(r'\varepsilon=k_B T_{\rm phys}',-3.5,.65,29,DIM))
  self.add(physics);self.to(4)
  self.play(FadeOut(physics),run_time=.4)
  self.add(txt('인공지능: 최적값의 미분에서 학습으로',0,3,30,BLUE),tex(r'F_1(\mathbf s)=\log\sum_j e^{s_j}',-3.7,1.65,42,PURPLE),tex(r'\nabla F_1=\mathbf p',3.7,1.65,44,GREEN),tex(r'\nabla_{\mathbf s}L=\mathbf p-\mathbf q',0,.1,52,GOLD),Arrow([4,-1,0],[-4,-1,0],color=GOLD),txt('역전파 → 내부 파라미터 갱신',0,-1.75,31,BLUE),txt('교차 엔트로피 · TAI = 1',0,-2.65,25,DIM))
 def s5(self):
  p=optimum();base=project(p,x=-3.7,y=.2,scale=.85);top=project(p,value(p),x=-3.7,y=.2,scale=.85)
  body=VGroup(triangle(x=-3.7,y=.2,scale=.85),mesh('J',x=-3.7,y=.2,scale=.85),DashedLine(base,top,color=GREEN),Dot(top,color=GREEN,radius=.09),Dot(base,color=GREEN,radius=.07),txt('최적의 확률분포',-3.7,-2.25,29,GREEN),tex(r'\mathbf p^*=\underset{\mathbf p\in\Delta}{\arg\max}\,\left(\mathbf p^{\mathsf T}\mathbf s+T H(\mathbf p)\right)',3.5,1.9,33,PURPLE),txt('점수를 확률로 변환하는 함수',3.5,.4,29,BLUE),tex(r'\mathbf p^*=\operatorname{Softmax}(\mathbf s/T)',3.5,-1.1,34,GREEN))
  self.add(body);self.to(6.5);self.play(FadeOut(body),run_time=.4)
  self.add(bars([3,2,1],x=-4.2,base=-.9,width=5.2,scale=.9),bars(optimum(),x=4.2,base=-.9,width=5.2,scale=4,percent=True,color=GREEN),Arrow([-1.1,.4,0],[1.1,.4,0],color=GOLD,buff=0),tex(r'\exp',0,1.1,37,GOLD),txt('점수',-4.2,-1.5,27,BLUE),txt('확률분포',4.2,-1.5,27,GREEN),tex(r'p_i=\frac{e^{s_i/T}}{\sum_j e^{s_j/T}}',0,-2.5,40,GREEN),txt('Softmax · T = 1',0,3,34,GREEN))

class Shot01(Chapter):shot=1
class Shot02(Chapter):shot=2
class Shot03(Chapter):shot=3
class Shot04(Chapter):shot=4
class Shot05(Chapter):shot=5
