"""Softmax chapter 4: exact 139-second independent scenes."""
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

class Chapter(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row;self.audit=[]
  self.add(txt('SOFTMAX  /  CHAPTER 4',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  self.add(txt('고정된 점수',-3.8,3,28,BLUE),txt('변수인 선택 확률',3.8,3,28,GREEN))
  self.play(FadeIn(bars([3,2,1],x=-3.8,base=-.8,width=5,scale=.85)),run_time=.6)
  g=bars([.5,.3,.2],x=3.8,base=-.8,width=5,scale=4,color=GREEN)
  self.play(FadeIn(g),run_time=.7)
  self.add(tex(r'\mathbf s=(3,2,1)',-3.8,-2,38,BLUE),tex(r'\mathbf p=(p_1,p_2,p_3)',3.8,-2,38,GREEN))
  self.add(txt('확률을 움직여 최적의 분포를 찾는다',0,-2.75,27,DIM))
 def s2(self):
  origin=np.array([-2.8,-1,0]);basis=[np.array([-3,-1.1,0]),np.array([3,-1.1,0]),np.array([0,3.2,0])]
  for i,b in enumerate(basis):self.add(Arrow(origin,origin+b*1.2,buff=0,color=DIM),tex('p_'+str(i+1),*(origin+b*1.3)[:2],size=30))
  p=ValueTracker(0)
  presets=[np.array([.5,.3,.2]),np.array([.2,.6,.2]),np.array([.2,.2,.6])]
  def state():
   v=p.get_value();i=min(int(v),1);q=(1-(v-i))*presets[i]+(v-i)*presets[i+1]
   pos=origin+sum(vv*b for vv,b in zip(q,basis));g=VGroup(Dot(pos,color=GREEN,radius=.1),txt('P',pos[0]+.3,pos[1]+.3,27,GREEN),bars(q,x=4,base=-.7,width=4.5,scale=3.8,percent=True,color=GREEN),txt('p = ('+', '.join(f'{v:.2f}' for v in q)+')',3.8,-2.0,26,GREEN))
   for vv,b in zip(q,basis):g.add(DashedLine(origin+vv*b,pos,color=GREEN,stroke_opacity=.35))
   return g
  self.add(always_redraw(state));self.to(1);self.play(p.animate.set_value(1),run_time=1.6);self.to(3.5);self.play(p.animate.set_value(2),run_time=1.6)
 def s3(self):
  origin=np.array([-2.7,-1.3,0]);basis=[np.array([-3,-.8,0]),np.array([3,-.8,0]),np.array([0,3.4,0])]
  for i,b in enumerate(basis):self.add(Line(origin,origin+b*1.15,color=DIM),tex('p_'+str(i+1),*(origin+b*1.25)[:2],size=28))
  tri=Polygon(*[origin+b for b in basis],stroke_color=GREEN,fill_color=GREEN,fill_opacity=.16)
  self.play(Create(tri),run_time=1)
  dots=VGroup()
  for a in np.linspace(0,1,10):
   for b in np.linspace(0,1-a,10):dots.add(Dot(origin+a*basis[0]+b*basis[1]+(1-a-b)*basis[2],radius=.025,color=GREEN))
  self.play(FadeIn(dots),run_time=.7)
  self.add(tex(r'p_1+p_2+p_3=1',3.9,1.7,38),tex(r'p_1,p_2,p_3\geq0',3.9,.5,36),txt('가능한 확률분포의 영역',3.7,-.7,27,GREEN),tex(r'\Delta^2=\{\mathbf p\geq0:\ \sum_i p_i=1\}',3.9,-1.65,28))
 def s4(self):
  t=simplex(-2.7,.15,.9);self.add(t)
  for p,label in zip(np.eye(3),['(1,0,0)','(0,1,0)','(0,0,1)']):
   loc=flat(p,-2.7,.15,.9);self.add(Dot(loc,color=BLUE),txt(label,loc[0],loc[1]+(.35 if p[0] else -.35),25))
  center=flat([1/3]*3,-2.7,.15,.9)
  self.play(FadeIn(Dot(center,color=GOLD,radius=.1)),run_time=.5)
  self.add(txt('중심: 균등분포',3.9,2.5,29,GOLD),tex(r'(\tfrac13,\tfrac13,\tfrac13)',3.9,1.6,37,GOLD),bars([1/3]*3,x=3.9,base=-.4,width=4.6,scale=3,percent=True,color=GREEN),txt('꼭짓점: 하나의 후보만 선택',3.9,-1.5,25,DIM))
 def s5(self):
  self.add(simplex(-4.3,.3,.62),Dot(flat([.5,.3,.2],-4.3,.3,.62),radius=.08,color=GREEN),tex(r'\mathbf p=(0.5,0.3,0.2)',-4.3,-1.5,31,GREEN))
  self.to(4)
  ps=[.5,.3,.2];rects=VGroup();start=-.3
  for pi,si in zip(ps,[3,2,1]):
   w=6.3*pi;rects.add(Rectangle(width=w,height=si*.75,stroke_color=BLUE,fill_color=BLUE,fill_opacity=.35).move_to([start+w/2,-.7+si*.375,0]),txt(f'{pi*si:.1f}',start+w/2,-.7+si*.375,25),txt(str(pi),start+w/2,-1.1,23,GREEN));start+=w
  self.play(FadeIn(rects),run_time=.8)
  self.add(txt('너비 = 확률 · 높이 = 점수',3,2.7,26,DIM),tex(r'0.5\cdot3+0.3\cdot2+0.2\cdot1',3,2.05,32,BLUE))
  self.to(9)
  self.play(FadeIn(tex(r'\mathbb E_P[s]=\sum_i p_i s_i=2.3',0,-2.5,42,BLUE)),run_time=.8)
 def s6(self):
  x=-2.6;self.add(triangle(x=x),mesh('E',x=x))
  q=ValueTracker(0)
  def marker():
   t=q.get_value();p=(1-t)*np.array([.2,.5,.3])+t*np.array([1.,0,0]);b=project(p,x=x);top=project(p,value(p,'E'),x=x)
   return VGroup(Dot(b,color=GREEN),Dot(top,color=BLUE,radius=.09),DashedLine(b,top,color=GREEN),txt(f'기댓값 = {value(p,"E"):.3f}',4.1,.5,30,BLUE))
  self.add(always_redraw(marker),tex(r'E(\mathbf p)=3p_1+2p_2+p_3',3.9,2.5,33,BLUE),txt('높이 = 기댓값',3.9,1.5,27,DIM))
  self.to(6);self.play(q.animate.set_value(1),run_time=2)
  self.add(tex(r'\mathbf p^*=(1,0,0)',3.9,-1,37),txt('최댓값 = 3',3.9,-1.9,30,BLUE))
 def s7(self):
  x=-2.6;self.add(triangle(x=x));self.play(Create(mesh('H',x=x,height=2)),run_time=1.6)
  p=np.array([1/3]*3);b=project(p,x=x);top=project(p,entropy(p),x=x,height=2)
  self.to(5)
  self.play(FadeIn(VGroup(Dot(top,color=GOLD,radius=.1),DashedLine(b,top,color=GREEN),Dot(b,color=GREEN))),run_time=.7)
  self.add(tex(r'H(\mathbf p)=-\sum_i p_i\log p_i',3.8,2.1,35,GOLD),txt('꼭짓점: H = 0',3.8,.7,29,DIM),txt('중심: H = log 3 ≈ 1.099',3.8,-.5,27,GOLD),txt('확률분포의 위치와 함수의 높이를 구분',0,-2.65,26,DIM))
 def s8(self):
  for x,kind,label,height in [(-3.7,'E','기댓값 E',.9),(3.7,'H','엔트로피 H',2)]:
   self.add(triangle(x=x,scale=.7),mesh(kind,x=x,scale=.7,height=height),txt(label,x,-1.9,27,BLUE if kind=='E' else GOLD))
  self.play(FadeIn(tex(r'J_T(\mathbf p)=E(\mathbf p)+T H(\mathbf p),\quad T>0',0,-2.65,36,PURPLE)),run_time=.8)
 def s9(self):
  x=-2.8;self.add(triangle(x=x));self.play(Create(mesh('J',x=x)),run_time=1.6)
  p=optimum();b=project(p,x=x);top=project(p,value(p),x=x)
  self.add(tex(r'J_T(\mathbf p)=\mathbf p^\top\mathbf s+TH(\mathbf p)',3.7,2.4,33,PURPLE),txt('T = 1',3.7,1.5,29,DIM))
  self.to(5)
  self.play(FadeIn(VGroup(Dot(b,color=GREEN,radius=.08),DashedLine(b,top,color=GREEN),Dot(top,color=GREEN,radius=.11))),run_time=.8)
  self.add(txt('최댓점의 확률분포는?',3.7,.3,29,GREEN),txt('삼각형 위의 위치 p',3.7,-.7,24,DIM),txt('그 위치에서의 높이 J(p)',3.7,-1.5,24,DIM))
 def s10(self):
  self.add(simplex(-4.5,1.4,.45),tex(r'\sum_i p_i=1,\quad p_i\geq0',3,2.5,37),txt('제약조건 아래에서 최대화',3,1.5,28,DIM))
  self.play(FadeIn(tex(r'\mathcal L=\sum_i p_i s_i-T\sum_i p_i\log p_i-\lambda\left(\sum_i p_i-1\right)',0,-.7,38)),run_time=1)
  self.add(txt('기댓값',-4.5,-2.2,25,BLUE),txt('엔트로피 가중항',-.5,-2.2,25,GOLD),txt('확률 합 제약',4.2,-2.2,25,DIM))
 def s11(self):
  self.add(tex(r'\mathcal L=\sum_i p_i s_i-T\sum_i p_i\log p_i-\lambda(\sum_i p_i-1)',0,2.5,35))
  self.play(FadeIn(tex(r'\frac{\partial\mathcal L}{\partial p_i}=s_i-T(\log p_i+1)-\lambda',0,.7,48)),run_time=.8)
  self.to(2.5)
  self.play(FadeIn(tex(r's_i-T(\log p_i+1)-\lambda=0',0,-1.2,47,GREEN)),run_time=.8)
  self.add(txt('T > 0 · 최적해는 모든 확률이 양수인 내부에 존재',0,-2.65,24,DIM))
 def s12(self):
  self.add(tex(r'\log p_i=\frac{s_i}{T}-1-\frac\lambda T',-3.5,2.4,43))
  self.play(FadeIn(tex(r'\log p_i=\frac{s_i}{T}+C',-3.5,.7,47,GREEN)),run_time=.7)
  self.add(tex(r'C=-1-\frac\lambda T',-3.5,-1.1,36,DIM),txt('모든 후보에 공통인 상수',-3.5,-2.2,25,DIM))
  ax=Axes(x_range=[0,4,1],y_range=[-4,0,1],x_length=5.7,y_length=3.5,axis_config={'color':DIM,'include_numbers':True,'font_size':22}).move_to([3.6,.3,0]);self.add(ax)
  C=-np.log(np.exp(SCORES).sum());line=ax.plot(lambda v:v+C,x_range=[0,3.4],color=PURPLE);self.play(Create(line),run_time=.8)
  self.add(*[Dot(ax.c2p(v,v+C),color=GREEN) for v in [1,2,3]],txt('기울기 = 1/T',3.8,-2.3,27,PURPLE),txt('T = 1인 예시',3.8,-2.8,20,DIM))
 def s13(self):
  a=tex(r'\log p_i=\frac{s_i}{T}+C',0,2.3,45);self.add(a)
  self.to(1);b=tex(r'p_i=e^{s_i/T+C}=e^C e^{s_i/T}',0,.6,49,GOLD);self.play(FadeIn(b),run_time=.9)
  self.to(4)
  self.play(FadeIn(tex(r'p_i\propto e^{s_i/T}',0,-1.4,58,GREEN)),run_time=.8)
  self.add(txt('共通因子 eᶜ'.replace('共通因子','공통 인자')+' · 후보별 차이는 지수형 가중치에서',0,-2.65,26,DIM))
 def s14(self):
  self.add(tex(r'1=\sum_i p_i=e^C\sum_i e^{s_i/T}',0,2.5,37))
  self.play(FadeIn(tex(r'p_i^*=\frac{e^{s_i/T}}{\sum_j e^{s_j/T}}',0,1.1,48,GREEN)),run_time=.8)
  self.add(bars([3,2,1],x=-3.8,base=-1.8,width=5,scale=.55),bars(optimum(),x=3.8,base=-1.8,width=5,scale=2.6,percent=True,color=GREEN),txt('점수',-3.8,-2.5,26,BLUE),txt('최적 확률분포 · T = 1',3.8,-2.5,26,GREEN))
 def s15(self):
  x=-3.3;p=optimum();self.add(triangle(x=x,scale=.8),mesh('J',x=x,scale=.8));b=project(p,x=x,scale=.8);top=project(p,value(p),x=x,scale=.8)
  self.add(Dot(top,color=GREEN,radius=.1),DashedLine(b,top,color=GREEN),tex(r'\nabla^2J_T=-T\operatorname{diag}(1/p_i)',3.6,2.6,29),txt('T > 0 · 엄격한 오목성',3.6,1.7,27,DIM))
  ax=Axes(x_range=[-.6,.6,.3],y_range=[3,3.5,.25],x_length=5.5,y_length=3.2,axis_config={'color':DIM}).move_to([3.7,-.5,0]);q=np.array([-.4,.4,0])
  self.add(ax);self.play(Create(ax.plot(lambda t:value(p+t*q),x_range=[-.6,.6],color=PURPLE)),run_time=1)
  self.add(Dot(ax.c2p(0,value(p)),color=GREEN,radius=.08),txt('p*를 지나는 단면',3.8,-2.4,25,DIM),txt('유일한 전역 최댓점',-3.3,-2.6,29,GREEN))
 def s16(self):
  self.add(txt('점수 차이 → 확률 비율',-3.8,3,28,BLUE),txt('기댓값 + 엔트로피',3.8,3,28,PURPLE))
  ax=Axes(x_range=[0,3,1],y_range=[0,8,2],x_length=5,y_length=2.7,axis_config={'color':DIM}).move_to([-3.8,1,0]);self.add(ax,ax.plot(lambda x:np.exp(.65*x),x_range=[0,3],color=GOLD),triangle(x=3.8,y=.4,scale=.7),mesh('J',x=3.8,y=.4,scale=.7))
  self.add(tex(r'p_i=\frac{e^{ks_i}}{\sum_j e^{ks_j}}',-3.8,-1.5,39),tex(r'p_i^*=\frac{e^{s_i/T}}{\sum_j e^{s_j/T}}',3.8,-1.5,39))
  self.play(FadeIn(txt('동일한 지수형 확률분포',0,-2.65,31,GREEN)),run_time=.8)
 def s17(self):
  T=ValueTracker(.7);self.add(tex(r'k=\frac1T',0,2.8,48,GOLD))
  tri=simplex(3.6,.1,.75);self.add(tri)
  ax=Axes(x_range=[0,2,1],y_range=[0,18,6],x_length=5,y_length=3.2,axis_config={'color':DIM}).move_to([-3.8,.5,0]);self.add(ax)
  curve=always_redraw(lambda:ax.plot(lambda x:np.exp(x/T.get_value()),x_range=[0,2],color=GOLD))
  def labels():
   t=T.get_value();p=optimum(t);pos=flat(p,3.6,.1,.75)
   return VGroup(txt(f'k = {1/t:.2f}',-3.8,-1.6,31,BLUE),txt(f'T = {t:.2f}',3.6,-1.6,31,GOLD),Dot(pos,color=GREEN,radius=.1),txt('p*',pos[0]+.35,pos[1],25,GREEN),txt('최적 확률 ('+', '.join(f'{100*v:.1f}%' for v in p)+')',0,-2.65,27,GREEN))
  self.add(curve,always_redraw(labels));self.to(.7);self.play(T.animate.set_value(2.4),run_time=3.2)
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
