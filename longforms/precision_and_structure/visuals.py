"""Vector scenes; all numerical trajectories are computed, not illustrative data."""
from pathlib import Path
from functools import lru_cache
import json,os,math
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
BG='#0F141D';INK='#E3E5E8';MUTED='#8794A6';BLUE='#79A9ED';GOLD='#E5BF65';GREEN='#60C8AE';RED='#E88C9B';PURPLE='#B4A0DB'
config.background_color=BG;config.frame_width=128/9;config.frame_height=8
PHI=(1+math.sqrt(5))/2
@lru_cache(maxsize=600)
def _text(s,size,c):return Text(s,font='Malgun Gothic',font_size=size,color=c)
def tx(s,x=0,y=0,size=26,c=INK,w=12):
 m=_text(str(s),size,c).copy()
 if m.width>w:m.scale_to_fit_width(w)
 return m.move_to([x,y,0])
@lru_cache(maxsize=160)
def _math(s,size,c):return MathTex(s,font_size=size,color=c)
def eq(s,x=0,y=0,size=40,c=INK,w=12):
 m=_math(s,size,c).copy()
 if m.width>w:m.scale_to_fit_width(w)
 return m.move_to([x,y,0])
def line(points,c=BLUE,sw=3):return VMobject(stroke_color=c,stroke_width=sw).set_points_as_corners(points)
def p(x,y):return np.array([x,y,0.])
def ramp(t,a,b):return float(np.clip((t-a)/(b-a),0,1))
def box(label,x,y,w=3,h=1,c=BLUE):
 return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.10,color=c,stroke_width=1.5,fill_color=c,fill_opacity=.07).move_to(p(x,y)),tx(label,x,y,26,c,w=w-.2))
def arrow(a,b,c=MUTED):return Arrow(p(*a),p(*b),buff=.12,color=c,stroke_width=1.5,max_tip_length_to_length_ratio=.15)
def word(n):
 s='A'
 for _ in range(n):s=''.join('AB' if c=='A' else 'A' for c in s)
 return s
def blocks(s,x=0,y=0,width=10,h=.8,letters=True):
 g=VGroup();w=width/len(s)
 for j,c in enumerate(s):
  color=GOLD if c=='A' else BLUE;xc=x-width/2+(j+.5)*w
  g.add(Rectangle(width=w-.015,height=h,color=color,stroke_width=1.25,fill_color=color,fill_opacity=.19).move_to(p(xc,y)))
  if letters and w>.3:g.add(tx(c,xc,y,min(28,w*45),color,w=w-.05))
 return g
def partition(ratio,stages=6):
 x=y=0.;w=ratio;h=1.;squares=[];groups=[]
 for k in range(stages):
  short=min(w,h);horizontal=w>=h;q=int(max(w,h)/short+1e-9);groups.append(q)
  for _ in range(q):
   squares.append((x,y,short,k))
   if horizontal:x+=short;w-=short
   else:y+=short;h-=short
  if min(w,h)<1e-10:break
 return squares,groups
def partition_view(ratio,count=99,x=0,y=.5,width=7,height=3.9):
 scale=min(width/ratio,height);g=VGroup(Rectangle(width=ratio*scale,height=scale,color=INK,stroke_width=1.2).move_to(p(x,y)))
 sq,qs=partition(ratio)
 for j,(a,b,s,k) in enumerate(sq[:count]):
  c=[BLUE,GREEN,GOLD][k%3]
  g.add(Square(side_length=s*scale,color=c,stroke_width=1.5,fill_color=c,fill_opacity=.15).move_to(p(x-ratio*scale/2+(a+s/2)*scale,y+scale/2-(b+s/2)*scale)))
 return g
def circle(x=0,y=.3,r=2):
 return VGroup(Line(p(x-r-.3,y),p(x+r+.3,y),color=MUTED,stroke_width=1,stroke_opacity=.5),Line(p(x,y-r-.3),p(x,y+r+.3),color=MUTED,stroke_width=1,stroke_opacity=.5),Circle(radius=r,color=MUTED,stroke_width=1.5).move_to(p(x,y)))
def trajectories(steps=150,h=.15):
 a=[(1.,0.)];b=[(1.,0.)]
 for _ in range(steps):
  x,v=a[-1];a.append((x+h*v,v-h*x))
  x,v=b[-1];v-=h*x;b.append((x+h*v,v))
 return np.array(a),np.array(b)
EX,SY=trajectories()
CHAPTERS=[(0,'AI 컴퓨팅과 정밀도'),(64,'원주율의 두 가지 근사'),(126,'필요한 정밀도와 허용 오차'),(171,'구조 보존 수치해석'),(247,'이차 무리수와 공간 분할'),(322,'연분수와 주기성'),(366,'반복 깊이와 근사 오차'),(425,'준결정과 반복 구조'),(503,'광학적 구조와 연산 재사용'),(541,'문제에 맞는 수의 표현')]

