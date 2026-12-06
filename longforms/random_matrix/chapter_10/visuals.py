"""Two routes to the same spectral statistic: matrix operations and moments."""
from pathlib import Path
import importlib.util,json,textwrap
import numpy as np
from manim import *
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rm_common',R.parent/'chapter_00'/'visuals.py');common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
tx,eq,heat,arrow=common.tx,common.eq,common.heat,common.arrow
BG,BLUE,ORANGE,GOLD,INK,MUTED=common.BG,common.BLUE,common.ORANGE,common.GOLD,common.INK,common.MUTED
FW=128/9;config.frame_width=FW;config.frame_height=8;config.background_color=BG
D=np.load(R/'experiments.npz')
GREEN='#42b888';PURPLE='#a48cde'






TEAL='#36b5a5'
def scatter(vals,x,y,scale=.55,c=BLUE,r=.028):
 return VGroup(Line([x-2,y,0],[x+2,y,0],color=MUTED,stroke_width=1),Line([x,y-1.8,0],[x,y+1.8,0],color=MUTED,stroke_width=1),*[Dot([x+float(a)*scale,y+float(b)*scale,0],radius=r,color=c,fill_opacity=.65) for a,b in np.asarray(vals).T])
def mp_density(v,g=.5):
 a,b=(1-np.sqrt(g))**2,(1+np.sqrt(g))**2
 return np.sqrt(np.maximum(0,(b-v)*(v-a)))/(2*np.pi*g*np.maximum(v,1e-15))
def mpplot(signal=False,x=0,y=-.9,w=10,h=2.9):
 vals=D['signal_e'] if signal else D['noise_e'];edges=D['mp_bins'];den=np.histogram(vals,bins=edges)[0]/(len(vals)*.1);g=VGroup()
 def xx(v):return x-w/2+v/6.5*w
 for j,v in enumerate(den):
  hh=max(.001,float(v)*h);g.add(Rectangle(width=w/65,height=hh,stroke_width=0,fill_color=TEAL,fill_opacity=.33).move_to([xx((edges[j]+edges[j+1])/2),y+hh/2,0]))
 a,b=(1-np.sqrt(.5))**2,(1+np.sqrt(.5))**2
 g.add(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1),VMobject(color=TEAL,stroke_width=2.8).set_points_as_corners([[xx(v),y+float(mp_density(v))*h,0] for v in np.linspace(a,b,211)]),DashedLine([xx(b),y,0],[xx(b),y+h,0],color=TEAL,stroke_width=1.3))
 for v in [0,1,2,3,4,5,6]:g.add(tx(str(v),xx(v),y-.28,18,MUTED,w=.5))
 if signal:g.add(Dot([xx(float(vals[-1])),y,0],radius=.07,color=PURPLE),tx('구조의 후보',xx(float(vals[-1]))-.2,y+1,26,PURPLE,w=3))
 return g
def eigbars(vals,x,y,w=4,h=1,c=GOLD):
 g=VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1));st=w/len(vals)
 for i,v in enumerate(vals):
  hh=max(.001,float(v)*h);g.add(Rectangle(width=st*.7,height=hh,stroke_width=0,fill_color=c,fill_opacity=.8).move_to([x+(i-(len(vals)-1)/2)*st,y+hh/2,0]))
 return g
def levels(vals,x=0,y=0,w=2.3,h=3.3,c=GOLD):
 vals=np.asarray(vals);lo,hi=float(vals.min()),float(vals.max());g=VGroup()
 for v in vals:
  yy=y-h/2+(float(v)-lo)/(hi-lo)*h;g.add(Line([x-w/2,yy,0],[x+w/2,yy,0],color=c,stroke_width=2))
 return g
def spacing_axes(x=0,y=-1.4,w=9,h=3):
 return Axes(x_range=[0,4,1],y_range=[0,1.2,.3],x_length=w,y_length=h,axis_config=dict(include_tip=False,color=MUTED,stroke_width=1)).move_to([x,y+h/2,0])
