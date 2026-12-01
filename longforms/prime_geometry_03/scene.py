"""Quadratic residues and reciprocity, 107 seconds at exact supplied boundaries."""
import json,os,textwrap
from pathlib import Path
import numpy as np
from manim import *
from longforms.prime_geometry_00_01.scene import txt,eq,grid,BG,INK,MINT,RED,BLUE,PURPLE,GOLD,MUTED
from longforms.prime_geometry_00.scene import Intro
from longforms.prime_geometry_02.scene import vector,point,standard,box
HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ASSET=HERE.parents[1]/'media'/'prime_geometry_03_assets'/os.environ.get('PRIME_ASSET','default')
ASSET.mkdir(parents=True,exist_ok=True)
config.tex_dir=str(ASSET/'Tex');config.text_dir=str(ASSET/'texts')
config.frame_width=16;config.frame_height=9;config.background_color=BG
def residues(p):return {n*n%p for n in range(1,p)}
def legendre(a,p):return 0 if a%p==0 else 1 if a%p in residues(p) else -1
class Space(VGroup):
 def __init__(self,p,x=0,y=.4,r=1.65,colored=False,labels=True):
  super().__init__();self.p=p;self.x=x;self.y=y;self.r=r;self.nodes={};self.labels={}
  self.ring=Circle(radius=r,color='#475569',stroke_width=1.8).move_to([x,y,0]);self.add(self.ring)
  for n in range(p):
   v=self.location(n);col=MUTED if n==0 else MINT if colored and n in residues(p) else RED if colored else BLUE
   self.nodes[n]=Dot(v,radius=.055 if p<20 else .016,color=col);self.add(self.nodes[n])
   if labels:
    theta=PI/2-TAU*n/p;lab=txt(str(n),x+(r+.3)*np.cos(theta),y+(r+.3)*np.sin(theta),20 if p<10 else 18,MUTED,width=.6);self.labels[n]=lab;self.add(lab)
  self.title=txt(f'mod {p}',x,y,32 if p<20 else 27);self.add(self.title)
 def location(self,n):
  theta=PI/2-TAU*(n%self.p)/self.p
  return np.array([self.x+self.r*np.cos(theta),self.y+self.r*np.sin(theta),0])
 def color_results(self):
  return [self.nodes[n].animate.set_color(MUTED if n==0 else MINT if n in residues(self.p) else RED) for n in range(self.p)]
def symbol(a,p,x,y,size=38):
 value=legendre(a,p);return eq(rf'\left(\frac{{{a}}}{{{p}}}\right)={"+1" if value==1 else "-1"}',x,y,size,color=MINT if value==1 else RED,width=6)
def pair(p,q,with_symbols=True):
 left=Space(q,-3.6,.55,1.15,True);right=Space(p,3.6,.55,1.15,True)
 g=VGroup(left,right,eq(rf'x^2\equiv {p}\pmod{{{q}}}',-3.6,2.4,32),eq(rf'x^2\equiv {q}\pmod{{{p}}}',3.6,2.4,32))
 for space,a in [(left,p),(right,q)]:
  g.add(Circle(radius=.16,color=GOLD,stroke_width=2).move_to(space.location(a)))
  g.add(eq(rf'{a}\equiv {a%space.p}\pmod{{{space.p}}}',space.x,-1.2,30,color=GOLD,width=6))
 if with_symbols:g.add(symbol(p,q,-3.6,-2.05),symbol(q,p,3.6,-2.05))
 return g
PRIMES=[5,13,17,3,7,11]
class Matrix(VGroup):
 def __init__(self,x=-3.3,y=.3,u=.55):
  super().__init__();self.x=x;self.y=y;self.u=u;self.cells={}
  for i,p in enumerate(PRIMES):
   for j,q in enumerate(PRIMES):
    v=legendre(p,q);col=MINT if v==1 else RED if v==-1 else '#475569';cell=VGroup(Square(side_length=u*.92,stroke_width=0,fill_color=col,fill_opacity=.5),txt('+' if v==1 else '−' if v==-1 else '—',size=24,color=col,width=.4)).move_to(self.location(i,j));self.cells[i,j]=cell;self.add(cell)
  for i,p in enumerate(PRIMES):
   c=BLUE if p%4==1 else PURPLE
   self.add(txt(str(p),x-2.15,y+(2.5-i)*u,23,c,width=.6),txt(str(p),x+(i-2.5)*u,y+1.9,23,c,width=.6))
  self.add(txt('p',x-2.7,y,25,MUTED,width=.5),txt('q',x,y+2.45,25,MUTED,width=.5))
 def location(self,i,j):return np.array([self.x+(j-2.5)*self.u,self.y+(2.5-i)*self.u,0])
 def corner(self):return Square(side_length=self.u*3,color=GOLD,stroke_width=2.7).move_to([self.x+1.5*self.u,self.y-1.5*self.u,0])
