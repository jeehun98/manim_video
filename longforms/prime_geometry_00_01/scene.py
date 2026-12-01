"""Prime geometry: independent 16:9 shots at supplied sentence boundaries."""
import json, os, textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width=16; config.frame_height=9; config.background_color='#10151E'
BG='#10151E'; INK='#F1F5F9'; MINT='#5EEAD4'; RED='#F87171'; BLUE='#60A5FA'; PURPLE='#C084FC'; GOLD='#FACC15'; MUTED='#94A3B8'
asset=HERE.parents[1]/'media'/'prime_geometry_assets'/os.environ.get('PRIME_ASSET','default')
asset.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(asset/'Tex'); config.text_dir=str(asset/'texts')
def txt(s,x=0,y=0,size=28,color=INK,width=14):
 m=Text(s,font='Malgun Gothic',font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def eq(s,x=0,y=0,size=40,color=INK,width=7):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def grid(x=0,y=.4,scale=.43,n=5,ideal=False,dy=1):
 g=VGroup()
 for a in range(-n,n+1):
  for b in range(-n,n+1):
   good=(a-b)%2==0
   g.add(Dot([x+a*scale,y+b*scale*dy,0],radius=.025 if not ideal or not good else .043,color=MINT if ideal and good else '#475569'))
 g.add(Line([x-n*scale,y,0],[x+n*scale,y,0],color='#475569',stroke_width=1),Line([x,y-n*scale*dy,0],[x,y+n*scale*dy,0],color='#475569',stroke_width=1))
 return g
def circle(p,x=0,y=.4,scale=.43,d=1,n=5):
 pts=[(a,b) for a in range(-n,n+1) for b in range(-n,n+1) if a*a+d*b*b==p]
 c=MINT if pts else RED
 g=grid(x,y,scale,n)
 g.add(Ellipse(width=2*np.sqrt(p)*scale,height=2*np.sqrt(p/d)*scale,color=c,stroke_width=2.5).move_to([x,y,0]))
 g.add(*[Dot([x+a*scale,y+b*scale,0],radius=.065,color=MINT) for a,b in pts])
 g.add(eq(rf'x^2+{str(d) if d!=1 else ""}y^2={p}',x,y-n*scale-.45,size=30),txt(f'{len(pts)}개의 정수 격자점',x,y-n*scale-.95,22,c))
 return g
def torus(x=0,y=.4,s=1):
 def point(u,v):
  X=(1.7+.58*np.cos(v))*np.cos(u); Y=(1.7+.58*np.cos(v))*np.sin(u); Z=.58*np.sin(v)
  return np.array([x+s*X,y+s*(.42*Y+.85*Z),0])
 return VGroup(*[ParametricFunction(lambda u,v=v:point(u,v),t_range=[0,TAU],color=MINT,stroke_width=1) for v in np.linspace(0,TAU,12,endpoint=False)],*[ParametricFunction(lambda v,u=u:point(u,v),t_range=[0,TAU],color=PURPLE,stroke_width=1) for u in np.linspace(0,TAU,20,endpoint=False)])
def cell(x=0,y=.3,s=.65,slant=1,h=2):
 return Polygon([x,y,0],[x+2*s,y,0],[x+(2+slant)*s,y+h*s,0],[x+slant*s,y+h*s,0],color=GOLD,fill_color=MINT,fill_opacity=.12,stroke_width=2)
class PrimeScene(Scene):
 index=1
 def construct(self):
  row=DATA['lines'][self.index-1]; title=DATA['scenes'][self.index-1]['title']; duration=row['end']-row['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.6,4.06,21,MUTED,width=6),txt('00 · 탐구의 지도' if self.index<=12 else '01 · 소수와 정수 격자',5.2,4.06,21,MINT,width=5),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A',stroke_width=1),txt(title,0,3.15,30))
  cap=VGroup(*[txt(t,size=25,width=13.7) for t in textwrap.wrap(row['text'],width=65,break_long_words=False)]).arrange(DOWN,buff=.13).move_to([0,-3.77,0])
  assert cap.height<1.12 and cap.width<14
  self.add(RoundedRectangle(width=14.7,height=1.25,corner_radius=.1,stroke_width=0,fill_color='#080D14',fill_opacity=.95).move_to([0,-3.77,0]),cap)
  body,second=self.visual(self.index)
  for m in body:
   assert m.get_left()[0]>=-7.5 and m.get_right()[0]<=7.5,(self.index,'width')
   assert m.get_bottom()[1]>-3.05 and m.get_top()[1]<2.75,(self.index,'height',m.get_bottom(),m.get_top())
  self.play(FadeIn(body,shift=UP*.1),run_time=.6)
  if second is not None:
   self.wait(max(.1,duration*.35-.6)); self.play(Transform(body,second),run_time=min(1.3,duration*.25))
  else:
   self.wait(max(.1,duration*.4-.6));self.play(Indicate(body,scale_factor=1.015,color=MINT),run_time=.7)
  self.wait(duration-self.time)
 def visual(self,i):
  if i==1:
   nums=VGroup(*[txt(str(n),(n-10.5)*.65,.8,26,BLUE if n in [2,3,5,7,11,13,17,19] else '#475569') for n in range(1,21)])
   return VGroup(nums,eq(r'15=3\times5',-3,-1,48),eq(r'13=1\times13',3,-1,48,color=MINT)),None
  if i==2:return VGroup(circle(11,-3.7,scale=.39),circle(13,3.7,scale=.39)),None
  if i in [3,26]:
   g=grid(-3.5,scale=.46);g.add(Circle(radius=np.sqrt(13)*.46,color=MUTED).move_to([-3.5,.4,0]))
   for b,c in [(3,MINT),(-3,PURPLE)] if i==3 else [(3,MINT)]:
    q=np.array([-3.5+2*.46,.4+b*.46,0]);g.add(Arrow([-3.5,.4,0],q,buff=0,color=c),Dot(q,color=c))
   return VGroup(g,eq(r'\mathbb Z\longrightarrow\mathbb Z[i]',3.3,1.8,40),eq(r'13=(2+3i)(2-3i)' if i==3 else r'(2,3)\longmapsto2+3i',3.3,.4,40,color=MINT),txt('가우스 정수 · 실수부와 허수부가 모두 정수',3.3,-1.1,23,width=6.5)),None
  if i==4:
   g=VGroup()
   for p,x in [(7,-3.5),(13,3.5)]:
    residues={a*a%p for a in range(p)}
    g.add(Circle(radius=1.6,color='#475569').move_to([x,.5,0]),txt(f'mod {p}',x,.5,32))
    for r in range(p):
     a=PI/2-TAU*r/p;q=[x+1.6*np.cos(a),.5+1.6*np.sin(a),0]
     g.add(Dot(q,color=MINT if r in residues else '#475569',radius=.065),txt(str(r),x+1.94*np.cos(a),.5+1.94*np.sin(a),18,GOLD if r==p-1 else MUTED))
    g.add(eq(rf'x^2\equiv-1\pmod{{{p}}}',x,-2,31,color=MINT if p==13 else RED))
   return g,None
  if i==5:return circle(13,scale=.43),circle(13,scale=.43,d=5)
  if i==6:return VGroup(*[circle(29,x,scale=.27,d=d,n=6) for x,d in [(-5,1),(0,2),(5,5)]]),None
  if i==7:return VGroup(eq(r'R=\mathbb Z[\sqrt{-5}]',y=1.9),eq(r'6=2\cdot3=(1+\sqrt{-5})(1-\sqrt{-5})',y=.3,size=46,width=13,color=PURPLE),txt('같은 수의 서로 다른 기약인수분해',y=-1.5,size=29,color=RED)),None
  if i==8:return VGroup(grid(-3,.3,.28,3,dy=np.sqrt(5)),eq(r'2R+(1+\sqrt{-5})R',3.5,.7,36),eq(r'R=\mathbb Z[\sqrt{-5}]',3.5,-.5,34)),VGroup(grid(-3,.3,.28,3,True,dy=np.sqrt(5)),cell(-3,.3,.28,h=np.sqrt(5)),eq(r'2R+(1+\sqrt{-5})R',3.5,.7,36),txt('한 원소의 배수 전체로 표현되지 않는 집합',3.5,-.7,23,width=6))
  if i==9:return VGroup(grid(-3.6,.6,.25,3,dy=np.sqrt(5)),grid(3.6,.6,.25,3,True,dy=np.sqrt(5)),eq(r'x^2+5y^2',-3.6,-1.5,38),eq(r'2x^2+2xy+3y^2',3.6,-1.5,38),eq(r'D=-20',0,-2.5,30,color=GOLD)),None
  if i==10:
   a=VGroup(grid(-4,.2,.43,4),cell(-4,.2,.43),txt('기본 영역 · 마주 보는 변의 식별',3.3,1.9,25,width=6),torus(3.3,-.1,1),eq(r'\mathbb C/\Lambda',3.3,-2,35))
   b=a.copy();b[1].become(cell(-4,.2,.43,slant=3));return a,b
  if i==11:
   a=grid(-3.6,.4,.35,4);b=a.copy().move_to([3.6,.4,0]);b.rotate(.5).scale(1.15)
   return VGroup(a,b,eq(r'\Lambda',-3.6,-1.8),eq(r'\alpha\Lambda',3.6,-1.8,color=MINT),eq(r'\mathbb C/\Lambda\cong\mathbb C/(\alpha\Lambda)',0,-2.55,32),Arrow([-1,.4,0],[1,.4,0],color=GOLD)),None
  if i==12:return VGroup(circle(13,-5,.5,.29),eq(r'\longrightarrow',-2.5,.5),Ellipse(width=3,height=1.5,color=PURPLE).rotate(-.4).move_to([0,.5,0]),eq(r'\longrightarrow',2.5,.5),torus(5,.5,.65),txt('산술적 관계에서 공간의 구조로',y=-2.1,size=32)),None
  if i==13:return VGroup(grid(-3.5,.3,.45,5),Dot([-3.5+.9,.3+1.35,0],radius=.09,color=MINT),eq(r'(2,3)\in\mathbb Z^2',3.2,.8,color=MINT),txt('가로와 세로의 좌표가 모두 정수',3.2,-.5,25,width=6)),None
  if i==14:return VGroup(circle(13,-3.5,scale=.43),eq(r'x^2+y^2=r^2',3.2,1.2),eq(r'r^2=p',3.2,0,color=GOLD),eq(r'x^2+y^2=p',3.2,-1.2,color=MINT)),None
  if i==15:return VGroup(circle(3,-3.6,scale=.43),circle(5,3.6,scale=.43)),None
  if i in [16,17]:
   ps=[7,11,13] if i==16 else [3,5,7,11,13,17,19,23,29]
   g=VGroup()
   for k,p in enumerate(ps):
    x=(k%3-1)*4.6; y=1.7-(k//3)*1.6 if i==17 else .6
    mini=circle(p,x,y,scale=.105 if i==17 else .25,n=6)
    if i==17:
     mini.remove(*list(mini[-2:]))
     count=sum(a*a+b*b==p for a in range(-6,7) for b in range(-6,7))
     mini.add(txt(f'p = {p}  ·  {count}개',x,y-.85,22,MINT if count else RED))
    g.add(mini)
   return g,None
  if i in [18,19,20]:
   return VGroup(eq(r'p\equiv1\pmod4',-3.7,2.2,color=MINT),eq(r'p\equiv3\pmod4',3.7,2.2,color=RED),circle(13,-3.7,.2,.32),circle(11,3.7,.2,.32),txt('5, 13, 17, 29, …',-3.7,-2.2,25,MINT),txt('3, 7, 11, 19, …',3.7,-2.2,25,RED),txt('소수 2는 예외 · 4개의 격자점',0,-2.85,21,GOLD)),None
  if i==21:
   g=circle(13,-3.7,scale=.43);o=np.array([-3.7,.4,0]);q=o+np.array([.86,1.29,0]);g.add(Polygon(o,o+[.86,0,0],q,color=GOLD,fill_color=GOLD,fill_opacity=.12))
   return VGroup(g,eq(r'2^2+3^2=13',3,1,size=48,color=GOLD),eq(r'x^2+y^2=p',3,-.3),txt('격자점의 존재 ⇔ 두 제곱수의 합',3,-1.5,25,width=6.7)),None
  if i==22:
   g=VGroup()
   for n,x,col in [(4,-3.6,BLUE),(5,3.6,MINT)]:
    for a in range(n):
     for b in range(n):g.add(Square(side_length=.48,stroke_color=BG,stroke_width=2,fill_color=GOLD if n==5 and a==4 and b==4 else col,fill_opacity=.75).move_to([x+(a-(n-1)/2)*.5,.8+(b-(n-1)/2)*.5,0]))
    g.add(eq(rf'{n}^2\equiv{n*n%4}\pmod4',x,-1.3,38,color=col))
   g.add(eq(r'(2k)^2=4k^2\qquad(2k+1)^2=4k(k+1)+1',y=-2.5,size=32,width=13));return g,None
  if i==23:return VGroup(*[eq(s,y=1.6-k*1.25,color=MINT) for k,s in enumerate([r'0+0\equiv0\pmod4',r'0+1\equiv1\pmod4',r'1+1\equiv2\pmod4'])],txt('나머지 3은 나올 수 없다',y=-2.5,size=29,color=RED)),None
  if i==24:return VGroup(*[circle(p,x,.5,.28,n=5) for p,x in [(7,-4.7),(11,0),(19,4.7)]],eq(r'x^2+y^2\not\equiv3\pmod4',y=-2.5,color=RED,width=12)),None
  if i==25:return VGroup(eq(r'p=x^2+y^2\ \Longrightarrow\ p\equiv1\pmod4',y=1.5,size=44,width=13),eq(r'p\equiv1\pmod4\ \stackrel{?}{\Longrightarrow}\ p=x^2+y^2',y=0,size=44,color=GOLD,width=13),txt('나머지가 가능하다는 것과 해가 존재한다는 것은 다르다',y=-1.5,size=29),txt('홀수 소수 p에 대하여 · 역방향은 아직 증명하지 않았다',y=-2.5,size=23,color=MUTED)),None
  raise ValueError(i)

for _i in range(1,27):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(PrimeScene,),{'index':_i,'__module__':__name__})