def hist(ax,vals,c):
 edges=D['spacing_bins'];den=np.histogram(vals,bins=edges)[0]/(len(vals)*.125);g=VGroup()
 for i,v in enumerate(den):
  a=ax.c2p(edges[i],0);b=ax.c2p(edges[i+1],float(v));g.add(Rectangle(width=b[0]-a[0],height=max(.001,b[1]-a[1]),stroke_color=c,stroke_width=.6,fill_color=c,fill_opacity=.18).move_to([(a[0]+b[0])/2,(a[1]+b[1])/2,0]))
 return g
def spacing_curve(ax,beta=2):
 f=(lambda s:32/np.pi**2*s*s*np.exp(-4*s*s/np.pi)) if beta==2 else (lambda s:np.pi/2*s*np.exp(-np.pi*s*s/4))
 return VMobject(color=GOLD,stroke_width=2.3).set_points_as_corners([ax.c2p(s,f(s)) for s in np.linspace(0,4,161)])
def zeta_plane(x=2.7,y=.1):
 g=VGroup(Line([x-1.5,y-2,0],[x+1.5,y-2,0],color=MUTED,stroke_width=1),Line([x-1.5,y-2,0],[x-1.5,y+2.1,0],color=MUTED,stroke_width=1),DashedLine([x,y-2,0],[x,y+2.1,0],color=PURPLE,stroke_width=1))
 vals=D['zeros'][:11];lo,hi=float(vals[0]),float(vals[-1])
 for v in vals:g.add(Dot([x,y-1.8+(float(v)-lo)/(hi-lo)*3.5,0],radius=.05,color=PURPLE))
 g.add(eq(r'\operatorname{Re}s=\tfrac12',x,y-2.25,25,PURPLE,w=3),tx('Im s',x-1.2,y+2.35,20,MUTED,w=1.2));return g
def semi(x,y,w=3,h=1.1):
 pts=[[x+v*w/4,y+np.sqrt(max(0,4-v*v))/2*h,0] for v in np.linspace(-2,2,91)]
 return VGroup(Polygon(*[np.array(p) for p in pts],stroke_width=0,fill_color=BLUE,fill_opacity=.15),VMobject(color=BLUE,stroke_width=2.5).set_points_as_corners(pts),Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1))
def mpmini(x,y,w=3,h=1.7):
 a,b=(1-np.sqrt(.5))**2,(1+np.sqrt(.5))**2
 return VGroup(Line([x-w/2,y,0],[x+w/2,y,0],color=MUTED,stroke_width=1),VMobject(color=TEAL,stroke_width=2.5).set_points_as_corners([[x-w/2+v/3.2*w,y+float(mp_density(v))*h,0] for v in np.linspace(a,b,121)]))