def four_cases():
 g=VGroup()
 for i,p in enumerate([1,3]):
  for j,q in enumerate([1,3]):
   x=-2.3+j*4.6;y=1.3-i*2.2;different=p==q==3;col=GOLD if different else MINT
   g.add(RoundedRectangle(width=4.2,height=1.8,corner_radius=.12,color=col,fill_color=col,fill_opacity=.05).move_to([x,y,0]),eq(rf'p\equiv {p},\ q\equiv {q}\pmod4',x,y+.48,28,width=4),txt('부호 반전' if different else '부호 유지',x,y-.1,29,col,width=3.8),txt('+ ↔ −' if different else '+ ↔ +   /   − ↔ −',x,y-.65,22,MUTED,width=3.8))
 return g
def lattice(d,x=0,y=.4,s=.36,n=2):
 return grid(x,y,s,n,dy=np.sqrt(d))
def norm_picture(d,x=0,y=.4,s=.32,progress=0):
 stretch=d**((1-progress)/2);g=VGroup()
 for a in range(-6,7):
  for b in range(-int(np.ceil(6/stretch)),int(np.ceil(6/stretch))+1):g.add(Dot([x+a*s,y+b*s*stretch,0],radius=.025,color='#475569'))
 g.add(Line([x-6*s,y,0],[x+6*s,y,0],color='#475569',stroke_width=1),Line([x,y-6*s,0],[x,y+6*s,0],color='#475569',stroke_width=1))
 g.add(ParametricFunction(lambda t:np.array([x+s*np.sqrt(29)*np.cos(t),y+s*np.sqrt(29/d)*stretch*np.sin(t),0]),t_range=[0,TAU],color=PURPLE,stroke_width=2.6))
 return g
def ending():
 g=VGroup()
 for d,x in [(1,-5),(2,0),(5,5)]:
  g.add(norm_picture(d,x,.5,.31,1),eq(r'\mathbb Z[i]' if d==1 else rf'\mathbb Z[\sqrt{{-{d}}}]',x,2.65,30,width=4.5),eq(r'x^2+y^2=p' if d==1 else rf'x^2+{d}y^2=p',x,-2,34,width=4.5))
 return g
