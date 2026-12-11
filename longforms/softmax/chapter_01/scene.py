"""Softmax chapter 1: exact 83-second independent scenes."""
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
  self.add(txt('SOFTMAX  /  CHAPTER 1',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  sentence=box('오늘 날씨가 정말 ___',0,2.6,w=8,color=DIM)
  self.play(FadeIn(sentence),run_time=.5)
  candidates=VGroup(*[box(t,x,1.25,w=2.4,h=.7) for t,x in zip(['좋다','춥다','덥다'],[-4,0,4])])
  branches=VGroup(*[Line([0,2.05,0],[x,1.6,0],color=DIM,stroke_opacity=.5) for x in [-4,0,4]])
  self.play(Create(branches),FadeIn(candidates),run_time=.7)
  self.play(FadeIn(bars([3,2,-1],base=-1.1,width=12,scale=.53)),run_time=1)
  self.add(txt('Logits · 세 후보로 단순화한 예시',0,-2.6,22,DIM))
 def pipeline(self):
  g=VGroup()
  for y,s,p in zip([2.1,.6,-.9],[3,2,-1],[72.1,26.5,1.3]):
   g.add(box(str(s),-4.6,y),box('',0,y,color=GOLD),tex('e^{'+str(s)+'}',0,y,color=GOLD),box(f'{p:.1f}%',4.6,y,color=GREEN),Arrow([-3.2,y,0],[-1.5,y,0],color=DIM),Arrow([1.5,y,0],[3.2,y,0],color=DIM))
  return g
 def s2(self):
  self.add(txt('점수',-4.6,3.05,26,BLUE),txt('양수 가중치',0,3.05,26,GOLD),txt('확률',4.6,3.05,26,GREEN))
  self.play(FadeIn(self.pipeline()),run_time=1.5)
  self.to(3)
  self.play(FadeIn(tex(r'p_i=\frac{e^{s_i}}{\sum_j e^{s_j}}',0,-2.05,39)),run_time=.6)
  self.add(txt('Softmax',5.3,-2.3,27,GREEN),txt('반올림된 값',5.3,-2.8,18,DIM))
 def s3(self):
  a=box('점수',-4.5,.8);b=box('',0,.8,h=1.8,color=GOLD);c=box('확률',4.5,.8,color=GREEN)
  self.add(a,b,c,tex('e^x',0,.8,64,GOLD),Arrow(a.get_right(),b.get_left(),color=DIM),Arrow(b.get_right(),c.get_left(),color=DIM))
  self.play(Indicate(b,color=GOLD),run_time=1)
  self.play(Create(DashedLine([-4.5,-.3,0],[4.5,-.3,0],color=DIM)),run_time=.7)
  self.add(txt('점수를 바로 나누면 어떨까?',0,-1.3,34))
 def s4(self):
  for x,label in [(-4.8,'점수와 확률'),(0,'정보의 불확실성'),(4.8,'물리학의 열평형')]:self.add(txt(label,x,-1.6,27))
  curve=VMobject(color=BLUE).set_points_as_corners([[-6.5+u,-.8+np.exp(u)/6,0] for u in np.linspace(0,2.5,80)])
  self.play(Create(curve),run_time=1)
  wire=VGroup()
  def proj(a,b):
   p=np.array([a,b,1-a-b]);h=-sum(v*np.log(v) for v in p if v>0)
   return [2.8*(a-b),-.8+1.4*(1-a-b)+1.1*h,0]
  for a in np.linspace(.02,.98,16):
   bs=np.linspace(.001,1-a-.001,55)
   wire.add(VMobject(color=GREEN,stroke_width=1.1).set_points_as_corners([proj(a,b) for b in bs]))
  for b in np.linspace(.02,.98,16):
   wire.add(VMobject(color=GREEN,stroke_width=1).set_points_as_corners([proj(a,b) for a in np.linspace(.001,1-b-.001,55)]))
  self.play(Create(wire),run_time=1.8)
  states=VGroup()
  for y,n in [(-.6,7),(.65,4),(1.9,2)]:
   states.add(Line([3.3,y,0],[6.6,y,0],color=DIM))
   states.add(*[Dot([3.55+i*.42,y+.22,0],radius=.09,color=GOLD) for i in range(n)])
  self.play(FadeIn(states),run_time=1)
  self.add(txt('三 상태의 관측 빈도를 나타낸 개념도'.replace('三','세'),4.8,-2.3,18,DIM))
 def s5(self):
  self.add(bars([3,2,-1],base=-.5,width=10,labels=['A','B','C']))
  self.to(4)
  self.play(FadeIn(tex(r'p_i\geq0',-3.2,-2.4,37)),FadeIn(tex(r'\sum_i p_i=1',3.2,-2.4,37)),run_time=.8)
 def s6(self):
  self.add(tex(r'3+2-1=4',0,2.85,39))
  b=bars([3,2,-1],base=-.4,width=10,scale=.6);self.add(b)
  self.play(Transform(b,bars([.75,.5,-.25],base=-.4,width=10,scale=3)),run_time=1.4)
  self.add(tex(r'\frac{(3,2,-1)}{4}=(0.75,0.50,-0.25)',0,-1.9,34))
  self.play(FadeIn(txt('合計 = 1'.replace('合計','합계')+'   ✓',-3.4,-2.65,27,GREEN)),FadeIn(txt('음수인 값   ×',3.4,-2.65,27,RED)),run_time=.6)
 def s7(self):
  left=bars([3,2,-1],x=-3.8,base=-.5,width=5,scale=.7);self.add(left)
  self.play(Transform(left,bars([3,2,1],x=-3.8,base=-.5,width=5,scale=.7)),run_time=1)
  self.to(3)
  self.add(txt('점수',-3.8,2.7,27,BLUE),txt('단순 정규화',3.8,2.7,27,GREEN))
  self.play(FadeIn(bars(np.array([3,2,1])/6,x=3.8,base=-.5,width=5,scale=4.2,percent=True,color=GREEN)),run_time=1)
  self.add(tex(r'p_i=\frac{s_i}{\sum_j s_j}',0,-2,37),txt('음이 아닌 값  ✓     합계 = 1  ✓',0,-2.8,25,GREEN))
 def s8(self):
  # One fixed scale throughout the +10 shift.
  def graph(c):
   g=bars([3+c,2+c,1+c],base=-1.6,width=11,scale=.3)
   for i,v in enumerate([3,2,1]):
    if c>0:g.add(Rectangle(width=2.2,height=c*.3,stroke_width=0,fill_color=GOLD,fill_opacity=.85).move_to([(i-1)*11/3,-1.6+v*.3+c*.15,0]))
   return g
  c=ValueTracker(0);g=always_redraw(lambda:graph(c.get_value()));label=always_redraw(lambda:txt(f'모든 점수에 +{c.get_value():.0f}',0,-2.5,29,GOLD));self.add(g,label)
  self.play(c.animate.set_value(10),run_time=2.2,rate_func=smooth)
 def s9(self):
  for x,label in [(-3.8,'기존 점수'),(3.8,'모두 +10')]:self.add(txt(label,x,3,26))
  self.add(bars([3,2,1],x=-3.8,base=.7,width=5,scale=.13),bars([13,12,11],x=3.8,base=.7,width=5,scale=.13))
  self.add(txt('인접 점수 차이 = 1',-3.8,.15,21,DIM),txt('인접 점수 차이 = 1',3.8,.15,21,DIM))
  l=bars(np.array([3,2,1])/6,x=-3.8,base=-2.3,width=5,scale=3.4,percent=True,color=GREEN)
  r=bars(np.array([3,2,1])/6,x=3.8,base=-2.3,width=5,scale=3.4,percent=True,color=GOLD)
  self.play(FadeIn(l),FadeIn(r),run_time=.8)
  self.play(Transform(r,bars(np.array([13,12,11])/36,x=3.8,base=-2.3,width=5,scale=3.4,percent=True,color=GOLD)),run_time=2)
 def s10(self):
  line=NumberLine(x_range=[0,15,1],length=12,include_numbers=True,font_size=22,color=DIM).move_to([0,1.5,0]);self.add(line)
  dots=VGroup(*[Dot(line.n2p(v),radius=.1,color=BLUE) for v in [1,2,3]])
  labels=VGroup(*[txt(str(v),line.n2p(v)[0],2.05,24) for v in [1,2,3]])
  self.add(dots,labels)
  self.play(dots.animate.shift(RIGHT*8),Transform(labels,VGroup(*[txt(str(v),line.n2p(v)[0],2.05,24) for v in [11,12,13]])),run_time=2)
  self.add(tex(r'(s_i+c)-(s_j+c)=s_i-s_j',0,-.2,43))
  self.play(FadeIn(txt('상대적 차이  유지',-3.5,-1.5,30,GREEN)),FadeIn(txt('단순 정규화 결과  변화',3.5,-1.5,30,RED)),run_time=.7)
  self.add(txt('상대적 차이를 중요하게 볼 때 선택하는 설계 조건',0,-2.6,23,DIM))
 def s11(self):
  for y,vals in [(1.7,'3   2   1'),(-.3,'13  12  11')]:
   self.add(box(vals,-4.8,y,w=3),box('F',0,y,color=GOLD),box('p₁  p₂  p₃',4.8,y,w=3,color=GREEN),Arrow([-3.1,y,0],[-1.4,y,0],color=DIM),Arrow([1.4,y,0],[3.1,y,0],color=DIM))
  self.add(txt('=',4.8,.7,38,GREEN))
  self.play(FadeIn(tex(r'F:\mathbb R^n\longrightarrow\Delta^{n-1}',-3.1,-1.9,34)),run_time=.5)
  self.play(FadeIn(tex(r'F(\mathbf s+c\mathbf 1)=F(\mathbf s)',3,-1.9,34)),run_time=.5)
  self.add(txt('모든 실수 점수 처리',-3.1,-2.65,23,DIM),txt('공통 이동에도 같은 확률분포',3,-2.65,23,DIM))
 def s12(self):
  for y,s in [(2,'s₁'),(.65,'s₂'),(-.7,'s₃')]:
   self.add(box(s,-4.7,y,w=2),box('g('+s+')',-.7,y,w=2.5,color=GOLD),Arrow([-3.5,y,0],[-2.1,y,0],color=DIM))
  self.add(box('정규화',4.2,.65,w=3,h=3.8,color=GREEN))
  self.add(*[Arrow([.7,y,0],[2.5,y,0],color=DIM) for y in [2,.65,-.7]])
  self.add(tex(r'p_i=\frac{g(s_i)}{\sum_jg(s_j)}',-1,-2.2,38),tex('g(x)=?',4.2,-2.2,40,GOLD))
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
