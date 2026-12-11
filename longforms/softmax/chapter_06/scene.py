"""Softmax chapter 6: exact 74-second independent scenes."""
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


PROB_COLORS=[GREEN,'#87B9AE','#BAD4CA']
UNIFORMS=np.random.default_rng(12).uniform(0,1,12)
def sample(p,u):return min(int(np.searchsorted(np.cumsum(p),u,side='right')),2)
def interval(p,x=0,y=0,width=11,height=.5,show_bounds=True):
 g=VGroup();left=x-width/2
 for i,v in enumerate(p):
  w=width*float(v);center=left+w/2
  g.add(Rectangle(width=max(.002,w),height=height,fill_color=PROB_COLORS[i],fill_opacity=1,stroke_width=0).move_to([center,y,0]))
  if w>.6:g.add(txt('ABC'[i],center,y,24,'#10151D'))
  left+=w
 if show_bounds:g.add(txt('0',x-width/2,y-.55,20,DIM),txt('1',x+width/2,y-.55,20,DIM))
 return g

class Chapter(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row;self.audit=[]
  self.add(txt('SOFTMAX  /  CHAPTER 6',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  self.add(txt('점수',-4.8,3,27,BLUE),txt('온도로 나누기',0,3,27,GOLD),txt('양수 가중치',4.8,3,27,GOLD))
  for si,y in zip([3,2,1],[2,.5,-1]):
   self.add(box(str(si),-4.8,y,w=2.3),box('',0,y,w=2.5,color=GOLD),tex(fr'\frac{{{si}}}{{T}}',0,y,36,GOLD),box('',4.8,y,w=2.5,color=GOLD),tex(fr'e^{{{si}/T}}',4.8,y,38,GOLD),Arrow([-3.5,y,0],[-1.4,y,0],color=DIM),Arrow([1.4,y,0],[3.4,y,0],color=DIM))
  self.play(FadeIn(tex(r'p_i(T)=\frac{e^{s_i/T}}{\sum_j e^{s_j/T}},\quad T>0',0,-2.5,40,GREEN)),run_time=.7)
 def s2(self):
  T=ValueTracker(1)
  ax=NumberLine(x_range=[0,12,2],length=7,include_numbers=True,font_size=22,color=DIM).move_to([-2.7,1.5,0]);self.add(ax,txt('온도로 나눈 점수 sᵢ/T',-2.7,3,27,BLUE))
  def state():
   t=T.get_value();p=optimum(t);g=VGroup()
   for si,label,yoff in zip([3,2,1],'ABC',[.45,.45,.45]):
    pos=ax.n2p(si/t);g.add(Dot(pos,color=BLUE),txt(label,pos[0],pos[1]+yoff,22,BLUE))
   g.add(bars(p,x=3.8,base=-1.2,width=5,scale=3.3,percent=True,color=GREEN),txt(f'T = {t:.2f}',-3.5,-.2,31,GOLD),txt(f'점수 차이 1/T = {1/t:.2f}',-3.5,-1.15,27,BLUE),txt(f'A/B 가중치 비율 = {np.exp(1/t):.2f}배',0,-2.6,29,GOLD))
   return g
  self.add(always_redraw(state));self.to(.7);self.play(T.animate.set_value(.25),run_time=3)
 def s3(self):
  self.add(txt('점수 (3, 2, 1) · 최고점 하나',0,3,29,BLUE))
  top=VGroup()
  for x,t in [(-4.8,1),(0,.5),(4.8,.1)]:top.add(bars(optimum(t),x=x,base=.5,width=3.7,scale=1.5,percent=True,color=GREEN),txt(f'T = {t}',x,2.6,24,GOLD))
  self.play(FadeIn(top),run_time=.8);self.to(5)
  self.play(top.animate.set_opacity(.18),run_time=.5)
  self.add(txt('T → 0⁺ 에서의 극한',0,-.2,26,GOLD))
  self.play(FadeIn(bars([1,0,0],x=-3.8,base=-2.1,width=5,scale=1.4,percent=True,color=GREEN)),FadeIn(bars([.5,.5,0],x=3.8,base=-2.1,width=5,scale=1.4,percent=True,color=GREEN)),run_time=.8)
  self.add(txt('점수 (3, 2, 1)',-3.8,-2.7,26,BLUE),txt('점수 (3, 3, 1) · 최고점 동률',3.8,-2.7,24,BLUE))
 def s4(self):
  self.add(tex(r'\frac{p_i}{p_j}=e^{(s_i-s_j)/T}\longrightarrow1',0,2.7,43,GOLD))
  row=VGroup()
  for x,t in [(-4.8,1),(0,5),(4.8,20)]:
   row.add(bars(optimum(t),x=x,base=-.9,width=3.7,scale=3.3,percent=True,color=GREEN),txt(f'T = {t}',x,1.9,25,GOLD),DashedLine([x-1.6,-.9+3.3/3,0],[x+1.6,-.9+3.3/3,0],color=GOLD))
  self.play(FadeIn(row),run_time=1)
  self.to(5)
  self.play(FadeIn(tex(r'T\to\infty\quad\Longrightarrow\quad p_i\to\frac1n',0,-2.1,44,GREEN)),run_time=.8)
  self.add(txt('固定された有限個の候補'.replace('固定された有限個の候補','고정된 유한한 후보 집합'),0,-2.8,24,DIM))
 def s5(self):
  p=optimum();bar=bars(p,base=.5,width=9,scale=3,percent=True,color=GREEN);self.add(bar,txt('확률분포 · T = 1',0,3,29,GREEN))
  band=interval(p,y=-1.4,width=11)
  self.play(FadeIn(band),run_time=.7)
  u=.78;xx=-5.5+u*11
  self.play(GrowArrow(Arrow([xx,-.3,0],[xx,-1.05,0],buff=0,color=GOLD)),run_time=.7)
  self.add(txt('U = 0.78 → B 선택',0,-2.65,30,GOLD))
 def s6(self):
  for y,t,label in [(2, .3,'낮은 온도'),(.1,1,'기준 온도'),(-1.6,5,'높은 온도')]:
   p=optimum(t);self.add(txt(f'T = {t} · {label}',-5.1,y+.5,24,GOLD),interval(p,y=y,width=11,height=.35,show_bounds=False))
   picks=[sample(p,u) for u in UNIFORMS]
   cells=VGroup(*[box('ABC'[v],-5.5+i, y-.6,w=.72,h=.45,color=PROB_COLORS[v]) for i,v in enumerate(picks)])
   self.play(LaggedStart(*[FadeIn(c) for c in cells],lag_ratio=.02),run_time=.7)
   counts=np.bincount(picks,minlength=3);self.add(txt('  '.join(f'{c}: {v}회' for c,v in zip('ABC',counts)),4.8,y+.5,21,DIM))
  self.add(txt('같은 12개 난수로 비교 · 유한 표본의 예시',0,-2.8,23,DIM))
 def s7(self):
  self.add(box('점수 (3, 2, 1)',-3.7,2.6,w=3.5),box('온도 T',3.7,2.6,color=GOLD))
  self.add(tex(r'\mathbf p=\operatorname{Softmax}(\mathbf s/T)',0,1.3,43,GREEN))
  self.add(txt('확률분포의 계산',-4.5,.4,27,DIM))
  p=optimum();band=interval(p,y=-.1,width=9);self.add(band)
  self.to(5)
  self.add(txt('확률분포는 고정 · 난수 U로 표본 추출',0,-1,28,GOLD))
  u=ValueTracker(.21)
  def draw():
   v=u.get_value();xx=-4.5+9*v;pick=sample(p,v)
   return VGroup(Arrow([xx,.9,0],[xx,.2,0],buff=0,color=GOLD),txt(f'U = {v:.2f}  →  {"ABC"[pick]} 선택',0,-2,32,GOLD))
  self.add(always_redraw(draw));self.play(u.animate.set_value(.78),run_time=1.6);self.to(8)
  self.play(u.animate.set_value(.96),run_time=1.2)
  self.add(txt('온도 변환과 무작위 추출은 별개의 연산',0,-2.8,25,DIM))
 def s8(self):
  T=ValueTracker(1)
  def state():
   t=T.get_value();p=optimum(t);g=VGroup(bars(p,base=-.6,width=10,scale=3,percent=True,color=GREEN),txt(f'T = {t:.1f}',0,3,31,GOLD))
   g.add(SurroundingRectangle(g[0][1:3],color=GOLD,buff=.16),txt('항상 A가 최고 확률',0,-1.5,29,GOLD))
   return g
  self.add(always_redraw(state));self.to(.6);self.play(T.animate.set_value(10),run_time=3.2)
  self.add(tex(r'\underset{i}{\arg\max}\ p_i(T)=\underset{i}{\arg\max}\ s_i,\quad T>0',0,-2.55,39),txt('A > B > C',0,2.4,25,BLUE))
 def s9(self):
  self.add(tex(r'J_T(\mathbf p)=\mathbb E_P[s]+TH(P)',0,2.85,39,PURPLE))
  t=ValueTracker(1)
  # Shared probability coordinates and fixed height scale in both surfaces.
  low=mesh('J',T=1,x=-3.6,scale=.7,height=.5);high=mesh('J',T=4,x=-3.6,scale=.7,height=.5)
  self.add(triangle(x=-3.6,scale=.7),low,simplex(3.8,.4,.65))
  def labels():
   T=t.get_value();p=optimum(T);loc=flat(p,3.8,.4,.65);base=project(p,x=-3.6,scale=.7,height=.5);top=project(p,value(p,T=T),x=-3.6,scale=.7,height=.5)
   return VGroup(Dot(loc,color=GREEN,radius=.09),Dot(top,color=GREEN,radius=.09),DashedLine(base,top,color=GREEN),txt(f'T = {T:.1f}',3.8,2.2,30,GOLD),txt(f'기대 점수 = {p@SCORES:.3f}',-3.6,-1.9,27,BLUE),txt(f'엔트로피 = {entropy(p):.3f}',3.8,-1.9,27,GOLD))
  self.add(always_redraw(labels));self.to(1)
  self.play(Transform(low,high),t.animate.set_value(4),run_time=3)
  self.add(txt('점수 차이를 반영하는 강도 · 기댓값과 엔트로피의 균형',0,-2.7,27,DIM))
class Shot01(Chapter):shot=1
class Shot02(Chapter):shot=2
class Shot03(Chapter):shot=3
class Shot04(Chapter):shot=4
class Shot05(Chapter):shot=5
class Shot06(Chapter):shot=6
class Shot07(Chapter):shot=7
class Shot08(Chapter):shot=8
class Shot09(Chapter):shot=9
