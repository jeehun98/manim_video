"""167-second projection-to-Born-rule portrait narrative."""
import os,sys,json,textwrap
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from quantum_series.shared.theme import text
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
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('QCS_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30;config.background_color='#10151F'
BG='#10151F';INK='#EEECE5';MUTED='#95A1B3';BLUE='#609AD2';ORANGE='#CC9369';GOLD='#EAC66E';GREEN='#38B5A3'
@lru_cache(None)
def _txt(s,size,color):return text(s,0,0,size,color)
def txt(s,y=0,size=30,color=INK,x=0,width=7.5):
 m=_txt(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
@lru_cache(None)
def _eq(s,size,color):return MathTex(s,font_size=size,color=color)
def eq(s,y=0,size=44,color=INK,x=0,width=7.5):
 m=_eq(s,size,color).copy()
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
class InnerScene(Scene):
 shot=0
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.caption_index=-1;self.records=[];self.bounds=[]
  self.header=VGroup(txt('GEOMETRY  /  QUANTUM PROBABILITY',7.15,17,MUTED),Line([-3.7,6.7,0],[3.7,6.7,0],color=MUTED,stroke_width=1,stroke_opacity=.3),txt(self.info['title'],5.85,34))
  self.caption=VGroup().set_z_index(40)
  self.panel=Rectangle(width=8.7,height=2.7,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-6.05,0]).set_z_index(39)
  self.add(self.header,self.panel,self.caption);self.caption.add_updater(self.update_caption);self.update_caption(self.caption)
 def update_caption(self,m,dt=0):
  now=min(166.999999,self.offset+self.time+1e-7)
  i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now)-1);s=DATA['sentences'][i]
  j=min(len(s['cards'])-1,int((now-s['start'])/(s['end']-s['start'])*len(s['cards'])))
  if getattr(self,'caption_card',None)==(i,j):return
  self.caption_card=(i,j);c=txt(s['cards'][j],-6,29,width=7.25)
  assert c.get_bottom()[1]>-7.15 and c.get_top()[1]<-4.85
  m.become(c).set_z_index(40)
  self.records.append(dict(sentence=i+1,card=j,left=float(c.get_left()[0]),right=float(c.get_right()[0]),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
 def audit(self):
  for m in self.mobjects:
   if m in [self.caption,self.panel,self.header] or not m.width or not m.height:continue
   box=dict(left=float(m.get_left()[0]),right=float(m.get_right()[0]),bottom=float(m.get_bottom()[1]),top=float(m.get_top()[1]))
   assert box['left']>-4.4 and box['right']<4.4,box
   assert box['bottom']>-4.8 and box['top']<5.2,box
   self.bounds.append(box)
 def show(self,*objs,run_time=.6):
  self.play(*[FadeIn(o,shift=UP*.06) for o in objs],run_time=run_time);self.audit()
 def to(self,target):
  frames=round((target-self.offset-self.time)*30)
  if frames<0:raise RuntimeError(f'overrun {self.offset+self.time} > {target}')
  if frames:self.wait(frames/30, frozen_frame=False)
 def clear(self):
  objs=[m for m in self.mobjects if m not in [self.header,self.panel,self.caption]]
  if objs:self.play(*[FadeOut(o) for o in objs],run_time=.4)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.audit();self.caption.clear_updaters()
  p=Path(os.environ.get('QCS_AUDIT_DIR',str(HERE/'audit')));p.mkdir(exist_ok=True,parents=True)
  # Deduplicate frame-wise bounds records.
  records=list({json.dumps(r,sort_keys=True):r for r in self.records}.values())
  (p/f'{self.shot+1:02}.json').write_text(json.dumps(dict(captions=records,body=self.bounds),indent=2),encoding='utf-8')



TEAL=GREEN;PURPLE='#A79ACA'
THETA=PI/6
def arrow(a,b,c):return Arrow(a,b,buff=0,color=c,stroke_width=5,max_tip_length_to_length_ratio=.13)
def geom(theta=THETA,basis=0,quantum=False,projections=True,unitcircle=True,origin=(-1.3,.9),scale=3):
 o=np.array([*origin,0.]);u=np.array([np.cos(theta),np.sin(theta),0]);e=np.array([np.cos(basis),np.sin(basis),0]);f=np.array([-np.sin(basis),np.cos(basis),0]);p=o+scale*u
 a=float(u@e);b=float(u@f);q=o+scale*a*e;r=o+scale*b*f
 g=VGroup()
 if unitcircle:g.add(Circle(radius=scale,color=MUTED,stroke_opacity=.25,stroke_width=1).move_to(o))
 g.add(Line(o-scale*e,o+scale*e,color=MUTED,stroke_width=1),Line(o-scale*f,o+scale*f,color=MUTED,stroke_width=1))
 g.add(arrow(o,o+scale*e,BLUE),arrow(o,o+scale*f,ORANGE))
 if projections:g.add(Line(o,q,color=BLUE,stroke_width=8),Line(o,r,color=ORANGE,stroke_width=8),DashedLine(q,p,color=MUTED,stroke_width=2),DashedLine(r,p,color=MUTED,stroke_width=2))
 g.add(arrow(o,p,TEAL),eq(r'|\psi\rangle' if quantum else 'v',p[1]+.35,32,TEAL,x=p[0],width=2))
 # Place basis labels inside body bounds, separate from state label.
 g.add(eq(r"|0'\rangle" if quantum and abs(basis)>.001 else r'|0\rangle' if quantum else 'e_1',o[1]+scale*e[1]-.35,28,BLUE,x=o[0]+scale*e[0],width=1.6))
 g.add(eq(r"|1'\rangle" if quantum and abs(basis)>.001 else r'|1\rangle' if quantum else 'e_2',o[1]+scale*f[1]+.3,28,ORANGE,x=o[0]+scale*f[0],width=1.6))
 return g
def squaregeo(theta=THETA,hyp=False,origin=(-1.4,.8),scale=3):
 o=np.array([*origin,0.]);a=scale*np.cos(theta);b=scale*np.sin(theta);p=o+np.array([a,b,0]);q=o+RIGHT*a
 g=VGroup(Line(o-LEFT*.1,o+RIGHT*4,color=MUTED,stroke_width=1),Line(o+DOWN*3.1,o+UP*3.6,color=MUTED,stroke_width=1),Line(o,p,color=TEAL,stroke_width=5),Line(o,q,color=BLUE,stroke_width=5),Line(q,p,color=ORANGE,stroke_width=5))
 if hyp:
  d=p-o;n=np.array([-d[1],d[0],0])
  g.add(Polygon(o,p,p+n,o+n,color=TEAL,fill_color=TEAL,fill_opacity=.17),eq(r'1^2', (o+p+n)[1]/2,38,TEAL,x=(o+p+n)[0]/2))
 g.add(Square(side_length=max(.008,a),color=BLUE,fill_color=BLUE,fill_opacity=.27).move_to(o+np.array([a/2,-a/2,0])))
 g.add(Square(side_length=max(.008,b),color=ORANGE,fill_color=ORANGE,fill_opacity=.27).move_to(q+np.array([b/2,b/2,0])))
 return g
def areas(a=.75,y=0):
 return VGroup(Square(side_length=3*np.sqrt(a),color=BLUE,fill_color=BLUE,fill_opacity=.3).move_to([-1.9,y,0]),Square(side_length=3*np.sqrt(1-a),color=ORANGE,fill_color=ORANGE,fill_opacity=.3).move_to([1.8,y,0]))
def bar(p=.75,y=-3.3,w=6.8,h=.55):
 p=float(np.clip(p,.00001,.99999))
 return VGroup(Rectangle(width=w*p,height=h,color=BLUE,fill_color=BLUE,fill_opacity=.7,stroke_width=0).move_to([-w/2+w*p/2,y,0]),Rectangle(width=w*(1-p),height=h,color=ORANGE,fill_color=ORANGE,fill_opacity=.7,stroke_width=0).move_to([w*p/2,y,0]))
def probability_values(p=.75,y=-2.6):
 return VGroup(DecimalNumber(p*100,num_decimal_places=1,unit=r'\%',font_size=34,color=BLUE).move_to([-1.9,y,0]),DecimalNumber((1-p)*100,num_decimal_places=1,unit=r'\%',font_size=34,color=ORANGE).move_to([1.9,y,0]))
class Shot01(InnerScene):
 shot=0
 def s01(self):
  o=np.array([-.9,.6,0]);p=o+3*np.array([np.cos(THETA),np.sin(THETA),0])
  g=VGroup(Line([-3.6,.6,0],[3.6,.6,0],color=MUTED,stroke_width=1),Line([-.9,-2.5,0],[-.9,3.8,0],color=MUTED,stroke_width=1),DashedVMobject(Circle(radius=3,color=MUTED,stroke_width=1).move_to(o)),arrow(o,p,TEAL))
  self.show(g,eq(r'\|v\|=1',3.7,45,TEAL),run_time=.8);self.to(3)
  self.show(eq(r'v=(\cos30^\circ,\sin30^\circ)',-2.9,35),run_time=.6);self.to(9.5)
  self.show(txt('기하학 → 측정 확률?',-3.9,36),run_time=.5)
class Shot02(InnerScene):
 shot=1
 def s02(self):
  g=geom(projections=False,unitcircle=False);self.show(g,eq(r'\langle e_1,e_2\rangle=0,\quad\|e_i\|=1',4.7,35),run_time=.7);self.to(17)
  self.play(Transform(g,geom()),run_time=1)
  self.show(eq(r'a=\cos30^\circ,\quad b=\sin30^\circ',-3.8,34),run_time=.7);self.to(21)
  tip=np.array([-1.3+3*np.cos(THETA),.9,0])
  shifted=arrow(tip,tip+UP*1.5,ORANGE)
  self.play(Create(shifted),run_time=1)
  form=eq(r'v=a e_1+b e_2',-1.9,44)
  self.show(form,run_time=.7);self.to(27)
  self.play(Transform(form,eq(r'a=\langle e_1,v\rangle',-1.9,42,BLUE)),run_time=.7)
  self.show(eq(r'b=\langle e_2,v\rangle',-2.8,42,ORANGE),run_time=.7)
class Shot03(InnerScene):
 shot=2
 def s03(self):
  g=squaregeo();self.show(g,run_time=.8)
  self.show(eq(r'a^2',-.5,44,BLUE,x=-.1),eq(r'b^2',1.55,38,ORANGE,x=1.95),run_time=.6);self.to(38)
  formula=eq(r'A_0=a^2,\quad A_1=b^2',-3.2,40)
  self.show(formula,run_time=.6);self.to(43)
  self.play(Transform(g,squaregeo(hyp=True)),run_time=1.5)
  self.play(Transform(formula,eq(r'a^2+b^2=\|v\|^2',-3.2,42)),run_time=.8);self.to(51)
  self.play(Transform(formula,eq(r'\tfrac34+\tfrac14=1',-3.2,48)),run_time=.7)
class Shot04(InnerScene):
 shot=3
 def s04(self):
  angle=ValueTracker(THETA);g=squaregeo();values=probability_values(y=-2.65);bb=bar()
  self.show(g,values,bb,eq(r'a^2+b^2=1',-4.25,39),run_time=.6)
  g.add_updater(lambda m:m.become(squaregeo(angle.get_value())))
  bb.add_updater(lambda m:m.become(bar(np.cos(angle.get_value())**2)))
  values.add_updater(lambda m:[m[j].set_value(100*(np.cos(angle.get_value())**2 if j==0 else np.sin(angle.get_value())**2)) for j in range(2)])
  self.to(57);self.play(angle.animate.set_value(11*DEGREES),run_time=3);self.to(61)
  self.play(angle.animate.set_value(60*DEGREES),run_time=4);self.to(66)
  self.play(angle.animate.set_value(35*DEGREES),run_time=3);self.play(angle.animate.set_value(THETA),run_time=3)
  g.clear_updaters();bb.clear_updaters();values.clear_updaters()
class Shot05(InnerScene):
 shot=4
 def s05(self):
  sq=areas(y=1.7);n0=eq(r'\tfrac34',1.7,44,BLUE,x=-1.9);n1=eq(r'\tfrac14',1.7,40,ORANGE,x=1.8);total=eq(r'A_0+A_1=1',-.5,42)
  self.show(sq,n0,n1,total,run_time=.7);self.to(77)
  packed=VGroup(Rectangle(width=3*.75,height=3,color=BLUE,fill_color=BLUE,fill_opacity=.3).move_to([-.375,.4,0]),Rectangle(width=3*.25,height=3,color=ORANGE,fill_color=ORANGE,fill_opacity=.3).move_to([1.125,.4,0]))
  progress=ValueTracker(0)
  def reshape():
   t=progress.get_value();g=VGroup()
   for prob,x0,x1,c in [(.75,-1.9,-.375,BLUE),(.25,1.8,1.125,ORANGE)]:
    width=(1-t)*3*np.sqrt(prob)+t*3*prob;height=9*prob/width
    g.add(Rectangle(width=width,height=height,color=c,fill_color=c,fill_opacity=.3).move_to([(1-t)*x0+t*x1,(1-t)*1.7+t*.4,0]))
   return g
  sq.add_updater(lambda m:m.become(reshape()))
  self.play(progress.animate.set_value(1),n0.animate.move_to([-.375,.4,0]),n1.animate.scale(.8).move_to([1.125,.4,0]),total.animate.move_to([0,3.5,0]),run_time=2)
  sq.clear_updaters();self.to(79)
  self.show(eq(r'p_i\ge0,\qquad\sum_i p_i=1',-4.1,38),run_time=.7)
  self.show(bar(y=-2.6),run_time=.6)
class Shot06(InnerScene):
 shot=5
 def s06(self):
  g=geom();self.add(g);self.to(86)
  self.play(Transform(g,geom(quantum=True)),run_time=2)
  self.show(eq(r'v\ \longrightarrow\ |\psi\rangle',-2.6,45,TEAL),run_time=.7);self.to(91)
  self.show(eq(r'|\psi\rangle=\tfrac{\sqrt3}{2}|0\rangle+\tfrac12|1\rangle',-3.7,37),txt('가능한 측정 결과 0과 1',4.6,28,MUTED),run_time=.7)
class Shot07(InnerScene):
 shot=6
 def s07(self):
  g=geom(quantum=True);self.add(g)
  self.show(eq(r'\langle0|\psi\rangle=\tfrac{\sqrt3}{2}',-2.4,38,BLUE),eq(r'\langle1|\psi\rangle=\tfrac12',-3.4,38,ORANGE),run_time=.7);self.to(104)
  self.clear()
  sq=areas(y=1.25);self.show(sq,eq(r'\tfrac34',1.25,48,BLUE,x=-1.9),eq(r'\tfrac14',1.25,45,ORANGE,x=1.8),txt('확률 진폭의 절댓값 제곱',3.8,32),run_time=.6)
  self.show(eq(r'P(0)=|\langle0|\psi\rangle|^2',-.8,37,BLUE),eq(r'P(1)=|\langle1|\psi\rangle|^2',-1.9,37,ORANGE),bar(),probability_values(),run_time=.7);self.to(113)
  self.show(txt('보른 규칙',4.6,38,TEAL),run_time=.6)
class Shot08(InnerScene):
 def update_caption(self,m,dt=0):
  now=min(166.999999,self.offset+self.time+1e-7)
  i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now)-1);s=DATA['sentences'][i]
  starts=s.get('card_starts',[s['start']+(s['end']-s['start'])*k/len(s['cards']) for k in range(len(s['cards']))])
  j=min(len(s['cards'])-1,max(0,bisect_right(starts,now)-1))
  if getattr(self,'caption_card',None)==(i,j):return
  self.caption_card=(i,j);c=txt(s['cards'][j],-6,29,width=7.25)
  assert c.get_bottom()[1]>-7.15 and c.get_top()[1]<-4.85
  m.become(c).set_z_index(40)
  self.records.append(dict(sentence=i+1,card=j,left=float(c.get_left()[0]),right=float(c.get_right()[0]),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
 shot=7
 def s08(self):
  phase=ValueTracker(0)
  left=np.array([-1.9,1.8,0]);right=np.array([1.9,1.8,0]);radius=1.4
  circles=VGroup()
  for o,r,c in [(left,radius*np.sqrt(.75),BLUE),(right,radius*.5,ORANGE)]:
   circles.add(Line(o+LEFT*1.55,o+RIGHT*1.55,color=MUTED,stroke_width=1),Line(o+DOWN*1.55,o+UP*1.55,color=MUTED,stroke_width=1),DashedVMobject(Circle(radius=r,color=c,stroke_width=1).move_to(o)))
  a=arrow(left,left+RIGHT*radius*np.sqrt(.75),BLUE)
  b=arrow(right,right+RIGHT*radius*.5,ORANGE)
  self.show(circles,a,b,txt('복소평면',4,28,x=-1.9),txt('복소평면',4,28,x=1.9),eq(r'|\alpha|=\sqrt3/2,\quad|\beta|=1/2',-.5,35),eq(r'|\psi\rangle=\tfrac{\sqrt3}{2}|0\rangle+\tfrac{e^{i\phi}}2|1\rangle',-1.7,37),bar(),eq(r'|\alpha|^2+|\beta|^2=1',-4.2,38),run_time=.7)
  b.add_updater(lambda m:m.become(arrow(right,right+radius*.5*np.array([np.cos(phase.get_value()),np.sin(phase.get_value()),0]),ORANGE)))
  self.play(phase.animate.set_value(TAU),run_time=7,rate_func=linear);b.clear_updaters()
class Shot09(InnerScene):
 shot=8
 def s09(self):
  basis=ValueTracker(0);g=geom(quantum=True,origin=(0,1.1),scale=2.5);bb=bar();values=probability_values()
  self.add(g,bb,values);self.show(txt('양자 상태는 고정',4.65,31,TEAL),eq(r'P(0^\prime)=|\langle0^\prime|\psi\rangle|^2',-4.2,34),run_time=.7)
  g.add_updater(lambda m:m.become(geom(basis=basis.get_value(),quantum=True,origin=(0,1.1),scale=2.5)))
  bb.add_updater(lambda m:m.become(bar(np.cos(THETA-basis.get_value())**2)))
  values.add_updater(lambda m:[m[j].set_value(100*(np.cos(THETA-basis.get_value())**2 if j==0 else np.sin(THETA-basis.get_value())**2)) for j in range(2)])
  self.to(130);self.play(basis.animate.set_value(THETA),run_time=5);self.to(136)
  self.play(basis.animate.set_value(PI/2),run_time=4);self.to(141)
  self.play(basis.animate.set_value(0),run_time=3)
  g.clear_updaters();bb.clear_updaters();values.clear_updaters()
class Shot10(InnerScene):
 def update_caption(self,m,dt=0):
  now=min(166.999999,self.offset+self.time+1e-7)
  i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now)-1);s=DATA['sentences'][i]
  starts=s.get('card_starts',[s['start']+(s['end']-s['start'])*k/len(s['cards']) for k in range(len(s['cards']))])
  j=min(len(s['cards'])-1,max(0,bisect_right(starts,now)-1))
  if getattr(self,'caption_card',None)==(i,j):return
  self.caption_card=(i,j);c=txt(s['cards'][j],-6,29,width=7.25)
  assert c.get_bottom()[1]>-7.15 and c.get_top()[1]<-4.85
  m.become(c).set_z_index(40)
  self.records.append(dict(sentence=i+1,card=j,left=float(c.get_left()[0]),right=float(c.get_right()[0]),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
 shot=9
 def s10(self):
  lines=[('물리적 상태',r'|\psi\rangle',TEAL),('측정의 기준',r'\{|0\rangle,|1\rangle\}',PURPLE),('내적으로 얻는 확률 진폭',r'\langle i|\psi\rangle',BLUE),('측정 확률',r'|\langle i|\psi\rangle|^2',ORANGE)]
  g=VGroup()
  for j,(name,formula,c) in enumerate(lines):
   y=4-j*2.4
   g.add(txt(name,y,29,c),eq(formula,y-.85,43,c))
  self.show(g,run_time=.7);self.to(155)
  self.clear()
  v=geom(quantum=True,origin=(-1,1.5),scale=2.5);self.show(v,run_time=.6)
  f=eq(r'\langle i|\psi\rangle',-1.8,48,BLUE);self.show(f,run_time=.6);self.to(159)
  self.play(Transform(f,eq(r'P(i)=|\langle i|\psi\rangle|^2',-1.8,46,ORANGE)),run_time=1)
  self.show(bar(y=-3.1),probability_values(y=-2.55),run_time=.6);self.to(163)
  self.play(FadeOut(v),run_time=.7)
  self.play(f.animate.move_to([0,1.1,0]).scale(1.12),run_time=.8)
  self.show(txt('벡터의 성분에서\n양자역학의 측정 확률로',3.5,35),run_time=.6)
