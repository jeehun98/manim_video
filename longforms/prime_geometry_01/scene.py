"""Chapter 1: observation, sorting, area remainders, and complex reinterpretation."""
import json,os,textwrap,math
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,grid,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
from longforms.prime_geometry_00.scene import Intro
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_01_assets'/os.environ.get('PRIME_ASSET','default')
ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts')
config.frame_width=16;config.frame_height=9;config.background_color=BG
PRIMES=[2,3,5,7,11,13,17,19,23,29]
def points(p):
 n=math.isqrt(p)
 return [(x,y) for x in range(-n,n+1) for y in range(-n,n+1) if x*x+y*y==p]
def dotset(p,x=-3.3,y=.4,s=.43,color=MINT):
 return VGroup(*[Dot([x+a*s,y+b*s,0],radius=.07,color=color) for a,b in points(p)])
def observation(p,show=True):
 g=grid(-3.3,.4,.43,5)
 g.add(Circle(radius=np.sqrt(p)*.43,color=BLUE).move_to([-3.3,.4,0]))
 if show:g.add(dotset(p))
 g.add(eq(rf'p={p}',3.2,1.5,51),eq(rf'r=\sqrt{{{p}}}',3.2,.3,40,color=GOLD),txt('원의 둘레 위 정수 격자점',3.2,-.8,25,width=6),txt(f'{len(points(p))}개' if show else '반지름의 제곱이 소수',3.2,-1.8,35 if show else 26,MINT if show else MUTED,width=6))
 return g
class Record(VGroup):
 def __init__(self,p,x,y,classified=False,unit=.105):
  super().__init__();self.prime=p
  col=(MINT if p%4==1 else RED if p!=2 else GOLD) if classified else BLUE
  self.add(grid(x,y,unit,6))
  self.ring=Circle(radius=np.sqrt(p)*unit,color=col,stroke_width=1.8).move_to([x,y,0]);self.add(self.ring)
  self.hits=VGroup(*[Dot([x+a*unit,y+b*unit,0],radius=.038,color=MINT) for a,b in points(p)]);self.add(self.hits)
  self.add(txt(f'{p}  ·  {len(points(p))}개',x,y-.87,21,col if classified else INK))