class Chapter(Intro):
 def construct(self):
  row=DATA['lines'][self.index-1];self.target_end=row['end']-row['start']
  self.add(txt('소수에서 발견하는 기하학적 세계',-4.5,4.05,22,MUTED,width=6.6),txt('03 · 제곱수의 나머지와 상호법칙',4.9,4.05,21,MINT,width=6),Line([-7.3,3.65,0],[7.3,3.65,0],color='#36465A'),txt(DATA['scenes'][self.index-1]['title'],0,3.17,30))
  cap=VGroup(*[txt(s,size=26,width=13.7) for s in textwrap.wrap(row['text'],width=62,break_long_words=False)]).arrange(DOWN,buff=.12).move_to([0,-3.77,0]);assert cap.width<14 and cap.height<1.12
  self.add(RoundedRectangle(width=14.7,height=1.25,corner_radius=.1,stroke_width=0,fill_color='#080D14',fill_opacity=.95).move_to([0,-3.77,0]),cap)
  self.fixed_ids={id(m) for m in self.mobjects};self.audit_frames=0;self.add_updater(lambda dt:self.audit())
  self.playpart();self.at(self.target_end)
  (ASSET/'audit.json').write_text(json.dumps({'scene':self.index,'frames_checked':self.audit_frames,'caption_width':cap.width,'caption_height':cap.height,'duration':self.time}),encoding='utf-8')
 def show(self,*m,rt=.7):self.play(*[FadeIn(a) for a in m],run_time=rt)
 def square(self,space,n,rt=.55):
  target=n*n%space.p;start=space.location(n);end=space.location(target);tracer=Dot(start,color=GOLD,radius=.065)
  self.add(tracer)
  if n%space.p==target:
   self.play(Flash(space.nodes[target],color=GOLD,flash_radius=.16),run_time=rt)
  else:
   path=ArcBetweenPoints(start,end,angle=.45);self.play(MoveAlongPath(tracer,path),run_time=rt,rate_func=linear);self.add(path.set_stroke(color=BLUE,width=1,opacity=.25))
  space.nodes[target].set_color(MUTED if target==0 else MINT);self.remove(tracer)
 def playpart(self):
  i=self.index
  if i==1:
   row=VGroup(*[Dot([-6+k*.85,.6,0],color=GOLD if k%7==0 else BLUE,radius=.045) for k in range(15)])
   labels=VGroup(*[txt(str(k),-6+k*.85,.1,20,MUTED,width=.7) for k in range(15)])
   self.play(FadeIn(row),FadeIn(labels),run_time=.7)
   self.show(eq(r'0\equiv7\equiv14\pmod7',y=-1.2,size=38,color=GOLD,width=13),rt=.6)
   self.at(2);space=Space(7,-3.3,.4,1.65);self.cross(VGroup(row,labels,*[m for m in self.mobjects if isinstance(m,MathTex)]),space,1)
   self.show(eq(r'x\longmapsto x^2\pmod7',3.3,.5,42,width=6.5),rt=.7)
  elif i==2:
   space=Space(7,-3.3,.4,1.65);self.add(space);rows=VGroup()
   for n in range(7):
    self.square(space,n,.55);r=eq(rf'{n}^2\equiv {n*n%7}\pmod7',3.3,2.25-n*.56,27,width=6);self.add(r);rows.add(r)
   self.play(*space.color_results(),run_time=.7)
   self.show(txt('도착한 나머지: 1, 2, 4',3.3,-2,26,MINT,width=6.4),txt('도착하지 않는 나머지: 3, 5, 6',3.3,-2.7,25,RED,width=6.6),rt=.8)
  elif i==3:
   space=Space(7,-3.3,.4,1.65,True);self.add(space)
   for ns,y,col in [([1,2,4],1.3,MINT),([3,5,6],-.8,RED)]:
    targets=VGroup(*[box(str(n),1.9+k*1.3,y,col,.9) for k,n in enumerate(ns)])
    self.play(TransformFromCopy(VGroup(*[space.nodes[n] for n in ns]),targets),run_time=1.1)
    self.show(txt('이차 잉여' if col==MINT else '이차 비잉여',3.2,y-.72,28,col,width=6),rt=.5)
   self.show(eq(r'x^2\equiv d\pmod p,\quad d\not\equiv0\pmod p',y=-2.65,size=32,width=13),rt=.8)
  elif i==4:
   old=Space(7,-3.3,.4,1.65);new=Space(13,-3.3,.4,1.65);self.add(old)
   self.play(*[old.nodes[n].animate.move_to(new.nodes[n]) for n in range(7)],*[old.labels[n].animate.move_to(new.labels[n]) for n in range(7)],Transform(old.title,new.title),run_time=1.2)
   self.play(*[FadeIn(new.nodes[n]) for n in range(7,13)],*[FadeIn(new.labels[n]) for n in range(7,13)],run_time=.7)
   self.show(eq(r'\mathbb Z/7\mathbb Z\longrightarrow\mathbb Z/13\mathbb Z',3.3,.7,37,width=6.7),txt('같은 원 · 나머지의 위치를 다시 배치',3.3,-.7,25,MUTED,width=6.5),rt=.7)
  elif i==5:
   space=Space(13,-3.3,.4,1.65);self.add(space)
   for n in range(1,7):self.square(space,n,.25)
   self.play(*space.color_results(),run_time=.4)
   pairspace=VGroup(Space(7,-3.6,.5,1.35,True),Space(13,3.6,.5,1.35,True));old_paths=VGroup(*[m for m in self.mobjects if isinstance(m,ArcBetweenPoints)]);self.cross(VGroup(space,old_paths),pairspace,.8)
   self.show(eq(r'R_7=\{1,2,4\}',-3.6,-1.8,34,width=6.6),eq(r'R_{13}=\{1,3,4,9,10,12\}',3.6,-1.8,32,width=6.6),txt('영이 아닌 나머지 중 각각 3/6, 6/12',y=-2.65,size=25,color=MUTED),rt=.7)
  elif i==6:
   p=box('p',-3.3,.7,BLUE,1.7);q=box('q',3.3,.7,PURPLE,1.7);self.add(p,q)
   self.play(Create(CurvedArrow([-2.3,1.1,0],[2.3,1.1,0],angle=-.5,color=GOLD)),run_time=.7)
   self.show(eq(r'x^2\equiv p\pmod q',-3.3,-.8,39),eq(r'x^2\equiv q\pmod p',3.3,-.8,39),rt=.8)
   self.play(Create(CurvedArrow([2.3,.2,0],[-2.3,.2,0],angle=-.5,color=GOLD)),run_time=.7)
   self.show(txt('판별 대상과 기준 소수를 서로 교환한다',y=-2.3,size=29),rt=.6)
  elif i==7:
   space=Space(5,-3.3,.4,1.65,True);target=box('3',2,.9,BLUE,1.4);mod=box('5',4.5,.9,PURPLE,1.4);self.add(space,target,mod)
   f=eq(r'x^2\equiv3\pmod5',3.3,-.6,40);mark=Circle(radius=.17,color=GOLD).move_to(space.location(3));self.show(f,mark,rt=.8)
   self.at(2);self.play(target.animate(path_arc=PI/2).move_to([4.5,.9,0]).set_color(PURPLE),mod.animate(path_arc=-PI/2).move_to([2,.9,0]).set_color(BLUE),FadeOut(mark),Transform(f,eq(r'x^2\equiv5\pmod3',3.3,-.6,40)),run_time=.9)
   newspace=Space(3,-3.3,.4,1.65,True);self.cross(space,newspace,.8);self.add(Circle(radius=.17,color=GOLD).move_to(newspace.location(5)))
   self.show(eq(r'5\equiv2\pmod3',3.3,-1.7,37,color=GOLD),txt('두 번째 판별 대상은 나머지 2에 해당',3.3,-2.6,23,MUTED,width=6.6),rt=.7)
  elif i==8:
   g=pair(3,5);self.add(g)
   self.show(eq(r'\left(\frac35\right)=\left(\frac53\right)=-1',y=-2.75,size=24,color=GOLD,width=13),rt=.8)
   self.play(Indicate(g[-2],color=RED),Indicate(g[-1],color=RED),run_time=1)
   self.show(txt('르장드르 기호: 나눗셈이 아닌 판별 결과',y=2.8,size=20,color=MUTED),rt=.7)
  elif i==9:
   old=pair(3,5);new=pair(3,7);self.add(old);self.morph(old,new,1.5)
  elif i==10:
   g=pair(3,7);self.add(g)
   self.show(eq(r'\left(\frac37\right)=-\left(\frac73\right)',y=-2.75,size=24,color=GOLD,width=13),rt=.8)
   self.play(Indicate(g[-2],color=RED),Indicate(g[-1],color=MINT),run_time=1)
  elif i==11:
   matrix=Matrix();self.play(FadeIn(matrix),run_time=1)
   self.show(txt('가로: 기준 소수 q · 세로: 판별 대상 p',3.3,2.2,24,MUTED,width=6.6),eq(r'M_{p,q}=\left(\frac pq\right)',3.3,1,40,width=6.6),rt=.7)
   self.play(Create(matrix.corner()),run_time=.6)
   self.play(*[cell.animate.move_to(matrix.location(j,i)) for (i,j),cell in matrix.cells.items()],run_time=1.4)
   self.show(eq(r'M^{\mathsf T}_{p,q}=\left(\frac qp\right)',3.3,-.3,40,width=6.6),txt('p ≡ q ≡ 3 (mod 4)인 영역만 부호 반전',3.3,-1.6,25,GOLD,width=6.8),txt('대각선은 제외 · 예시는 정리의 증명을 대신하지 않는다',y=-2.7,size=24,color=MUTED),rt=.8)
  elif i==12:
   self.play(FadeIn(four_cases()),run_time=1)
   self.show(txt('서로 다른 홀수 소수 · 각 소수를 4로 나눈 나머지',y=-2.75,size=24,color=MUTED),rt=.6)
  elif i==13:
   f=four_cases();self.add(f);self.cross(f,VGroup(eq(r'\left(\frac pq\right)\left(\frac qp\right)=(-1)^{\frac{p-1}{2}\frac{q-1}{2}}',y=.7,size=51,color=GOLD,width=13),txt('이차 상호법칙 · Quadratic Reciprocity',y=-.6,size=31),txt('서로 다른 홀수 소수 p, q',y=-1.5,size=25,color=MUTED)),1.1)
   self.show(eq(r'p\equiv q\equiv3\pmod4\Longrightarrow(-1)^{\mathrm{odd}}=-1',y=-2.65,size=32,width=13,color=PURPLE),rt=.8)
  elif i==14:
   a=Space(101,-3.7,.4,1.5,labels=False);b=Space(7,3.7,.4,1.5,True);self.add(a)
   self.play(Create(Arrow([-1.7,.4,0],[1.7,.4,0],color=GOLD)),FadeIn(b),run_time=1)
   self.show(eq(r'\left(\frac7{101}\right)=\left(\frac{101}7\right)=\left(\frac37\right)=-1',y=-2.15,size=41,width=13,color=GOLD),rt=.8)
   self.show(Circle(radius=.17,color=GOLD).move_to(b.location(3)),txt('101 ≡ 3 (mod 7)',3.7,-1.6,24,MUTED,width=5),rt=.7)
  elif i==15:
   a=Space(13,-3.7,.5,1.4,True);g=standard().shift(RIGHT*6.7).scale(.7,about_point=[3.4,.4,0]);self.add(a,g)
   self.show(eq(r't^2\equiv-1\pmod p',-3.7,-1.6,37,width=6.5),eq(r'p=(a+bi)(a-bi)',3.4,-1.6,37,width=6.6),rt=1)
   self.show(eq(r'i^2=-1,\qquad(t+i)(t-i)=t^2+1',y=-2.65,size=36,width=13,color=GOLD),rt=1)
   self.play(Create(Arrow([-1.8,.5,0],[1.4,.5,0],color=GOLD)),run_time=.8)
  elif i==16:
   g=lattice(1,-3.3,.4,.38,2);self.add(g);f=eq(r'\mathbb Z[i]',3.3,1.3,44);self.add(f)
   for d in [2,5]:
    new=lattice(d,-3.3,.4,.38,2);self.morph(g,new,1);g=new
    self.play(Transform(f,eq(rf'\mathbb Z[\sqrt{{-{d}}}]',3.3,1.3,44,width=6.6)),run_time=.5)
   self.show(Arrow([-3.3,.4,0],[-2.92,.4,0],buff=0,color=BLUE),Arrow([-3.3,.4,0],[-3.3,.4+.38*np.sqrt(5),0],buff=0,color=PURPLE),eq(r'(\sqrt{-5})^2=-5',3.3,-.2,39),txt('가로 생성원 1 · 세로 생성원 √−5',3.3,-1.5,25,MUTED,width=6.7),rt=.8)
  elif i==17:
   d=5;o=(-3.3,.4);s=.32;g=norm_picture(d,*o,s,0);self.add(g)
   z=3+2j*np.sqrt(d);v=vector(z,MINT,o,s);self.play(Create(v),run_time=.6);cv=vector(z.conjugate(),PURPLE,o,s);self.play(TransformFromCopy(v,cv),run_time=.6)
   self.show(eq(r'(x+y\sqrt{-d})(x-y\sqrt{-d})',3.3,1.5,36,width=6.7),eq(r'=x^2+dy^2',3.3,.3,45,color=GOLD),rt=.7)
   newg=norm_picture(d,*o,s,1);self.play(ReplacementTransform(g,newg),Transform(v,vector(3+2j,MINT,o,s)),Transform(cv,vector(3-2j,PURPLE,o,s)),run_time=1.2)
   self.at(4);allbody=VGroup(*[m for m in self.mobjects if id(m) not in self.fixed_ids and isinstance(m,VMobject)]);self.cross(allbody,ending(),1)

for _i in range(1,18):globals()[f'Algebra{_i:02}']=type(f'Algebra{_i:02}',(Chapter,),{'index':_i,'__module__':__name__})
