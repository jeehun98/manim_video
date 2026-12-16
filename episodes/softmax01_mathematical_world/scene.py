"""Softmax mathematical world: exact 166-second portrait short, 21 independent scenes."""
import os,sys,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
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
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('SD_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30;config.background_color='#10151D'
BLUE='#7B9FCC';GOLD='#C7AC72';GREEN='#5EB5A0';INK='#ECEAE3';DIM='#93A0AE';RED='#D88D78'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def txt(s,x=0,y=0,size=28,color=INK):return text(s,x,y,size,color)
def tex(s,x=0,y=0,size=36,color=INK):
 obj=MathTex(s,font_size=size,color=color)
 limit=7.2-2*abs(x+.2)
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



def labels_abc(y=-.3):return txt('A                 B                 C',-.2,y,25,DIM)
def plot(fn,xr=(-2,2),yr=(0,1),center=(-.2,2.5),width=6,height=3,color=GOLD):
 ax=Axes(x_range=[xr[0],xr[1],(xr[1]-xr[0])/4],y_range=[yr[0],yr[1],(yr[1]-yr[0])/3],x_length=width,y_length=height,axis_config={'color':DIM,'include_ticks':False,'tip_length':.12}).move_to([*center,0])
 return ax,ax.plot(fn,x_range=[*xr,(xr[1]-xr[0])/100],color=color,stroke_width=3)
def distrib(p,y=1,x=-.2,w=6,scale=2.5,color=GREEN):return bars(p,x=x,base=y,width=w,scale=scale,percent=True,color=color)
def optimal_mesh(y=1.3):return VGroup(triangle(x=-.2,y=y,scale=.9),mesh('J',x=-.2,y=y,scale=.9,height=.95))
def mark_opt(y=1.3):
 p=optimum();a=project(p,x=-.2,y=y,scale=.9,height=.95);b=project(p,value(p),x=-.2,y=y,scale=.9,height=.95)
 return VGroup(DashedLine(a,b,color=GREEN),Dot(a,color=GREEN,radius=.07),Dot(b,color=GOLD,radius=.09))

class Chapter(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  self.row=DATA['scenes'][self.shot-1];row=self.row;self.audit={'captions':[],'layout':[]}
  title=txt('\n'.join(textwrap.wrap(row['title'],width=17,break_long_words=False)),-.2,6.5,32)
  assert title.width<7.15
  self.add(txt('SOFTMAX  /  수학의 연결',-.2,7.35,22,DIM),title,Line([-3.8,5.85,0],[3.4,5.85,0],color=DIM,stroke_opacity=.25))
  self.add(Rectangle(width=8.2,height=2.9,fill_color='#10151D',fill_opacity=1,stroke_width=0).move_to([-.2,-5.9,0]).set_z_index(50))
  for s in DATA['sentences']:
   if not row['start']<=s['start']<row['end']:continue
   width=22
   while True:
    c=txt('\n'.join(textwrap.wrap(s['text'],width=width,break_long_words=False)),-.2,-5.85,26)
    if c.width<7.15:break
    width-=1
   b=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]
   assert -3.9<b[0]<b[1]<3.5 and -7<b[2]<b[3]<-4.5,b
   self.audit['captions'].append(dict(**s,bounds=b));c.set_z_index(51)
   c.add_updater(lambda m,dt,s=s:m.set_opacity(1 if s['start']<=self.row['start']+self.time<s['end'] else 0));self.add(c);c.update(0)
  getattr(self,'s'+str(self.shot))();self.to(row['end']-row['start'])
  out=Path(os.getenv('SD_AUDIT',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True);(out/(row['id']+'.json')).write_text(json.dumps(self.audit,ensure_ascii=False),encoding='utf-8')
 def main(self,*objects):
  g=VGroup(*objects);b=[float(g.get_left()[0]),float(g.get_right()[0]),float(g.get_bottom()[1]),float(g.get_top()[1])]
  assert -4.05<b[0]<b[1]<3.65 and -1.05<b[2]<b[3]<5.65,(self.shot,b)
  self.audit['layout'].append(dict(section='main',bounds=b));self.add(g);return g
 def key(self,eq,result,size=36):
  f=tex(eq,-.2,-2.05,size,GOLD);r=txt('\n'.join(textwrap.wrap(result,width=22,break_long_words=False)),-.2,-3.65,28,GREEN)
  if r.width>7.1:r.scale_to_fit_width(7.1)
  assert f.get_top()[1]<-.95 and f.get_bottom()[1]>-2.9 and r.get_top()[1]<-3.05 and r.get_bottom()[1]>-4.25,(self.shot,f.height,r.height)
  self.audit['layout'] += [dict(section='equation',bounds=[float(f.get_left()[0]),float(f.get_right()[0]),float(f.get_bottom()[1]),float(f.get_top()[1])]),dict(section='result',bounds=[float(r.get_left()[0]),float(r.get_right()[0]),float(r.get_bottom()[1]),float(r.get_top()[1])])]
  self.add(f,r)
 def s1(self):
  self.main(bars([3,2,1],x=-.2,base=3.1,width=6,scale=.55),box('Softmax',-.2,2.6,w=4,h=.7,color=GOLD),distrib(optimum(),y=-.1,scale=2.6))
  self.key(r'p_i=\frac{e^{s_i}}{\sum_j e^{s_j}}','하나의 함수에서 시작하는 수학',40)
 def s2(self):
  line=NumberLine(x_range=[0,3,1],length=6,include_numbers=True,font_size=26,color=DIM).move_to([-.2,4,0]);self.main(line,txt('같은 간격으로 +1',-.2,5.1,28,BLUE))
  for i in range(3):self.play(Create(ArcBetweenPoints(line.n2p(i)+UP*.15,line.n2p(i+1)+UP*.15,angle=-PI/2,color=BLUE)),run_time=.3)
  g=VGroup()
  for i,v in enumerate([1,2,4,8]):
   x=-3.05+i*1.9;g.add(Rectangle(width=.75,height=v*.25,fill_color=GREEN,fill_opacity=1,stroke_width=0).move_to([x,.3+v*.125,0]),txt(str(v),x,.3+v*.25+.3,27,GREEN))
  self.main(g,txt('×2             ×2             ×2',-.2,3,26,GREEN),tex(r'2^x',-.2,3.5,30,GOLD));self.key(r'e^{x+y}=e^x e^y','덧셈의 구조 → 곱셈의 구조',40)
 def s3(self):
  g=VGroup(txt('같은 점수 차이 · 같은 확률 비율',-.2,5.15,27,BLUE))
  for y,values in [(4.05,[1,2,3]),(2.6,[11,12,13])]:
   g.add(Line([-3.3,y,0],[2.9,y,0],color=DIM))
   for x,v in zip([-2.5,-.2,2.1],values):g.add(Dot([x,y,0],color=BLUE),txt(str(v),x,y+.4,28,BLUE))
  self.main(g,distrib(optimum(),y=.05,scale=2.5));self.to(3)
  self.play(FadeIn(txt('모든 점수에 +10',-.2,3.35,25,GOLD)),run_time=.6)
  self.key(r'\frac{p_i}{p_j}=e^{(s_i-s_j)/T}','점수 차이가 같으면 확률 비율도 같다',37)
 def s4(self):
  a=box('입력 x',-.2,4.75,w=3,color=BLUE);b=box('미지의 함수 f ?',-.2,3,w=5,color=GOLD)
  self.main(a,b,Arrow([-.2,4.1,0],[-.2,3.65,0],buff=0,color=DIM),tex(r'f(x+c)=f(x)f(c)',-.2,1.55,37),txt('f > 0 · 연속 · f(0) = 1',-.2,.35,26,DIM))
  self.key(r'f(x)=e^{\alpha x},\quad\alpha>0','함수의 조건 → 함수의 형태',38)
  self.to(5);self.play(Transform(b,box('지수함수',-.2,3,w=5,color=GREEN)),run_time=1)
 def s5(self):
  self.main(simplex(-.2,2,.95),txt('확률분포 p',-.2,5.05,30,GREEN))
  p=Dot(flat([.3,.5,.2],-.2,2,.95),color=GREEN,radius=.09);self.add(p);self.play(p.animate.move_to(flat(optimum(),-.2,2,.95)),run_time=2)
  self.key(r'\mathbf p\in\Delta,\quad p_i\ge0,\quad\sum_i p_i=1','삼각형 위의 한 점 = 하나의 확률분포',34)
 def s6(self):
  a=VGroup(triangle(x=-.2,y=1.8,scale=.9),mesh('E',x=-.2,y=1.8,scale=.9,height=.95));self.main(a,txt('기대 점수 + T × 엔트로피',-.2,5.15,29,PURPLE))
  self.to(2.5);self.play(Transform(a,VGroup(triangle(x=-.2,y=1.8,scale=.9),mesh('H',x=-.2,y=1.8,scale=.9,height=.95))),run_time=1.1)
  self.to(5);self.play(Transform(a,optimal_mesh(1.5)),run_time=1.2);self.add(mark_opt(1.5))
  self.key(r'\max_{\mathbf p\in\Delta}\{\mathbf p^\top\mathbf s+T H(\mathbf p)\}','점수의 선호와 불확실성의 균형',34)
 def s7(self):
  g=VGroup()
  for y,p,label in [(4.8,[1,0,0],'H = 0'),(4,[.7,.2,.1],'H = 0.802'),(3.2,[1/3]*3,'H = 1.099')]:
   x=-3.3
   for v,c in zip(p,[BLUE,GREEN,GOLD]):
    g.add(Line([x,y,0],[x+4.1*v,y,0],color=c,stroke_width=10));x+=4.1*v
   g.add(txt(label,2.1,y,22,DIM))
  self.main(g,simplex(-.2,1.1,.65))
  ends=[np.array([.3,.7,0]),np.array([.65,0,.35])];line=Line(flat(ends[0],-.2,1.1,.65),flat(ends[1],-.2,1.1,.65),color=GOLD,stroke_width=4)
  self.to(4);self.play(Create(line),run_time=1);self.add(Dot(flat(soft(0.4661214567413179*np.array([3,2,1])), -.2,1.1,.65),color=GREEN,radius=.08))
  self.key(r'\max H(\mathbf p)\quad\mathrm{s.t.}\quad\mathbf p^\top\mathbf s=\mu','Shannon: 불확실성'+' · Jaynes: 제약 안의 최대 엔트로피',30)
 def s8(self):
  self.main(optimal_mesh(1.5),mark_opt(1.5),txt('최적해: 위치',-1.8,4.8,28,GREEN),txt('최적값: 높이',1.45,4.8,28,GOLD))
  self.key(r'A_T(\mathbf s)=T\log\sum_i e^{s_i/T}','최적해는 Softmax · 최적값은 LogSumExp',38)
 def s9(self):
  self.main(box('LogSumExp',-.2,4.65,6,.9,GOLD),Arrow([2.6,4,0],[2.6,2.5,0],color=GOLD,buff=0),txt('각 점수 sᵢ에 대해 미분',-.6,3.15,26,DIM),distrib(optimum(),y=.15,scale=2.9))
  self.key(r'\nabla_{\mathbf s}A_T(\mathbf s)=\mathbf p^*','스칼라 최적값 → 확률 벡터',40)
 def s10(self):
  self.main(simplex(-.2,3.5,.55),Dot(flat(optimum(),-.2,3.5,.55),color=GREEN),txt('확률 공간 p',-.2,5.25,27,GREEN),Arrow([-.2,2.4,0],[-.2,1.65,0],buff=0,color=GOLD),box('점수 s → 최적값 Aₜ(s)',-.2,.65,6.4,1.1,GOLD))
  self.key(r'A_T(\mathbf s)=\max_{\mathbf p\in\Delta}\{\langle\mathbf p,\mathbf s\rangle+T H(\mathbf p)\}','최적화하는 변수 p · 새 함수의 입력 s',32)
 def s11(self):
  ax,c=plot(lambda u:entropy([u,1-u]),xr=(.001,.999),yr=(-.75,.75),center=(-.2,2.7),height=3.8,color=GREEN)
  neg=ax.plot(lambda u:-entropy([u,1-u]),x_range=[.001,.999,.01],color=BLUE);self.main(ax,c,txt('H(p): 오목',-.2,5.2,28,GREEN),txt('−T H(p): 볼록',-.2,-.4,28,BLUE))
  self.play(Create(neg),run_time=1.2);u=.78;h=-entropy([u,1-u]);slope=np.log(u/(1-u));self.play(Create(Line(ax.c2p(u-.35,h-.35*slope),ax.c2p(u+.12,h+.12*slope),color=GOLD)),run_time=.8)
  self.key(r'(-T H+I_\Delta)^*(\mathbf s)=A_T(\mathbf s)','확률 단체 위 음의 엔트로피 ↔ LogSumExp',34)
 def s12(self):
  self.main(txt('최적 분포 p*',-.2,5.25,29,GREEN),distrib(optimum(),y=2.7,scale=2.5),txt('임의의 분포 p',-.2,1.85,29,DIM),distrib([1/3]*3,y=-.1,scale=2.4,color=DIM))
  self.key(r'\begin{gathered}\mathbf p^*=(.665,.245,.090)\\\mathbf p=(1/3,1/3,1/3)\end{gathered}','확률분포를 바꾸면 목적함수의 값도 변한다',29)
 def gap(self,moving=False):
  u=np.ones(3)/3;p=optimum();fn=lambda t:value(p+t*(u-p));ax,c=plot(fn,xr=(-.3,1.05),yr=(3,3.5),center=(-.2,2.8),height=3.6,color=PURPLE);v=ValueTracker(1)
  self.main(ax,c,txt('p와 p*를 지나는 실제 목적함수 단면',-.2,5.2,23,DIM))
  def points():
   z=v.get_value();h=fn(z);f=fn(0);return VGroup(Dot(ax.c2p(0,f),color=GREEN,radius=.09),Dot(ax.c2p(z,h),color=DIM,radius=.09),Line(ax.c2p(z,h),ax.c2p(z,f),color=GOLD,stroke_width=4),txt(f'높이 차이 = {f-h:.4f}',-.2,.3,30,GOLD))
  self.add(always_redraw(points))
  if moving:self.to(1);self.play(v.animate.set_value(0),run_time=3)
 def s13(self):
  self.gap();self.key(r'A_T(\mathbf s)-J_{\mathbf s}(\mathbf p)=T D_{\rm KL}(\mathbf p\Vert\mathbf p^*)','T = 1: 높이 차이 = KL ≈ 0.3090',33)
 def s14(self):
  self.gap(True);self.key(r'\mathbf p\to\mathbf p^*\ \Longrightarrow\ D_{\rm KL}\to0','KL은 직선거리가 아니라 최적값의 손실',35)
 def s15(self):
  g=VGroup()
  for y,e,p in [(4.6,2,optimum()[2]),(2.8,1,optimum()[1]),(1,0,optimum()[0])]:
   g.add(Line([-3.2,y,0],[.7,y,0],color=BLUE),Dot([-1.8,y,0],color=BLUE),txt('E = '+str(e),-1.4,y+.4,25,BLUE),Line([1.15,y,0],[1.15+3*p,y,0],color=GREEN,stroke_width=18),txt(f'{p:.1%}',2.05,y+.45,25,GREEN))
  self.main(g);self.key(r'p_i=\frac{e^{-\beta E_i}}{Z},\quad Z=\sum_i e^{-\beta E_i}','자유에너지'+' 최소화 → 볼츠만 분포',36)
  self.to(6);self.add(txt('β = 1/(kBT) · 예시 β = 1',-.2,-.15,25,DIM))
 def s16(self):
  energy=np.array([0,1,2]);fn=lambda b:float(np.logaddexp.reduce(-b*energy));ax,c=plot(fn,xr=(0,3),yr=(0,1.2),center=(-.2,2.8),height=3.6);b=ValueTracker(.4);self.main(ax,c,txt('로그 분배함수 log Z(β)',-.2,5.25,29,GOLD))
  def tangent():
   x=b.get_value();m=-float(soft(-x*energy)@energy);h=fn(x);return VGroup(Dot(ax.c2p(x,h),color=GREEN),Line(ax.c2p(x-.35,h-.35*m),ax.c2p(x+.35,h+.35*m),color=GREEN,stroke_width=3),txt(f'평균 에너지 = {-m:.3f}',-.2,.25,29,GREEN))
  self.add(always_redraw(tangent));self.play(b.animate.set_value(2.3),run_time=2.5);self.key(r'-\frac{\partial}{\partial\beta}\log Z=\langle E\rangle','기울기에서 물리량의 기댓값을 얻는다',39)
 def s17(self):
  g=VGroup(txt('베르누이 분포',-.2,5.1,29,BLUE),Line([-3.3,3.1,0],[2.9,3.1,0],color=DIM))
  for x,v,label in [(-1.7,.3,'0'),(1.3,.7,'1')]:g.add(Rectangle(width=1.05,height=v*1.5,fill_color=BLUE,fill_opacity=1,stroke_width=0).move_to([x,3.1+v*.75,0]),txt(f'{v:.1f}',x,3.1+v*1.5+.3,27,BLUE),txt(label,x,2.7,25,DIM))
  self.main(g)
  ax,c=plot(lambda x:np.exp(-x*x/2)/np.sqrt(2*PI),xr=(-3,3),yr=(0,.45),center=(-.2,.8),height=1.6,color=GREEN);self.main(ax,c,txt('정규분포',-.2,2.15,28,GREEN))
  self.key(r'p_\eta(x)=h(x)\exp\{\eta^\top t(x)-A(\eta)\}','서로 다른 분포를 하나의 정규화 구조로',32)
 def s18(self):
  sig=lambda z:1/(1+np.exp(-z))
  for y,fn,c,label in [(4.6,lambda z:np.logaddexp(0,z)/4,GOLD,'A(η)/4'),(2.5,sig,GREEN,"A′(η)"),(.4,lambda z:4*sig(z)*(1-sig(z)),PURPLE,"4A″(η)")]:
   ax,curve=plot(fn,xr=(-4,4),yr=(0,1.1),center=(-1.1,y),width=4.4,height=1.3,color=c);self.main(ax,curve,txt(label,2.15,y,25,c))
  self.key(r'\begin{gathered}\nabla A=\mathbb E[t(X)]\\\nabla^2 A=\operatorname{Cov}(t(X))\end{gathered}','한 번 미분: 평균 · 두 번 미분: 공분산',30)
 def s19(self):
  g=VGroup(box('상태 s',-.2,.3,w=2.3,h=.8,color=BLUE))
  for x,q,p in zip([-2.7,-.2,2.3],[2,3,1],soft([2,3,1])):
   g.add(Arrow([-.2,.8,0],[x,4,0],color=GREEN,stroke_width=2+7*p,buff=.1),Circle(radius=.4,color=GOLD).move_to([x,4.45,0]),txt(str(q),x,4.45,29,GOLD),txt(f'{p:.1%}',x,2.4,25,GREEN))
  self.main(g,txt('행동 가치 Q와 선택 확률',-.2,5.3,28,DIM));self.key(r'\pi^*(a\mid s)\propto e^{Q_{\rm soft}(s,a)/\alpha}','높은 보상 + 다양한 행동의 탐색',35)
 def s20(self):
  g=VGroup(box('Query',-.2,5,w=2.7,h=.7,color=BLUE))
  for x,i,p in zip([-2.7,-.2,2.3],[1,2,3],optimum()):
   g.add(Line([-.2,4.65,0],[x,3.95,0],color=BLUE),box('K'+str(i),x,3.55,w=1.65,h=.7,color=BLUE),txt(str(4-i),x,2.8,25,BLUE),txt(f'{p:.1%}',x,1.1,24,GREEN),box('V'+str(i),x,.3,w=1.65,h=.65,color=PURPLE))
  g.add(box('Softmax',-.2,2,w=6.7,h=.7,color=GOLD));self.main(g)
  self.key(r'\begin{gathered}W=\operatorname{softmax}(QK^\top/\sqrt{d_k})\\\mathrm{output}=WV\end{gathered}','관계의 점수'+' → 정규화된 가중치 → 가중합',31)
 def s21(self):
  center=box('Softmax',-.2,2.5,w=3.3,h=1,color=GREEN);g=VGroup()
  for x,y,label,c in [(-2.45,4.9,'함수방정식',BLUE),(2.05,4.9,'정보이론',GREEN),(-2.45,.3,'통계역학',GOLD),(2.05,.3,'지수족',BLUE)]:g.add(Line([-.2,2.5,0],[x,y,0],color=DIM,stroke_opacity=.5),box(label,x,y,w=2.65,h=.85,color=c))
  g.add(center,txt('볼록해석학 · 최적화',-.2,1.5,27,PURPLE));self.main(g)
  self.key(r'\nabla A_T=\operatorname{Softmax}(\mathbf s/T)','하나의 함수가 여러 수학적 구조를 잇는다',37)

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
class Shot15(Chapter):shot=15
class Shot16(Chapter):shot=16
class Shot17(Chapter):shot=17
class Shot18(Chapter):shot=18
class Shot19(Chapter):shot=19
class Shot20(Chapter):shot=20
class Shot21(Chapter):shot=21
