"""Grokking 6–7: computed modular Fourier example and explicitly schematic training."""
import importlib.util,json,os,textwrap
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('grokking_part2',HERE.parent/'part_02/scene.py')
prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
txt,math,card=prev.txt,prev.math,prev.card
BLUE,GREEN,GOLD,PURPLE,RED,DIM,INK,BG=prev.BLUE,prev.GREEN,prev.GOLD,prev.PURPLE,prev.RED,prev.DIM,prev.INK,prev.BG
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'));COLS=[BLUE,PURPLE,GOLD];KS=[1,2,3]
P=12
def fourier_vector(n,k=1,p=P):return np.array([np.cos(TAU*k*n/p),np.sin(TAU*k*n/p)])
def compose_vectors(a,b,k,p=P):
 x,y=fourier_vector(a,k,p);u,v=fourier_vector(b,k,p);return np.array([x*u-y*v,y*u+x*v])
def candidate_score(a,b,c,k,p=P):return float(compose_vectors(a,b,k,p)@fourier_vector(c,k,p))
def compute_logits(a=8,b=7,frequencies=KS,weights=(1,1,1),p=P):return np.array([sum(w*candidate_score(a,b,c,k,p) for k,w in zip(frequencies,weights)) for c in range(p)])
def score(c,k):return np.cos(TAU*k*(15-np.asarray(c))/12)
def ray(n,k,x,y,r=1.25,color=BLUE):
 q=np.r_[fourier_vector(n,k),0];o=np.array([x,y,0]);return Arrow(o,o+r*q,buff=0,color=color,stroke_width=3)
def circle_k(k,x,y,r=1.25,collisions=False):
 g=VGroup(Circle(radius=r,color=DIM,stroke_width=1.2).move_to([x,y,0]),Line([x-r-.15,y,0],[x+r+.15,y,0],color=DIM,stroke_opacity=.35),Line([x,y-r-.15,0],[x,y+r+.15,0],color=DIM,stroke_opacity=.35))
 groups={}
 for n in range(12):groups.setdefault((k*n)%12,[]).append(n)
 for residue,ns in groups.items():
  v=np.r_[fourier_vector(residue),0];g.add(Dot(np.array([x,y,0])+r*v,radius=.045,color=COLS[k-1]))
  if collisions:g.add(txt(','.join(map(str,ns)),x+(r+.28)*v[0],y+(r+.28)*v[1],16,DIM))
 return g
def multi(n=6,y=.3,r=1.3,collisions=False):
 return VGroup(*[VGroup(circle_k(k,x,y,r,collisions),ray(n,k,x,y,r,col),math('k='+str(k),x,y+r+.65,28,col)) for k,x,col in zip(KS,[-4.7,0,4.7],COLS)])
def comparison(c=9):
 g=VGroup();handles=[]
 for k,x,col in zip(KS,[-4.7,0,4.7],COLS):
  ctr=np.array([x,.45,0]);r=1.3;v=ctr+r*np.r_[fourier_vector(c,k),0]
  line=DashedLine(ctr,v,color=DIM,stroke_width=2);dot=Dot(v,radius=.075,color=DIM,fill_color=BG,fill_opacity=1,stroke_width=2)
  group=VGroup(circle_k(k,x,.45,r),ray(15,k,x,.45,r,GREEN),line,dot,math('k='+str(k),x,2.5,28,col));g.add(group);handles.append((line,dot,ctr,r,k))
 return g,handles
def candidate_update(handles,c):
 for line,dot,ctr,r,k in handles:
  v=ctr+r*np.r_[fourier_vector(c,k),0];line.put_start_and_end_on(ctr,v);dot.move_to(v)
def wave(k,x,y,w=10,amp=.4,f=np.cos,dashed=False):
 pts=[[x-w/2+w*n/12,y+amp*f(TAU*k*n/12),0] for n in np.linspace(0,12,220)]
 path=VMobject(color=COLS[k-1],stroke_width=2,stroke_opacity=.55).set_points_as_corners(pts)
 if dashed:path=DashedVMobject(path,num_dashes=35)
 samples=VGroup(*[Dot([x-w/2+w*n/12,y+amp*f(TAU*k*n/12),0],radius=.035,color=COLS[k-1]) for n in range(13)])
 return VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=DIM,stroke_opacity=.25),path,samples)
