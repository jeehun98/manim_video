"""Analytic number theory, Chapter 2. 107s, 16:9, native landscape layout."""
import os,sys,json,math
from pathlib import Path
from bisect import bisect_right
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists():os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
PREVIEW=os.getenv('QCS_PREVIEW')=='1'
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if PREVIEW else (1920,1080)
config.frame_rate=60
config.background_color='#101218'
config.tex_dir=str(ROOT/'media/analytic_number_theory_02/tex')
BLUE,RED,GOLD,GREEN,INK,MUTED,DIM='#58C4DD','#FC6255','#F5D76E','#83C167','#ECECE6','#A0A6B0','#343A45'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def t(s,y=0,size=30,color=INK,x=0,width=14.4):return text(s,x,y,size,color,width)
def e(s,y=0,size=47,color=INK,x=0,width=14.4):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
TEAL='#55BBA8'
BLUE='#71A7E8'
PURPLE="#B29AD9"
DIV=[sum(n%d==0 for d in range(1,n+1)) for n in range(1,13)]
PRIME=[int(n>1 and all(n%d for d in range(2,int(n**.5)+1))) for n in range(1,13)]

class IntroScene(MovingCameraScene):
 shot=0
 def setup(self):
  super().setup();self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
  self.header=t('ANALYTIC NUMBER THEORY  /  CHAPTER 2',4.12,16,MUTED)
  self.title=t(self.info['title'],3.42,30)
  self.panel=Rectangle(width=15.7,height=1.15,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.65,0]).set_z_index(30)
  self.caption=VGroup().set_z_index(40)
  self.caption.add_updater(self.caption_update)
  self.add(self.header,self.title,self.panel,self.caption)
  for hud in [self.header,self.title,self.panel]:
   template=hud.copy();center=hud.get_center().copy()
   hud._last_frame=None
   def fixed(m,dt=0,template=template,center=center):
    scale=self.camera.frame.width/16;position=self.camera.frame.get_center();key=(scale,*position)
    if m._last_frame==key:return
    m.become(template.copy().scale(scale).move_to(position+center*scale));m._last_frame=key
   hud.add_updater(fixed)
  self.caption._hudscale=1
  def follow(m,dt=0):
   scale=self.camera.frame.width/16;m.scale(scale/m._hudscale);m._hudscale=scale
   m.move_to(self.camera.frame.get_center()+np.array([0,-3.65,0])*scale)
  self.caption.add_updater(follow)
  self.caption_update(self.caption)
 def caption_update(self,mob,dt=0):
  now=self.offset+self.time;idx=bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1
  if idx==self.cap_index:return
  self.cap_index=idx;s=DATA['sentences'][idx]['text'];lines=[];line=''
  for w in s.split():
   if line and len(line)+len(w)+1>53:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  lines.append(line);cap=t('\n'.join(lines),-3.65,25,x=0,width=14.2)
  if cap.height>1:cap.scale_to_fit_height(1)
  assert cap.height<1.05,(idx,cap.height)
  mob.become(cap).set_z_index(40);mob._hudscale=1
  self.audit.append(dict(sentence=idx+1,at=now,left=cap.get_left()[0],right=cap.get_right()[0],bottom=cap.get_bottom()[1],top=cap.get_top()[1]))
 def to(self,target):
  while True:
   now=self.offset+self.time;frames=round((target-now)*60)
   if frames<0:raise RuntimeError(f'overrun {now} > {target}')
   if frames==0:
    self.caption_update(self.caption);return
   boundary=min([target]+[s['start'] for s in DATA['sentences'] if now+1/120<s['start']<target])
   self.caption_update(self.caption);self.wait(round((boundary-now)*60)/60-1e-9,frozen_frame=True)
 def show(self,*m,run_time=.65):self.play(*[FadeIn(x) for x in m],run_time=run_time)
 def clear(self):
  keep=[self.header,self.title,self.panel,self.caption]
  objs=[m for m in self.mobjects if m not in keep]
  if objs:self.play(*[FadeOut(m) for m in objs],run_time=.35)
 def construct(self):
  getattr(self,'s'+self.info['id'])();self.to(self.info['end']);self.caption.clear_updaters()
  for hud in [self.header,self.title,self.panel]:hud.clear_updaters()
  for m in self.mobjects:
   if m in [self.caption,self.panel,self.camera.frame] or not m.width or not m.height:continue
   assert m.get_left()[0]>=-7.7 and m.get_right()[0]<=7.7,(self.shot,'horizontal',m)
   assert m.get_bottom()[1]>=-2.95 and m.get_top()[1]<=4.4,(self.shot,'vertical',m)
  out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
  (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def s01(self):
  formula=e(r'\zeta(s)^2',2.45,48,TEAL);self.show(formula,run_time=.5)
  self.play(TransformMatchingTex(formula,e(r'\zeta(s)\times\zeta(s)',2.45,48,TEAL)),run_time=.6)
  g=product_grid(5,x=0,y=-.4,cell=.77,terms=True)
  self.play(LaggedStart(*[FadeIn(m) for m in g],lag_ratio=.006),run_time=2.4)
  self.show(e(r'\cdots',-.1,32,MUTED,x=2.7),t('표시된 영역은 무한 격자의 일부',-2.65,23,MUTED),e(r'\operatorname{Re}(s)>1',1.85,22,MUTED,x=5.5,width=3),run_time=.6)
 def s02(self):
  g=product_grid(5,x=-4.4,y=.05,cell=.70,terms=True);g.set_opacity(.25);self.show(g)
  f=e(r'\frac1{m^s}\times\frac1{n^s}',1.6,49,TEAL,x=2.5,width=7);self.show(f)
  self.play(TransformMatchingTex(f,e(r'\frac1{m^s n^s}',1.6,49,TEAL,x=2.5)),run_time=1.1)
  self.show(e('m',-.2,49,BLUE,x=.5),e(r'\times',-.2,34,MUTED,x=2.5),e('n',-.2,49,PURPLE,x=4.5),run_time=.6)
  self.show(Arrow([.5,-.65,0],[2,-1.6,0],color=BLUE),Arrow([4.5,-.65,0],[3,-1.6,0],color=PURPLE),e('mn',-1.85,48,TEAL,x=2.5),run_time=.6)
  self.show(e(r'm^s n^s=(mn)^s',-2.65,32,TEAL,x=2.5,width=7),run_time=.6)
  # Retain the complete exponent-law result as the concluding expression.
  self.show(e(r'=\frac1{(mn)^s}',.55,41,TEAL,x=2.5),run_time=.6)
 def s03(self):
  g=product_grid(6,x=-3.6,y=.15,cell=.70,terms=True);self.show(g,run_time=.6)
  row=SurroundingRectangle(g.rows[5],buff=.025,color=PURPLE,stroke_width=2);col=SurroundingRectangle(g.cols[1],buff=.025,color=BLUE,stroke_width=2)
  self.play(Create(row),Create(col),g.cells[(6,2)].animate.set_fill(GOLD,.8),run_time=.8)
  self.show(e(r'\frac1{2^s}\cdot\frac1{6^s}',1.3,50,BLUE,x=3.7,width=6),run_time=.6)
  self.show(e(r'=\frac1{12^s}',-.25,58,GOLD,x=3.7),t('2 × 6 = 12',-1.7,34,TEAL,x=3.7,width=6),run_time=.7)
 def s04(self):
  g=product_grid(12,x=-3.7,y=.0,cell=.395,terms=False)
  self.add(g);self.camera.frame.save_state()
  self.play(self.camera.frame.animate.scale(.96).shift(LEFT*.1),run_time=.6)
  self.play(Restore(self.camera.frame),run_time=.6)
  pairs=[(1,12),(2,6),(3,4),(4,3),(6,2),(12,1)];cards=VGroup()
  for i,(m,n) in enumerate(pairs):
   y=2.1-i*.72;card=VGroup(e(rf'{m}\times{n}',y,28,GOLD,x=2.1),e(r'\frac1{12^s}',y,28,INK,x=5.0));cards.add(card)
  for i in range(3):
   m,n=pairs[i];self.play(g.cells[(m,n)].animate.set_fill(GOLD,.8),FadeIn(cards[i]),run_time=.7)
  self.to(25)
  for i in range(3,6):
   m,n=pairs[i];self.play(g.cells[(m,n)].animate.set_fill(GOLD,.8),FadeIn(cards[i]),run_time=.5)
  self.show(t('곱하는 순서까지 세면 6개',-2.65,25,GOLD,x=-3.5,width=7),run_time=.5)
  self.to(28)
  target=e(r'\underbrace{\frac1{12^s}+\cdots+\frac1{12^s}}_{6\text{ terms}}=\frac6{12^s}',-.15,42,GOLD,x=3.5,width=6.9)
  self.play(ReplacementTransform(cards,target),run_time=.9)
 def s05(self):
  pairs=[(1,12),(2,6),(3,4),(4,3),(6,2),(12,1)]
  self.show(t('곱셈 쌍 (m,n)',2.65,28,MUTED,x=-3.8),t('12의 양의 약수',2.65,28,MUTED,x=3.8))
  left=VGroup();right=VGroup();arrows=VGroup()
  for i,(m,n) in enumerate(pairs):
   y=1.95-i*.68;left.add(e(rf'({m},{n})',y,30,BLUE,x=-3.8));right.add(e(str(m),y,30,GOLD,x=3.8));arrows.add(Arrow([-2.5,y,0],[2.8,y,0],color=DIM,buff=.1,stroke_width=1.5))
  self.show(left,right,e('d(12)=6',-2.65,38,GOLD),run_time=.9);self.to(37)
  self.play(LaggedStart(*[GrowArrow(a) for a in arrows],lag_ratio=.12),run_time=1.7)
  self.show(e(r'm=d,\qquad n=\frac{12}{d}',-2.0,30,TEAL),run_time=.65)
 def s06(self):
  g=product_grid(12,x=-4.4,y=.15,cell=.35,terms=False);self.show(g,run_time=.6)
  chart=divisor_chart(DIV,x=3.15,base=-1.4,width=7,height=2.5,color=GOLD,blocks=True)
  self.show(t('입력 계수는 모두 1',2.6,28,TEAL,x=2.8,width=7),e(r'\zeta(s)\times\zeta(s)',1.8,36,TEAL,x=3.0,width=7),run_time=.5)
  for n in range(1,13):
   source=VGroup(*[g.cells[(d,n//d)].copy().set_fill(GOLD,.9) for d in range(1,n+1) if n%d==0]);self.add(source)
   self.play(ReplacementTransform(source,chart.columns[n-1]),run_time=.15)
  self.show(chart.axes,chart.labels,t('결과 계수 : 약수의 개수',-2.2,25,GOLD,x=3.1,width=7),run_time=.5)
  self.to(50);self.clear()
  direct=divisor_chart(DIV,x=0,base=.55,width=12,height=1.4,color=GOLD)
  output=divisor_chart(DIV,x=0,base=-1.65,width=12,height=1.4,color=TEAL)
  self.show(direct,t('직접 센 약수의 개수',2.6,26,GOLD),run_time=.6)
  self.show(output,t('제타함수 제곱에서 얻은 계수',.1,25,TEAL),e('=',.15,30,MUTED,x=-6.7),run_time=.7)
  self.show(e(r'\zeta(s)^2=\sum_{n=1}^{\infty}\frac{d(n)}{n^s}',-2.48,28,TEAL),t('Re(s)>1 · 두 그래프 모두 n=1…12',2.05,20,MUTED),run_time=.6)
 def s07(self):
  g=product_grid(4,x=-4.2,y=.4,cell=1.0,general=True);self.show(g,run_time=.7)
  self.show(e('A(s)B(s)',2.35,42,TEAL,x=3.1,width=7),t('같은 분모를 갖는 항의 계수를 더한다',1.35,25,GOLD,x=3.0,width=7),run_time=.7)
  self.play(*[g.cells[p].animate.set_fill(GOLD,.3) for p in [(1,4),(2,2),(4,1)]],run_time=.7)
  self.show(e(r'\frac{a(1)b(4)+a(2)b(2)+a(4)b(1)}{4^s}',.15,32,GOLD,x=3.0,width=7),run_time=.7)
  self.to(63)
  self.show(t('디리클레 합성곱',-1.05,32,TEAL,x=3.0,width=7),e(r'(a*b)(n)=\sum_{d\mid n}a(d)b(n/d)',-1.95,32,TEAL,x=3.0,width=7),t('A, B의 공통 절대수렴 영역에서',-2.7,23,MUTED),run_time=.8)
 def s08(self):
  boxes=VGroup();positions=[(-3.6,1.6),(3.6,1.6),(-3.6,-1.05),(3.6,-1.05)]
  expr=[r'm,\ n',r'm^{-s},\ n^{-s}',r'mn',r'(mn)^{-s}'];colors=[BLUE,PURPLE,BLUE,TEAL]
  for (x,y),f,col in zip(positions,expr,colors):boxes.add(VGroup(RoundedRectangle(width=4.3,height=1.1,corner_radius=.1,color=col,stroke_width=1.5).move_to([x,y,0]),e(f,y,43,col,x=x,width=4)))
  self.show(boxes,t('자연수의 세계',2.65,25,BLUE,x=-3.6),t('급수 표현의 세계',2.65,25,PURPLE,x=3.6),run_time=.8)
  horizontal=VGroup(*[Arrow([-1.35,y,0],[1.35,y,0],color=MUTED,buff=.1,stroke_width=1.5) for y in [1.6,-1.05]])
  self.show(horizontal,t('표현',2.05,21,MUTED),run_time=.7)
  self.to(76)
  self.show(Arrow([-3.6,1,0],[-3.6,-.43,0],color=TEAL,buff=.1),Arrow([3.6,1,0],[3.6,-.43,0],color=TEAL,buff=.1),t('곱셈',.3,23,TEAL,x=-4.55),t('곱셈',.3,23,TEAL,x=4.55),run_time=.7)
  self.show(e(r'm^{-s}n^{-s}=(mn)^{-s}',-2.55,45,TEAL),run_time=.7)
  self.play(Indicate(boxes[-1],color=GOLD),run_time=1)
 def s09(self):
  tree=factor_tree(x=0,variant=0);self.show(tree.root,run_time=.6);self.to(86)
  self.show(tree.first,run_time=.7);self.to(88)
  self.show(tree.last,run_time=1)
  self.show(e(r'12=2\times2\times3',-2.45,45,RED),t('소수 : 1보다 큰 두 자연수의 곱으로 분해되지 않는 수',2.65,24,MUTED),run_time=.7)
 def s10(self):
  left=factor_tree(x=-3.65,variant=0,scale=.8);right=factor_tree(x=3.65,variant=1,scale=.8)
  self.show(left,right,t('서로 다른 분해, 같은 소수 조합',2.65,27,MUTED),run_time=1)
  self.show(e(r'2^2\times3',-2.5,47,TEAL),run_time=.8)
  self.to(100);self.clear()
  self.show(e(r'12=2^2\times3',1.7,50,RED),Arrow([0,1,0],[0,.05,0],color=MUTED),e(r'\sum_{n=1}^{\infty}\frac1{n^s}',-.8,58,TEAL),t('소수의 정보는 이 급수 안에 어떻게 나타날까?',-2.55,31,INK),run_time=.9)

def product_grid(size,x,y,cell,terms=False,general=False):
 g=VGroup();g.cells={};g.rows=[VGroup() for _ in range(size)];g.cols=[VGroup() for _ in range(size)];left=x-(size-1)*cell/2;top=y+(size-1)*cell/2
 for m in range(1,size+1):
  for n in range(1,size+1):
   px=left+(n-1)*cell;py=top-(m-1)*cell
   rect=Rectangle(width=cell*.94,height=cell*.94,color=DIM,stroke_width=.6,fill_color='#1D2A3A',fill_opacity=.8).move_to([px,py,0]);g.cells[(m,n)]=rect
   f=rf'\frac{{a({n})b({m})}}{{{m*n}^s}}' if general else rf'\frac1{{{m*n}^s}}' if terms else str(m*n)
   label=e(f,py,18 if general else 19 if terms else 13,MUTED,x=px,width=cell*.85)
   g.add(rect,label);g.rows[m-1].add(rect);g.cols[n-1].add(rect)
 for i in range(1,size+1):
  f=rf'a({i})' if general else rf'\frac1{{{i}^s}}' if terms else str(i)
  h=rf'b({i})' if general else rf'\frac1{{{i}^s}}' if terms else str(i)
  g.add(e(f,top+cell*.9,19 if size<10 else 16,BLUE,x=left+(i-1)*cell,width=cell*.9),e(h,top-(i-1)*cell,19 if size<10 else 16,PURPLE,x=left-cell*.9,width=cell*.9))
 return g

def divisor_chart(values,x,base,width,height,color,blocks=False):
 g=VGroup();xs=np.linspace(x-width/2+.3,x+width/2-.3,len(values));g.columns=VGroup();g.axes=VGroup(Line([x-width/2,base,0],[x+width/2,base,0],color=MUTED,stroke_width=1));g.labels=VGroup()
 for n,(v,px) in enumerate(zip(values,xs),1):
  h=v/6*height;col=VGroup()
  if blocks:
   for j in range(v):col.add(Rectangle(width=width/len(values)*.6,height=height/6*.9,stroke_width=0,fill_color=color,fill_opacity=.85).move_to([px,base+(j+.5)*height/6,0]))
  else:col.add(Rectangle(width=width/len(values)*.6,height=h,stroke_width=0,fill_color=color,fill_opacity=.85).move_to([px,base+h/2,0]))
  col.add(e(str(v),base+h+.17,20,color,x=px));g.columns.add(col);g.labels.add(e(str(n),base-.24,19,MUTED,x=px))
 g.add(g.columns,g.axes,g.labels);return g

def factor_tree(x,variant=0,scale=1):
 g=VGroup();nodes=[(12,0,1.75),(2 if not variant else 3,-1.5,.25),(6 if not variant else 4,1.5,.25),(2,.6,-1.3),(3 if not variant else 2,2.4,-1.3)]
 items=[]
 for value,px,py in nodes:
  col=RED if value in [2,3] else BLUE;items.append(VGroup(Circle(radius=.44,color=col,fill_color=col,fill_opacity=.06).move_to([px,py,0]),e(str(value),py,35,col,x=px)))
 edges=[Line(items[a].get_center(),items[b].get_center(),buff=.44,color=MUTED,stroke_width=1.5) for a,b in [(0,1),(0,2),(2,3),(2,4)]]
 g.root=items[0];g.first=VGroup(*edges[:2],items[1],items[2]);g.last=VGroup(*edges[2:],items[3],items[4]);g.add(g.root,g.first,g.last)
 g.scale(scale).shift(RIGHT*x);return g

for i in range(10):globals()[f'Shot{i+1:02}']=type(f'Shot{i+1:02}',(IntroScene,),{'shot':i,'__module__':__name__})
