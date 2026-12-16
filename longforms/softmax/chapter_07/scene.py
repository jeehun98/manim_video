"""Softmax chapter 7: exact 105-second independent scenes."""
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
  self.add(txt('SOFTMAX  /  CHAPTER 7',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  p=optimum();x=-3;self.add(triangle(x=x),Dot(project(p,x=x),color=GREEN,radius=.08))
  self.to(3);self.play(Create(mesh('J',x=x)),run_time=1.5)
  base=project(p,x=x);top=project(p,value(p),x=x);self.add(DashedLine(base,top,color=GREEN),Dot(top,color=GOLD,radius=.1),txt('최댓점의 위치',3.7,2.5,29,GREEN),tex(r'\mathbf p^*\simeq(0.665,0.245,0.090)',3.7,1.4,31,GREEN))
  self.to(9);self.play(FadeIn(tex(r'J_T(\mathbf p^*)=?',3.7,-.1,47,GOLD)),run_time=.6)
  self.add(txt('그 지점에서의 높이는?',3.7,-1.2,29,GOLD),txt('확률분포의 좌표와 목적함수의 최댓값을 구분',0,-2.65,26,DIM))
 def s2(self):
  self.add(tex(r'J_T(\mathbf p)=\sum_i p_is_i-T\sum_i p_i\log p_i',0,2.7,38))
  logp=tex(r'\log p_i^*=\frac{s_i}{T}-\log Z,\qquad Z=\sum_j e^{s_j/T}',0,1.2,38,GREEN);self.play(FadeIn(logp),run_time=.7)
  self.to(4)
  terms=tex(r'J_T(\mathbf p^*)=\sum_i p_i^*s_i-\sum_i p_i^*s_i+T\log Z\sum_i p_i^*',0,-.5,39)
  self.play(FadeIn(terms),run_time=.7)
  self.to(6)
  result=tex(r'J_T(\mathbf p^*)=T\log Z',0,-1.8,51,GOLD)
  self.play(TransformMatchingTex(terms,result),run_time=1)
  self.add(txt('기대 점수 항 상쇄 · 확률의 합은 1',0,-2.75,25,DIM))
 def s3(self):
  self.add(txt('최적점에서의 높이를 점수의 함수로',0,3,30,DIM))
  self.play(FadeIn(tex(r'F_T(\mathbf s)=T\log\sum_i e^{s_i/T}',0,1.7,56,GOLD)),run_time=.8)
  for x,s in [(-4.5,'3'),(0,'2'),(4.5,'1')]:self.add(box(s,x,.2,w=2,color=BLUE),tex('e^{'+s+'/T}',x,-.95,38,GOLD))
  self.to(7)
  self.add(txt('LogSumExp',0,-2,31,GOLD),txt('T = 1:  최고 점수 3.000  →  최적값 3.408',0,-2.75,27,DIM))
 def s4(self):
  ax=Axes(x_range=[-2.5,2.5,1],y_range=[-1,3,1],x_length=7.3,y_length=4.5,axis_config={'color':DIM,'include_numbers':True,'font_size':22}).move_to([-2.5,.5,0])
  self.add(ax,ax.plot(lambda x:x,x_range=[-2.5,2.5],color=BLUE,stroke_opacity=.35),ax.plot(lambda x:-x,x_range=[-2.5,2.5],color=GOLD,stroke_opacity=.35))
  self.add(tex(r'\max(x,-x)',4.3,2,43),txt('두 입력 중 큰 값을 선택',4.3,.8,27,DIM))
  self.to(6)
  self.play(Create(ax.plot(lambda x:abs(x),x_range=[-2.5,2.5,.02],color=GREEN,stroke_width=4)),run_time=1.4)
  self.add(tex(r'\max(x,-x)=|x|',4.3,-.4,38,GREEN))
  self.to(12)
  self.play(FadeIn(Dot(ax.c2p(0,0),radius=.1,color=GOLD)),run_time=.5)
  self.add(txt('왼쪽 기울기 −1',4.3,-1.45,26,BLUE),txt('오른쪽 기울기 +1',4.3,-2.15,26,BLUE),txt('원점에서 미분 불가능',0,-2.8,28,GOLD))
 def s5(self):
  ax=Axes(x_range=[-2.5,2.5,1],y_range=[0,3.3,1],x_length=7.3,y_length=4.3,axis_config={'color':DIM,'include_numbers':True,'font_size':22}).move_to([-2.5,.5,0]);T=ValueTracker(1)
  self.add(ax,DashedVMobject(ax.plot(lambda x:abs(x),x_range=[-2.5,2.5,.03],color=BLUE),num_dashes=50),tex(r'f_T(x)=T\log(e^{x/T}+e^{-x/T})',0,3.05,35,GOLD))
  curve=always_redraw(lambda:ax.plot(lambda x:lse([x,-x],T.get_value()),x_range=[-2.5,2.5],color=GOLD,stroke_width=3))
  def marker():
   t=T.get_value();gap=t*np.log(2);return VGroup(Dot(ax.c2p(0,gap),color=GOLD),Line(ax.c2p(0,0),ax.c2p(0,gap),color=GREEN),txt(f'T = {t:.2f}',4.1,1.6,32,GOLD),txt(f'원점의 높이 = {gap:.3f}',4.1,.5,27,GOLD),txt('모든 T > 0에서 매끈함',4.1,-.6,25,DIM))
  self.add(curve,always_redraw(marker));self.to(5);self.play(T.animate.set_value(.1),run_time=3)
  self.add(tex(r'f_T(0)=T\log2\longrightarrow0',0,-2.65,35,GREEN))
 def s6(self):
  T=ValueTracker(1.6);x=.7
  ax=Axes(x_range=[0,1,.25],y_range=[-.8,1.5,.5],x_length=7.4,y_length=4.1,axis_config={'color':DIM,'include_numbers':True,'font_size':22}).move_to([-2.5,.6,0])
  self.add(ax,ax.plot(lambda p:x*(2*p-1),x_range=[0,1],color=BLUE),txt('두 후보 점수: (0.7, −0.7)',0,3.1,26,DIM))
  def state():
   t=T.get_value();ph=soft([x,-x],t)[0];H=lambda p:entropy([p,1-p]);E=lambda p:x*(2*p-1)
   return VGroup(ax.plot(lambda p:t*H(p),x_range=[0,1,.01],color=GOLD,stroke_width=2),ax.plot(lambda p:E(p)+t*H(p),x_range=[0,1,.01],color=PURPLE,stroke_width=3),Dot(ax.c2p(ph,lse([x,-x],t)),color=GREEN,radius=.08),txt(f'T = {t:.2f}',4.2,2,30,GOLD),txt(f'최적값 = {lse([x,-x],t):.3f}',4.2,.9,28,PURPLE),txt('최고 점수 = 0.700',4.2,-.2,27,BLUE))
  self.add(always_redraw(state),txt('파랑: 기대 점수 · 금색: T×엔트로피 · 보라: 합',0,-1.9,24,DIM));self.to(5)
  self.play(T.animate.set_value(.1),run_time=3);self.to(11)
  self.add(tex(r'\max_i s_i\leq F_T(\mathbf s)\leq\max_i s_i+T\log n',0,-2.65,35,GREEN))
 def s7(self):
  self.add(txt('각 점수를 독립적인 입력 변수로',0,3,29,BLUE))
  for x,label in [(-3.8,'s₁'),(0,'s₂'),(3.8,'s₃')]:self.add(box(label,x,2,w=2,color=BLUE))
  self.add(tex(r'F_T(\mathbf s)=T\log\sum_j e^{s_j/T}',0,.65,43))
  self.to(5)
  self.play(FadeIn(tex(r'\frac{\partial F_T}{\partial s_i}=T\,\frac{e^{s_i/T}}{\sum_j e^{s_j/T}}\,\frac1T=p_i^*',0,-1.1,43,GREEN)),run_time=.8)
  self.add(txt('입력 (x, −x)를 함께 움직이는 한 변수 미분과 구분',0,-2.7,25,DIM))
 def s8(self):
  a=ValueTracker(1.2);lo=score_mesh([1.2,2,1],x=-3.6,scale=.7);hi=score_mesh([4.3,2,1],x=-3.6,scale=.7)
  self.add(triangle(x=-3.6,scale=.7),lo)
  ax=Axes(x_range=[0,5,1],y_range=[2,5.2,1],x_length=5.5,y_length=3.6,axis_config={'color':DIM,'include_numbers':True,'font_size':22}).move_to([3.7,.55,0]);self.add(ax,ax.plot(lambda z:lse([z,2,1]),x_range=[0,5],color=PURPLE),txt('最適値 F₁(s₁,2,1)'.replace('最適値','최적값'),3.7,3.05,26,PURPLE))
  def state():
   z=a.get_value();s=np.array([z,2,1]);p=soft(s);F=lse(s);base=project(p,x=-3.6,scale=.7,height=.5);top=project(p,F,x=-3.6,scale=.7,height=.5)
   tangent=Line(ax.c2p(z-.4,F-.4*p[0]),ax.c2p(z+.4,F+.4*p[0]),color=GOLD,stroke_width=3)
   return VGroup(Dot(top,color=GOLD,radius=.09),DashedLine(base,top,color=GREEN),Dot(base,color=GREEN),Dot(ax.c2p(z,F),color=GREEN,radius=.08),tangent,txt(f's₁ = {z:.2f} · F = {F:.3f}',-3.6,2.85,27,GOLD),txt(f'기울기 = p₁* = {p[0]:.3f}',3.7,-1.8,27,GREEN),txt('p* = ('+', '.join(f'{v:.3f}' for v in p)+')',-3.6,-1.8,25,GREEN))
  self.add(always_redraw(state));self.to(7)
  self.play(Transform(lo,hi),a.animate.set_value(4.3),run_time=3.5)
  self.add(tex(r'\nabla_{\mathbf s}F_T(\mathbf s)=\mathbf p^*',0,-2.65,41,GREEN))
 def s9(self):
  nodes=[]
  for x,ys in [(-5,[-1.3,0,1.3]),(-2.8,[-1.8,-.6,.6,1.8]),(-.6,[-1,0,1])]:nodes.append(VGroup(*[Circle(radius=.16,color=BLUE,stroke_width=1.5).move_to([x,y+.8,0]) for y in ys]))
  wires=VGroup(*[Line(a.get_center(),b.get_center(),color=DIM,stroke_opacity=.25) for left,right in zip(nodes,nodes[1:]) for a in left for b in right])
  self.add(wires,*nodes,bars(optimum(),x=4,base=-.8,width=4.5,scale=3.4,percent=True,color=GREEN),Arrow([.1,.8,0],[1.4,.8,0],color=DIM),tex(r'\nabla_{\mathbf s}F_T=\mathbf p^*',0,-2.2,41,GREEN))
class Shot01(Chapter):shot=1
class Shot02(Chapter):shot=2
class Shot03(Chapter):shot=3
class Shot04(Chapter):shot=4
class Shot05(Chapter):shot=5
class Shot06(Chapter):shot=6
class Shot07(Chapter):shot=7
class Shot08(Chapter):shot=8
class Shot09(Chapter):shot=9