def score_waves(include_sum=True):
 g=VGroup();ys=[2.15,1.05,-.05];x0=-5.7;w=11.4
 for k,y,col in zip(KS,ys,COLS):
  pts=[[x0+w*c/11,y+.36*score(c,k),0] for c in np.linspace(0,11,220)]
  g.add(VGroup(Line([x0,y,0],[x0+w,y,0],color=DIM,stroke_opacity=.3),VMobject(color=col,stroke_width=2.1,stroke_opacity=.65).set_points_as_corners(pts),*[Dot([x0+w*c/11,y+.36*score(c,k),0],radius=.042 if c==3 else .025,color=GREEN if c==3 else col) for c in range(12)],math('k='+str(k),-6.65,y,23,col)))
 if include_sum:
  y=-1.65;pts=[[x0+w*c/11,y+.35*sum(score(c,k) for k in KS),0] for c in np.linspace(0,11,220)]
  g.add(VGroup(Line([x0,y,0],[x0+w,y,0],color=DIM,stroke_opacity=.3),VMobject(color=GREEN,stroke_width=2.6).set_points_as_corners(pts),*[Dot([x0+w*c/11,y+.35*sum(score(c,k) for k in KS),0],radius=.055 if c==3 else .026,color=GREEN if c==3 else DIM) for c in range(12)],txt('합',-6.65,y,24,GREEN)))
  g.add(DashedLine([x0+w*3/11,2.7,0],[x0+w*3/11,-2.1,0],color=GREEN,stroke_opacity=.6))
  g.add(*[txt(str(c),x0+w*c/11,-2.55,18,GREEN if c==3 else DIM) for c in range(12)])
 return g
def bars(weights=(1,1,1),x=0,y=.55,w=11.4,h=3.5):
 vals=compute_logits(weights=weights);g=VGroup();dx=w/12;baseline=y
 g.add(Line([x-w/2-.2,baseline,0],[x+w/2+.2,baseline,0],color=DIM,stroke_width=1.2))
 for i,v in enumerate(vals):
  cx=x+(i-5.5)*dx;hh=h*abs(v)/6.4
  if hh>1e-8:g.add(Rectangle(width=dx*.62,height=hh,fill_color=GREEN if i==int(vals.argmax()) else DIM,fill_opacity=.88,stroke_width=0).move_to([cx,baseline+np.sign(v)*hh/2,0]))
  g.add(txt(str(i),cx,baseline-h/2-.25,19,GREEN if i==3 else DIM))
 g.add(txt('정답 후보 c',x,baseline-h/2-.7,22,DIM))
 return g
def grid_mask(core=True,x=0,y=.5,step=.2):
 mask=np.zeros((12,12),dtype=bool);mask[0,0]=True
 for k in KS:mask[k,k]=True;mask[-k,-k]=True
 if not core:mask=~mask
 return VGroup(*[Square(side_length=step*.92,fill_color=(GOLD if core else PURPLE) if mask[a,b] else DIM,fill_opacity=.85 if mask[a,b] else .055,stroke_width=0).move_to([x+(b-5.5)*step,y+(5.5-a)*step,0]) for a in range(12) for b in range(12)])
def slice_image(c,x,y,size=2.5):
 a,b=np.meshgrid(np.arange(12),np.arange(12),indexing='ij');v=sum(np.cos(TAU*k*(a+b-c)/12) for k in KS)/3
 bg=np.array([14,19,29]);pos=np.array([104,173,230]);neg=np.array([235,119,124]);rgb=np.array([[bg+((pos if z>=0 else neg)-bg)*abs(z) for z in row] for row in v],dtype=np.uint8)
 return ImageMobject(rgb).set_resampling_algorithm(RESAMPLING_ALGORITHMS['nearest']).set_height(size).move_to([x,y,0])
def smooth01(t,a,b):
 z=np.clip((t-a)/(b-a),0,1);return z*z*(3-2*z)