def records(classified=False):
 return VGroup(*[Record(p,(k%5-2)*2.8,1.35-(k//5)*2.05,classified) for k,p in enumerate(PRIMES)])
def destination(p):
 if p==2:return np.array([0,-2.36,0])
 group=[5,13,17,29] if p%4==1 else [3,7,11,19,23]
 k=group.index(p)
 return np.array([(-5.15+(k%2)*2.5) if p%4==1 else (1.15+(k%3)*2.45),1.35-(k//(2 if p%4==1 else 3))*1.9,0])
def grouped(classified=False):
 g=records(classified)
 for r in g:
  if r.prime==2:r.scale(.58,about_point=r[0].get_center())
  r.shift(destination(r.prime)-r[0].get_center())
 return g
def headers():
 return VGroup(eq(r'p=4k+1',-3.9,2.55,34,color=MINT),eq(r'p=4k+3',3.6,2.55,34,color=RED),txt('2는 예외 · 4개의 격자점',3.8,-2.72,22,GOLD,width=5))
def large13():
 return VGroup(grid(-3.3,.4,.43,5),Circle(radius=np.sqrt(13)*.43,color=MUTED).move_to([-3.3,.4,0]),dotset(13),eq(r'x^2+y^2=13',3.2,1.2,42))
def area_shapes():
 # Squares on perpendicular triangle legs of lengths 2 and 3.
 o=np.array([-3.3,.4,0]);s=.43;q=o+[2*s,3*s,0];foot=o+[2*s,0,0]
 return VGroup(Polygon(o,foot,q,color=GOLD,fill_color=GOLD,fill_opacity=.1),Square(side_length=2*s,color=BLUE,fill_color=BLUE,fill_opacity=.25).move_to(o+[s,-s,0]),Square(side_length=3*s,color=PURPLE,fill_color=PURPLE,fill_opacity=.25).move_to(foot+[1.5*s,1.5*s,0]),eq('4',o[0]+s,o[1]-s,36,color=BLUE),eq('9',foot[0]+1.5*s,foot[1]+1.5*s,36,color=PURPLE))
def tiled_square(n,x,y=.6,width=2.35):
 u=width/n;g=VGroup();even=n-(n%2)
 for a in range(n):
  for b in range(n):
   color=GOLD if a==n-1 and b==n-1 and n%2 else PURPLE if n%2 and (a==n-1 or b==n-1) else BLUE
   g.add(Square(side_length=u,stroke_color=BG,stroke_width=1.1,fill_color=color,fill_opacity=.75).move_to([x+(a-(n-1)/2)*u,y+(b-(n-1)/2)*u,0]))
 # 2×2 outlines make the grouping into multiples of four visible.
 for a in range(0,even,2):
  for b in range(0,even,2):g.add(Square(side_length=2*u,stroke_color=INK,stroke_width=1.5).move_to([x+(a+.5-(n-1)/2)*u,y+(b+.5-(n-1)/2)*u,0]))
 return g
def remainders(n=4):
 return VGroup(tiled_square(n,-3.5),tiled_square(n+1,3.5),eq(rf'{n}^2\equiv0\pmod4',-3.5,-1.2,37,color=BLUE),eq(rf'{n+1}^2\equiv1\pmod4',3.5,-1.2,37,color=GOLD),eq(r'(2k)^2=4k^2',-3.5,-2.45,34),eq(r'(2k+1)^2=4k^2+4k+1',3.5,-2.45,34))
def complex_end():
 g=VGroup(grid(-3.3,.4,.43,5),Circle(radius=np.sqrt(13)*.43,color=MUTED).move_to([-3.3,.4,0]))
 o=np.array([-3.3,.4,0]);q=o+[.86,1.29,0]
 g.add(Arrow(o,q,buff=0,color=PURPLE),Dot(q,color=PURPLE,radius=.08),eq('2+3i',-1.6,2.05,32,color=PURPLE),eq(r'z=x+yi',3.2,.9,44),txt('Complex Plane · 복소평면',3.2,-.5,26,width=6),txt('Re',-.75,.4,23,MUTED),txt('Im',-3.3,2.65,23,MUTED))
 return g
class Chapter(Intro):
 def construct(self):
  row=DATA['lines'][self.index-1];self.target_end=row['end']-row['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('01 · 소수와 정수 격자',5,4.05,21,MINT,width=5.5),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(DATA['scenes'][self.index-1]['title'],0,3.17,30))
  cap=VGroup(*[txt(s,size=26,width=13.7) for s in textwrap.wrap(row['text'],width=62,break_long_words=False)]).arrange(DOWN,buff=.12).move_to([0,-3.77,0])
  assert cap.width<14 and cap.height<1.12
  self.add(RoundedRectangle(width=14.7,height=1.25,corner_radius=.1,stroke_width=0,fill_color='#080D14',fill_opacity=.95).move_to([0,-3.77,0]),cap)
  self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps({'scene':self.index,'frames_checked':self.audit_frames,'caption_width':cap.width,'caption_height':cap.height,'duration':self.time}),encoding='utf-8')
 def playpart(self):
  i=self.index
  if i==1:
   g=grid(-3.3,.4,.43,5);axes=g[-2:];row=VGroup(*[Dot([-3.3+a*.43,.4,0],radius=.035,color=BLUE) for a in range(-5,6)])
   self.play(Create(axes),run_time=.6);self.play(LaggedStart(*[GrowFromCenter(d) for d in row],lag_ratio=.05),run_time=.7)
   self.play(LaggedStart(*[TransformFromCopy(row,VGroup(*[Dot([-3.3+a*.43,.4+b*.43,0],radius=.025,color='#475569') for a in range(-5,6)])) for b in range(-5,6) if b],lag_ratio=.03),run_time=1.5)
   q=Dot([-3.3+.86,.4+1.29,0],color=MINT,radius=.07);self.play(GrowFromCenter(q),Write(eq(r'(2,3)\in\mathbb Z^2',3.2,.5,40)),run_time=.7)
  elif i==2:
   self.add(grid(-3.3,.4,.43,5));o=np.array([-3.3,.4,0]);r=np.sqrt(2)*.43;arrow=Arrow(o,o+[r,0,0],buff=0,color=GOLD)
   self.play(GrowArrow(arrow),Write(eq(r'r^2=p\quad\Rightarrow\quad r=\sqrt p',3.2,1.2,37,width=6.6)),run_time=1)
   self.play(Rotate(arrow,TAU,about_point=o),Create(Circle(radius=r,color=BLUE).move_to(o)),run_time=2.5,rate_func=linear)
   self.play(Write(eq(r'p=2,\quad r=\sqrt2',3.2,-.3,40)),run_time=.8);self.play(FadeOut(arrow),run_time=.5)
  elif i==3:
   g=observation(2,False);self.add(g);hits=dotset(2);self.play(LaggedStart(*[GrowFromCenter(d) for d in hits],lag_ratio=.15),run_time=1.1)
   self.play(Transform(g[-1],txt('4개',3.2,-1.8,35,MINT)),run_time=.6);self.at(2.6)
   self.play(FadeOut(hits),run_time=.3);self.morph(g,observation(3),1.3)
  elif i==4:
   old=observation(3);self.add(old);new=observation(5,False);self.morph(old,new,.8)
   order=[(1,2),(-1,2),(1,-2),(-1,-2),(2,1),(-2,1),(2,-1),(-2,-1)]
   hits=VGroup(*[Dot([-3.3+a*.43,.4+b*.43,0],color=MINT,radius=.07) for a,b in order]);self.play(LaggedStart(*[GrowFromCenter(d) for d in hits],lag_ratio=.15),run_time=1.5)
   self.play(Transform(new[-1],txt('8개',3.2,-1.8,35,MINT)),Write(eq(r'(1,2)\leftrightarrow(2,1)',3.2,-2.65,30,width=6.5)),run_time=.7)
  elif i==5:
   g=observation(5);g.scale(.85,about_point=[-3.3,.4,0]);self.add(g)
   for p in [7,11,13,17,19,23,29]:
    target=observation(p).scale(.85,about_point=[-3.3,.4,0]);self.morph(g,target,.35);g=target
  elif i==6:
   g=observation(29).scale(.85,about_point=[-3.3,.4,0]);self.add(g);r=records();self.cross(g,r,1.4)
   self.play(LaggedStart(*[Indicate(a[-1],color=GOLD,scale_factor=1.08) for a in r],lag_ratio=.06),run_time=1.6)
   self.play(Write(self.note('어떤 규칙이 존재할까?')),run_time=.7)
  elif i==7:
   r=records();self.add(r);exception=r[0]
   self.play(exception.animate.scale(.58,about_point=exception[0].get_center()).shift(destination(2)-exception[0].get_center()),run_time=1)
   sort_eq=eq(r'13=4\times3+1\qquad11=4\times2+3',y=2.55,size=31,width=12);self.play(Write(sort_eq),run_time=1)
   self.play(*[a.animate.shift(destination(a.prime)-a[0].get_center()) for a in r if a.prime!=2],run_time=2)
   # Replace only the sorting equation, retaining every circle and label.
   self.play(FadeOut(sort_eq),FadeIn(headers()),run_time=.7)
  elif i==8:
   r=grouped();h=headers();self.add(r,h)
   self.play(*[a.ring.animate.set_color(MINT if a.prime%4==1 else RED if a.prime!=2 else GOLD) for a in r],run_time=1)
   self.play(Write(txt('관찰된 규칙 · 아직 전체 증명은 하지 않았다',0,-2.1,22,MUTED,width=11)),run_time=.8)
   self.play(LaggedStart(*[Indicate(a.hits,color=MINT,scale_factor=1.12) for a in r if a.prime%4==1],lag_ratio=.15),run_time=1.6)
  elif i==9:
   r=grouped(True);h=headers();self.add(r,h);selected=r[PRIMES.index(13)];self.play(*[a.animate.set_opacity(.13) for a in r if a is not selected],FadeOut(h),run_time=.6)
   selected.remove(selected[-1]); selected[0].become(grid(*selected[0].get_center()[:2],.105,5))
   # Actual selected record moves and enlarges; its coordinate unit remains uniform.
   self.play(selected.animate.scale(.43/.105,about_point=selected[0].get_center()).shift(np.array([-3.3,.4,0])-selected[0].get_center()),run_time=1.3)
   self.play(Write(eq(r'x^2+y^2=13',3.2,1.2,42)),run_time=.5)
  elif i==10:
   g=large13();self.add(g);a=area_shapes();self.play(Create(a[0]),run_time=1)
   self.play(Create(a[1]),Create(a[2]),run_time=1.1);self.play(Write(a[3:]),run_time=.6)
   f=eq('4+9=13',3.3,.2,47,color=GOLD);self.play(Write(f),run_time=.7);self.play(Transform(f,eq('2^2+3^2=13',3.3,.2,47,color=GOLD)),run_time=.8)
   self.play(Write(eq(r'x^2+y^2=p,\quad x,y\in\mathbb Z',3.2,-1.5,35,width=6.9)),run_time=.9)
   self.at(5.8);self.cross(VGroup(*[m for m in self.mobjects if id(m) not in self.fixed_ids and isinstance(m,VMobject)]),VGroup(tiled_square(2,-3.5),tiled_square(3,3.5)),1)
  elif i==11:
   squares=VGroup(tiled_square(2,-3.5),tiled_square(3,3.5));self.add(squares)
   self.play(Write(eq(r'(2k)^2=4k^2',-3.5,-2.45,34)),Write(eq(r'(2k+1)^2=4k^2+4k+1',3.5,-2.45,34)),run_time=.8)
   for n in [4,6]:
    nexts=VGroup(tiled_square(n,-3.5),tiled_square(n+1,3.5));self.cross(squares,nexts,.65);squares=nexts
   labels=VGroup(txt('짝수의 제곱 · 나머지 0',-3.5,2.3,26,BLUE),txt('홀수의 제곱 · 나머지 1',3.5,2.3,26,GOLD))
   self.play(Write(labels),run_time=.6)
   # Two strips contain 2k+2k = 4k cells, so only the corner remains.
   # Move copies of the two six-cell strips into one 2×6 rectangle.
   strips=VGroup(*[squares[1][a*7+6].copy() for a in range(6)],*[squares[1][6*7+b].copy() for b in range(6)])
   packed=VGroup(*[Square(side_length=.27,stroke_color=BG,stroke_width=1,fill_color=PURPLE,fill_opacity=.8).move_to([-.675+(j%6)*.27,.7-(j//6)*.27,0]) for j in range(12)])
   self.play(TransformFromCopy(strips,packed),run_time=.8)
   groups=VGroup(*[Rectangle(width=.54,height=.54,color=INK,stroke_width=1.4).move_to([-.54+j*.54,.565,0]) for j in range(3)])
   self.play(Create(groups),Write(txt('4k = 12',0,-.15,23,PURPLE,width=2)),run_time=.5)
   self.play(Write(eq(r'4k^2+\underbrace{2k+2k}_{4k}+1',y=-1.45,size=33,color=GOLD,width=12)),run_time=.8)
  elif i==12:
   rows=VGroup()
   for k,(a,b) in enumerate([(0,0),(0,1),(1,1)]):
    y=1.6-k*1.25;row=VGroup(eq(str(a),-4.5,y,39,color=GOLD if a else MUTED),eq('+',-3.2,y,34),eq(str(b),-1.9,y,39,color=GOLD if b else MUTED),eq('=',-.6,y,34),eq(str(a+b),1,y,42,color=MINT))
    for j in range(a+b):row.add(Square(side_length=.4,color=MINT,fill_color=MINT,fill_opacity=.65).move_to([2.3+j*.5,y,0]))
    rows.add(row)
   self.play(LaggedStart(*[FadeIn(row) for row in rows],lag_ratio=.3),run_time=2)
   self.play(Write(eq(r'x^2+y^2\equiv0,1,2\pmod4',y=-2.4,size=39,width=12)),Write(txt('3은 불가능',5.2,.3,32,RED,width=3)),run_time=1)
  elif i==13:
   r=VGroup(*[Record(p,x,.5,True,unit=.16) for p,x in [(3,-5.1),(7,-1.7),(11,1.7),(19,5.1)]]);self.add(r)
   self.play(Write(eq(r'x^2+y^2\not\equiv3\pmod4',y=2.35,size=39,width=12)),run_time=.8)
   self.play(Write(eq(r'p\equiv3\pmod4\quad\Rightarrow\quad p\ne x^2+y^2',y=-1.9,size=38,width=13)),run_time=1)
   self.play(Write(txt('이 경우의 표현 불가능성을 증명했다',y=-2.75,size=25,color=MINT)),run_time=.7)
  elif i==14:
   self.add(eq(r'p\equiv1\pmod4',-3.5,2.25,36,color=MINT),eq(r'p\equiv3\pmod4',3.5,2.25,36,color=RED))
   self.add(Record(13,-3.5,.8,True,unit=.21),Record(11,3.5,.8,True,unit=.21))
   self.play(Write(txt('왜 항상 존재하는가?',-3.5,-.9,27,GOLD)),Write(txt('표현 불가능 · 증명 완료',3.5,-.9,27,MINT)),run_time=1)
   f=eq(r'p=x^2+y^2\Rightarrow p\equiv1\pmod4',y=-1.9,size=35,width=13);self.play(Write(f),run_time=.8)
   self.play(Write(eq(r'p\equiv1\pmod4\ \stackrel{?}{\Longrightarrow}\ p=x^2+y^2',y=-2.7,size=35,color=GOLD,width=13)),run_time=.8)
   self.at(4);cases=VGroup(*[txt(str(p),-5.5+k*1.55,.3,29,MINT if k<4 else MUTED) for k,p in enumerate([5,13,17,29,37,41,53,61])])
   self.cross(VGroup(*[m for m in self.mobjects if id(m) not in self.fixed_ids and isinstance(m,VMobject)]),VGroup(cases,txt('유한한 사례의 관찰만으로 모든 경우가 증명되지는 않는다',y=-1.2,size=29),txt('홀수 소수 p에 대한 존재성은 아직 남은 문제',y=-2.4,size=24,color=GOLD)),1)
  elif i==15:
   g=large13();self.add(g);o=np.array([-3.3,.4,0]);q=o+[.86,1.29,0];v=Arrow(o,q,buff=0,color=MINT);label=eq('(2,3)',-1.6,2.05,32,color=MINT)
   self.play(Create(v),Write(label),FadeOut(g[2]),run_time=1)
   x=txt('x',-.75,.4,23,MUTED);y=txt('y',-3.3,2.65,23,MUTED);self.add(x,y)
   self.play(Transform(x,txt('Re',-.75,.4,23,MUTED)),Transform(y,txt('Im',-3.3,2.65,23,MUTED)),run_time=1)
   ticks=VGroup(*[eq(f'{n}i',-3.66,.4+n*.43,22,color=PURPLE,width=1) for n in [-3,-2,-1,1,2,3]])
   self.play(FadeIn(ticks),run_time=.7);self.play(Transform(label,eq('2+3i',-1.6,2.05,32,color=PURPLE)),v.animate.set_color(PURPLE),run_time=1)
   self.play(Transform(g[3],eq(r'z=x+yi',3.2,1.2,42)),Write(eq(r'(x,y)\longmapsto x+yi',3.2,-.1,36,width=6.6)),Write(txt('점의 위치는 그대로 · 해석만 바뀐다',3.2,-1.4,25,width=6.5)),run_time=1)
   self.play(Indicate(label,color=PURPLE,scale_factor=1.08),run_time=.7)

for _i in range(1,16):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