class FilmScene(Scene):
 index=1
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1];a=self.rec['start'];b=a+self.rec['duration_seconds']
  ch=max((q for q in CHAPTERS if q[0]<=a),key=lambda q:q[0])
  title='문제를 설명하는 수의 표현' if self.index==41 else self.rec['title']
  self.add(tx('PRECISION / STRUCTURE',-4.6,3.61,16,MUTED,w=4.2),tx(ch[1],3.8,3.61,20,MUTED,w=5.5),Line(p(-6.45,3.24),p(6.45,3.24),color=MUTED,stroke_width=1,stroke_opacity=.25),tx(title,0,2.82,27,INK,w=12))
  self.audit=[];self.clock=ValueTracker(a);self.add(self.clock)
  if os.environ.get('PRECISION_SNAPSHOT'):
   t=float(os.environ['PRECISION_SNAPSHOT']);g=self.frame(t);self.check(g,t);self.add(g);self.save_audit();return
  g=self.frame(a);self.add(g)
  # Text/geometry bounds sampled at all supplied sentence boundaries and four
  # intermediate points per scene; dynamic position extrema are covered too.
  for t in np.linspace(a,b-.001,9):self.check(self.frame(float(t)),float(t))
  if self.index in (7,8,11,12,13,14,18,19,20,25,30,35,37):
   g.add_updater(lambda m:m.become(self.frame(self.clock.get_value())))
   self.play(self.clock.animate.set_value(b),run_time=b-a,rate_func=linear)
   g.clear_updaters()
  else:
   changes={1:[6,10],2:[29],3:[43,48],6:[77,80,84],16:[266],31:[452,454,456]}.get(self.index,[])
   events=[a]+[x for x in changes if a<x<b]+[b]
   for left,right in zip(events,events[1:]):
    g.become(self.frame(left));self.play(FadeIn(g),run_time=.3);self.wait(right-left-.3)
  self.save_audit()
 def check(self,g,t):
  if not g.get_all_points().size:return
  bounds=[float(g.get_left()[0]),float(g.get_right()[0]),float(g.get_bottom()[1]),float(g.get_top()[1])]
  assert bounds[0]>=-6.65 and bounds[1]<=6.65 and bounds[2]>=-3.65 and bounds[3]<=2.45,(self.index,t,bounds)
  self.audit.append(dict(time=t,bounds=bounds))
 def save_audit(self):(R/self.rec['directory']/'layout_audit.json').write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def foot(self,s,c=MUTED):return tx(s,0,-3.20,19,c,w=12.4)
 def frame(self,t):
  i=self.index;u=t-self.rec['start'];d=self.rec['duration_seconds'];f=min(u/d,.999999);g=VGroup()
  if i==1:
   for row in range(4):
    for col in range(4):
     x=-5.1+col*.72;y=1.4-row*.72;c=BLUE if (row,col)==(1,2) else MUTED
     g.add(box(f'{((row*4+col)*.137+.125)%1:.3f}',x,y,.65,.65,c))
   g.add(arrow((-2.55,.68),(-.7,.68),BLUE),box('0.618033988…',2.25,.68,5.3,1.25,BLUE),tx('Tensor / Weight',-4,-1.8,22,MUTED))
   if t>=6:g.add(tx('0.6  →  0.618  →  0.618034',2.2,-.7,27,BLUE,w=6))
   if t>=10:g.add(tx('Higher Precision → Higher Accuracy?',0,-2.4,30,GOLD))
  elif i==2:
   formats=[('FP32',8,23),('FP16',5,10),('BF16',8,7),('FP8 E4M3',4,3),('FP4 E2M1',2,1)]
   if t<29:
    for k,(name,e,m) in enumerate(formats):
     y=1.8-k*.72;g.add(tx(name,-5.5,y,22,w=2))
     for j in range(1+e+m):
      c=RED if j==0 else BLUE if j<=e else GREEN
      g.add(RoundedRectangle(width=.25,height=.4,corner_radius=.05,stroke_width=0,fill_color=c,fill_opacity=1).move_to(p(-3.9+j*.28,y)))
     g.add(tx(str(1+e+m)+' bit',5.7,y,21,MUTED,w=1.2))
    g.add(tx('Sign    /    Exponent    /    Fraction',0,-2.2,24,MUTED),self.foot('FP8·FP4는 표시한 형식의 예시 · 저장량 감소와 반올림 오차 증가'))
   else:
    g.add(tx('Possible outcomes of lower precision',0,1.9,29,MUTED))
    for x,h,c,s in [(-4,1.0,RED,'Degradation'),(0,1.65,BLUE,'Comparable'),(4,2.2,GREEN,'Improvement')]:
     for dx,hh,cc in [(-.45,h,c),(.45,1.65,MUTED)]:g.add(Rectangle(width=.65,height=hh,stroke_width=0,fill_color=cc,fill_opacity=.7).move_to(p(x+dx,-1+hh/2)))
     g.add(tx(s,x,-1.5,24,c,w=3.4))
    g.add(self.foot('실제 벤치마크가 아닌 개념도 · 결과는 모델·데이터·양자화 조건에 따라 달라짐'))
  elif i==3:
   if t<48:
    ax=Axes(x_range=[0,10,2],y_range=[0,7,1],x_length=10.5,y_length=3.7,tips=False,axis_config={'include_ticks':False,'stroke_color':MUTED}).move_to(p(0,.1));g.add(ax)
    for k,x in enumerate(np.linspace(.2,9.7,29)):
     y=.6*x+.4+(.44*np.sin(k*2.3));g.add(Dot(ax.c2p(x,y),radius=.047,color=BLUE))
    if t>=43:g.add(line([ax.c2p(x,.6*x+.4+.4*np.sin(5*x)) for x in np.linspace(.2,9.7,160)],RED,2),line([ax.c2p(x,.6*x+.4) for x in [0,10]],GREEN,3))
    g.add(tx('Noisy observations',-3,-2.3,22,BLUE),tx('Underlying pattern',3,-2.3,22,GREEN),self.foot('데이터 불확실성을 설명하는 비유 · 저정밀도가 과적합을 항상 해결하지는 않음'))
   else:
    for x,name,s,c in [(-3,'FP16','5 exponent / 10 fraction',BLUE),(3,'BF16','8 exponent / 7 fraction',GREEN)]:
     g.add(box(name,x,.7,4.7,1.3,c),tx(s,x,-.55,25,c,w=5))
    g.add(tx('같은 16 bit, 다른 표현 범위와 유효 정밀도',0,-1.8,28,GOLD),self.foot('데이터 분포와 연산의 특성에 따라 표현을 선택'))
  elif i==4:
   g.add(tx('Higher Precision',0,1.2,40,BLUE),tx('vs.',0,.1,25,MUTED),tx('Better Representation',0,-1,40,GOLD),self.foot('How should we represent it?',GOLD))
  elif i==5:
   g.add(eq(r'\pi',0,1.9,58,GOLD),arrow((0,1.3),(-3,.7)),arrow((0,1.3),(3,.7)),box('Series',-3,-.1,4.7,1.7,BLUE),box('Rotation',3,-.1,4.7,1.7,GOLD),eq(r'\sum a_k',-3,-1.8,48,BLUE),eq(r'e^{ix}=-1',3,-1.8,45,GOLD))
  elif i==6:
   if t<77:g.add(eq(r'\frac1\pi=\frac1{426880\sqrt{10005}}\sum_{k=0}^{\infty}\frac{(-1)^k(6k)!(13591409+545140134k)}{(3k)!(k!)^3(640320)^{3k}}',0,.5,38,w=12.4))
   else:
    g.add(eq(r'\frac1\pi=C(a_0+a_1+a_2+\cdots)',0,1.65,45))
    vals=['3.1415926535897…','3.141592653589793238462643383…','3.141592653589793238462643383279502884197…']
    for j,v in enumerate(vals[:1+int(ramp(t,77,84)*2)]):g.add(tx(f'{j+1} term'+('s' if j else ''),-5,.4-j*.9,22,MUTED),tx(v,1,.4-j*.9,26,BLUE,w=9.2))
   g.add(self.foot('항 하나당 약 14자리 · 회전은 이 급수의 직접적인 근사 기준이 아님'))
  elif i in (7,8):
   cx=-2.6 if i==8 else 0;cy=.2;r=1.85;g.add(circle(cx,cy,r))
   if i==7:angle=PI*ramp(t,94,100)
   else:
    vals=[2.5]
    for _ in range(4):vals.append(vals[-1]-math.tan(vals[-1]))
    z=ramp(t,105,113)*3;k=min(int(z),2);angle=(1-(z-k))*vals[k]+(z-k)*vals[k+1] if z<3 else vals[3]
   target=p(cx-r,cy);point=p(cx+r*math.cos(angle),cy+r*math.sin(angle))
   g.add(Arc(radius=r,start_angle=0,angle=angle,color=GOLD if i==7 else BLUE,stroke_width=3).shift(p(cx,cy)),Line(p(cx,cy),point,color=BLUE,stroke_width=2),Dot(point,color=BLUE),Dot(target,color=GOLD),tx('−1',cx-r-.25,cy-.4,23,GOLD),tx('1',cx+r+.25,cy-.4,23,BLUE))
   if i==7:g.add(eq(r'e^{ix}=\cos x+i\sin x',0,-2.3,38),eq(r'e^{i\pi}=-1',0,2.05,42,GOLD))
   else:
    g.add(Line(point,target,color=RED,stroke_width=4),eq(r'x_{n+1}=x_n-\frac{\sin x_n}{\cos x_n}',3.4,1.5,35,w=5.6),eq(r'|e^{ix}+1|',3.4,-.15,40,RED),tx(f'{math.hypot(math.cos(angle)+1,math.sin(angle)):.3e}',3.4,-1,29,RED),eq(r'|x-\pi|',3.4,-1.9,32,BLUE),self.foot('x₀ = 2.5 · π 근방의 영점 선택 · sin/cos는 시각화용 수치 평가'))
  elif i==9:g.add(eq(r'10^{-3}\to10^{-6}\to10^{-9}\to10^{-12}\to\cdots',0,.7,43,RED),tx('How much precision do we need?',0,-1.2,35,GOLD))
  elif i==10:
   if t<138:
    for rr in [1.2,2.1,3.1,4.1]:g.add(Ellipse(width=rr*2,height=rr*.75,color=MUTED,stroke_width=1).move_to(p(0,.6)))
    g.add(Dot(p(0,.6),radius=.25,color=GOLD))
    for rr,th in [(1.2,.8),(2.1,2.7),(3.1,.4)]:g.add(Dot(p(rr*math.cos(th),.6+rr*.375*math.sin(th)),radius=.10,color=BLUE))
    g.add(tx('Interplanetary navigation',0,2,27,MUTED),eq(r'\pi\approx3.141592653589793',0,-1.75,42,BLUE))
   else:
    g.add(Circle(radius=1.65,color=BLUE,stroke_width=2).move_to(p(-3.4,.3)),tx('Observable universe',-3.4,.3,22,BLUE,w=3),arrow((-1.4,.3),(1,.3)),Circle(radius=.3,color=GOLD).move_to(p(3,.3)),tx('Hydrogen atom',3,-.6,25,GOLD,w=4),eq(r'|\Delta C|=2r|\Delta\pi|',0,-1.9,40),self.foot('별도 축척의 개념도 · NASA/JPL: How Many Decimals of Pi Do We Really Need?'))
   g.add(tx('15 decimal places',-3.6,-2.6,26,BLUE,w=5),tx('37 decimal places',3.6,-2.6,26,GOLD,w=5))
  elif i==11:
   if t<161:
    g.add(box('Problem',0,1.7,3.1,.8,INK),arrow((0,1.2),(-3,.6)),arrow((0,1.2),(3,.6)),box('How accurate?',-3,0,4.6,1.1,BLUE),box('Which method?',3,0,4.6,1.1,GOLD),tx('Tolerance',-3,-.95,23,MUTED),tx('Mathematical structure',3,-.95,23,MUTED),box('Approximation',0,-2.1,4,.85,GREEN))
   else:
    g.add(circle(-3,.2,1.5));angle=(t-161)*1.4;pt=p(-3+1.5*math.cos(angle),.2+1.5*math.sin(angle));g.add(Dot(pt,color=GOLD),Line(p(-3,.2),pt,color=BLUE),DashedLine(pt,p(0,pt[1]),color=MUTED),line([p(x,.2+1.5*math.sin(angle-x)) for x in np.linspace(0,5.5,120)],GREEN),self.foot('회전 → 주기적 운동 → 물리적 시스템'))
  elif i==12:
   angle=(t-171)*1.6;x=2*math.cos(angle);v=-math.sin(angle);origin=-5.;end=x+.5
   pts=[p(origin,.9),p(origin+.3,.9)]+[p(xx,.9+(.25 if j%2 else -.25)) for j,xx in enumerate(np.linspace(origin+.4,end-.6,20))]+[p(end,.9)]
   g.add(Line(p(-5,0),p(5.5,0),color=MUTED,stroke_width=1),line(pts,INK,2),box('m',end+.45,.9,.9,.9,BLUE),eq(r'E=\tfrac12v^2+\tfrac12x^2=\mathrm{constant}',0,2.05,38),tx('m = k = 1',4.6,1.8,21,MUTED,w=2.8))
   for y,h,c,s in [(-.7,v*v,BLUE,'Kinetic'),(-1.4,1-v*v,GOLD,'Potential'),(-2.1,1,GREEN,'Total')]:
    g.add(tx(s,-4,y,24,c,w=3),Rectangle(width=max(.015,6*h),height=.36,stroke_width=0,fill_color=c,fill_opacity=1).move_to(p(-1+3*h,y)))
  elif i==13:
   if t<202:
    for x,c,name in [(-3.3,RED,'Explicit Euler'),(3.3,GREEN,'Symplectic Euler')]:
     g.add(tx(name,x,1.9,28,c,w=5.5))
    g.add(eq(r'x_{n+1}=x_n+hv_n',-3.3,.8,34,w=5.8),eq(r'v_{n+1}=v_n-hx_n',-3.3,-.4,34,w=5.8),eq(r'v_{n+1}=v_n-hx_n',3.3,.8,34,w=5.8),eq(r'x_{n+1}=x_n+hv_{n+1}',3.3,-.4,34,GREEN,w=5.8),self.foot('심플렉틱 오일러: 갱신한 속도를 위치 계산에 사용 · h = 0.15'))
   else:
    n=max(1,int(100*ramp(t,202,218)))
    for cx,data,c,name in [(-3.3,EX,RED,'Explicit Euler'),(3.3,SY,GREEN,'Symplectic Euler')]:
     scale=.57;g.add(circle(cx,.1,scale),tx(name,cx,2.05,27,c,w=5.7))
     points=[p(cx+scale*x,.1+scale*v) for x,v in data[:n+1]];g.add(line(points,c,2.5),Dot(points[-1],radius=.06,color=c),tx(f'E / E₀ = {100*np.sum(data[n]**2):.1f}%',cx,-2.3,26,c,w=5.8))
    g.add(self.foot(f'h = 0.15 · {n} steps · 같은 초기 조건 x₀ = 1, v₀ = 0'))
  elif i==14:
   ax=Axes(x_range=[0,40,10],y_range=[.75,2.6,.5],x_length=10.3,y_length=3.65,tips=False,axis_config={'include_ticks':False,'stroke_color':MUTED}).move_to(p(0,.1));g.add(ax)
   n=max(2,int(40*ramp(t,219,236)))
   for val in [1,1.5,2,2.5]:
    g.add(Line(ax.c2p(0,val),ax.c2p(40,val),color=MUTED,stroke_opacity=.15,stroke_width=.7),tx(str(val),-5.55,float(ax.c2p(0,val)[1]),17,MUTED,w=.5))
   for data,c in [(EX,RED),(SY,GREEN)]:g.add(line([ax.c2p(k,float(np.sum(data[k]**2))) for k in range(n+1)],c,3))
   g.add(DashedLine(ax.c2p(0,1),ax.c2p(40,1),color=GOLD,stroke_width=1),tx('Euler',3.7,1.7,26,RED),tx('Symplectic Euler',2,-.85,25,GREEN,w=5),tx('E / E₀',-5.9,2.1,20,MUTED,w=1.4),tx('Time steps: 0 → 40',0,-2.25,23,MUTED),self.foot('모두 1차 정확도 · h = 0.15 < 2 · 심플렉틱 ≠ 에너지의 정확한 보존'))
  elif i==15:g.add(tx('Approximation',-4,1,29,BLUE,w=3.8),tx('Error',0,1,29,RED),tx('Structure',4,1,29,GREEN,w=3.8),eq(r'\sqrt2\qquad\sqrt3\qquad\varphi',0,-.9,65,GOLD))
  elif i==16:
   s=1.6;cx=-4.3;cy=.4;g.add(Square(side_length=s,color=BLUE).move_to(p(cx,cy)),Line(p(cx-s/2,cy-s/2),p(cx+s/2,cy+s/2),color=GOLD),eq(r'\sqrt2',cx,1.7,35,GOLD),tx('Side = 1',cx,-.95,21,MUTED))
   cx=0;g.add(Polygon(p(-1,-.4),p(1,-.4),p(0,math.sqrt(3)-.4),color=BLUE),Line(p(0,-.4),p(0,math.sqrt(3)-.4),color=GOLD),eq(r'\sqrt3',0,1.9,35,GOLD),tx('Side = 2',0,-.95,21,MUTED))
   verts=[p(4.3+1.1*math.cos(PI/2+j*TAU/5),.4+1.1*math.sin(PI/2+j*TAU/5)) for j in range(5)];g.add(Polygon(*verts,color=BLUE),Line(verts[0],verts[2],color=GOLD),eq(r'\varphi',4.3,1.9,35,GOLD),tx('Diagonal / Side',4.3,-.95,21,MUTED,w=3.5))
   if t>=266:
    for x,v in [(-4.3,'1.41421356…'),(0,'1.73205080…'),(4.3,'1.61803398…')]:g.add(tx(v,x,-2,25,BLUE,w=3.8))
  elif i==17:
   for x,r,s in [(-4.4,math.sqrt(2),r'\sqrt2'),(0,math.sqrt(3),r'\sqrt3'),(4.4,PHI,r'\varphi')]:
    g.add(Rectangle(width=r*1.55,height=1.55,color=BLUE,stroke_width=1.5).move_to(p(x,.4)),Line(p(x-r*1.55/2,1.175),p(x+r*1.55/2,1.175),color=GOLD,stroke_width=3),eq(s,x,1.85,39,GOLD),tx('Height = 1',x,-1,23,MUTED))
  elif i in (18,19,20):
   r={18:math.sqrt(2),19:math.sqrt(3),20:PHI}[i];n=1+int(f*9)
   if i==18 and t>=289:
    r=math.sqrt(2)+1;n=1+int(ramp(t,289,301)*8)
    g.add(partition_view(r,n,x=-1.5,y=.35,width=6.5,height=3.5),tx('회전·정규화한 나머지 직사각형',-1.5,2,22,GREEN,w=6.6))
   else:g.add(partition_view(r,n,x=-1.5,y=.35,width=6.5,height=3.5))
   if i==18:
    g.add(eq(r'1\mid2\mid2\mid2\mid\cdots',3.8,1.5,36,GOLD,w=4.4),eq(r'\frac1{\sqrt2-1}=\sqrt2+1',3.8,.1,34,w=4.4),tx('반복되는 비율',3.8,-1.1,23,GREEN,w=4),self.foot('첫 제거 이후에는 √2 + 1 비율에서 두 정사각형씩 제거'))
   elif i==19:g.add(eq(r'\sqrt3=[1;\overline{1,2}]',3.7,.6,36,GOLD,w=4.6),self.foot('최초 1 이후: 1, 2를 번갈아 제거'))
   else:g.add(eq(r'\varphi=1+\frac1\varphi',3.7,.6,43,GOLD,w=4.6),self.foot('정사각형을 하나 제거할 때마다 같은 비율'))
  elif i==21:
   specs=[(math.sqrt(2),r'\sqrt2=1+\cfrac1{2+\cfrac1{2+\ddots}}'),(math.sqrt(3),r'\sqrt3=1+\cfrac1{1+\cfrac1{2+\ddots}}'),(PHI,r'\varphi=1+\cfrac1{1+\cfrac1{1+\ddots}}')]
   for j,(r,s) in enumerate(specs):
    y=1.45-j*1.6;g.add(partition_view(r,5,x=-4,y=y,width=2.4,height=1.1),arrow((-2.5,y),(-1.3,y),GREEN),eq(s,2,y,32,w=7.2))
   g.add(self.foot('정사각형 제거 개수 → 연분수의 계수',GREEN))
  elif i==22:
   for j in range(3):g.add(Rectangle(width=2.5,height=2.5,color=BLUE,stroke_width=1.5,fill_color=BLUE,fill_opacity=.1).move_to(p(-3.7+j*2.5,.1)),eq('b',-3.7+j*2.5,.1,39,BLUE))
   g.add(Rectangle(width=1,height=2.5,color=GOLD,fill_color=GOLD,fill_opacity=.12).move_to(p(5.05,.1)),eq('r',5.05,.1,39,GOLD),eq(r'a=qb+r,\quad 0\leq r<b',0,1.95,38),eq(r'\frac ab=q+\frac rb=q+\frac1{b/r}',0,-2.05,43),self.foot('r > 0일 때 b/r가 다음 직사각형의 비율 · r = 0이면 분할 종료'))
  elif i==23:
   g.add(eq(r'ax^2+bx+c=0',0,1.95,41),eq(r'a,b,c\in\mathbb Q,\quad a\ne0,\quad x\notin\mathbb Q',0,1.15,27,MUTED))
   for j,(s,seq) in enumerate([(r'\sqrt2:\ x^2-2=0','2, 2, 2, 2, …'),(r'\sqrt3:\ x^2-3=0','1, 2, 1, 2, …'),(r'\varphi:\ x^2-x-1=0','1, 1, 1, 1, …'),(r'\sqrt7:\ x^2-7=0','1, 1, 1, 4, …')]):
    y=.35-j*.68;g.add(eq(s,-3.2,y,30,w=5.8),tx(seq,3.3,y,26,GOLD,w=5.8))
   g.add(self.foot('라그랑주 정리: 이차 무리수 ⇔ 단순 연분수의 궁극적 주기성'))
  elif i==24:
   g.add(eq(r'\varphi=1+\frac1\varphi',0,1.9,45,GOLD),box('xₙ',-4,.15,1.8,1.1,BLUE),box('1 + 1/x',0,.15,3.6,1.5,GOLD),box('xₙ₊₁',4,.15,1.8,1.1,GREEN),arrow((-3,.15),(-2,.15)),arrow((2,.15),(3,.15)),eq(r'1\to2\to\frac32\to\frac53\to\frac85\to\frac{13}8\to\cdots',0,-1.75,40),self.foot('正의 초기값 x₀ > 0'.replace('正의','양수인')))
  elif i in (25,26):
   if i==25:
    ax=Axes(x_range=[0,12,1],y_range=[.9,2.1,.2],x_length=8,y_length=3.3,tips=False,axis_config={'include_ticks':False,'stroke_color':MUTED}).move_to(p(-1.7,.2));g.add(ax)
    vals=[1.]
    for _ in range(12):vals.append(1+1/vals[-1])
    n=max(1,int(12*ramp(t,377,387)));g.add(DashedLine(ax.c2p(0,PHI),ax.c2p(12,PHI),color=GOLD),line([ax.c2p(k,vals[k]) for k in range(n+1)],BLUE))
    for k in range(n+1):g.add(Dot(ax.c2p(k,vals[k]),color=BLUE,radius=.05))
    g.add(eq(r'e_{n+1}=-\frac{e_n}{x_n\varphi}',4.1,1.3,34,w=3.8),eq(r'\left|\frac{e_{n+1}}{e_n}\right|\to0.382',4.1,-.2,31,GREEN,w=3.8),tx('점근적 오차 감소율',4.1,-1.5,20,MUTED,w=3.8),self.foot('양수 x₀ ≠ φ에서 양쪽을 번갈아 접근 · Iteration depth 0 → 12'))
   else:
    g.add(eq(r'\varphi:\ T(x)=1+\frac1x',-3.2,1.8,35,GOLD,w=5.8),eq(r'\sqrt2:\ T(x)=1+\frac1{x+1}',3.2,1.8,35,BLUE,w=5.8))
    ax=Axes(x_range=[0,10,2],y_range=[-8,0,2],x_length=9.5,y_length=2.8,tips=False,axis_config={'include_ticks':False,'stroke_color':MUTED}).move_to(p(0,-.3));g.add(ax)
    for target,c,extra in [(PHI,GOLD,0),(math.sqrt(2),BLUE,1)]:
     vals=[1.]
     for _ in range(10):vals.append(1+1/(vals[-1]+extra))
     g.add(line([ax.c2p(k,max(-8,math.log10(abs(v-target)))) for k,v in enumerate(vals)],c))
    g.add(tx('log₁₀ |error|',-5.3,-.2,18,MUTED,w=1.3),tx('0 → 10 iterations',0,-2.2,21,MUTED),self.foot('|T′(φ)| ≈ 0.382    /    |T′(√2)| ≈ 0.172 · 同じ回数'.replace(' · 同じ回数','')))
  elif i==27:
   g.add(tx('Decimal precision',-3.2,1.95,29,BLUE),tx('Iteration depth',3.2,1.95,29,GOLD))
   for j,(dec,rat) in enumerate(zip(['1.6','1.61','1.618','1.6180','1.61803'],['2',r'\frac32',r'\frac53',r'\frac85',r'\frac{13}8'])):
    y=1.1-j*.62;g.add(tx(f'{j+1}    {dec}',-3.2,y,27,BLUE,w=5),eq(f'{j+1}\\quad {rat}',3.2,y,31,GOLD,w=5))
   g.add(eq(r'10^{-n}',-3.2,-2.5,35,BLUE),eq(r'T^n(x_0)',3.2,-2.5,35,GOLD),self.foot('同じ回数は同じ精度・計算費用を意味しない'.replace('同じ回数は同じ精度・計算費用を意味しない','同じ'.replace('同じ','같은 횟수가 같은 정밀도나 계산 비용을 뜻하지는 않음'))))
  elif i==28:g.add(eq(r'x_{n+1}=1+\frac1{x_n}',-3.5,.6,43,BLUE,w=5),tx('?',0,.6,37,MUTED),blocks('ABAAB',3.4,.6,4.7,1),tx('Numerical approximation',-3.5,-1,24,BLUE,w=5.7),tx('Physical structure',3.4,-1,24,GOLD,w=5.7))
  elif i==29:g.add(blocks('A',-4,1.1,1,1),arrow((-3.3,1.1),(-1.7,1.1)),blocks('AB',.2,1.1,2.1,1),blocks('B',-4,-.6,1,1),arrow((-3.3,-.6),(-1.7,-.6)),blocks('A',-.35,-.6,1,1),eq(r'A\mapsto AB,\qquad B\mapsto A',0,-2.2,43,GOLD),self.foot('물질의 화학적 변화가 아닌 배열 설계용 기호 치환'))
  elif i==30:
   for n in range(min(6,1+int(f*6))):
    s=word(n);y=1.9-n*.76;g.add(tx(f'G{n}',-5.9,y,20,MUTED,w=.7),blocks(s,x=-5.2+len(s)*.32,y=y,width=len(s)*.64,h=.54),tx(f"{s.count('A')} : {s.count('B')}",5.3,y,24,GOLD,w=1.5))
   g.add(self.foot('1, 1, 2, 3, 5, 8, 13, …'))
  elif i==31:
   if t<456:
    g.add(eq(r'a_{n+1}=a_n+b_n,\qquad b_{n+1}=a_n',0,1.65,39),eq(r'r_n=\frac{a_n}{b_n}',-3.8,.2,41,BLUE,w=4))
    if t>=452:g.add(eq(r'r_{n+1}=\frac{a_n+b_n}{a_n}=1+\frac{b_n}{a_n}',1.5,.2,39,w=8))
    if t>=454:g.add(eq(r'\boxed{r_{n+1}=1+\frac1{r_n}}',0,-1.8,48,GOLD))
   else:
    g.add(tx('Approximating a number',-3.4,1.65,25,BLUE,w=5.8),tx('Generating a structure',3.4,1.65,25,GOLD,w=5.8),eq(r'x_{n+1}=1+\frac1{x_n}',-3.4,.15,44,BLUE,w=5.8),eq(r'r_{n+1}=1+\frac1{r_n}',3.4,.15,44,GOLD,w=5.8),eq('=',0,.15,42),tx('Same mathematical structure',0,-1.75,34,GREEN,w=12),self.foot('同一の反復関数'.replace('同一の反復関数','같은 반복 함수가 수의 근사와 구조의 생성에 나타남')))
  elif i==32:
   g.add(tx('Periodic arrangement',-4,1.95,23,MUTED,w=4),blocks('AB'*13,0,1.15,12,.65,False),tx('Fibonacci quasiperiodic arrangement',-2.8,.1,23,MUTED,w=7),blocks(word(7)[:26],0,-.75,12,.65,False),DashedVMobject(Rectangle(width=5,height=1.05,color=MUTED).move_to(p(0,-.75))),tx('Infinite structure → Finite model',0,-2.15,28,GREEN),self.foot('무한 피보나치 구조의 비주기성 · 화면에는 유한한 부분만 표시'))
  elif i==33:
   g.add(eq(r'\frac{13}8=1.625',0,1.95,41),tx('Count-based arrangement',-3.9,1.05,23,MUTED,w=5),blocks('A'*13+'B'*8,0,.3,12,.8,False),tx('Fibonacci generation rule',-3.8,-.65,23,MUTED,w=5),blocks(word(6),0,-1.45,12,.8,False),self.foot('Same ratio / Different structure · 두 배열 모두 A 13개, B 8개',GREEN))
  elif i==34:
   for j in range(3):g.add(blocks(word(4),x=-4.1+j*4.1,y=.35,width=3.8,h=1.4,letters=False),DashedVMobject(Rectangle(width=3.95,height=1.9,color=GOLD).move_to(p(-4.1+j*4.1,.35))))
   g.add(tx('Periodic repetition of a finite Fibonacci block',0,-1.5,29,MUTED,w=12),self.foot('원래의 무한 구조와 구분 · 인공적인 주기·경계 효과가 생길 수 있음'))
  elif i==35:
   g.add(blocks(word(5),0,.35,8.5,3.2,True),line([p(x,.35+.35*math.sin(7*x-t*2)) for x in np.linspace(-6,6,250)],GREEN,3),arrow((-6,-1.9),(-4.4,-1.9),GREEN),arrow((4.4,-1.9),(6,-1.9),GREEN),eq(r'\mathbf u_{j+1}=M_j\mathbf u_j',0,2.1,36),eq(r'\mathbf u_{out}=M_N\cdots M_2M_1\mathbf u_{in}',0,-2.35,35),self.foot('nA ≠ nB · 파형은 진행 방향을 설명하는 개념도이며 실제 전기장 분포가 아님'))
  elif i==36:
   for n,y in [(2,1.6),(3,.2),(4,-1.4)]:g.add(tx(f'S{n}',-5.8,y,25,MUTED,w=.8),blocks(word(n),x=-4.7+len(word(n))*.55,y=y,width=len(word(n))*1.1,h=.75))
   g.add(eq(r'S_n=S_{n-1}S_{n-2}',0,-2.65,38,GREEN),Line(p(-4.7,-2),p(.8,-2),color=GREEN),Line(p(.8,-2),p(4.1,-2),color=PURPLE))
  elif i==37:
   if t<532:
    g.add(eq(r'S_n=S_{n-1}S_{n-2}',-3.4,1.95,34,w=5.7),eq(r'\boxed{M_n=M_{n-2}M_{n-1}}',3.4,1.95,34,GREEN,w=5.7),blocks(word(4),0,.6,11,.65),box('M₂',-2.3,-1.1,3.7,1.1,GREEN),box('M₃',2.3,-1.1,3.7,1.1,PURPLE),eq(r'\times',0,-1.1,38),eq(r'M_4=M_2M_3',0,-2.35,37),self.foot('左から右へ進む状態ベクトル'.replace('左から右へ進む状態ベクトル','光は左から右へ'.replace('光は左から右へ','빛은 왼쪽에서 오른쪽으로 · 상태 벡터에 행렬을 왼쪽에서 곱하는 관례'))))
   elif t<537:
    n=4+int(6*ramp(t,532,536.5));N=len(word(n));g.add(tx(f'Generation depth  {n}',0,1.8,30,GOLD),tx(f'{N} layers',0,.95,27,BLUE))
    for y,c,k,name in [(-.1,BLUE,N-1,'Direct'),(-1.3,GREEN,n,'Recursive')]:
     width=10*k/143;g.add(tx(name,-5.4,y,22,c,w=2),Rectangle(width=max(width,.02),height=.42,stroke_width=0,fill_color=c,fill_opacity=1).move_to(p(-4.1+width/2,y)),tx(str(k),5.8,y,25,c,w=1))
    g.add(eq(r'O(N)\quad\longrightarrow\quad O(\log N)',0,-2.25,40,GREEN),self.foot('두 종류의 균일한 층 · 세대별 전체 전달행렬 저장·재사용 · 곱셈 횟수 비교'))
   else:
    for x,name,s,c in [(-4.3,'Number',r'r_{n+1}=1+\frac1{r_n}',BLUE),(0,'Structure',r'S_n=S_{n-1}S_{n-2}',GOLD),(4.3,'Computation',r'M_n=M_{n-2}M_{n-1}',GREEN)]:g.add(tx(name,x,1.6,25,c,w=3.9),eq(s,x,.25,31,c,w=3.9))
    g.add(tx('Structure-aware computation',0,-1.6,34,GREEN),self.foot('전체 전달행렬 계산에 한정 · 모든 층의 내부장을 구하는 비용과는 구분'))
  elif i==38:
   g.add(circle(-3.6,.65,1.4),Line(p(-3.6,.65),p(-2.2,.65),color=GOLD),eq(r'C=2\pi r',-3.6,-1.35,39),eq(r'|\widetilde\pi-\pi|',-3.6,-2.3,34,BLUE),blocks(word(5),3.2,.65,5.5,2.8,False),eq(r'S_n=S_{n-1}S_{n-2}',3.2,-1.35,35,w=5.8),tx('구조와 계산의 깊이 n',3.2,-2.3,25,GOLD,w=5.8),self.foot('문제에 따라 필요한 정보와 근사의 기준이 달라짐'))
  elif i==39:
   for j,n in enumerate(range(3,7)):
    s=word(n);y=1.7-j*1.05;g.add(tx(f'G{n}',-6,y,21,MUTED,w=.6),eq(f"\\frac{{{s.count('A')}}}{{{s.count('B')}}}",-4.95,y,29,GOLD,w=.8),blocks(s,x=.8,y=y,width=10,h=.65,letters=False))
   g.add(self.foot('Approximation  /  Model size  /  Computation'))
  elif i==40:
   for row in range(3):
    for col in range(4):g.add(box(f'{((row*4+col)*.173+.18)%1:.2f}',-5+col*.85,1.1-row*.85,.76,.76,BLUE))
   g.add(partition_view(PHI,5,x=3.5,y=.25,width=4.3,height=2.65),tx('AI Computing',-3.7,2,25,BLUE,w=5),tx('Mathematical Structure',3.5,2,25,GOLD,w=5.8),tx('데이터와 연산의 특성',-3.7,-1.6,23,MUTED,w=5),tx('수에 내재된 구조와 연산',3.5,-1.6,23,MUTED,w=5.8),tx('Problem-aware representation',0,-2.7,31,GREEN))
  elif i==41:g.add(tx('1.6180339887498948482…',0,1.9,36,BLUE,w=11),partition_view(PHI,6,x=0,y=-.05,width=4.5,height=2.45),tx('Beyond numerical precision',0,-2,32,INK),tx('A representation that explains the problem.',0,-2.9,24,MUTED,w=12))
  return g