def restricted(t):return 10**(.4-3.4*smooth01(t,.12,1))
def excluded(t):return 10**(-2*(1-np.exp(-35*t))+2.2*smooth01(t,.10,.67))
def strength(t):return smooth01(t,.10,.72)
def other_strength(t):return (1-np.exp(-35*t))*(1-.85*smooth01(t,.3,1))
def timeline(t=1,strengths=False):
 top=Axes(x_range=[0,1,1],y_range=[0,1,1],x_length=11.7,y_length=1.8,tips=False,axis_config={'include_ticks':False,'color':DIM,'stroke_width':1}).move_to([0,1.65,0])
 bottom=Axes(x_range=[0,1,1],y_range=[0,1,1] if strengths else [-3.2,1,1],x_length=11.7,y_length=1.9,tips=False,axis_config={'include_ticks':False,'color':DIM,'stroke_width':1}).move_to([0,-1.05,0])
 g=VGroup()
 for a,b,col,label in [(0,.1,BLUE,'암기'),(.1,.67,GOLD,'회로 형성'),(.67,1,GREEN,'정리')]:
  x1=top.c2p(a,0)[0];x2=top.c2p(b,0)[0]
  g.add(Rectangle(width=x2-x1,height=4.5,fill_color=col,fill_opacity=.045,stroke_width=0).move_to([(x1+x2)/2,.3,0]),txt(label,(x1+x2)/2,3.02,22,col))
 g.add(top,bottom,txt('정확도',-6.65,1.7,20,DIM),txt('기여 (개념)' if strengths else '손실 · log',-7.15,-1.05,17,DIM).rotate(PI/2))
 for value,label in [(0,'0%'),(1,'100%')]:g.add(txt(label,-6.1,top.c2p(0,value)[1],17,DIM))
 if not strengths:
  for z in [-3,-1,1]:g.add(math('10^{'+str(z)+'}',-6.25,bottom.c2p(0,z)[1],19,DIM))
 g.add(txt('학습 진행 · 개념 축',0,-2.38,19,DIM))
 names=['학습 정확도','테스트 정확도','푸리에 계산 구조' if strengths else 'Restricted Loss','나머지 성분의 기여' if strengths else 'Excluded Loss']
 for name,col,x in zip(names,[BLUE,GREEN,GOLD,PURPLE],[-5.3,-2.1,1.2,4.6]):g.add(txt(name,x,-2.8,17,col))
 funcs=[prev.previous.train,prev.previous.test,strength if strengths else lambda u:np.log10(restricted(u)),other_strength if strengths else lambda u:np.log10(excluded(u))]
 paths=[];dots=[]
 for i,(f,col) in enumerate(zip(funcs,[BLUE,GREEN,GOLD,PURPLE])):
  path=VMobject(color=col,stroke_width=2.3);dot=Dot(radius=.05,color=col);g.add(path,dot);paths.append(path);dots.append(dot)
 marker=DashedLine([top.c2p(t,0)[0],2.7,0],[top.c2p(t,0)[0],-2.05,0],color=DIM,stroke_opacity=.5);g.add(marker)
 handles=(top,bottom,funcs,paths,dots,marker)
 update_timeline(handles,t);return g,handles
def update_timeline(h,t):
 top,bottom,funcs,paths,dots,marker=h
 for i,f in enumerate(funcs):
  ax=top if i<2 else bottom;us=np.linspace(0,max(.00001,t),max(3,int(t*140)));pts=[ax.c2p(u,float(f(u))) for u in us];paths[i].set_points_as_corners(pts);dots[i].move_to(pts[-1])
 marker.set_x(top.c2p(t,0)[0])