class Chapter(MovingCameraScene):
 index=1
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1];self.target_duration=self.rec['duration_seconds'];self.audit=[]
  getattr(self,f'shot{self.index}')()
  if self.time<self.target_duration-1e-6:
   frames=round((self.target_duration-self.time)*float(config.frame_rate));self.wait((frames+1e-5)/float(config.frame_rate))
  assert abs(self.time-self.target_duration)<1/30+1e-6,(self.time,self.target_duration)
  (R/self.rec['directory']/'layout_audit.json').write_text(json.dumps(self.audit,indent=2),encoding='utf-8')
 def cam(self,x=0,y=0,w=FW):return self.camera.frame.animate.set(width=w).move_to([x,y,0])
 def ui(self):
  line=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines'][self.index-1]
  cap=VGroup(*[tx(s,size=25,w=12.3) for s in textwrap.wrap(line['text'],width=54,break_long_words=False,break_on_hyphens=False)]).arrange(DOWN,buff=.1).move_to([0,-3.35,0])
  self.audit.append(dict(left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
  base=VGroup(RoundedRectangle(width=13.25,height=1.08,corner_radius=.12,stroke_width=0,fill_color=BG,fill_opacity=.98).move_to([0,-3.35,0]),cap,tx('CHAPTER 10  /  RANDOM MATRIX THEORY',-3.9,3.63,16,MUTED,w=6),tx('무작위 행렬을 연구하는 이유',4.4,3.63,19,w=4),Line([-6.6,3.28,0],[6.6,3.28,0],color=MUTED,stroke_opacity=.24))
  self.fixed_ui=base.set_z_index(100);self.add(self.fixed_ui)
 def shot1(self):
  self.ui()
  for vals,x,c,name in zip([D['signal'],D['noise'],D['observed']],[-4.6,0,4.6],[GOLD,BLUE,PURPLE],['합성 신호','잡음','관측값의 합성 예시']):self.add(scatter(vals,x,.4,.4,c),tx(name,x,-1.9,25,c,w=4))
  self.add(eq('+',-2.3,.4,43),eq('=',2.3,.4,43),tx('설명용 합성 데이터',0,2.85,25,MUTED))
 def shot2(self):
  self.ui();vals=D['observed'];v=D['pca_v'][:,-1]
  self.add(scatter(vals,-3.8,.45,.55),tx('주성분: 분산이 가장 큰 방향',-3.8,2.85,24,GOLD,w=6),heat(D['pca_cov'],x=3.3,y=1.45,size=1.8,numbers=True),tx('표본 공분산행렬',3.3,2.85,24,TEAL,w=5))
  self.play(Create(Arrow([-3.8,.45,0],[-3.8+float(v[0])*2.8,.45+float(v[1])*2.8,0],buff=0,color=GOLD,stroke_width=4)),run_time=.9)
  self.play(FadeIn(eigbars(D['pca_e'],3.3,-1.25,w=3.6,h=.7)),run_time=.9)
  self.add(eq(r'C=\frac1{m-1}X_cX_c^\top,\qquad Cv_k=\lambda_kv_k',0,-2.05,30,TEAL),tx('중심화한 데이터 · 고유값은 해당 방향의 표본분산',0,-2.72,19,MUTED))
 def shot3(self):
  self.ui();self.add(heat(D['x_block'],x=-4.7,y=.6,size=2.1),tx('독립 N(0,1) 표본',-4.7,2.6,24,BLUE,w=3.6),arrow([-3.2,.6,0],[-2,.6,0]),mpplot(False,x=1.5,y=-.7,w=8,h=2.7))
  self.add(eq(r'\Sigma=I\quad\ne\quad C_{\mathrm{sample}}',0,-2.2,34,GOLD),tx('변수 p = 300 · 표본 m = 601 · 표본평균 제거',0,-2.7,22,MUTED))
 def shot4(self):
  self.ui();v=D['tiny_v'][:,-1];self.add(scatter(D['tiny'],-2.7,.3,.8),tx('독립 잡음의 표본 25개',-2.7,2.85,26,BLUE,w=6))
  self.play(Create(Arrow([-2.7,.3,0],[-2.7+v[0]*2.3,.3+v[1]*2.3,0],buff=0,color=GOLD,stroke_width=4)),run_time=.8)
  self.add(tx('모집단 공분산 I',3.3,2.3,28,TEAL,w=5),eq(r'\lambda_{\max}='+f'{D["tiny_e"][-1]:.3f}',3.3,1.1,36,GOLD,w=5),eq(r'\lambda_{\min}='+f'{D["tiny_e"][0]:.3f}',3.3,.1,36,BLUE,w=5),tx('표본에서 생긴 큰 분산의 방향',3.3,-1.15,25,MUTED,w=5.5),tx('큰 표본 주성분이 곧 의미 있는 신호라는 뜻은 아니다',0,-2.6,25,GOLD))
 def shot5(self):
  self.ui();self.add(mpplot(False),tx('마르첸코–파스투르 법칙',0,2.85,29,TEAL),eq(r'\gamma=\frac p{m-1}=\frac12,\quad\lambda_\pm=(1\pm\sqrt\gamma)^2',0,-2.1,33,TEAL))
  self.add(tx('극한 지지구간 약 [0.086, 2.914] · 실제 잡음 고유값 히스토그램',0,-2.65,21,MUTED))
 def shot6(self):
  self.ui();g=mpplot(False);self.add(g,tx('적합한 잡음 모형을 기준으로 비교',0,2.85,28,TEAL))
  self.play(Transform(g,mpplot(True)),run_time=1.6)
  self.add(tx('독립 잡음 + 한 방향의 모집단 분산 구조',0,-2.05,26,PURPLE),tx('경계 밖의 고유값은 후보 · 유한 표본 변동과 모형 가정도 검토',0,-2.65,22,MUTED))
 def shot7(self):
  self.ui();self.add(mpmini(-3.7,.1,4,2),tx('데이터 분석',-3.7,2.5,30,TEAL),arrow([-.7,.5,0],[.8,.5,0]),eq(r'H\psi_k=E_k\psi_k',3.6,.6,42,GOLD,w=6),tx('양자역학',3.6,2.5,30,GOLD))
 def shot8(self):
  self.ui();rng=np.random.default_rng(10);parts=VGroup(*[Dot([-4.7+a*.5,.7+b*.5,0],radius=.1,color=BLUE if j%2 else ORANGE,fill_opacity=.65) for j,(a,b) in enumerate(rng.standard_normal((24,2)))])
  self.add(parts,tx('다입자 상호작용 개념도',-4.7,2.85,24,MUTED,w=4),heat(D['hamiltonian']*np.sqrt(300),x=0,y=.7,size=2.5),levels(D['energy_e'][140:153],4.7,.7,w=2.5,h=3),arrow([-3,.7,0],[-1.7,.7,0]),arrow([1.7,.7,0],[3,.7,0]))
  self.add(eq(r'H\psi_k=E_k\psi_k',0,-1.7,43,GOLD),tx('에너지 준위는 해밀토니안의 고유값 · 여기서는 모형의 임의 단위',0,-2.6,24,MUTED))
 def shot9(self):
  self.ui();self.add(heat(D['hamiltonian']*np.sqrt(300),x=-3.5,y=.5,size=2.8),levels(D['energy_e'][140:153],3.5,.5,h=3.3),arrow([-1.5,.5,0],[1.3,.5,0]),tx('위그너의 원자핵 스펙트럼 모형화',0,2.85,29,GOLD))
  self.add(tx('미세한 상호작용의 정확한 계산 → 스펙트럼의 통계적 성질',0,-1.85,26,MUTED),tx('대칭성과 같은 양자수의 준위들을 구분해 모형화한다',0,-2.6,24,MUTED))
 def shot10(self):
  self.ui();ax=spacing_axes();self.add(ax,hist(ax,D['goe_spacing'],TEAL));self.play(Create(spacing_curve(ax,1)),run_time=1)
  for x in [0,1,2,3,4]:self.add(tx(str(x),*(ax.c2p(x,0)[:2]+[0,-.25]),size=18,c=MUTED,w=.5))
  self.add(tx('개별 준위의 정확한 값보다 간격의 통계',0,2.85,29,GOLD),tx('실수 대칭 모형의 실제 간격 · 골드: GOE 간격 근사',0,-2.25,24,TEAL),tx('복잡한 계의 모든 스펙트럼에 무조건 적용되는 것은 아님',0,-2.7,20,MUTED))
 def shot11(self):
  self.ui();self.add(levels(D['energy_e'][140:153],-3.5,.2,h=3.6),zeta_plane(3.5,.2),tx('에너지 준위',-3.5,2.85,27,GOLD),tx('제타함수의 영점',3.5,2.85,27,PURPLE),eq(r'\zeta(s)=0',0,.5,41,PURPLE,w=3))
  self.add(tx('전혀 다른 두 대상 사이에서 발견된 통계적 유사성',0,-2.65,24,MUTED))
 def shot12(self):
  self.ui();self.add(zeta_plane(-3.3,.1),eq(r'\zeta\!\left(\frac12+i\gamma_k\right)=0',3,.9,40,PURPLE,w=6),tx('함수에 의해 결정된 값',3,2.4,28,PURPLE,w=6),tx('난수로 생성한 점이 아니다',3,-.3,28,MUTED,w=6))
  self.add(tx('표시된 것은 수치 계산한 임계선 위의 영점들',0,-2.65,23,MUTED))
 def shot13(self):
  self.ui();ax=spacing_axes(y=-1.3,h=3);self.add(ax,hist(ax,D['gue_spacing'],BLUE),hist(ax,D['zeta_spacing'],PURPLE));self.play(Create(spacing_curve(ax,2)),run_time=1)
  self.add(tx('GUE: 실제 복소 에르미트 고유값',-3.2,2.85,24,BLUE,w=6.3),tx('제타: 실제 계산한 영점의 허수부',3.2,2.85,24,PURPLE,w=6.3))
  for x in [0,1,2,3,4]:self.add(tx(str(x),*(ax.c2p(x,0)[:2]+[0,-.25]),size=18,c=MUTED,w=.5))
  self.add(tx('각각 평균 밀도로 간격 정규화 · 골드: GUE 근사 비교곡선',0,-2.15,23,GOLD),tx('GUE n300 × 100회 / 영점 1001–6001번의 5,000개 간격',0,-2.7,20,MUTED))
 def shot14(self):
  self.ui();self.add(heat(np.abs(D['gue_h'])*np.sqrt(300),x=-4,y=.5,size=2.4),eq(r'\zeta(s)',4,.5,60,PURPLE,w=4),DashedLine([-2.3,.5,0],[2.3,.5,0],color=MUTED,stroke_width=1.5),eq('?',0,.5,52,GOLD))
  self.add(tx('수치 실험의 강한 증거 · 제한된 범위의 수학적 결과',0,2.7,27,BLUE),tx('일반적인 GUE 간격 통계의 연결은 아직 완전한 정리가 아니다',0,-1.65,27,PURPLE),tx('이 관찰이 리만 가설을 증명하는 것은 아니다',0,-2.6,24,MUTED))
 def shot15(self):
  self.ui();self.add(mpplot(True),tx('데이터 분석: 무작위성은 비교의 기준',0,2.85,29,TEAL),tx('가정한 잡음만으로 설명하기 어려운 구조의 후보를 탐색',0,-2.25,26,PURPLE))
 def shot16(self):
  self.ui();self.add(levels(D['energy_e'][142:151],-4.7,.7,h=2.9),eq(r'\zeta(s)=0',-4.7,-1.65,35,PURPLE,w=4),heat(np.real(D['gue_h'])*np.sqrt(300),x=0,y=.7,size=2.3),arrow([-3,.7,0],[-1.6,.7,0]),arrow([1.6,.7,0],[3,.7,0]))
  ax=spacing_axes(x=4.7,y=-.7,w=3,h=2.5);self.add(ax,spacing_curve(ax,2),tx('복잡하거나 결정론적인 연구 대상',-3.3,2.85,27,GOLD,w=6.4),tx('통계적 모형으로 이해',3.6,2.85,27,BLUE,w=6),tx('물리학·정수론: 대상의 세부 값이 아닌 통계적 구조를 연구',0,-2.6,25,MUTED))
 def shot17(self):
  self.ui();self.add(heat(D['hamiltonian']*np.sqrt(300),x=0,y=1.3,size=2),tx('무작위성 자체가 연구할 수 있는 수학적 구조',0,2.85,29,INK))
  self.play(Create(arrow([-.7,.1,0],[-4.5,-.65,0],BLUE)),Create(arrow([0,.1,0],[0,-.65,0],TEAL)),Create(arrow([.7,.1,0],[4.5,-.65,0],PURPLE)),run_time=.9)
  self.add(semi(-4.5,-1.9,3,1),mpmini(0,-1.9,3,1.3))
  ax=spacing_axes(x=4.5,y=-1.9,w=3,h=1.4);self.add(ax,spacing_curve(ax,2),tx('극한 분포',-4.5,-2.45,25,BLUE,w=3.5),tx('정보 탐색의 기준',0,-2.45,25,TEAL,w=4),tx('간격의 통계',4.5,-2.45,25,PURPLE,w=3.5))
