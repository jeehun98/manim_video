"""Softmax chapter 3: exact 67-second independent scenes."""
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
  self.add(txt('SOFTMAX  /  CHAPTER 3',-5.45,4.08,20,DIM),txt(row['title'],2.8,4.08,24),Line([-7.2,3.65,0],[7.2,3.65,0],color=DIM,stroke_opacity=.25))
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
  self.add(txt('가능한 결과는 A, B, C · 각 결과의 확률은 모른다',0,2.9,28,DIM))
  groups=VGroup()
  for x,p,label in [(-4.8,[1/3]*3,'분포 ①'),(0,[.665,.245,.09],'분포 ②'),(4.8,[.98,.01,.01],'분포 ③')]:
   groups.add(bars(p,x=x,base=-.7,width=3.7,scale=2.65,percent=True,color=GREEN),txt('A       B       C',x,-1.15,22,DIM),txt(label,x,-1.85,25,DIM))
  self.play(FadeIn(groups),run_time=1)
  self.add(tex('p_A+p_B+p_C=1',0,-2.65,35))
  self.to(5)
  self.play(Indicate(groups[0],color=GOLD),Indicate(groups[2],color=GOLD),run_time=.7)
 def s2(self):
  self.add(txt('집중된 분포',-3.8,3.05,27),txt('반복 추출 예시',3.5,3.05,25,DIM))
  graph=bars([.98,.01,.01],x=-3.8,base=.3,width=4.8,scale=2.1,percent=True,color=GREEN)
  self.add(graph)
  grid=VGroup(*[box('A',1.2+(i%6)*.85,2.05-(i//6)*.9,w=.65,h=.65,color=GREEN) for i in range(12)])
  self.play(LaggedStart(*[FadeIn(c) for c in grid],lag_ratio=.07),run_time=1.2)
  self.add(txt('예측하기 쉬움',-3.8,-.45,27,GOLD))
  self.to(3.7)
  bottom=bars([1/3]*3,x=-3.8,base=-2.4,width=4.8,scale=2.1,percent=True,color=GREEN)
  self.play(FadeIn(bottom),run_time=.6)
  mixed='ACBBACABCCAB'
  grid2=VGroup(*[box(t,1.2+(i%6)*.85,-.9-(i//6)*.9,w=.65,h=.65,color=GREEN) for i,t in enumerate(mixed)])
  self.play(LaggedStart(*[FadeIn(c) for c in grid2],lag_ratio=.06),run_time=1.1)
  self.add(txt('균등분포 · 예측하기 어려움',-3.8,-2.85,24,GOLD),txt('분포의 특징을 보여주는 추출 예시',3.7,-2.75,20,DIM))
 def s3(self):
  for x,p,label,value in [(-3.8,[.98,.01,.01],'낮은 불확실성',.1),(3.8,[1/3]*3,'높은 불확실성',1)]:
   self.add(bars(p,x=x,base=-.3,width=5,scale=2.7,color=GREEN,percent=True),txt(label,x,-1.15,28,DIM))
   self.play(GrowFromEdge(Rectangle(width=5*value,height=.13,stroke_width=0,fill_color=GOLD,fill_opacity=1).move_to([x-2.5+2.5*value,-1.8,0]),LEFT),run_time=.5)
  self.play(FadeIn(txt('Entropy',0,-2.5,35,GOLD)),run_time=.6)
 def s4(self):
  ax=Axes(x_range=[0,1,.25],y_range=[0,3,1],x_length=7.5,y_length=3.9,axis_config={'color':DIM,'include_numbers':True,'font_size':23}).move_to([-2.4,.5,0])
  self.add(ax,tex(r'I(p)=-\log p',3.8,2.5,43,GOLD),txt('自然対数 · nat'.replace('自然対数','자연로그'),3.8,1.6,22,DIM))
  self.play(Create(ax.plot(lambda p:-np.log(p),x_range=[.05,1],color=GOLD)),run_time=.8)
  prob=ValueTracker(.665)
  def marker():
   p=prob.get_value();ip=-np.log(p);loc=ax.c2p(p,ip)
   return VGroup(Dot(loc,color=GOLD),DashedLine(ax.c2p(p,0),loc,color=GREEN),DashedLine(ax.c2p(0,ip),loc,color=GREEN),txt(f'발생 확률  {100*p:.1f}%',3.8,.3,29,GREEN),txt(f'정보량  {ip:.3f}',3.8,-.65,29,GOLD))
  self.add(always_redraw(marker));self.to(1.5)
  self.play(prob.animate.set_value(.245),run_time=1.1);self.to(3)
  self.play(prob.animate.set_value(.09),run_time=1.1)
  self.add(txt('발생 가능성 ↓    관측했을 때의 정보량 ↑',0,-2.5,27,DIM))
 def s5(self):
  p=np.array([.665,.245,.09]);info=-np.log(p);area=-p*np.log(p)
  self.add(txt('너비 = 확률     높이 = 정보량',0,3.05,28),tex(r'P=(0.665,\ 0.245,\ 0.090)',0,2.3,32))
  segments=VGroup();rects=VGroup();labels=VGroup();start=-5.5;colors=[GREEN,'#88BCB0','#B6D2C7']
  for i,(pi,ip) in enumerate(zip(p,info)):
   w=11*pi;center=start+w/2
   segments.add(Rectangle(width=w,height=.14,stroke_width=0,fill_color=colors[i],fill_opacity=1).move_to([center,-1.1,0]))
   rects.add(Rectangle(width=w,height=ip*1.1,stroke_color=GOLD,stroke_width=1.5,fill_color=GOLD,fill_opacity=.45).move_to([center,-1.1+ip*.55,0]))
   labels.add(txt('ABC'[i],center,-1.1+ip*.55,26),txt(f'{pi:.3f}',center,-1.5,24,GREEN))
   start+=w
  self.play(FadeIn(segments),run_time=.6)
  self.add(txt('전체 너비 = 1',0,-1.95,23,DIM));self.to(2)
  self.play(LaggedStart(*[GrowFromEdge(r,DOWN) for r in rects],lag_ratio=.15),FadeIn(labels),run_time=1.5)
  self.to(4.8)
  self.play(FadeIn(tex(r'H(P)=\sum_i p_i(-\log p_i)',-1.4,-2.55,35,GOLD)),FadeIn(txt(f'= {area.sum():.3f}',4.7,-2.55,31,GOLD)),run_time=.7)
 def s6(self):
  a=ValueTracker(.98)
  def distribution():
   v=a.get_value();return np.array([v,(1-v)/2,(1-v)/2])
  def state():
   p=distribution();g=VGroup(bars(p,x=-3.8,base=-.8,width=5,scale=3,percent=True,color=GREEN))
   start=1.2
   for pi in p:
    h=-np.log(pi)*.65;w=5.5*pi
    g.add(Rectangle(width=w,height=max(.003,h),stroke_color=GOLD,stroke_width=1.2,fill_color=GOLD,fill_opacity=.5).move_to([start+w/2,-1.1+h/2,0]));start+=w
   h=-np.dot(p,np.log(p));g.add(txt(f'H(P) = {h:.3f}',0,-2.35,35,GOLD))
   return g
  self.add(txt('확률분포',-3.8,3.05,27,GREEN),txt('정보량의 평균 · 전체 넓이',3.9,3.05,27,GOLD),txt('너비 = 확률 · 높이 = −log p',3.9,2.35,21,DIM),always_redraw(state))
  self.to(.8);self.play(a.animate.set_value(1/3),run_time=3)
  self.add(tex(r'H_{\max}=\log3\simeq1.099',0,-1.6,35))
 def s7(self):
  ax=Axes(x_range=[0,1,.25],y_range=[0,1.2,.3],x_length=7.2,y_length=3.9,axis_config={'color':DIM,'include_numbers':True,'font_size':22}).move_to([-2.7,.5,0])
  def h(a):
   p=np.array([a,(1-a)/2,(1-a)/2]);return -sum(v*np.log(v) for v in p if v>0)
  self.add(ax,txt('H(P)',-6.6,2.9,24,GOLD),txt('p₁',1.4,-1.8,23,DIM))
  self.play(Create(ax.plot(h,x_range=[0,1,.01],color=GOLD)),run_time=1.2)
  point=Dot(ax.c2p(1/3,np.log(3)),radius=.09,color=GOLD);self.play(FadeIn(point),run_time=.5)
  self.add(DashedLine(ax.c2p(1/3,0),point.get_center(),color=GREEN),txt('1/3',ax.c2p(1/3,0)[0],-1.8,25,GREEN))
  self.add(bars([1/3]*3,x=4.5,base=-.6,width=3.8,scale=3.7,percent=True,color=GREEN),tex(r'P^*=(\tfrac13,\tfrac13,\tfrac13)',4.3,2.4,32,GREEN),txt('가능한 결과를 동등하게 취급',4.2,-1.65,23,DIM),txt('추가 정보 없음',4.2,-2.2,24,DIM))
  self.add(tex(r'P(a)=\left(a,\frac{1-a}{2},\frac{1-a}{2}\right)',-2.7,-2.5,29))
 def s8(self):
  candidates=[[.7,.2,.1],[.2,.5,.3],[1/3]*3,[.05,.15,.8],[.25,.25,.5]];groups=[]
  self.add(txt('주어진 조건을 만족하는 후보 분포들',0,3.05,27,DIM))
  for x,p in zip([-5.6,-2.8,0,2.8,5.6],candidates):
   g=VGroup(Line([x-1.05,.1,0],[x+1.05,.1,0],color=DIM))
   for i,v in enumerate(p):g.add(Rectangle(width=.43,height=v*2.3,stroke_width=0,fill_color=GREEN,fill_opacity=1).move_to([x+(i-1)*.65,.1+v*1.15,0]))
   h=-np.dot(p,np.log(p));g.add(txt(f'{h:.3f}',x,-.4,27,GOLD if x==0 else INK));groups.append(g)
  self.play(FadeIn(VGroup(*groups)),run_time=.8)
  outline=RoundedRectangle(width=2.5,height=2.9,corner_radius=.12,stroke_color=GOLD).move_to([0,.75,0]);self.play(Create(outline),run_time=.6)
  self.to(3)
  self.play(*[g.animate.set_opacity(.25) for i,g in enumerate(groups) if i!=2],run_time=.7)
  self.add(tex(r'P^*=\underset{P\in\mathcal C}{\operatorname{arg\,max}}\ H(P)',0,-1.7,42,GOLD),txt('최대 엔트로피 원리',0,-2.65,32,GOLD),txt('C: 주어진 정보와 제약을 만족하는 분포의 집합',0,2.45,22,DIM))
 def s9(self):
  self.add(txt('후보별 점수',-3.8,3.05,28,BLUE),txt('추가 정보가 없을 때의 선택',3.8,3.05,26,DIM))
  scores=bars([3,2,1],x=-3.8,base=-.6,width=5,scale=.85,color=BLUE)
  self.play(FadeIn(scores),run_time=.8)
  self.add(bars([1/3]*3,x=3.8,base=-.6,width=5,scale=3.5,percent=True,color=GREEN))
  self.add(tex(r'\mathbf s=(3,2,1)',-3.8,-1.65,37,BLUE),tex(r'P=(\tfrac13,\tfrac13,\tfrac13)',3.8,-1.65,35,GREEN))
  self.play(FadeIn(txt('후보에 대한 선호를 나타내는 정보가 추가된다',0,-2.6,29,GOLD)),run_time=.7)
 def s10(self):
  self.add(tex(r'\mathbf s=(3,2,1)',0,3,38,BLUE))
  self.add(txt('높은 점수를 선호',-3.8,2.05,29,BLUE),txt('불확실성을 유지',3.8,2.05,29,GOLD))
  self.play(FadeIn(bars([1,0,0],x=-3.8,base=-.7,width=5,scale=2.1,percent=True,color=GREEN)),FadeIn(bars([1/3]*3,x=3.8,base=-.7,width=5,scale=2.1,percent=True,color=GREEN)),run_time=.8)
  self.add(txt('기대 점수  3.000',-3.8,-1.4,27,BLUE),txt('기대 점수  2.000',3.8,-1.4,27,BLUE),txt('엔트로피  0.000',-3.8,-2.05,27,GOLD),txt('엔트로피  1.099',3.8,-2.05,27,GOLD))
  self.to(2.5)
  self.play(FadeIn(txt('두 목표를 어떻게 결합할까?',0,-2.75,31)),run_time=.8)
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