class GrokkingPart3(prev.GrokkingPart2):
 shot=53
 def construct(self):
  self.row=next(s for s in DATA['scenes'] if int(s['id'])==self.shot);self.body=Group()
  chapter=6 if self.shot<=70 else 7;title='하나의 숫자를 여러 개의 파동으로 표현하기' if chapter==6 else '인공지능은 언제부터 규칙을 발견하고 있었을까?'
  self.add(txt(f'{chapter}장  /  {title}',0,4.02,22,DIM).to_edge(LEFT,buff=.75),Line([-7.25,3.62,0],[7.25,3.62,0],color=DIM,stroke_opacity=.2),txt('수학적 예시 · 개념도 · 실제 측정값 아님',4.7,3.28,16,DIM))
  rows=[s for s in DATA['sentences'] if self.row['start']<=s['start']<self.row['end']];caps=[txt('\n'.join(textwrap.wrap(s['text'],width=48,break_long_words=False)),0,-3.65,25) for s in rows]
  for c in caps:assert c.width<14.8 and c.get_bottom()[1]>-4.3 and c.get_top()[1]<-3.05
  self.add(Rectangle(width=16,height=1.45,fill_color=BG,fill_opacity=1,stroke_width=0).move_to([0,-3.8,0]).set_z_index(50),caps[0].set_z_index(51))
  getattr(self,'s'+str(self.shot))();self.to(self.row['end']-self.row['start'])
  bounds=[]
  for obj in self.body:
   if obj.width and obj.height:
    b=[float(obj.get_left()[0]),float(obj.get_right()[0]),float(obj.get_bottom()[1]),float(obj.get_top()[1])];bounds.append(b)
    assert b[0]>=-7.8 and b[1]<=7.8 and b[2]>=-2.96 and b[3]<=3.2,(self.shot,b)
  out=Path(os.environ['GK_AUDIT']);out.mkdir(parents=True,exist_ok=True)
  (out/(self.row['id']+'.json')).write_text(json.dumps(dict(scene=self.row['id'],duration=self.time,captions=[dict(start=s['start'],end=s['end'],text=s['text'],bounds=[float(c.get_left()[0]),float(c.get_right()[0]),float(c.get_bottom()[1]),float(c.get_top()[1])]) for s,c in zip(rows,caps)],body_bounds=bounds)),encoding='utf-8')
 def metrics(self,a,b,duration,strengths=False):
  g,h=timeline(a,strengths);v=ValueTracker(a);g.add_updater(lambda m:update_timeline(h,v.get_value()));self.put(g);self.play(v.animate.set_value(b),run_time=duration,rate_func=linear);g.clear_updaters();return g
 def s53(self):
  g=multi(6,.15,1.35);g[1:].fade(.82);self.put(g,math(r'\Delta\theta=2\pi/12=30^\circ',0,-2.4,34,BLUE))
  self.to(1.5);self.play(Rotate(g[0][1],2*TAU/12,about_point=[-4.7,.15,0]),run_time=1.5,rate_func=linear)
 def s54(self):
  g=multi(0,.25,1.3);self.put(g)
  self.put(*[math(str(30*k)+r'^\circ\,/\,\mathrm{step}',x,-1.7,29,col) for k,x,col in zip(KS,[-4.7,0,4.7],COLS)],math(r'\theta_k(n)=2\pi kn/12',0,-2.5,33,GOLD))
  self.to(1);self.play(*[Rotate(gr[1],5*k*TAU/12,about_point=[x,.25,0]) for gr,k,x in zip(g,KS,[-4.7,0,4.7])],run_time=2.8,rate_func=linear)
 def s55(self):
  g=multi(5,.35,1.25);self.put(g);self.to(2.1)
  labels=VGroup(*[VGroup(circle_k(k,x,.35,1.25,True),math('k='+str(k),x,2.4,28,col),txt(str(12//np.gcd(12,k))+'개의 서로 다른 위치',x,-1.55,25,col)) for k,x,col in zip(KS,[-4.7,0,4.7],COLS)])
  self.swap(g,labels,1);self.put(math(r'k=2:\quad1\ \mathrm{and}\ 7\ \mapsto\ 60^\circ',0,-2.35,30,PURPLE));self.to(5.7)
  self.play(Indicate(labels[1][0],color=PURPLE,scale_factor=1.04),Indicate(labels[2][0],color=GOLD,scale_factor=1.04),run_time=.9)
 def s56(self):
  g=VGroup();arrows=[];samples=[];cursor=ValueTracker(0)
  for k,y,col in zip(KS,[1.85,.15,-1.55],COLS):
   c=circle_k(k,-5.9,y,.5);a=ray(0,k,-5.9,y,.5,col);g.add(c,a);arrows.append((a,k,y,col))
   for f,cx in [(np.cos,-2.65),(np.sin,3.05)]:
    w=wave(k,cx,y,4.4,.4,f);w[1].set_stroke(opacity=.3);g.add(w);samples.append(w[2])
  self.put(g,txt('회전',-5.9,2.9,22,DIM),txt('가로 좌표 · cos',-2.65,2.9,22,BLUE),txt('세로 좌표 · sin',3.05,2.9,22,PURPLE))
  def update(m):
   n=cursor.get_value()
   for a,k,y,col in arrows:a.become(ray(n,k,-5.9,y,.5,col))
   for points in samples:
    for i,d in enumerate(points):d.set_opacity(1 if i<=n else .08)
  g.add_updater(update);self.play(cursor.animate.set_value(12),run_time=4.8,rate_func=linear);g.clear_updaters()
 def s57(self):
  for k,y,col in zip(KS,[1.85,.2,-1.45],COLS):
   a=wave(k,.3,y,11,.47,np.cos);b=wave(k,.3,y,11,.47,np.sin,True);b.remove(b[0],b[2]);self.put(a,b,math('k='+str(k),-6.25,y,28,col));self.play(Create(a[1]),run_time=.5)
  self.put(math(r'\omega_k=2\pi k/P',0,2.9,31,GOLD),txt('실선: cos · 점선: sin · 점: 정수 입력',0,-2.5,22,DIM))
 def s58(self):
  g=VGroup()
  for i,(k,f) in enumerate([(1,np.cos),(1,np.sin),(2,np.cos),(2,np.sin),(3,np.cos),(3,np.sin)]):g.add(wave(k,-3.35,2.2-i*.79,5.1,.27,f))
  x=-3.35-2.55+5.1*5/12;scan=DashedLine([x,2.6,0],[x,-2.15,0],color=GOLD);self.put(g,scan,txt('n = 5',x,-2.5,23,DIM));self.to(2)
  f=math(r'\mathbf f(n)=\begin{pmatrix}\cos\omega_1n\\\sin\omega_1n\\\cos\omega_2n\\\sin\omega_2n\\\cos\omega_3n\\\sin\omega_3n\end{pmatrix}',3.5,.5,34,GOLD);self.put(f);self.play(TransformFromCopy(g,f),run_time=1.4)
  self.put(txt('Discrete Fourier Basis',2.5,2.9,27,GOLD),math(r'\phi_k(n)=e^{2\pi i kn/P}',3.5,-2.3,30,DIM))
 def s59(self):
  m=prev.embedding(0,1.85,.21).stretch_to_fit_width(11).stretch_to_fit_height(1.2);self.put(m,txt('P = 113 · 연구에서 분석한 주파수',0,2.9,27,GOLD));self.to(1)
  ax=Axes(x_range=[0,56,10],y_range=[0,1.2,1],x_length=11,y_length=1.65,tips=False,axis_config={'include_ticks':False,'color':DIM}).move_to([0,-.7,0]);self.put(ax,txt('DFT · 숫자 토큰 방향',0,.8,21,GOLD))
  stems=VGroup()
  for k in [14,35,41,42,52]:
   p=ax.c2p(k,1);stems.add(Line(ax.c2p(k,0),p,color=GOLD,stroke_width=3),txt(str(k),p[0],p[1]+(.5 if k==41 else .16),18,GOLD))
  self.put(stems);self.play(Create(stems),run_time=1.2)
  self.put(txt('임베딩의 두드러진 성분: 6개 · 이후 계산의 핵심 성분: 5개',0,-2.05,24,DIM),txt('핵심 주파수의 위치만 표시 · 막대 높이는 측정값이 아님',0,-2.6,20,DIM))
 def s60(self):
  g=VGroup(*[card(s,x,.5,3,.95,BLUE if i<2 else GOLD,25) for i,(s,x) in enumerate(zip(['입력 8, 7','주파수 표현','회전 합성','정답 선택'],[-5.15,-1.72,1.72,5.15]))]);self.put(g)
  for a,b in zip(g,g[1:]):self.put(Arrow(a.get_right(),b.get_left(),buff=.04,color=DIM,stroke_width=1.5))
  self.play(Indicate(g[0],color=BLUE),Indicate(g[1],color=BLUE),run_time=.9)
 def s61(self):
  g=VGroup()
  for k,y,col in zip(KS,[1.8,.15,-1.5],COLS):
   row=VGroup(circle_k(k,-4.9,y,.55),ray(8,k,-4.9,y,.55,col),circle_k(k,-1.75,y,.55),ray(7,k,-1.75,y,.55,col),card('합성',1.35,y,1.4,.55,GOLD,21),circle_k(k,4.65,y,.55),ray(15,k,4.65,y,.55,GREEN),Line([-4.2,y,0],[-2.45,y,0],color=DIM),Line([-.99,y,0],[.65,y,0],color=DIM),Line([2.05,y,0],[3.95,y,0],color=GOLD));g.add(row)
  self.put(g,txt('입력 a = 8',-4.9,2.9,25,BLUE),txt('입력 b = 7',-1.75,2.9,25,PURPLE),txt('주파수별 합성 결과',4.65,2.9,25,GREEN));self.to(3)
  for row in g:self.play(Indicate(row[4],color=GOLD),run_time=.6)
  self.put(txt('주파수별 연산을 분리한 개념도 · 실제 뉴런과 일대일 대응 아님',0,-2.6,20,DIM))
 def s62(self):
  g=multi(15,.5,1.3)
  for a in g:a[1].set_color(GREEN)
  self.put(g,*[math(s,x,-1.6,32,GREEN) for s,x in zip([r'(0,1)',r'(-1,0)',r'(0,-1)'],[-4.7,0,4.7])],txt('동일한 결과에 대한 세 가지 주파수 표현',0,-2.5,25,DIM));self.play(Indicate(g,color=GREEN,scale_factor=1.025),run_time=1)
 def s63(self):
  g=VGroup(*[VGroup(circle_k(k,-4.8,y,.58),ray(15,k,-4.8,y,.58,GREEN)) for k,y in zip(KS,[1.8,.1,-1.6])]);tokens=VGroup(*[card(str(c),2.5+(c%3)*1.3,1.95-(c//3)*1.12,.9,.75,DIM,26) for c in range(12)])
  self.put(g,tokens,txt('?',-.6,.3,64,GOLD),txt('벡터를 정답 숫자로 어떻게 읽어 낼까?',0,2.95,29,GOLD));self.to(3)
  f=math(r'\begin{pmatrix}0\\1\\-1\\0\\0\\-1\end{pmatrix}',-3.3,.3,34,GREEN);self.swap(g,f,1)
 def s64(self):
  g,h=comparison(9);self.put(g,card('정답 후보 c = 9',0,2.98,3.8,.4,DIM,23),txt('초록: 계산 결과 · 점선: 후보 표현',0,-1.5,25,DIM),math(r'k=2:\ \mathbf u_2(15)=\mathbf u_2(9)',0,-2.35,31,PURPLE));self.play(Indicate(g[1],color=GREEN,scale_factor=1.04),run_time=1)
 def s65(self):
  c=VGroup(circle_k(1,-3,.5,1.7),ray(15,1,-3,.5,1.7,GREEN),ray(2,1,-3,.5,1.7,DIM));arc=Arc(radius=.95,start_angle=TAU/6,angle=TAU/12,color=GOLD).shift([-3,.5,0]);self.put(c,arc,math(r'30^\circ',-1.7,1.6,29,GOLD),math(r'\|\mathbf u_1\|=1',-3,-1.8,30,DIM))
  f=math(r's_k(c)=\mathbf u_k(a+b)\cdot\mathbf u_k(c)',3.2,1.5,31);self.put(f);self.to(2)
  self.swap(f,math(r's_k(c)=\cos\big(\omega_k(a+b-c)\big)',3.1,1.5,31,GOLD),.8)
  self.put(math(r's_1(2)=\cos30^\circ=\sqrt3/2',3.1,.2,30,GREEN),txt('같은 방향: 1 · 수직: 0 · 반대 방향: −1',0,-2.5,25,DIM))
 def s66(self):
  g,h=comparison(2);v=ValueTracker(2);g.add_updater(lambda m:candidate_update(h,v.get_value()));self.put(g,txt('정답 후보 c: 2 → 3',0,2.98,26,DIM));self.play(v.animate.set_value(3),run_time=2,rate_func=linear);g.clear_updaters()
  self.put(*[math(r's_'+str(k)+r'(3)=1',x,-1.5,33,GREEN) for k,x in zip(KS,[-4.7,0,4.7])],txt('모든 주파수에서 위상 정렬',0,-2.45,30,GREEN));self.play(Indicate(g,color=GREEN,scale_factor=1.025),run_time=.8)
 def s67(self):
  g=score_waves(False);self.put(g,txt('후보 c에 대한 내적 점수 · α₁ = α₂ = α₃ = 1',0,2.95,23,DIM));self.to(2.5)
  total=score_waves(True);self.swap(g,total,1.4);self.play(Indicate(total[3],color=GREEN,scale_factor=1.015),run_time=.8)
 def s68(self):
  g=bars((1,0,0));self.put(g,txt('주파수별 점수를 결합한 출력 로짓',0,2.95,28,GOLD));self.to(1.4)
  g=self.swap(g,bars((1,0,1)),.7);self.to(3);g=self.swap(g,bars(),.7)
  self.put(math(r'\hat c=\arg\max_c L_c=3',0,-2.65,34,GREEN));self.play(Indicate(g,color=GREEN,scale_factor=1.01),run_time=.7)
 def s69(self):
  g=bars(w=9,h=2.7);self.put(g,txt('설명용 P = 12 · 일부 주파수의 가중치를 0으로',0,2.9,26,DIM));self.to(1.1)
  self.swap(g,bars((0,1,1),w=9,h=2.7),.8);self.put(txt('로짓의 변화 예시 · 하나를 제거해도 반드시 오답이 되지는 않음',0,-2.55,22,DIM));self.to(3)
  self.play(*[FadeOut(o) for o in list(self.body)],run_time=.4);self.body=Group()
  self.put(txt('실제 P = 113 모델의 제거 실험',0,2.2,31,GOLD),math(r'K=\{14,35,41,42,52\}',0,1.1,37,GOLD),txt('핵심 주파수 제거 → 예측 손실 크게 증가',0,-.1,33,RED),txt('Nanda et al. · Figure 6 · 정량값을 재현한 그래프가 아님',0,-1.5,22,DIM))
 def s70(self):
  p=VGroup(card('8',-1,2.6,1.1,.65,BLUE),card('7',1,2.6,1.1,.65,PURPLE));self.put(p)
  for k,x,col in zip(KS,[-4.7,0,4.7],COLS):self.put(card('주파수 '+str(k)+' · 회전 합성',x,.95,3.8,.85,col,25),wave(k,x,-.45,3.5,.35,np.cos))
  self.put(math(r'L_c=\sum_k\alpha_k\cos\big(\omega_k(a+b-c)\big)',0,-1.6,34,GOLD),math(r'\arg\max_cL_c\ \longrightarrow\ 3',0,-2.5,34,GREEN));self.play(Indicate(p,color=GOLD),run_time=.8)
 def s71(self):
  g,ax=prev.previous.graph(1,0,.4,11.7,3.75);self.put(g,prev.previous.legends(-3.2,-2.3),card('분석한 푸리에 계산 구조',0,.5,4.4,.85,GOLD,26));self.play(FadeIn(g),run_time=1)
 def s72(self):
  ax=Axes(x_range=[0,1,1],y_range=[0,1,1],x_length=11,y_length=3.8,tips=False,axis_config={'include_ticks':False,'color':DIM}).move_to([0,.35,0]);pts=[ax.c2p(t,prev.previous.test(t)) for t in np.linspace(0,1,200)];curve=VMobject(color=GREEN,stroke_width=3).set_points_as_corners(pts);self.put(ax,curve,txt('규칙을 발견한 바로 그 순간일까?',0,2.9,33,GOLD));point=Dot(ax.c2p(.77,prev.previous.test(.77)),radius=.1,color=GOLD);self.put(point);self.play(Indicate(point,color=GOLD),run_time=1)
 def s73(self):
  g=VGroup()
  for i,x in enumerate([-5.4,-2.7,0,2.7,5.4]):
   block=VGroup(RoundedRectangle(width=1.8,height=1.35,corner_radius=.08,color=GOLD if i==4 else BLUE,stroke_width=1.3).move_to([x,1.2,0]),*[Dot([x+(j%3-1)*.42,1.6-(j//3)*.4,0],radius=.05,color=GOLD if i==4 else BLUE) for j in range(9)],math('t_'+str(i),x,.15,25,DIM));g.add(block)
  self.put(g,Arrow([5.4,-.5,0],[-2.7,-.5,0],color=GOLD),card('완성된 푸리에 계산 구조',0,-1.5,5.5,.8,GOLD,27),txt('저장된 중간 모델을 같은 기준으로 다시 분석',0,2.9,28,DIM));self.play(Indicate(g[1],color=GOLD),run_time=1)
 def s74(self):
  stack=Group(*[slice_image(c,-4.4+.16*c,.6+.16*c,2.7) for c in [3,2,1,0]])
  freq=grid_mask(True,3.5,.9,.23);self.put(stack,freq,math(r'L(a,b,c)',-4.2,2.7,34),txt('2D DFT',-.1,1.4,27,GOLD),Arrow([-2.5,.8,0],[1.8,.8,0],color=GOLD),txt('P = 12 예시 · 입력 a, b 방향으로 변환',0,-1.25,25,DIM))
  self.put(card('핵심 성분만 남기기',-3.7,-2.2,4.5,.7,GOLD,25),card('핵심 성분 제거하기',3.7,-2.2,4.5,.7,PURPLE,25));self.play(Indicate(freq,color=GOLD,scale_factor=1.03),run_time=1)
 def s75(self):
  a=grid_mask(True,-3.7,1,.2);b=grid_mask(False,3.7,1,.2)
  # Excluded removes only key directions; the constant term is retained.
  b[0].set_fill(PURPLE,opacity=.85)
  self.put(a,b,txt('Restricted Loss',-3.7,2.85,29,GOLD),txt('Excluded Loss',3.7,2.85,29,PURPLE),card('예측 손실',-3.7,-1.1,3.5,.7,GOLD,27),card('학습 데이터의 손실',3.7,-1.1,4,.7,PURPLE,26),txt('상수항과 핵심 성분 유지',-3.7,-2,24,GOLD),txt('핵심 성분을 제외하고 유지',3.7,-2,24,PURPLE),math(r'\mathcal L=-\log\big(\mathrm{softmax}(L)_y\big)',0,-2.65,30,DIM));self.play(Indicate(a,color=GOLD),run_time=.8);self.play(Indicate(b,color=PURPLE),run_time=.8)
 def s76(self):
  g,h=timeline();self.put(g);self.play(FadeIn(g),run_time=.8)
 def s77(self):self.metrics(0,.10,3.2)
 def s78(self):
  g=VGroup()
  for i,x in enumerate([-5.2,-1.75,1.75,5.2]):
   c=VGroup(RoundedRectangle(width=2.5,height=3.15,corner_radius=.1,color=DIM,stroke_width=1).move_to([x,.5,0]),*[Square(side_length=.33,fill_color=PURPLE,fill_opacity=.7-i*.1,stroke_width=0).move_to([x+(j%3-1)*.55,1.5-(j//3)*.5,0]) for j in range(6)],circle_k(1,x,-.25,.65).fade(1-(.15+i*.28)),ray(2,1,x,-.25,.65,GOLD).set_opacity(.15+i*.28));g.add(c)
  self.put(g,txt('일반화 계산 구조의 점진적인 형성',0,2.9,30,GOLD),txt('회로의 역할을 보여주는 개념도 · 뉴런 수나 절대 크기가 아님',0,-2.4,23,DIM));self.play(LaggedStart(*[Indicate(o,color=GOLD,scale_factor=1.025) for o in g],lag_ratio=.1),run_time=1.8)
 def s79(self):
  self.metrics(.25,.65,3.6)
 def s80(self):
  g=VGroup()
  for i,x in enumerate([-4.6,0,4.6]):
   group=VGroup(RoundedRectangle(width=3.7,height=3.7,corner_radius=.1,color=DIM,stroke_width=1).move_to([x,.4,0]),*[Square(side_length=.4,fill_color=PURPLE,fill_opacity=[.8,.35,.04][i],stroke_width=0).move_to([x+(j%3-1)*.7,1.8-(j//3)*.6,0]) for j in range(6)],circle_k(1,x,-.65,.7),ray(3,1,x,-.65,.7,GOLD));g.add(group)
  self.put(g,txt('이미 형성된 계산 구조의 상대적 역할이 커진다',0,2.9,29,GOLD),txt('암기 성분의 기여 감소 → 일반화 계산의 지배',0,-2.4,27,GOLD));self.play(LaggedStart(*[Indicate(o,color=GOLD,scale_factor=1.015) for o in g],lag_ratio=.15),run_time=2)
 def s81(self):self.metrics(.67,.97,2.5)
 def s82(self):
  g=self.metrics(0,1,5,True);self.to(5.6)
  label=VGroup(txt('능력의 변화는 갑작스러웠지만,',0,.7,34),txt('구조의 변화는 점진적이었다.',0,-.1,34,GOLD))
  self.play(g.animate.fade(.78),FadeIn(label),run_time=.6);self.body.add(label);self.to(7.7)
  matrix=prev.embedding(0,.55,.36);norm=math(r'\|\theta\|^2',0,-1.7,43,GOLD)
  self.play(FadeOut(g),FadeOut(label),FadeIn(matrix),FadeIn(norm),run_time=1.4);self.body.remove(g,label);self.body.add(matrix,norm)
  self.put(txt('푸리에 계산 구조',-4.7,.55,26,GOLD),txt('나머지 성분',4.7,.55,26,PURPLE))

class Shot53(GrokkingPart3):shot=53
class Shot54(GrokkingPart3):shot=54
class Shot55(GrokkingPart3):shot=55
class Shot56(GrokkingPart3):shot=56
class Shot57(GrokkingPart3):shot=57
class Shot58(GrokkingPart3):shot=58
class Shot59(GrokkingPart3):shot=59
class Shot60(GrokkingPart3):shot=60
class Shot61(GrokkingPart3):shot=61
class Shot62(GrokkingPart3):shot=62
class Shot63(GrokkingPart3):shot=63
class Shot64(GrokkingPart3):shot=64
class Shot65(GrokkingPart3):shot=65
class Shot66(GrokkingPart3):shot=66
class Shot67(GrokkingPart3):shot=67
class Shot68(GrokkingPart3):shot=68
class Shot69(GrokkingPart3):shot=69
class Shot70(GrokkingPart3):shot=70
class Shot71(GrokkingPart3):shot=71
class Shot72(GrokkingPart3):shot=72
class Shot73(GrokkingPart3):shot=73
class Shot74(GrokkingPart3):shot=74
class Shot75(GrokkingPart3):shot=75
class Shot76(GrokkingPart3):shot=76
class Shot77(GrokkingPart3):shot=77
class Shot78(GrokkingPart3):shot=78
class Shot79(GrokkingPart3):shot=79
class Shot80(GrokkingPart3):shot=80
class Shot81(GrokkingPart3):shot=81
class Shot82(GrokkingPart3):shot=82
