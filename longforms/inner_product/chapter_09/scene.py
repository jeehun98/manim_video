"""65-second Chapter 9: from signed coordinate products to function geometry."""
import os,sys,json
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
from longforms.computation_structure.layout import ChapterCamera

# MiKTeX may finish DVI generation but fail while writing its external log.
# Accept only a completed, error-free DVI transcript; genuine TeX failures raise.
from manim.utils import tex_file_writing as _tex
_original_compile_tex=_tex.compile_tex
def _verified_compile_tex(tex_file,tex_compiler,output_format):
 try:return _original_compile_tex(tex_file,tex_compiler,output_format)
 except ValueError:
  result=tex_file.with_suffix(output_format);log=tex_file.with_suffix('.log')
  transcript=log.read_text(errors='replace') if log.exists() else ''
  if result.exists() and result.stat().st_size>100 and 'Output written on' in transcript and not any(l.startswith('!') for l in transcript.splitlines()):
   return result
  raise
_tex.compile_tex=_verified_compile_tex

DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30;config.background_color='#10151F'
BG='#10151F';INK='#EEECE5';MUTED='#95A1B3';BLUE='#5089DB';GREEN='#209B88';GOLD='#DC9B32';PURPLE='#A18CDE';RED='#D97757'
@lru_cache(None)
def ct(s,size,color):return text(s,0,0,size,color)
def txt(s,x=0,y=0,size=30,color=INK,width=14):
 m=ct(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
@lru_cache(None)
def ce(s,size,color):return MathTex(s,font_size=size,color=color)
def eq(s,x=0,y=0,size=42,color=INK,width=14):
 m=ce(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def num(v,x,y,color=GOLD,size=36,sign=False):
 return DecimalNumber(v,num_decimal_places=2,font_size=size,color=color,include_sign=sign).move_to([x,y,0])
class ChapterScene(Scene):
 shot=0
 def __init__(self,**kwargs):super().__init__(camera_class=ChapterCamera,**kwargs)
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.records=[];self.body_bounds=[];self.key=None
  self.header=VGroup(Rectangle(width=16,height=1.5,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,3.75,0]),txt('내적에서 발견한 공통 구조',x=-3.6,y=4.1,size=21,width=8.2),txt('CHAPTER 9',x=6.3,y=4.1,size=17,color=MUTED,width=2),txt(self.info['title'],y=3.42,size=31),Line([-7.25,2.94,0],[7.25,2.94,0],color=MUTED,stroke_width=1,stroke_opacity=.35)).set_z_index(70)
  self.panel=Rectangle(width=16,height=1.4,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50)
  self.cap=VGroup().set_z_index(60);self.add(self.header,self.panel,self.cap);self.cap.add_updater(self.update_caption);self.update_caption(self.cap)
 def update_caption(self,m,dt=0):
  now=min(64.999999,self.offset+self.time)
  i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now)-1);s=DATA['sentences'][i]
  j=min(len(s['cards'])-1,int((now-s['start'])/(s['end']-s['start'])*len(s['cards'])))
  if (i,j)==self.key:return
  self.key=(i,j);m.become(txt(s['cards'][j],y=-3.65,size=29,width=14)).set_z_index(60)
  self.records.append(dict(sentence=i+1,card=j,left=float(m.get_left()[0]),right=float(m.get_right()[0]),bottom=float(m.get_bottom()[1]),top=float(m.get_top()[1])))
 def audit(self):
  for m in self.mobjects:
   if m in [self.header,self.panel,self.cap] or not m.width or not m.height:continue
   b=dict(left=float(m.get_left()[0]*.86),right=float(m.get_right()[0]*.86),bottom=float(m.get_bottom()[1]*.86-.35),top=float(m.get_top()[1]*.86-.35))
   assert b['left']>-7.8 and b['right']<7.8 and b['top']<2.9 and b['bottom']>-3.06,b
   self.body_bounds.append(b)
 def show(self,*objs,duration=.6):
  self.play(*[FadeIn(o,shift=UP*.05) for o in objs],run_time=duration);self.audit()
 def to(self,t):
  n=round((t-self.offset-self.time)*30)
  if n<0:raise RuntimeError(f'overrun {self.offset+self.time}>{t}')
  if n:self.wait(n/30,frozen_frame=False)
 def clear_body(self,duration=.5):
  objs=[m for m in self.mobjects if m not in [self.header,self.panel,self.cap]]
  if objs:self.play(*[FadeOut(m) for m in objs],run_time=duration)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.audit();self.cap.clear_updaters()
  assert all(c['bottom']>-4.35 and c['top']<-3.05 for c in self.records)
  out=Path(os.environ.get('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/f'{self.shot+1:02}.json').write_text(json.dumps(dict(captions=self.records,body=self.body_bounds),indent=2),encoding='utf-8')








def axes(x=0,y=.5,w=6,h=4):
 return Axes(x_range=[-1.6,1.9,1],y_range=[-1.5,1.6,1],x_length=w,y_length=h,tips=False,axis_config={'color':MUTED,'stroke_width':1,'include_ticks':False}).move_to([x,y,0])
def vectors(x=0,y=.6,w=6,h=4):
 o=np.array([x,y,0]);unit=min(w,h)/2.6
 a=VGroup(Line(o+LEFT*w/2,o+RIGHT*w/2,color=MUTED,stroke_width=1),Line(o+DOWN*h/2,o+UP*h/2,color=MUTED,stroke_width=1))
 u=Arrow(o,o+unit*np.array([1,1,0]),buff=0,color=BLUE);v=Arrow(o,o+unit*np.array([1,-1,0]),buff=0,color=GREEN)
 return VGroup(a,u,v,RightAngle(u,v,length=min(.22,unit*.3),color=GOLD))

def rectangles(values,widths,y=0,w=11,scale=1,colors=None):
 g=VGroup(Line([-w/2,y,0],[w/2,y,0],color=MUTED,stroke_width=1));left=-w/2
 for index,(v,ww) in enumerate(zip(values,widths)):
  ww=ww/sum(widths)*w;c=colors[index] if colors else BLUE if v>=0 else RED
  g.add(Rectangle(width=ww,height=max(.005,abs(v)*scale),color=c,stroke_width=1,fill_color=c,fill_opacity=.3).move_to([left+ww/2,y+v*scale/2,0]));left+=ww
 return g
def mini_wave(x,y,w=4,h=1.1,fn=lambda t:np.sin(t),color=BLUE):
 return ParametricFunction(lambda t:np.array([x+w*(t/TAU-.5),y+h*fn(t),0]),t_range=[0,TAU,.04],color=color,stroke_width=2.7)
def tile(i,mode='objects'):
 x,y=[(-4.5,1.5),(4.5,1.5),(-4.5,-1.35),(4.5,-1.35)][i]
 c=[BLUE,GREEN,GOLD,PURPLE][i]
 names=['벡터','함수','확률변수','양자 상태'] if mode=='objects' else ['기하학','함수해석학','확률론','양자역학']
 formulas=[r'\sum_i u_iv_i',r'\int f(x)g(x)\,dx',r'\mathbb E[XY]',r'\langle\psi|\phi\rangle'] if mode=='objects' else [r'\|v\|^2=\langle v,v\rangle',r'c_k=\langle e_k,f\rangle',r'\mathbb E[X|Y]=P_YX',r'p_k=|\langle k|\psi\rangle|^2']
 g=VGroup(RoundedRectangle(width=5.5,height=2.45,corner_radius=.13,color=c,stroke_opacity=.45,fill_color=c,fill_opacity=.035).move_to([x,y,0]),txt(names[i],x=x,y=y+.86,size=26,color=c,width=4.8))
 if i==0:
  g.add(vectors(x=x,y=y+.05,w=2.6,h=1.15) if mode=='objects' else VGroup(Ellipse(width=.8,height=1.2,color=BLUE).move_to([x,y+.05,0]),Circle(radius=.6,color=MUTED,stroke_opacity=.3).move_to([x,y+.05,0])))
 elif i==1:g.add(mini_wave(x,y+.03,w=3.4,h=.45),mini_wave(x,y+.03,w=3.4,h=.45,fn=lambda t:np.cos(t),color=GREEN))
 elif i==2:
  for j in range(6):
   g.add(Rectangle(width=.32,height=(j+1)*.13,color=BLUE,fill_color=BLUE,fill_opacity=.4).move_to([x+(j-2.5)*.4,y-.4+(j+1)*.065,0]))
 else:g.add(vectors(x=x,y=y+.04,w=2.4,h=1.2))
 g.add(eq(formulas[i],x=x,y=y-.84,size=28,color=c,width=4.9))
 return g
def dashboard(mode='objects'):
 ts=VGroup(*[tile(i,mode) for i in range(4)])
 center=VGroup(Circle(radius=1.03,color=PURPLE,fill_color=BG,fill_opacity=1),eq(r'\langle u,v\rangle',size=42,color=PURPLE),txt('내적',y=-.62,size=23)).move_to([0,.1,0])
 links=VGroup(*[Line([0,.1,0],[x,y,0],color=c,stroke_opacity=.5,stroke_width=1.5) for (x,y),c in zip([(-4.5,1.5),(4.5,1.5),(-4.5,-1.35),(4.5,-1.35)],[BLUE,GREEN,GOLD,PURPLE])])
 return VGroup(links,ts,center)
class Shot01(ChapterScene):
 shot=0
 def s01(self):
  # Begin with the previous chapter's two quadratic forms.
  a=VGroup(vectors(x=-3.6,y=.7,w=3.2,h=2.3),eq(r'v^{\mathsf T}Mv',x=-3.6,y=-1.6,size=36,color=BLUE))
  b=VGroup(rectangles([2,6],[.75,.25],y=0,w=4,scale=.3).shift(RIGHT*3.6),eq(r'\psi^\dagger A\psi',x=3.6,y=-1.6,size=36,color=PURPLE))
  self.add(a,b);self.to(.7)
  v=vectors(w=6,h=4)
  self.play(Transform(a,v),FadeOut(b),run_time=1.3)
  self.show(eq(r'u=(1,1)',x=3.6,y=2.4,size=34,color=BLUE),eq(r'v=(1,-1)',x=3.7,y=-1.4,size=34,color=GREEN),duration=.5);self.to(3)
  self.show(eq(r'\langle u,v\rangle=1\cdot1+1\cdot(-1)=0',y=-2.5,size=42),duration=.7)
class Shot02(ChapterScene):
 shot=1
 def s02(self):
  bars=rectangles([1,-1],[1,1]);label=eq(r'\sum_i u_iv_i=1-1=0',y=-2.5,size=42)
  title=txt('좌표별 곱 · 폭 1',y=2.8,size=30,color=GOLD)
  self.show(bars,label,title,duration=.5);self.to(8.5)
  vals=np.sin(np.linspace(.15,4*PI-.15,36))
  target=rectangles(vals,[1]*36,scale=1.5)
  self.play(Transform(bars,target),Transform(title,txt('구간 길이 Δx를 폭으로',y=2.8,size=30,color=GOLD)),Transform(label,eq(r'\sum_i f(x_i)g(x_i)\Delta x\ \longrightarrow\ \int f(x)g(x)\,dx',y=-2.5,size=37)),run_time=1.6);self.to(12)
  self.play(Transform(bars,rectangles([.4,-1,.7,-.6,1.1,-.5],[.1,.2,.15,.1,.25,.2],scale=1.3)),Transform(title,txt('사건의 확률 pᵢ를 폭으로 · 전체 확률 1',y=2.8,size=30,color=GOLD)),Transform(label,eq(r'\sum_i X_iY_i p_i=\mathbb E[XY]',y=-2.5,size=42)),run_time=1.7)
class Shot03(ChapterScene):
 shot=2
 def s03(self):
  d=dashboard();self.add(d[0],d[2])
  for i in range(4):
   self.show(d[1][i],duration=.55)
   self.to(17+i*1.35)
  self.to(22);self.show(txt('대상과 표기는 달라도, 내적의 구조는 유지됩니다',y=-2.95,size=26,color=MUTED),duration=.4)
class Shot04(ChapterScene):
 shot=3
 def s04(self):
  o=np.array([-3.5,-.6,0]);angle=ValueTracker(25*DEGREES)
  def picture():
   p=o+3.8*np.array([np.cos(angle.get_value()),np.sin(angle.get_value()),0]);q=np.array([p[0],o[1],0])
   return VGroup(Line(o+LEFT*.4,o+RIGHT*7,color=MUTED,stroke_width=1),Arrow(o,p,buff=0,color=PURPLE),Arrow(o,q,buff=0,color=GREEN),DashedLine(q,p,color=RED),RightAngle(Line(q,q+RIGHT),Line(q,q+UP),length=.18,color=GOLD))
  g=picture();self.show(g,txt('선택한 기준 e₁',x=4.1,y=-.6,size=25,color=GREEN),eq(r'v=\sum_k c_ke_k',y=2.8,size=38,color=PURPLE),eq(r'\langle e_j,v\rangle=\sum_k c_k\langle e_j,e_k\rangle=c_j',y=-2.3,size=38),txt('정규직교기저: 서로 다른 성분의 내적은 0',y=-2.95,size=25,color=MUTED))
  g.add_updater(lambda m:m.become(picture()));self.to(25)
  self.play(angle.animate.set_value(65*DEGREES),run_time=2);self.play(angle.animate.set_value(40*DEGREES),run_time=1.5);g.clear_updaters()
class Shot05(ChapterScene):
 shot=4
 def s05(self):
  boxes=VGroup(*[RoundedRectangle(width=6.5,height=2.55,corner_radius=.1,color=MUTED,stroke_opacity=.3).move_to([x,y,0]) for x,y in [(-3.7,1.5),(3.7,1.5),(-3.7,-1.35),(3.7,-1.35)]])
  self.add(boxes)
  # All four problems remain in the same space; emphasis follows the narration.
  f=VGroup(txt('주파수 성분 추출',x=-3.7,y=2.45,size=27,color=GREEN),mini_wave(-3.7,1.5,w=4.8,h=.4,fn=lambda t:.6*np.sin(t)+.4*np.sin(2*t)+.2*np.sin(3*t),color=PURPLE),eq(r'c_k=\langle e_k,f\rangle',x=-3.7,y=.6,size=29))
  o=np.array([2,.95,0]);q=np.array([4.4,.95,0]);p=np.array([5.1,1.9,0])
  pr=VGroup(txt('情報'.replace('情報','정보')+'로 제한된 부분공간',x=3.7,y=2.45,size=26,color=GOLD),Polygon([1,.7,0],[4.8,.4,0],[6,1.2,0],[2.2,1.5,0],color=BLUE,fill_color=BLUE,fill_opacity=.1),Arrow(o,p,buff=0,color=PURPLE),Arrow(o,q,buff=0,color=GREEN),DashedLine(q,p,color=RED),eq(r'\mathbb E[X|Y]=P_YX',x=3.7,y=.6,size=29))
  for item in list(pr)[1:-1]:item.shift(UP*.4)
  qm=VGroup(txt('양자 측정 확률',x=-3.7,y=-.4,size=27,color=PURPLE),vectors(x=-3.7,y=-1.35,w=2.7,h=1.1),eq(r'p_k=|\langle k|\psi\rangle|^2',x=-3.7,y=-2.3,size=29))
  rr=rectangles([2,6],[.75,.25],w=4.2,scale=.16,colors=[BLUE,GREEN]).shift([3.7,-1.65,0])
  obs=VGroup(txt('물리량의 기댓값',x=3.7,y=-.4,size=27,color=PURPLE),rr,eq(r'\langle\psi|\widehat A|\psi\rangle=3',x=3.7,y=-2.3,size=29))
  for g,t in [(f,34),(pr,37),(qm,40),(obs,43)]:
   self.show(g,duration=.6);self.to(t)
  self.play(Transform(f[1],mini_wave(-3.7,1.5,w=4.8,h=.4,fn=lambda t:np.sin(2*t),color=GREEN)),run_time=.7)
class Shot06(ChapterScene):
 shot=5
 def s06(self):
  d=dashboard('fields');self.add(d)
  self.to(46)
  self.play(d.animate.scale(.84).shift(UP*.28),run_time=2)
  statement=txt('대상의 확장',x=-3.7,y=-2.7,size=30,color=MUTED)
  self.show(statement);self.to(50)
  self.play(Transform(statement,txt('구조와 성질의 보존',x=-3.7,y=-2.7,size=30,color=GOLD)),run_time=.8)
  self.show(txt('서로 다른 문제의 연결',x=3.7,y=-2.7,size=30,color=PURPLE),duration=.6)
  # Trace the common inner-product relationships without introducing new claims.
  for i in range(4):
   self.play(Circumscribe(d[1][i],color=[BLUE,GREEN,GOLD,PURPLE][i],buff=.07),run_time=.85)
  self.to(57)
  self.play(Circumscribe(d[2],color=PURPLE,buff=.1),run_time=1)
class Shot07(ChapterScene):
 shot=6
 def s07(self):
  d=dashboard('fields').scale(.84).shift(UP*.28);self.add(d)
  faint=d[1].copy()
  for part in faint.family_members_with_points():
   part.set_fill(opacity=part.get_fill_opacity()*.18,family=False)
   part.set_stroke(opacity=part.get_stroke_opacity()*.18,family=False)
  self.play(d[0].animate.set_stroke(opacity=.18),Transform(d[1],faint),d[2].animate.scale(1.35),run_time=1.5)
  self.show(txt('내적이라는 연산에서 발견한 수학적 세계',y=-2.1,size=37,color=INK),duration=.9)
  self.show(txt('기하학에서 양자역학까지',y=-2.85,size=25,color=MUTED),duration=.6)
