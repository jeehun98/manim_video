"""The exponential map, a conditional contradiction, and exact construction."""
import importlib.util,json,textwrap
from pathlib import Path
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('transcendental_shared',R.parent/'chapter_01'/'visuals.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
tx,eq,box,slots,axes=shared.tx,shared.eq,shared.box,shared.slots,shared.axes
BG,INK,MUTED=shared.BG,shared.INK,shared.MUTED
MINT,BLUE,GOLD,PURPLE,ORANGE=shared.MINT,shared.BLUE,shared.GOLD,shared.PURPLE,shared.ORANGE
PINK='#DF91BD'
T=json.loads((R/'timing.json').read_text(encoding='utf-8'))
config.tex_dir='media/transcendental_numbers_chapter_04_170s/tex'
def exp_graph(value=1):
 a=axes(0,.3,10.5,3.8,(-.4,2.15,1),(-.3,8.8,2));g=a.plot(lambda x:np.exp(x),x_range=[-.4,2.15],color=BLUE)
 p=a.c2p(value,np.exp(value))
 return VGroup(a,g,Dot(p,color=ORANGE),DashedLine(a.c2p(value,0),p,color=GOLD),DashedLine(a.c2p(0,np.exp(value)),p,color=GOLD),eq('y=e^x',4.6,2.4,37,BLUE),eq('1' if value==1 else '2',a.c2p(value,0)[0],a.c2p(value,0)[1]-.4,29,GOLD))
def operator_flow(symbol,output,y=.8):
 return VGroup(eq(symbol,-4.8,y,55,MINT,w=3),Arrow([-3.2,y,0],[-1.4,y,0],color=MUTED,buff=.1),box(0,y,2.4,1.1,BLUE),eq(r'e^z',0,y,48,BLUE),Arrow([1.4,y,0],[3.2,y,0],color=MUTED,buff=.1),eq(output,4.8,y,55,ORANGE,w=3))
def circle_frame(x=0,y=.45,r=1.65):
 return VGroup(Circle(radius=r,color=MUTED,stroke_width=1.5).move_to([x,y,0]),Line([x-r-.4,y,0],[x+r+.4,y,0],color=MUTED,stroke_width=1),Line([x,y-r-.3,0],[x,y+r+.3,0],color=MUTED,stroke_width=1),eq('1',x+r+.28,y-.25,27),eq('-1',x-r-.35,y-.25,27),eq('i',x+.2,y+r+.25,27),eq('-i',x+.28,y-r-.2,24),tx('Re',x+r+.32,y+.25,18,MUTED,w=.6),tx('Im',x-.3,y+r+.25,18,MUTED,w=.6))
def pointer(theta,x=0,y=.45,r=1.65):
 center=np.array([x,y,0]);end=center+r*np.array([np.cos(theta),np.sin(theta),0]);projection=np.array([end[0],y,0])
 return VGroup(Line(center,end,color=PURPLE,stroke_width=3),Dot(end,color=MINT),Line(center,projection,color=BLUE,stroke_width=3),Line(projection,end,color=MINT,stroke_width=3),Arc(radius=.42,start_angle=0,angle=max(float(theta),1e-5),color=PURPLE,stroke_width=2).shift(center))
def area_pair(unknown=False,side=None):
 r=1.35;scale=r;s=np.sqrt(np.pi) if side is None else side
 c=Circle(radius=r,color=BLUE,fill_color=BLUE,fill_opacity=.04).move_to([-3.6,.75,0]);square=Square(side_length=s*scale,color=GOLD if unknown else ORANGE,fill_color=ORANGE,fill_opacity=.04).move_to([3.6,.75,0])
 if unknown:square=DashedVMobject(square,num_dashes=30)
 g=VGroup(c,Line([-3.6,.75,0],[-2.25,.75,0],color=MUTED),eq('1',-2.95,1.05,27,MUTED),square,eq(r'\approx' if side is not None else '=',0,.75,55),eq(r'A=\pi',-3.6,-1.2,38,BLUE),eq(r's\;?' if unknown else r's=\sqrt\pi' if side is None else f's={side}',3.6,2.45,38,GOLD if unknown else ORANGE))
 g.add(eq(r'A=s^2\;?' if unknown else r'A=s^2=\pi' if side is None else rf'A=s^2={side**2:.6f}',3.6,-1.2,34,ORANGE,w=6))
 return g
def addition():
 g=VGroup()
 for y,length,col,s in [(1.7,2.4,MINT,'a'),(.55,1.6,BLUE,'b')]:g.add(Line([-5.5,y,0],[-5.5+length,y,0],color=col,stroke_width=5),eq(s,-5.5+length/2,y+.35,31,col))
 g.add(Line([-5.5,-.7,0],[-3.1,-.7,0],color=MINT,stroke_width=5),Line([-3.1,-.7,0],[-1.5,-.7,0],color=BLUE,stroke_width=5),eq('a+b',-3.5,-1.25,37),eq(r'a,b\longmapsto a+b,\ a-b',3.3,1,42,w=6),tx('단위 길이에서 사칙연산',3.3,-.6,26,MUTED,w=6))
 return g
def multiplication():
 o=np.array([-4.8,-.9,0]);u=1.3;a=2;b=1.1
 p=o+[u,0,0];pa=o+[a*u,0,0];pb=o+[0,b*u,0];pab=o+[0,a*b*u,0]
 return VGroup(Line(o,o+[3.5,0,0],color=MUTED),Line(o,o+[0,3.2,0],color=MUTED),Line(p,pb,color=BLUE,stroke_width=3),Line(pa,pab,color=MINT,stroke_width=3),*(Dot(v,color=MINT) for v in [o,p,pa,pb,pab]),eq('1',p[0],-1.35,27),eq('a',pa[0],-1.35,30,MINT),eq('b',pb[0]-.4,pb[1],30,BLUE),eq('ab',pab[0]-.5,pab[1],30,MINT),tx('Similar Triangles',2.8,2,28,MUTED,w=6),eq(r'\frac{ab}{a}=\frac b1',2.8,.5,47,w=6),eq(r'a,b\mapsto ab,\ \frac ab\quad(a,b>0)',2.8,-1.1,35,w=6))
def square_root():
 a=np.array([-5.4,-.6,0]);b=a+[1.25,0,0];c=a+[3.75,0,0];h=1.25*np.sqrt(2);p=b+[0,h,0];center=(a+c)/2
 return VGroup(Arc(radius=1.875,start_angle=0,angle=PI,color=BLUE).shift(center),Line(a,b,color=GOLD,stroke_width=4),Line(b,c,color=MINT,stroke_width=4),DashedLine(a,p,color=MUTED),DashedLine(p,c,color=MUTED),Line(b,p,color=PURPLE,stroke_width=4),*(Dot(v,color=MUTED) for v in [a,b,c,p]),eq('1',(a[0]+b[0])/2,-1.15,29,GOLD),eq('2',(b[0]+c[0])/2,-1.15,29,MINT),eq(r'\sqrt2',p[0]+.5,.2,35,PURPLE),eq(r'h^2=1\cdot2',3,1.65,44,w=6),eq(r'h=\sqrt2',3,.2,48,PURPLE,w=6),tx('반원 위 직각삼각형의 높이',3,-1.2,24,MUTED,w=6))
def power_pair():
 g=VGroup()
 for x,s in [(-3.6,r'(\sqrt2)'),(3.6,r'\pi')]:
  g.add(slots(s,n=3,y=.6,width=6).shift(RIGHT*x),slots(s,n=3,y=-.5,width=6,start=3).shift(RIGHT*x))
 return g
def shots(i):
 if i==1:
  yield 0,dict(series=eq(r'L=\sum_{n=1}^{\infty}10^{-n!}',y=2.1,size=53,color=MINT),bound=eq(r'0<L-L_n<\frac2{q_n^{n+1}}',y=.15,size=49,color=MINT),conclusion=eq(r'L\notin\overline{\mathbb Q}',y=-1.7,size=50,color=ORANGE))
  yield 6,dict(left=eq(r'\left|L-\frac pq\right|',-3.6,1.5,58,MINT,w=6),right=eq(r'f(z)=e^z',3.6,1.5,61,BLUE,w=6),arrow=Arrow([-1,1.5,0],[1,1.5,0],color=MUTED,buff=.1),meaning=tx('수치적 근사에서 함수의 성질로',y=-.6,size=32),note=tx('Another Way to Prove Transcendence',y=-2,size=27,color=MUTED))
 if i==2:
  yield 12,dict(graph=exp_graph(1),formula=eq(r'f(x)=e^x',y=-2.2,size=44,color=BLUE))
  yield 16,dict(graph=exp_graph(1),formula=eq(r'1\longmapsto e^1=e\approx2.71828',y=-2.2,size=40,color=ORANGE))
  yield 19,dict(graph=exp_graph(2),formula=eq(r'2\longmapsto e^2\approx7.38906',y=-2.2,size=40,color=ORANGE))
  yield 22,dict(flow=operator_flow('z','e^z'),left=tx('Input',-4.8,2.3,26,MINT),middle=tx('Exponential Function',0,-.3,24,BLUE,w=4),right=tx('Output',4.8,2.3,26,ORANGE),question=tx('입력한 수의 대수적 성질은 어떻게 바뀔까?',y=-2,size=30))
 if i==3:
  yield 27,dict(flow=operator_flow(r'\alpha',r'e^\alpha'),condition=eq(r'\alpha\in\overline{\mathbb Q},\quad\alpha\ne0',y=2.6,size=41,color=MINT),conclusion=eq(r'e^\alpha\notin\overline{\mathbb Q}',y=-1.0,size=51,color=ORANGE),exception=eq(r'\alpha=0:\ e^0=1\quad\text{(exception)}',y=-2.25,size=31,color=MUTED))
  yield 32,dict(theorem=tx('Hermite–Lindemann Theorem',y=2.6,size=34),statement=eq(r'\alpha\in\overline{\mathbb Q}\setminus\{0\}\quad\Longrightarrow\quad e^\alpha\notin\overline{\mathbb Q}',y=.7,size=49),note=tx('알려진 정리로 사용 · 정리 자체의 증명은 생략',y=-1.8,size=26,color=MUTED))
  g=VGroup()
  for y,a,f,out in [(2.3,'1','x-1=0','e'),(.6,'2','x-2=0','e^2'),(-1.1,r'\sqrt2','x^2-2=0',r'e^{\sqrt2}')]:
   g.add(eq(a,-4.9,y,43,MINT),eq(f,-4.9,y-.55,28,MUTED,w=3),Arrow([-2.9,y,0],[-1.2,y,0],color=MUTED),eq(r'e^z',0,y,42,BLUE),Arrow([1.2,y,0],[2.9,y,0],color=MUTED),eq(out,4.9,y,47,ORANGE),tx('Transcendental',4.9,y-.55,20,ORANGE,w=3))
  yield 34,dict(examples=g)
  yield 42,dict(input=eq(r'z=x+iy\in\mathbb C',y=2.5,size=49,color=PURPLE),split=eq(r'e^{x+iy}=e^x\,e^{iy}',y=.65,size=60,color=BLUE),condition=eq(r'\alpha\in\overline{\mathbb Q}\setminus\{0\}\ \Longrightarrow\ e^\alpha\notin\overline{\mathbb Q}',y=-1.3,size=39),note=tx('정리는 복소수 범위에서도 성립한다',y=-2.35,size=26,color=MUTED))
 if i==4:
  yield 46,dict(formula=eq(r'e^{x+iy}=\underbrace{e^x}_{\mathrm{Scaling}}\ \underbrace{e^{iy}}_{\mathrm{Rotation}}',y=2.5,size=45),left=VGroup(Circle(radius=.8,color=MUTED).move_to([-3.6,.25,0]),DashedVMobject(Circle(radius=1.3,color=BLUE).move_to([-3.6,.25,0])),Line([-3.6,.25,0],[-2.3,.25,0],color=BLUE,stroke_width=3)),right=VGroup(Circle(radius=1.3,color=MUTED).move_to([3.6,.25,0]),pointer(PI/3,3.6,.25,1.3)),lc=tx('크기의 변화',-3.6,-1.6,27,BLUE),rc=tx('방향의 변화',3.6,-1.6,27,PURPLE))
  yield 50,dict(circle=VGroup(circle_frame(),pointer(0)),formula=eq(r'e^{i\theta}=\cos\theta+i\sin\theta',y=2.95,size=42),note=tx('θ∈ℝ · 각도는 라디안',y=-2.3,size=24,color=MUTED))
  yield 61,dict(circle='keep',formula=eq(r'e^0=1,\qquad e^{i\pi/2}=i',y=2.95,size=42,color=MINT),note=tx('0에서 π까지 반 바퀴 회전',y=-2.3,size=27,color=PURPLE))
  yield 65,dict(circle='keep',formula=eq(r'e^{i\pi/2}=i,\qquad e^{i\pi}=-1',y=2.95,size=42,color=PURPLE),note='keep')
  yield 69,dict(circle='keep',formula=eq(r'\boxed{e^{i\pi}=-1}',y=2.95,size=48,color=MINT),note=tx('θ=π · 단위원의 왼쪽 끝에 도달',y=-2.3,size=26,color=MUTED))
 if i==5:
  yield 73,dict(assumption=eq(r'\pi\in\overline{\mathbb Q}\;?',y=2.2,size=68,color=GOLD),meaning=tx('증명을 위한 임시 가정',y=.2,size=34,color=GOLD),known=eq(r'e^{i\pi}=-1',y=-1.65,size=50,color=MINT))
  yield 76,dict(assumption=eq(r'\pi\in\overline{\mathbb Q}\quad\text{(assumed)}',y=2.7,size=38,color=GOLD),imaginary=eq(r'i^2=-1\quad\Longrightarrow\quad i^2+1=0',y=.9,size=51,color=PURPLE),conclusion=eq(r'i\in\overline{\mathbb Q}',y=-1.2,size=59,color=MINT))
  yield 80,dict(product=eq(r'i\times\pi=i\pi',y=2.2,size=65),closure=eq(r'a,b\in\overline{\mathbb Q}\quad\Longrightarrow\quad ab\in\overline{\mathbb Q}',y=.3,size=43,color=MINT),conclusion=eq(r'i\pi\in\overline{\mathbb Q}\setminus\{0\}',y=-1.35,size=48,color=GOLD),note=tx('π의 대수성은 임시 가정 · iπ≠0',y=-2.35,size=24,color=MUTED))
  yield 88,dict(flow=operator_flow(r'i\pi',r'e^{i\pi}'),theorem=tx('Hermite–Lindemann Theorem',y=2.6,size=32),input=eq(r'i\pi\in\overline{\mathbb Q}\setminus\{0\}\quad\text{(assumed)}',y=-.85,size=36,color=GOLD),output=eq(r'e^{i\pi}\notin\overline{\mathbb Q}',y=-2.2,size=46,color=ORANGE))
  yield 94,dict(lefttitle=tx('Hermite–Lindemann',-3.6,2.6,28,ORANGE,w=6),righttitle=tx('Euler’s Identity',3.6,2.6,28,MINT,w=6),left=eq(r'e^{i\pi}\notin\overline{\mathbb Q}',-3.6,.9,48,ORANGE,w=6.5),right=eq(r'e^{i\pi}=-1\in\overline{\mathbb Q}',3.6,.9,46,MINT,w=6.5),root=eq(r'(-1)+1=0\quad\text{(root of }x+1\text{)}',y=-1.2,size=34),meaning=tx('두 결론이 가리키는 것은 동일한 하나의 수',y=-2.25,size=27))
  yield 99,dict(left=eq(r'-1\in\overline{\mathbb Q}',-3.6,1.3,59,MINT,w=6),right=eq(r'-1\notin\overline{\mathbb Q}',3.6,1.3,59,ORANGE,w=6),cross=tx('×',0,1.3,72,'#E87575',w=1),contradiction=tx('Contradiction',y=-.6,size=40,color=ORANGE),assumption=eq(r'\pi\in\overline{\mathbb Q}\quad\text{cannot hold}',y=-2,size=35,color=GOLD))
  yield 103,dict(chain=eq(r'\pi\in\overline{\mathbb Q}\ \Longrightarrow\ i\pi\in\overline{\mathbb Q}\setminus\{0\}\ \Longrightarrow\ -1\notin\overline{\mathbb Q}',y=2.4,size=37),contradiction=eq(r'-1\in\overline{\mathbb Q}\quad\bot',y=.7,size=45,color=MINT),result=eq(r'\boxed{\pi\notin\overline{\mathbb Q}}',y=-1.4,size=70,color=ORANGE))
 if i==6:
  c=Circle(radius=1.4,color=BLUE,fill_color=BLUE,fill_opacity=.05).move_to([0,.8,0])
  yield 108,dict(circle=VGroup(c,Line([0,.8,0],[1.4,.8,0],color=MUTED),eq('1',.7,1.15,28,MUTED)),area=eq(r'A=\pi r^2=\pi',y=-1.2,size=46,color=BLUE),name=tx('Squaring the Circle',y=-2.25,size=30))
  yield 114,dict(shapes=area_pair(unknown=True),note=tx('눈금 없는 자와 컴퍼스 · 단위 길이에서 유한 번의 정확한 작도',y=-2.35,size=23,color=MUTED))
  yield 121,dict(shapes=area_pair(),equation=eq(r's^2=\pi\quad\Longrightarrow\quad s=\sqrt\pi',y=-2.2,size=40,color=ORANGE))
 if i==7:
  yield 126,dict(geometry=addition(),note=tx('주어진 단위 길이 1에서 출발한다',y=-2.35,size=25,color=MUTED))
  yield 129,dict(geometry=multiplication(),note=tx('평행선과 닮음비로 곱셈·나눗셈 구성',y=-2.35,size=25,color=MUTED))
  yield 132,dict(geometry=square_root(),conclusion=eq(r'\mathbb Q\subset K_{\mathrm{constructible}}\subset\overline{\mathbb Q}\cap\mathbb R',y=-2.25,size=37,color=MINT))
 if i==8:
  yield 136,dict(assumption=eq(r'\sqrt\pi\in\overline{\mathbb Q}\;?',y=2.4,size=57,color=GOLD),squared=eq(r'(\sqrt\pi)^2=\pi\in\overline{\mathbb Q}',y=.7,size=51),contradiction=eq(r'\pi\notin\overline{\mathbb Q}\quad\Longrightarrow\quad\sqrt\pi\notin\overline{\mathbb Q}',y=-1.1,size=49,color=ORANGE),note=tx('작도 가능한 수는 모두 대수적 · 그 역은 성립하지 않는다',y=-2.35,size=24,color=MUTED))
  yield 142,dict(subset=eq(r'K_{\mathrm{constructible}}\subset\overline{\mathbb Q}\cap\mathbb R',y=2.5,size=45,color=MINT),outside=eq(r'\sqrt\pi\notin\overline{\mathbb Q}',y=.8,size=62,color=ORANGE),consequence=eq(r'\therefore\ \sqrt\pi\notin K_{\mathrm{constructible}}',y=-.9,size=47,color=ORANGE),scope=tx('같은 넓이의 정사각형은 존재 · 유한 번의 정확한 자·컴퍼스 작도가 불가능',y=-2.35,size=23,color=MUTED))
  yield 148,dict(shapes=area_pair(),label=tx('Exact Construction Is Impossible',y=-2.3,size=30,color=ORANGE))
  yield 152,dict(shapes=area_pair(side=1.772),error=eq(r's=1.772\in\mathbb Q,\quad|s^2-\pi|\approx0.001609>0',y=-2.2,size=32,color=GOLD))
 if i==9:
  yield 157,dict(rationals=eq(r'\mathbb Q\quad(+,-,\times,\div)',y=2.6,size=46),left=eq(r'\sqrt2',-3.6,.9,66,MINT,w=6),right=eq(r'\pi',3.6,.9,66,ORANGE,w=6),leftfield=eq(r'\mathbb Q(\sqrt2)',-3.6,-.7,58,MINT,w=6),rightfield=eq(r'\mathbb Q(\pi)',3.6,-.7,58,ORANGE,w=6),question=tx('하나의 수를 추가하면 어떤 연산 체계가 만들어질까?',y=-2.2,size=28))
  yield 164,dict(left=eq(r'\mathbb Q(\sqrt2)',-3.6,2.5,48,MINT,w=6),right=eq(r'\mathbb Q(\pi)',3.6,2.5,48,ORANGE,w=6),powers=power_pair(),question=tx('What Changes When We Add a Number?',y=-2,size=29))

class Film(Scene):
 index=1
 def construct(self):
  s=T['scenes'][self.index-1];self.body={};self.caption=VGroup();audits=[];self.theta=ValueTracker(0)
  self.add(tx('초월수  /  04  EXPONENTIAL & GEOMETRY',-3.4,4.06,18,MUTED,w=8.0),tx(s['title'],3.9,4.06,21,INK,w=6.6),Line([-7.4,3.65,0],[7.4,3.65,0],color='#304153',stroke_width=1),box(0,-3.46,14.8,1.35,'#283646'))
  changes=dict(shots(self.index));captions={r['start']:r['text'] for r in T['lines'] if s['start']<=r['start']<s['end']};events=sorted(changes.keys()|captions.keys()|{s['end']})
  for t,end in zip(events,events[1:]):
   if t in captions:
    self.remove(self.caption);rows=textwrap.wrap(captions[t],width=56,break_long_words=False,break_on_hyphens=False)
    self.caption=VGroup(*(tx(line,size=23,w=13.8) for line in rows)).arrange(DOWN,buff=.11).move_to([0,-3.46,0]).set_z_index(30)
    assert self.caption.height<=1.20,(t,self.caption.height)
    self.add(self.caption)
   if self.index==4 and t==61:self.theta.set_value(0)
   if self.index==4 and t==69:
    self.theta.set_value(PI);self.body['circle'].update(0);self.body['circle'].clear_updaters()
   anim=[]
   if t in changes:
    target=changes[t]
    if self.index==4 and t==50:target['circle']=VGroup(circle_frame(),always_redraw(lambda:pointer(self.theta.get_value())))
    for key,old in list(self.body.items()):
     if key not in target:anim.append(FadeOut(old));self.body.pop(key)
    for key,new in target.items():
     if isinstance(new,str):continue
     bounds=[float(new.get_left()[0]),float(new.get_right()[0]),float(new.get_bottom()[1]),float(new.get_top()[1])]
     assert bounds[0]>=-7.5 and bounds[1]<=7.5 and bounds[2]>=-2.65 and bounds[3]<=3.48,(self.index,t,key,bounds)
     audits.append(dict(time=t,key=key,bounds=bounds))
     old=self.body.get(key)
     if old is None:anim.append(FadeIn(new,shift=UP*.06))
     elif isinstance(old,MathTex) and isinstance(new,MathTex):anim.append(TransformMatchingTex(old,new))
     else:anim.append(ReplacementTransform(old,new))
     self.body[key]=new
   if anim:self.play(*anim,run_time=.8)
   remainder=end-t-(.8 if anim else 0)
   if self.index==4 and t in [50,61,65]:
    target_angle={50:TAU,61:PI/2,65:PI}[t]
    self.play(self.theta.animate.set_value(target_angle),run_time=remainder,rate_func=linear)
   else:self.wait(remainder+1e-7)
  assert abs(self.time-(s['end']-s['start']))<.04,(self.index,self.time)
  (R/'scenes'/f'{self.index:02d}'/'layout_audit.json').write_text(json.dumps(audits,indent=2),encoding='utf-8')
