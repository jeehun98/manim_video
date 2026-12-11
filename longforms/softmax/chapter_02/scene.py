"""Softmax chapter 2: exact 79-second independent scenes."""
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
def tex(s,x=0,y=0,size=36,color=INK):return MathTex(s,font_size=size,color=color).move_to([x,y,0])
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
class Chapter(Scene):
 shot=1
 def to(self,t):
  n=round((t-self.time)*30);assert n>=0,(self.shot,self.time,t)
  if n:self.wait(n/30,frozen_frame=False)
 def construct(self):
  row=DATA['scenes'][self.shot-1];self.row=row;self.audit=[]
  self.add(txt('SOFTMAX  /  CHAPTER 2',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  self.add(txt('점수',-4.8,3.05,26,BLUE),txt('양수 가중치',0,3.05,26,GOLD),txt('확률',4.8,3.05,26,GREEN))
  left=VGroup();middle=VGroup();right=VGroup()
  for y,v in zip([2,.65,-.7],[3,2,1]):
   left.add(box(str(v),-4.8,y,w=2.4))
   middle.add(box('',0,y,w=2.5,color=GOLD),tex(f'g({v})',0,y,35,GOLD),Arrow([-3.4,y,0],[-1.4,y,0],color=DIM))
   right.add(box('',4.8,y,w=2.5,color=GREEN),tex(r'\frac{g('+str(v)+')}{Z}',4.8,y,34,GREEN),Arrow([1.4,y,0],[3.4,y,0],color=DIM))
  self.add(left);self.play(FadeIn(middle),run_time=1)
  self.play(FadeIn(tex('Z=g(3)+g(2)+g(1)',0,-1.9,34,GOLD)),run_time=.7)
  self.play(FadeIn(right),run_time=1)
  self.add(tex(r'g:\mathbb R\to(0,\infty)',-3.5,-2.7,30),tex(r'p_i=\frac{g(s_i)}{\sum_j g(s_j)}',3.5,-2.55,34))
 def s2(self):
  self.add(tex(r'p_i=\frac{g(s_i)}{Z}',-3.7,2.3,43,BLUE),tex(r'p_j=\frac{g(s_j)}{Z}',3.7,2.3,43,BLUE))
  e=tex(r'\frac{p_i}{p_j}=\frac{g(s_i)/Z}{g(s_j)/Z}',0,.5,48)
  self.play(FadeIn(e),run_time=.7);self.to(2)
  f=tex(r'\frac{p_i}{p_j}=\frac{g(s_i)}{g(s_j)}\cdot\frac{Z}{Z}',0,.5,48)
  self.play(TransformMatchingTex(e,f),run_time=1)
  self.to(4)
  final=tex(r'\frac{p_i}{p_j}=\frac{g(s_i)}{g(s_j)}',0,-.3,54,GREEN)
  self.play(TransformMatchingTex(f,final),run_time=.8)
  self.add(txt('정규화는 가중치의 비율을 바꾸지 않는다',0,-2.1,28,DIM))
 def s3(self):
  self.add(Line([-6.3,1.65,0],[6.3,1.65,0],color=DIM))
  points=VGroup(Dot([-4,1.65,0],color=BLUE),Dot([-.5,1.65,0],color=BLUE))
  labels=VGroup(tex('x',-4,2.3),tex('y',-.5,2.3))
  span=VGroup(Line([-4,1.05,0],[-.5,1.05,0],color=GREEN),tex('y-x',-2.25,.55,30,GREEN))
  self.add(points,labels,span)
  self.play(points.animate.shift(RIGHT*3),span.animate.shift(RIGHT*3),Transform(labels,VGroup(tex('x+c',-1,2.3),tex('y+c',2.5,2.3))),run_time=1.5)
  self.add(txt('두 점수에 공통으로 +c',0,-.6,28,GOLD))
  self.play(FadeIn(tex(r'\frac{g(x+c)}{g(y+c)}=\frac{g(x)}{g(y)}',0,-1.85,47)),run_time=.7)
 def s4(self):
  self.add(txt('점수 공간',-5.5,3.05,26,BLUE),txt('가중치 공간',-5.4,.8,26,GOLD))
  xs=[-4.5,-1.5,1.5,4.5]
  self.add(Line([-6,2.1,0],[6,2.1,0],color=DIM),Line([-6,-1.9,0],[6,-1.9,0],color=DIM))
  def pair(i):
   x=xs[i];v=2**(i+1)
   return VGroup(Dot([x,2.1,0],color=BLUE),txt(str(i+1),x,2.65,27),DashedLine([x,1.85,0],[x,1.2,0],color=DIM),Rectangle(width=1.5,height=v*.15,fill_color=GOLD,fill_opacity=.9,stroke_width=0).move_to([x,-1.9+v*.075,0]),txt(str(v),x,-1.9+v*.15+.3,28,GOLD),tex(f'g({i+1})',x,-2.4,28))
  self.play(FadeIn(pair(0)),FadeIn(pair(1)),run_time=.9)
  arrows=VGroup(Arrow([-4.3,1.5,0],[-1.7,1.5,0],buff=0,color=BLUE),txt('+1',-3,1.15,24,BLUE),txt('×2',-3,-.7,27,GOLD))
  self.play(FadeIn(arrows),run_time=.6);self.to(4)
  self.play(FadeIn(pair(2)),FadeIn(txt('+1',0,1.15,24,BLUE)),FadeIn(txt('×2',0,-.7,27,GOLD)),run_time=1)
  self.to(8)
  self.play(FadeIn(pair(3)),FadeIn(txt('+1',3,1.15,24,BLUE)),FadeIn(txt('×2',3,-.5,27,GOLD)),run_time=1)
  self.add(txt('同じ増分 → 同じ倍率'.replace('同じ増分','같은 증가량').replace('同じ倍率','같은 증가 비율'),0,-2.8,25,DIM))
 def s5(self):
  self.add(txt('공통 배율을 바꾸어도 확률은 같다',0,3,25,DIM))
  norm=tex(r'\widetilde g(x)=\frac{g(x)}{g(0)},\qquad\widetilde g(0)=1',0,2.05,38)
  self.play(FadeIn(norm),run_time=.6)
  self.add(txt('정규화한 함수를 다시 g로 표기',0,1.25,22,DIM))
  cond=tex(r'\frac{g(x+y)}{g(y)}=\frac{g(x)}{g(0)}',0,.2,47)
  self.play(FadeIn(cond),run_time=.8);self.to(3.4)
  step=tex(r'\frac{g(x+y)}{g(y)}=g(x)',0,.2,47)
  self.play(TransformMatchingTex(cond,step),run_time=.8)
  self.to(5)
  result=tex('g(x+y)=g(x)g(y)',0,-.5,50,GOLD)
  self.play(TransformMatchingTex(step,result),run_time=.8)
  self.add(tex(r'0\xrightarrow{+x}x\xrightarrow{+y}x+y',-3.7,-2,34,BLUE),tex(r'1\xrightarrow{\times g(x)}g(x)\xrightarrow{\times g(y)}g(x+y)',3.4,-2,31,GOLD))
 def s6(self):
  ax=Axes(x_range=[-2,3.2,1],y_range=[0,9,2],x_length=7.2,y_length=4.1,axis_config={'color':DIM,'include_numbers':True,'font_size':23}).move_to([-2.4,.55,0])
  self.add(ax,txt('가중치 g(x)',-4,3,24,GOLD))
  pts=VGroup(*[Dot(ax.c2p(x,2**x),radius=.065,color=GOLD) for x in [0,1,2,3]])
  self.add(pts);dense=VGroup(*[Dot(ax.c2p(x,2**x),radius=.025,color=GOLD) for x in np.linspace(-2,3,55)])
  self.play(FadeIn(dense),run_time=.7)
  self.play(Create(ax.plot(lambda x:2**x,x_range=[-2,3.1],color=GOLD)),run_time=1)
  self.add(tex(r'2^x=e^{(\log 2)x}',4,1.9,37),tex('g(x)=e^{kx}',4,.4,47,GOLD),txt('연속성 · 양수 조건',4,-.8,26,DIM),tex('g(x+y)=g(x)g(y)',0,-2.35,38))
 def s7(self):
  ax=Axes(x_range=[-2,2,1],y_range=[0,8,2],x_length=6.3,y_length=3.7,axis_config={'color':DIM,'include_numbers':True,'font_size':22}).move_to([-3,.7,0])
  k=ValueTracker(-1)
  curve=always_redraw(lambda:ax.plot(lambda x:np.exp(k.get_value()*x),x_range=[-2,2],color=RED if k.get_value()<-.01 else GOLD))
  label=always_redraw(lambda:txt(f'k = {k.get_value():.1f}',-3,-1.65,30,GOLD))
  def probs():
   p=np.exp(k.get_value()*np.array([1,2,3]));p/=p.sum();g=VGroup()
   for i,v in enumerate(p):
    y=1.9-i*1.3
    g.add(txt(f'점수 {i+1}',1,y,24,DIM),Rectangle(width=max(.01,v*4.4),height=.35,stroke_width=0,fill_color=GREEN,fill_opacity=1).align_to([2,y,0],LEFT).set_y(y),txt(f'{v*100:.1f}%',6.2,y,25,GREEN))
   return g
  pp=always_redraw(probs);self.add(ax,curve,label,pp,tex('g(x)=e^{kx}',-3,3.1,35),txt('점수에 따른 확률',3.7,3.1,25,GREEN))
  self.to(.4);self.play(k.animate.set_value(0),run_time=.9);self.to(1.8)
  self.play(k.animate.set_value(1),run_time=1.3)
  self.add(tex('k>0',3.5,-2.1,45,GOLD),txt('높은 점수에 높은 확률',0,-2.7,25,DIM))
 def s8(self):
  self.add(tex(r'p_i=\frac{e^{ks_i}}{\sum_j e^{ks_j}}',0,2.35,43))
  eq=tex(r'\frac{p_i}{p_j}=\frac{e^{ks_i}}{e^{ks_j}}',0,.7,49)
  self.add(eq);self.to(1)
  nxt=tex(r'\frac{p_i}{p_j}=e^{k(s_i-s_j)}',0,.7,49)
  self.play(TransformMatchingTex(eq,nxt),run_time=.8);self.to(2.5)
  final=tex(r'\log\frac{p_i}{p_j}=k(s_i-s_j)',0,-1.15,52,GREEN)
  self.play(FadeIn(final),run_time=.8)
  self.add(txt('확률의 로그 비율 = 점수 차이 × k',0,-2.6,27,DIM))
 def s9(self):
  ax=NumberLine(x_range=[0,4,1],length=10,include_numbers=True,font_size=23,color=DIM).move_to([0,1.9,0]);self.add(ax,txt('점수 공간 · k = 1인 두 후보 예시',0,3.1,26,BLUE))
  d=ValueTracker(1)
  point=always_redraw(lambda:VGroup(Dot(ax.n2p(0),color=DIM),txt('B',ax.n2p(0)[0],2.5,26),Dot(ax.n2p(d.get_value()),color=BLUE),txt('A',ax.n2p(d.get_value())[0],2.5,26),Line(ax.n2p(0)+DOWN*.55,ax.n2p(d.get_value())+DOWN*.55,color=BLUE)))
  def output():
   v=d.get_value();pa=1/(1+np.exp(-v));g=VGroup()
   for y,p,label in [(.25,pa,'A'),(-.6,1-pa,'B')]:
    g.add(txt(label,-6,y,26),Rectangle(width=max(.01,p*9),height=.4,fill_color=GREEN,fill_opacity=1,stroke_width=0).move_to([-5+p*4.5,y,0]),txt(f'{100*p:.1f}%',5.2,y,27,GREEN))
   g.add(txt(f'점수 차이  {v:.1f}',-3.5,-1.8,30,BLUE),txt(f'확률 비율  {np.exp(v):.2f}배',3.2,-1.8,30,GREEN))
   return g
  self.add(point,always_redraw(output),tex(r'\frac{p_A}{p_B}=e^{k(s_A-s_B)}',0,-2.5,34))
  self.to(.6);self.play(d.animate.set_value(2),run_time=1.4);self.to(2.5);self.play(d.animate.set_value(3),run_time=1.5)
 def s10(self):
  self.add(txt('기존 점수',-3.8,3.1,25),txt('공통 이동한 점수',3.8,3.1,25))
  self.add(bars([3,2,1],x=-3.8,base=.7,width=5,scale=.13))
  c=ValueTracker(0)
  def shifted():
   shift=c.get_value();g=bars(np.array([3,2,1])+shift,x=3.8,base=.7,width=5,scale=.13)
   for i,v in enumerate([3,2,1]):
    if shift>0:g.add(Rectangle(width=1,height=shift*.13,stroke_width=0,fill_color=GOLD,fill_opacity=.85).move_to([3.8+(i-1)*5/3,.7+v*.13+shift*.065,0]))
   return g
  self.add(always_redraw(shifted))
  for x in [-3.8,3.8]:self.add(bars(np.exp([3,2,1])/np.exp([3,2,1]).sum(),x=x,base=-1.95,width=5,scale=3.0,percent=True,color=GREEN))
  self.add(txt('指数関数 → 正規化'.replace('指数関数','지수함수').replace('正規化','정규화'),0,.2,22,GOLD))
  self.add(tex(r'\frac{e^{k(s_i+c)}}{\sum_j e^{k(s_j+c)}}=\frac{e^{ks_i}}{\sum_j e^{ks_j}}',0,-2.6,30))
  self.play(c.animate.set_value(10),run_time=2.5)
  self.add(txt('동일한 확률분포 · k = 1',0,-.2,23,GREEN))
  self.to(5)
  self.add(txt('공통 배율',0,2.4,20,DIM))
  self.play(FadeIn(tex(r'\times e^{10}',0,1.8,34,GOLD)),run_time=.5)
 def s11(self):
  self.add(box('점수',-4.8,1.7,color=BLUE),box('Softmax',0,1.7,w=3,color=GOLD),box('확률분포',4.8,1.7,w=3,color=GREEN),Arrow([-3.4,1.7,0],[-1.6,1.7,0],color=DIM),Arrow([1.7,1.7,0],[3.2,1.7,0],color=DIM))
  self.to(1)
  plots=VGroup()
  for x,vals,label in [(-4.8,[1/3]*3,'균등한 분포'),(0,[.665,.245,.09],'편향된 분포'),(4.8,[.98,.01,.01],'집중된 분포')]:
   plots.add(bars(vals,x=x,base=-1.7,width=3.7,scale=2.3,color=GREEN,percent=True),txt(label,x,-2.35,25,DIM))
  self.play(FadeIn(plots),run_time=1)
  self.add(txt('어떤 확률분포를 선택해야 할까?',0,-2.8,27))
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
