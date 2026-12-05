"""164 s, seven independently replaceable Manim shots."""
import os,sys,json,textwrap
from pathlib import Path
from bisect import bisect_right
from manim import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from quantum_series.shared.theme import text
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('QCS_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30
config.background_color='#10151F'
INK,MUTED,BLUE,GREEN,GOLD,PURPLE,RED='#EEECE5','#95A1B3','#58BDD1','#89BC78','#EAC66E','#B697E6','#F37568'
def txt(s,y=0,size=32,color=INK,x=0,width=7.5):return text(s,x,y,size,color,width)
def eq(s,y=0,size=48,color=INK,x=0,width=7.5):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def mat(values,color=BLUE,label=None):
 cells=VGroup(*[VGroup(RoundedRectangle(width=.69,height=.69,corner_radius=.07,stroke_width=0,fill_color=color,fill_opacity=.13),eq(str(v),size=36,color=color,width=.6)) for row in values for v in row]).arrange_in_grid(rows=len(values),cols=len(values[0]),buff=.10)
 w,h=cells.width+.3,cells.height+.2
 brackets=VGroup(*[VMobject(color=color,stroke_width=2).set_points_as_corners([[s*(w/2-.12),h/2,0],[s*w/2,h/2,0],[s*w/2,-h/2,0],[s*(w/2-.12),-h/2,0]]) for s in [-1,1]])
 g=VGroup(cells,brackets)
 if label:g.add(eq(label,h/2+.5,34,color))
 g.cells=cells
 return g
A=[[1,2],[3,4]];B=[[2,1],[1,3]];C=[[4,7],[10,15]]
def vector(a,color=PURPLE):return mat([[v] for v in a],color)
def grid(n=6,color=BLUE):return VGroup(*[Square(.3,stroke_width=.5,stroke_color=color,fill_color=color,fill_opacity=.25) for _ in range(n*n)]).arrange_in_grid(rows=n,buff=.045)
def card(label,y,color=BLUE):
 return VGroup(RoundedRectangle(width=5.8,height=1.7,corner_radius=.18,stroke_color=color,stroke_opacity=.65,fill_color=color,fill_opacity=.06).move_to([0,y,0]),txt(label,y,30,color))
class FreivaldsScene(Scene):
 shot=0
 def setup(self):
  self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.caption_index=-2;self.records=[]
  self.header=VGroup(txt('MATHEMATICS  /  RANDOMIZED VERIFICATION',7.15,16,MUTED),Line([-3.7,6.65,0],[3.7,6.65,0],stroke_width=1,color=MUTED,stroke_opacity=.3),txt(self.info['title'],5.8,33))
  self.caption=VGroup().set_z_index(40);self.panel=Rectangle(width=8.5,height=2.4,fill_color=config.background_color,fill_opacity=1,stroke_width=0).move_to([0,-6,0]).set_z_index(39)
  self.add(self.header,self.panel,self.caption);self.caption.add_updater(self.update_caption);self.update_caption(self.caption)
 def update_caption(self,m,dt=0):
  i=bisect_right([s['start'] for s in DATA['sentences']],self.offset+self.time+1e-6)-1
  if i==self.caption_index:return
  self.caption_index=i;s=DATA['sentences'][i];lines=textwrap.wrap(s['text'],width=27)
  c=txt('\n'.join(lines),-6,30,width=7.35)
  assert c.get_bottom()[1]>-7.15 and c.get_top()[1]<-4.85
  self.records.append(dict(sentence=i+1,lines=len(lines),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
  m.become(c).set_z_index(40)
 def show(self,*o,run_time=.6):self.play(*[FadeIn(m,shift=UP*.08) for m in o],run_time=run_time)
 def to(self,t):
  f=round((t-self.offset-self.time)*30)
  if f<0:raise RuntimeError(f'overrun {self.offset+self.time} > {t}')
  if f:self.wait(f/30)
 def clear(self):
  o=[m for m in self.mobjects if m not in [self.header,self.panel,self.caption]]
  if o:self.play(*[FadeOut(m) for m in o],run_time=.35)
 def construct(self):
  getattr(self,f's{self.shot+1:02}')();self.to(self.info['end']);self.caption.clear_updaters()
  for m in self.mobjects:
   if m in [self.caption,self.panel] or (not m.width and not m.height):continue
   assert m.get_left()[0]>-4.4 and m.get_right()[0]<4.4,(self.shot,'width')
   assert m.get_bottom()[1]>-4.8 and m.get_top()[1]<7.9,(self.shot,'height')
  audit=Path(os.environ['QCS_AUDIT_DIR']);audit.mkdir(exist_ok=True,parents=True)
  (audit/f'{self.shot+1:02}.json').write_text(json.dumps(self.records),encoding='utf-8')
class Shot01(FreivaldsScene):
 shot=0
 def s01(self):
  pc=card('개인 컴퓨터',3.4);gpu=card('외부 GPU 서버',-1.2,GREEN);gpu[1].shift(UP*.45)
  self.show(pc,gpu);a=grid(color=BLUE).scale(.6).move_to([-1,1.7,0]);b=grid(color=GREEN).scale(.6).move_to([1,1.7,0]);self.show(a,b)
  self.play(a.animate.move_to([-1,-1.6,0]).scale(.5),b.animate.move_to([1,-1.6,0]).scale(.5),run_time=2);self.to(6)
  self.show(eq(r'A\times B',-2.8,45,GREEN));c=grid(color=GOLD).scale(.6).move_to([0,-1.6,0]);self.play(TransformFromCopy(VGroup(a,b),c),run_time=1)
  self.play(c.animate.move_to([0,1.6,0]),run_time=1.5);self.show(eq(r'AB\overset{?}{=}C',-.1,60,GOLD));self.to(11)
  recompute=txt('다시 계산해야 할까?',-3.9,34,RED);self.show(recompute);self.play(Indicate(pc,color=RED),run_time=1);self.to(17)
  self.play(FadeOut(recompute),FadeOut(a),FadeOut(b),gpu.animate.set_opacity(.25),run_time=.5)
  r=vector([1,0]).move_to([2.3,-2.7,0]);self.show(r,txt('무작위 벡터 하나로 검증',-4.2,31,PURPLE));self.to(24)
class Shot02(FreivaldsScene):
 shot=1
 def s02(self):
  a=mat(A,BLUE,'A').move_to([-2.6,2.6,0]);b=mat(B,GREEN,'B').move_to([0,2.6,0]);c=mat(C,GOLD,'C').move_to([2.6,2.6,0]);self.show(a,b,c,eq(r'AB\overset{?}{=}C',.1,55));self.to(29)
  calc=eq(r'1\times2+2\times1=4',-1.7,44,GOLD);self.show(calc)
  for inds,target in [([0,1],0),([0,1],1),([2,3],2),([2,3],3)]:
   self.play(Indicate(VGroup(*[a.cells[i] for i in inds]),color=BLUE),Indicate(c.cells[target],color=GOLD),run_time=.65)
  self.show(txt('모든 성분을 직접 계산',-3.5,30,RED));self.to(35);self.clear()
  r=vector([0,1]).move_to([0,2.8,0]);self.show(r,eq(r'r_i\in\{0,1\}',.6,49,PURPLE),txt('각 성분을 독립적으로 · 같은 확률로',-1.1,27,MUTED),txt('반환 결과 C가 확정된 뒤 선택',-2.2,26,MUTED))
  for xs in [[1,1],[0,0],[1,0]]:self.play(Transform(r,vector(xs).move_to([0,2.8,0])),run_time=.4)
  self.to(40);self.show(eq(r'ABr\overset{?}{=}Cr',-3.8,57));self.to(43);self.clear()
  old=eq(r'(AB)r',3.7,76);new=eq(r'A(Br)',1.8,76,PURPLE);self.show(old);self.play(TransformMatchingTex(old.copy(),new),run_time=1.4)
  br=VGroup(mat(B,GREEN),eq(r'\times',size=35),vector([1,0]),eq('=',size=35),vector([2,1],GOLD)).arrange(RIGHT,buff=.35).move_to([0,-.5,0]);self.show(br)
  self.play(br[0].cells[1].animate.set_opacity(.15),br[0].cells[3].animate.set_opacity(.15),run_time=.8);self.to(51)
  abr=VGroup(mat(A,BLUE),eq(r'\times',size=35),vector([2,1],GOLD),eq('=',size=35),vector([4,10],BLUE)).arrange(RIGHT,buff=.35).move_to([0,-3.1,0]);self.show(abr);self.to(55);self.clear()
  pair=VGroup(VGroup(eq('A(Br)',2,43,BLUE),vector([4,10],BLUE)),eq('=',size=45),VGroup(eq('Cr',2,43,GOLD),vector([4,10],GOLD))).arrange(RIGHT,buff=.8).move_to([0,1.4,0]);self.show(pair,txt('검증 통과',-2,38,GREEN),txt('두 행렬 대신 두 벡터 비교',-3.5,28,MUTED))
class Shot03(FreivaldsScene):
 shot=2
 def s03(self):
  self.show(eq(r'AB=C\ \Rightarrow\ A(Br)=Cr',4.1,45))
  for y,r,l in [(2.3,'(0,1)','(7,15)'),(.8,'(1,0)','(4,10)'),(-.7,'(1,1)','(11,25)')]:self.show(txt(f'r = {r}     {l} = {l}',y,28,GREEN))
  self.show(txt('어떤 벡터에서도 일치',-2.6,34,GREEN));self.to(66);self.clear()
  correct=mat(C,BLUE,'AB').move_to([-2,2.5,0]);wrong=mat([[5,6],[10,15]],GOLD,'C').move_to([2,2.5,0]);self.show(correct,wrong)
  for i in [0,1]:self.play(wrong.cells[i].animate.set_color(RED),run_time=.4)
  self.to(69);self.show(eq(r'E=C-AB=\begin{pmatrix}1&-1\\0&0\end{pmatrix}',-.4,48,RED),eq(r'Cr-A(Br)=Er',-2.2,45),txt('E는 증명용 · 실제 검증에서는 계산하지 않음',-4.1,23,MUTED));self.to(73);self.clear()
  formula=eq(r'r=(1,0)^T:\quad Er=(1,0)^T',3.8,41,RED);self.show(formula,txt('오류 검출',2.3,33,RED));self.to(75);self.clear()
  self.show(eq(r'r=(0,0)^T:\quad Er=0',3.8,47),txt('오류가 선택되지 않음',2.1,32,MUTED));self.to(77);self.clear()
  self.show(eq(r'r=(1,1)^T',4.1,49,PURPLE));plus=eq('+1',1.6,66,RED,x=-2);minus=eq('-1',1.6,66,PURPLE,x=2);self.show(plus,minus)
  self.play(plus.animate.move_to([-.3,1.6,0]),minus.animate.move_to([.3,1.6,0]),run_time=.7);self.play(FadeOut(plus,scale=.3),FadeOut(minus,scale=.3),FadeIn(eq('0',1.6,85,GREEN)),run_time=.6);self.to(80)
  self.show(eq(r'A(Br)=Cr=\begin{pmatrix}11\\25\end{pmatrix}',-.7,52),txt('잘못된 결과도 검증 통과',-3.1,34,GOLD))
class Shot04(FreivaldsScene):
 shot=3
 def s04(self):
  g=grid(6,MUTED).scale(1.6).move_to([0,2.4,0]);self.show(g,eq(r'E\ne0',-.3,61,RED));self.to(90)
  row=VGroup(*g[12:18]);self.play(Circumscribe(row,color=GOLD),run_time=.8);self.play(g[14].animate.set_fill(RED,opacity=.9),run_time=.5)
  self.show(eq(r'e_j\ne0',-1.4,52,RED),txt('나머지 벡터 성분은 모두 고정',-2.7,29,PURPLE),eq(r'(Er)_i=S+e_jr_j',-4,49));self.to(96);self.clear()
  top=eq(r'S+e_jr_j',4,65);left=eq('S',1.5,69,BLUE,x=-2);right=eq('S+e_j',1.5,69,RED,x=2)
  self.show(top);self.show(Arrow([0,3.3,0],[-2,2.2,0],color=MUTED),Arrow([0,3.3,0],[2,2.2,0],color=MUTED),left,right,eq('r_j=0',2.8,30,PURPLE,x=-2),eq('r_j=1',2.8,30,PURPLE,x=2),txt('각각 1/2',-.4,31,MUTED));self.to(102);self.clear()
  axis=NumberLine(x_range=[-3,3,1],length=6.6,include_numbers=True,font_size=26,color=MUTED).move_to([0,.6,0]);self.show(axis,DashedLine(axis.n2p(0)+DOWN*.5,axis.n2p(0)+UP*2,color=GREEN),txt('실수 예시: eⱼ = 1',4.4,27,MUTED))
  tracker=ValueTracker(-1.8)
  dots=always_redraw(lambda:VGroup(Dot(axis.n2p(tracker.get_value()),color=BLUE,radius=.12),Dot(axis.n2p(tracker.get_value()+1),color=RED,radius=.12),eq('S',size=38,color=BLUE).move_to(axis.n2p(tracker.get_value())+UP*.65),eq('S+e_j',size=38,color=RED).move_to(axis.n2p(tracker.get_value()+1)+UP*.65),Line(axis.n2p(tracker.get_value())+DOWN*.8,axis.n2p(tracker.get_value()+1)+DOWN*.8,color=PURPLE)))
  self.add(dots);self.show(eq(r'\text{distance}=|e_j|\ne0',-1.7,44,PURPLE))
  self.play(tracker.animate.set_value(0),run_time=1.3);self.play(tracker.animate.set_value(-1),run_time=1.3);self.show(txt('두 결과가 동시에 0일 수 없다',-3.5,33,GOLD));self.to(108);dots.clear_updaters();self.clear()
  self.show(txt('두 경우 중 많아야 하나만 0',3.7,34),eq(r'\Pr(Er=0\mid E\ne0)\leq\frac12',1.2,63,GOLD),txt('오류를 놓칠 확률 ≤ 50%',-1.1,36,GOLD),txt('정확한 산술 · 독립적이고 균등한 비트',-3.1,26,MUTED),txt('부동소수점 반올림 오차는 별도 처리',-4.2,23,MUTED))
class Shot05(FreivaldsScene):
 shot=4
 def s05(self):
  self.show(txt('잘못된 결과가 모두 통과할 확률의 상한',4.4,28,MUTED))
  for i,k in enumerate([1,2,3,4,5,10]):
   y=3-i*.9;w=4.4*2**(1-k)
   self.show(txt(f'{k}회',y,25,x=-3.1,width=.9),Rectangle(width=max(w,.012),height=.36,fill_color=RED,fill_opacity=.85,stroke_width=0).move_to([-2.3+w/2,y,0]),txt(f'{100*2**(-k):.4g}%',y,24,GOLD,x=3.1,width=1.2),run_time=.45)
  self.show(eq(r'P_{\mathrm{miss}}\leq2^{-k}',-3.2,65,GOLD),txt('매번 새로운 독립 무작위 벡터',-4.3,27,PURPLE))
class Shot06(FreivaldsScene):
 shot=5
 def s06(self):
  face=grid(5,BLUE).scale(1.2).move_to([-1.5,2.3,0]);layers=VGroup(*[face.copy().shift(RIGHT*.18*i+UP*.13*i) for i in range(6)])
  self.show(layers,eq('n^3',-.1,65,BLUE,x=-1.5),txt('고전적 행렬 곱셈',-1.2,27,BLUE,x=-1.5,width=3.5))
  plane=grid(5,PURPLE).scale(1.1).move_to([2.1,2.5,0]);self.show(plane,eq('n^2',-.1,65,PURPLE,x=2.1),txt('행렬 × 벡터',-1.2,27,PURPLE,x=2.1,width=3))
  self.to(127);self.show(eq(r'Br\quad A(Br)\quad Cr',-2.7,43),eq(r'3n^2=O(n^2)',-4.1,48,GOLD));self.to(132);self.clear()
  for j,n in enumerate([100,1000,10000]):
   if j:self.clear()
   self.show(eq(f'n={n:,}',4.1,52),txt('직접 계산: n³',2.6,29,BLUE),txt(f'{n**3:,}',1.5,38,BLUE),txt('검증 1회: 3n²',-.2,29,PURPLE),txt(f'{3*n*n:,}',-1.3,38,PURPLE),txt(f'곱셈 횟수 차이  {n/3:,.1f}배',-3.5,33,GOLD),run_time=.4)
   self.to([134,136,139][j])
  self.clear();self.show(txt("Freivalds’ Algorithm",2.7,42,GOLD),txt('프레이발즈 알고리즘',1.2,35,PURPLE),eq(r'A(Br)\overset{?}{=}Cr',-.5,63),txt('검증 1회 O(n²) · 독립 k회 O(kn²)',-2.7,27,MUTED),eq(r'P_{\mathrm{miss}}\leq2^{-k}',-4,43,GOLD),run_time=.5)
class Shot07(FreivaldsScene):
 shot=6
 def s07(self):
  rng=np.random.default_rng(17);bits=VGroup(*[txt(str(int(rng.integers(2))),size=34,color=PURPLE).move_to([rng.uniform(-3,3),rng.uniform(-.7,4.3),0]) for _ in range(16)])
  self.play(LaggedStart(*[FadeIn(b) for b in bits],lag_ratio=.04),run_time=1)
  row=VGroup(*[txt(str(v),size=31,color=PURPLE) for v in [1,0,0,1,0,1,1,0]]).arrange(RIGHT,buff=.5).move_to([0,2.4,0]);self.play(ReplacementTransform(bits,row),run_time=1.4)
  self.show(txt('무작위성',.6,35,PURPLE),Arrow([0,0,0],[0,-1.2,0],color=MUTED),txt('계산 비용을 줄이는 수학적 도구',-2.2,32,GOLD),eq(r'\Pr(\mathrm{miss})\leq2^{-k}',-3.9,49));self.to(152);self.clear()
  g=grid(6,BLUE).scale(1.4).move_to([-1.6,2.2,0]);v=VGroup(*[Square(.41,fill_color=GOLD,fill_opacity=.65,stroke_width=0) for _ in range(6)]).arrange(DOWN,buff=.075).move_to([2.4,2.2,0]);self.show(g,Arrow([.2,2.2,0],[1.7,2.2,0],color=MUTED))
  selected=VGroup(*[g[i] for i in range(36) if i%6 in [0,3,5]])
  self.play(g.animate.set_opacity(.2),run_time=.3);self.play(selected.animate.set_opacity(1),run_time=.4);self.play(TransformFromCopy(selected,v),run_time=1)
  self.show(eq(r'Mr=\sum_{j=1}^{n}r_jM_j',-.5,55),txt('열의 무작위 선형결합',-2.2,33,PURPLE),txt('적은 계산 · 수학적으로 제어하는 신뢰도',-3.8,28,GOLD));self.to(159)
  self.clear();self.show(txt('Randomized Algorithms',2.2,40,PURPLE),txt('확률적 알고리즘',.6,42),txt('무작위 선택으로 계산을 줄이고',-1.6,32),txt('오류 확률은 수학으로 제어한다',-2.8,32,GOLD))
