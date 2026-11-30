"""Narration-driven object choreography for all 41 scenes.

Each animation ends at a supplied absolute time. Geometry, equations and colour
semantics reuse visuals.py; no camera shake or decorative ambient motion.
"""
from visuals import *
from fractions import Fraction


def trace(points,c=BLUE,width=3):
 return line(points,c,width)

def ring(m,c=GOLD,buff=.13):
 return SurroundingRectangle(m,buff=buff,color=c,stroke_width=2,corner_radius=.06)

def phase_axes(cx,cy=.1,r=1.55):
 return VGroup(Line(p(cx-r-.2,cy),p(cx+r+.2,cy),color=MUTED,stroke_width=1),Line(p(cx,cy-r-.2),p(cx,cy+r+.2),color=MUTED,stroke_width=1),Circle(radius=r,color=MUTED,stroke_opacity=.45,stroke_width=1).move_to(p(cx,cy)))

def strip(s,x=0,y=0,width=10,h=.65):
 # One child per material, so copies can actually follow the substitution rule.
 w=width/len(s)
 return VGroup(*[blocks(c,x-width/2+(k+.5)*w,y,w,h,letters=w>.35) for k,c in enumerate(s)])


class AnimatedScene(FilmScene):
 def construct(self):
  self.rec=json.loads((R/'manifest.json').read_text(encoding='utf-8'))[self.index-1]
  self.start=self.rec['start'];self.end=self.start+self.rec['duration_seconds'];self.audit=[];self.events=[]
  chapter=max((c for c in CHAPTERS if c[0]<=self.start),key=lambda c:c[0])
  title='문제를 설명하는 수의 표현' if self.index==41 else self.rec['title']
  self.header=VGroup(tx('PRECISION / STRUCTURE',-4.6,3.61,16,MUTED,w=4.2),tx(chapter[1],3.8,3.61,20,MUTED,w=5.5),Line(p(-6.45,3.24),p(6.45,3.24),color=MUTED,stroke_width=1,stroke_opacity=.25),tx(title,0,2.82,27,w=12))
  self.add(self.header)
  getattr(self,f'scene_{self.index:02d}')()
  missing=round((self.end-self.start)*config.frame_rate)-round(self.time*config.frame_rate)
  assert missing>=0,(self.index,self.time,self.end-self.start)
  if missing:
   assert missing<=config.frame_rate,(self.index,'unexplained hold',missing)
   self.wait(missing/config.frame_rate)
  self.audit_now(self.end)
  self.save_audit()
  report=dict(scene=self.index,start=self.start,end=self.end,events=self.events,animated_seconds=sum(e['end']-e['start'] for e in self.events),duration=self.end-self.start)
  assert report['animated_seconds']>=.90*report['duration'],report
  (R/self.rec['directory']/'animation_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

 def at(self,target,*animations,label='',linear_motion=False):
  fps=config.frame_rate;now=round(self.time*fps);finish=round((target-self.start)*fps);frames=finish-now
  assert frames>0,(self.index,target,self.time)
  assert animations,(self.index,target,'missing explanatory motion')
  begin=self.start+now/fps
  self.play(*animations,run_time=frames/fps,rate_func=linear if linear_motion else smooth)
  self.events.append(dict(start=begin,end=self.start+finish/fps,explanation=label or type(animations[0]).__name__))
  self.audit_now(target)

 def audit_now(self,t):
  body=Group(*[m for m in self.mobjects if m is not self.header and not isinstance(m,ValueTracker)])
  if not body.get_all_points().size:return
  b=[float(body.get_left()[0]),float(body.get_right()[0]),float(body.get_bottom()[1]),float(body.get_top()[1])]
  assert b[0]>=-6.72 and b[1]<=6.72 and b[2]>=-3.60 and b[3]<=2.46,(self.index,t,b)
  self.audit.append(dict(time=t,bounds=b))

 def erase(self,target,label='다음 설명 대상으로 전환'):
  body=Group(*[m for m in self.mobjects if m is not self.header and not isinstance(m,ValueTracker)])
  self.at(target,FadeOut(body),label=label)

 def reveal(self,target,*objects,label='대상 구성'):
  self.at(target,LaggedStart(*[Create(m) if isinstance(m,(Line,VMobject)) and not isinstance(m,(Text,MathTex,VGroup)) else FadeIn(m,shift=UP*.15) for m in objects],lag_ratio=.12),label=label)

 def clocked(self,target,tracker,value,label):
  self.at(target,tracker.animate.set_value(value),label=label,linear_motion=True)

 def scene_01(self):
  cells=VGroup(*[box(f'{((r*4+c)*.137+.125)%1:.3f}',-5.1+c*.72,1.4-r*.72,.65,.65,MUTED) for r in range(4) for c in range(4)])
  self.at(3,LaggedStart(*[FadeIn(m,shift=UP*.18) for m in cells],lag_ratio=.10),label='행렬 원소를 순차적으로 채움')
  row=ring(VGroup(*cells[4:8]),BLUE);column=VGroup(*[Dot(p(-2.6,1.4-j*.72),color=BLUE) for j in range(4)])
  self.at(4.5,Create(row),LaggedStart(*[FadeIn(m) for m in column],lag_ratio=.2),label='행·열의 곱셈 입력 선택')
  selected=cells[6];detail=box('0.618033988…',2,.6,5.6,1.2,BLUE)
  self.at(6,TransformFromCopy(selected,detail),FadeOut(row),FadeOut(column),label='하나의 원소를 확대')
  values=VGroup(*[tx(v,2,-.65,31,BLUE,w=6) for v in ['0.6','0.618','0.618034']]);current=values[0]
  self.reveal(8,current,label='유효 자릿수의 시작')
  self.at(10,ReplacementTransform(current,values[1]),label='자릿수를 늘려 근사 갱신');current=values[1]
  axis=NumberLine(x_range=[.60,.64,.01],length=6,include_ticks=True,include_numbers=False,color=MUTED).move_to(p(2,-1.6));exact=axis.n2p(.618033988)
  moving=Dot(axis.n2p(.600),color=BLUE);error=Line(moving.get_center(),exact,color=RED,stroke_width=5)
  self.at(12,Create(axis),FadeIn(moving),Create(error),ReplacementTransform(current,values[2]),label='수직선에서 실제 값과의 거리 감소')
  self.at(14,moving.animate.move_to(exact),error.animate.put_start_and_end_on(exact+p(-.004,0),exact),Write(tx('Higher Precision → Higher Accuracy?',0,-2.65,28,GOLD)),label='수치 오차 감소와 질문 제시')

 def scene_02(self):
  old=self.frame(24);rows=VGroup(*list(old)[:-2]);legend=old[-2];foot=old[-1]
  self.at(19,LaggedStart(*[FadeIn(m,shift=RIGHT*.1) for m in rows[:34]],lag_ratio=.025),label='FP32를 부호·지수·가수 bit로 분해')
  self.at(23,LaggedStart(*[FadeIn(m,shift=DOWN*.1) for m in rows[34:]],lag_ratio=.03),FadeIn(legend),FadeIn(foot),label='더 짧은 bit 표현을 같은 크기로 비교')
  marker=Rectangle(width=9.1,height=.57,color=GOLD,stroke_width=2).move_to(p(.44,1.8))
  self.at(26,Create(marker),label='32 bit 저장 단위를 선택')
  small=marker.copy().stretch_to_fit_width(1.1).move_to(p(-3.46,-1.08))
  self.at(29,Transform(marker,small),label='4 bit 표현으로 저장량 감소 추적')
  self.erase(30,label='수치 오차와 모델 결과의 기준 분리')
  outcomes=self.frame(34);self.reveal(32,*outcomes,label='성능 결과 비교의 기준선 구성')
  # Bars grow from the baseline; heights remain explicitly conceptual.
  bars=[m for m in outcomes if isinstance(m,Rectangle)]
  self.at(35,AnimationGroup(*[GrowFromEdge(m,DOWN) for m in bars],lag_ratio=.15),label='낮음·동등·높음의 가능한 결과를 비교')
  self.at(38,Succession(*[Indicate(outcomes[j],color=c,scale_factor=1.05) for j,c in [(3,RED),(6,BLUE),(9,GREEN)]]),label='특정 조건에 따라 결과가 달라짐')

 def scene_03(self):
  original=self.frame(43);ax=original[0];dots=VGroup(*list(original)[1:30]);overfit=original[30];trend=original[31]
  self.reveal(39,ax,*list(original)[32:],label='관측 데이터의 좌표와 조건')
  self.at(43,LaggedStart(*[FadeIn(m,shift=UP*.2) for m in dots],lag_ratio=.07),label='노이즈를 가진 관측값을 순차 표시')
  self.at(46,Create(overfit),label='작은 데이터 변동까지 따라가는 함수')
  self.at(48,Create(trend),overfit.animate.set_opacity(.3),label='전체 경향과 관측 오차를 분리')
  self.erase(49)
  comparison=self.frame(53);self.reveal(51,*comparison,label='같은 16 bit의 두 표현 방식')
  ranges=VGroup(Line(p(-5,-2.3),p(-1,-2.3),color=BLUE),Line(p(1,-2.3),p(5,-2.3),color=GREEN))
  self.at(54,Create(ranges),label='지수 영역이 담당하는 표현 범위')
  self.at(57,ranges[0].animate.stretch(1.22,0),ranges[1].animate.stretch(.70,0),Indicate(comparison[1],color=BLUE),Indicate(comparison[3],color=GREEN),label='지수·가수 배분의 차이를 비교')

 def scene_04(self):
  a=tx('Higher Precision',0,1.2,40,BLUE);b=tx('Better Representation',0,-1,40,GOLD)
  self.at(59,Write(a),label='정밀도 질문 제시')
  self.at(61,TransformFromCopy(a,b),Write(tx('vs.',0,.1,25,MUTED)),label='수의 표현 방식이라는 다른 기준')
  self.at(64,a.animate.scale(.8).set_opacity(.35),b.animate.move_to(p(0,.1)).scale(1.12),Write(tx('How should we represent it?',0,-2.5,28,GOLD)),label='표현 방법으로 질문의 초점 이동')

 def scene_05(self):
  pi=eq(r'\pi',0,1.9,58,GOLD);left=box('Series',-3,-.1,4.7,1.7,BLUE);right=box('Rotation',3,-.1,4.7,1.7,GOLD)
  self.reveal(66,pi,left,right,label='동일한 π를 위한 두 경로')
  self.at(68,Create(arrow((0,1.3),(-3,.7))),Create(arrow((0,1.3),(3,.7))),Write(eq(r'\sum a_k',-3,-1.8,48,BLUE)),Write(eq(r'e^{ix}=-1',3,-1.8,45,GOLD)),label='급수와 회전의 기준을 나란히 연결')
  terms=VGroup(*[eq(s,-4.3+j*1.2,-.1,25,BLUE,w=1) for j,s in enumerate(['a_0','+a_1','+a_2'])])
  self.at(71,LaggedStart(*[FadeIn(m,shift=RIGHT*.2) for m in terms],lag_ratio=.3),left[1].animate.move_to(p(-3,.48)).scale(.75),label='추드노프스키의 급수 항 구성')
  self.at(74,Indicate(terms,color=BLUE,scale_factor=1.05),right.animate.set_opacity(.35),label='첫 번째 알고리즘에 주의 집중')

 def scene_06(self):
  formula=self.frame(75)[0];self.at(77,Write(formula),label='정수·팩토리얼로 이루어진 급수 표시')
  simple=eq(r'\frac1\pi=C(a_0+a_1+a_2+\cdots)',0,1.65,45)
  self.at(79,ReplacementTransform(formula,simple),label='각 항을 더하는 계산 구조로 축약')
  last=None
  for t,k in [(81,1),(84,2),(87,3)]:
   digits=tx(['3.1415926535897…','3.141592653589793238462643383…','3.141592653589793238462643383279502884197…'][k-1],0,.1,30,BLUE,w=11.6)
   count=tx(f'{k} term'+('s' if k>1 else ''),0,-1.05,25,MUTED)
   self.at(t,Write(digits) if last is None else ReplacementTransform(last[0],digits),FadeIn(count) if last is None else ReplacementTransform(last[1],count),label=f'{k}개 항으로 확보되는 자릿수 증가')
   last=(digits,count)
  self.at(89,Write(self.foot('항 하나당 약 14자리 · 회전은 직접적인 근사 기준이 아님')),Create(ring(simple,GOLD)),label='급수의 계산 기준과 회전의 역할을 구분')

 def rotation(self,cx=0,r=1.8):
  theta=ValueTracker(0);origin=p(cx,.2)
  c=circle(cx,.2,r);radius=always_redraw(lambda:Line(origin,origin+r*p(math.cos(theta.get_value()),math.sin(theta.get_value())),color=BLUE,stroke_width=3));point=always_redraw(lambda:Dot(origin+r*p(math.cos(theta.get_value()),math.sin(theta.get_value())),color=BLUE,radius=.075))
  self.add(theta);return theta,c,radius,point

 def scene_07(self):
  theta,c,radius,point=self.rotation();self.reveal(92,c,radius,point,label='복소평면의 단위원 구성')
  self.at(94,Write(eq(r'e^{ix}=\cos x+i\sin x',0,-2.3,38)),label='실수·허수 좌표와 회전을 연결')
  arc=always_redraw(lambda:Arc(radius=1.8,start_angle=0,angle=max(theta.get_value(),.001),color=GOLD,stroke_width=3).shift(p(0,.2)));self.add(arc)
  self.clocked(100,theta,PI,'각도가 증가하며 점이 단위원 반대편으로 회전')
  self.at(102,Write(eq(r'e^{i\pi}=-1',0,2.05,42,GOLD)),FadeIn(tx('−1',-2.08,-.15,26,GOLD)),label='반 바퀴 회전의 목표 상태 확인')
  for m in [arc,radius,point]:m.clear_updaters()

 def scene_08(self):
  theta,c,radius,point=self.rotation(-2.6,1.75);theta.set_value(2.5);self.add(c,radius,point)
  target=Dot(p(-4.35,.2),color=GOLD);residual=always_redraw(lambda:Line(target.get_center(),point.get_center(),color=RED,stroke_width=4))
  initial=eq(r'x_0=2.5',3.3,1.7,38,BLUE)
  self.reveal(105,target,initial,label='π 근처의 초기 각도와 목표 위치')
  self.at(109,Create(residual),Write(eq(r'x_{n+1}=x_n-\frac{\sin x_n}{\cos x_n}',3.3,.3,35,w=5.5)),label='현재 위치에서 −1까지의 회전 잔차')
  x=2.5
  for end in [111,113,116]:
   x-=math.tan(x);self.clocked(end,theta,x,'잔차로 뉴턴 보정하여 목표 위치에 접근')
  self.at(119,Write(eq(r'|x-\pi|\quad\ne\quad|e^{ix}+1|',2.6,-1.6,32,w=6.8)),Write(self.foot('동일한 값에 수렴 · 수치 오차와 회전 잔차는 다른 해석')),label='두 오차의 의미를 구별')
  inset=VGroup(RoundedRectangle(width=3.4,height=1.2,corner_radius=.08,color=RED).move_to(p(3.3,1.7)),Line(p(2.1,1.7),p(4.4,1.7),color=RED,stroke_width=5),tx('Residual · magnified',3.3,.85,20,RED,w=3.7))
  self.at(123,FadeOut(initial),FadeIn(inset),label='작아져 보이지 않는 잔차를 별도 확대 도식으로 표시')
  self.at(126,inset[1].animate.put_start_and_end_on(p(3.2,1.7),p(3.4,1.7)),Write(tx('별도 축척',3.3,2.3,17,MUTED)),label='잔차 크기의 감소를 확대 도식으로 해석')
  for m in [radius,point,residual]:m.clear_updaters()

 def scene_09(self):
  bar=Line(p(-4,.7),p(4,.7),color=RED,stroke_width=6);value=eq(r'10^{-3}',0,1.6,44,RED);self.add(bar,value)
  for t,s,w in [(127.4,r'10^{-6}',4),(128.7,r'10^{-9}',1.8),(130,r'10^{-12}',.5)]:
   new=eq(s,0,1.6,44,RED);self.at(t,bar.animate.put_start_and_end_on(p(-w/2,.7),p(w/2,.7)),ReplacementTransform(value,new),label='허용 오차를 얼마나 작게 만들 것인가');value=new
  self.at(131,Write(tx('How much precision do we need?',0,-1.25,34,GOLD)),label='수학적 가능성에서 실제 필요로 질문 전환')

 def scene_10(self):
  orbits=VGroup(*[Ellipse(width=r*2,height=r*.75,color=MUTED,stroke_width=1).move_to(p(0,.6)) for r in [1.2,2.1,3.1,4.1]])
  sun=Dot(p(0,.6),radius=.25,color=GOLD);probe=Triangle(color=BLUE,fill_opacity=1).scale(.12).move_to(p(1,.8));route=trace([p(x,.6+.06*x*x) for x in np.linspace(1,4.8,100)],GREEN,2)
  self.reveal(134,orbits,sun,probe,label='행성 간 항법의 계산 대상')
  self.at(138,MoveAlongPath(probe,route),Create(route),Write(eq(r'\pi\approx3.141592653589793',0,-1.8,40,BLUE)),label='우주선 경로와 소수점 아래 15자리')
  self.erase(139)
  universe=Circle(radius=1.55,color=BLUE).move_to(p(-3.4,.3));atom=Circle(radius=.25,color=GOLD).move_to(p(3.3,.3))
  self.reveal(142,universe,atom,tx('Observable universe',-3.4,2.1,23,BLUE,w=5),tx('Hydrogen atom',3.3,1.2,23,GOLD,w=5),label='서로 다른 확대 화면의 두 규모')
  self.at(147,Create(arrow((-1.6,.3),(2.6,.3))),Write(tx('37 decimal places',0,-1.2,32,GOLD)),Write(self.foot('별도 축척의 개념도 · NASA/JPL')),label='우주 규모 원 둘레에도 충분한 유한 자릿수')
  relation=eq(r'|\Delta C|=2r|\Delta\pi|',0,-2.2,42)
  self.at(151,Write(relation),label='반지름이 수치 오차를 결과로 증폭하는 관계')
  self.at(154,Indicate(relation,color=GOLD,scale_factor=1.04),universe.animate.scale(1.10),atom.animate.scale(.8),label='문제의 규모와 허용 오차가 정밀도를 결정')

 def scene_11(self):
  layout=self.frame(155);self.reveal(157,*list(layout)[:2],label='문제에서 허용 오차 기준으로 분기')
  self.reveal(161,*list(layout)[2:],label='수학적 구조도 근사법 선택의 입력으로 합류')
  self.erase(162)
  theta,c,radius,point=self.rotation(-3,1.4);self.add(c,radius,point)
  waveform=trace([p(x,.2+1.4*math.sin(x*1.4)) for x in np.linspace(-.5,5.7,160)],GREEN)
  self.at(166,theta.animate.set_value(TAU),Create(waveform),label='회전 좌표에서 주기적 파형을 생성',linear_motion=True)
  projection=always_redraw(lambda:DashedLine(point.get_center(),p(.3,point.get_y()),color=GOLD,stroke_width=1.5));self.add(projection)
  self.clocked(171,theta,TAU*2,'회전의 수직 좌표가 진동으로 이어짐')
  for m in [radius,point,projection]:m.clear_updaters()

 def scene_12(self):
  clock=ValueTracker(0);self.add(clock)
  def spring():
   x=2*math.cos(clock.get_value())+.5
   pts=[p(-5,.9)]+[p(xx,.9+(.25 if j%2 else -.25)) for j,xx in enumerate(np.linspace(-4.8,x-.2,20))]+[p(x,.9)]
   return VGroup(trace(pts,INK,2),box('m',x+.45,.9,.9,.9,BLUE))
  dynamic=always_redraw(spring);self.add(dynamic,Line(p(-5,0),p(5.5,0),color=MUTED,stroke_width=1))
  self.clocked(176,clock,4,'주기적 움직임을 용수철 진동으로 연결')
  self.clocked(180,clock,9,'마찰 없는 질량의 좌우 운동')
  self.add(eq(r'E=\tfrac12v^2+\tfrac12x^2=\mathrm{constant}',0,2.05,38))
  for y,c,label in [(-.7,BLUE,'Kinetic'),(-1.4,GOLD,'Potential'),(-2.1,GREEN,'Total')]:self.add(tx(label,-4,y,24,c,w=3))
  def bars():
   kinetic=math.sin(clock.get_value())**2
   return VGroup(*[Rectangle(width=max(.015,6*h),height=.36,stroke_width=0,fill_color=c,fill_opacity=1).move_to(p(-1+3*h,y)) for y,h,c in [(-.7,kinetic,BLUE),(-1.4,1-kinetic,GOLD),(-2.1,1,GREEN)]])
  energies=always_redraw(bars);self.add(energies);self.clocked(186,clock,17,'운동·위치 에너지 교환과 일정한 총에너지')
  self.clocked(189,clock,21,'연속적인 실제 운동을 관찰')
  samples=VGroup(*[Dot(p(-4.7+k*.5,-2.75+.15*math.sin(k)),color=BLUE,radius=.045) for k in range(20)])
  self.at(193,clock.animate.set_value(26),LaggedStart(*[FadeIn(m) for m in samples],lag_ratio=.1),label='유한 시간 간격으로 운동을 표본화',linear_motion=True)
  dynamic.clear_updaters();energies.clear_updaters()

 def scene_13(self):
  equations=self.frame(194);self.reveal(197,*list(equations)[:2],label='두 적분 방식의 시작')
  self.reveal(200,*list(equations)[2:4],label='오래된 x와 v로 두 값을 계산하는 Explicit Euler')
  self.reveal(202,*list(equations)[4:],label='갱신한 v를 다음 x에 쓰는 의존 관계')
  self.erase(202.5)
  for x,c,name in [(-3.3,RED,'Explicit Euler'),(3.3,GREEN,'Symplectic Euler')]:self.add(phase_axes(x,r=.58),tx(name,x,2.05,27,c,w=5.7))
  n=ValueTracker(0);self.add(n);nums=[]
  for cx,data,c in [(-3.3,EX,RED),(3.3,SY,GREEN)]:
   def draw(cx=cx,data=data,c=c):
    z=n.get_value();k=min(int(z),99);s=z-k;end=(1-s)*data[k]+s*data[k+1]
    pts=[p(cx+.57*x,.1+.57*v) for x,v in data[:k+1]]+[p(cx+.57*end[0],.1+.57*end[1])]
    return VGroup(trace(pts,c,2.5),Dot(pts[-1],color=c,radius=.06))
   trail=always_redraw(draw);self.add(trail)
   number=DecimalNumber(100,num_decimal_places=1,font_size=30,color=c).move_to(p(cx,-2.05));self.add(number,tx('E / E₀ (%)',cx,-2.65,22,c,w=5))
   number.add_updater(lambda m,data=data,cx=cx:m.set_value(100*float(np.sum(data[min(round(n.get_value()),100)]**2))).move_to(p(cx,-2.05)))
   nums.extend([trail,number])
  self.clocked(208,n,40,'Explicit Euler 궤적이 원 바깥으로 성장')
  self.clocked(214,n,75,'같은 step에서 심플렉틱 궤적은 제한된 영역 유지')
  self.clocked(219,n,100,'동일 h = 0.15와 100 step의 실제 계산 결과 비교')
  for m in nums:m.clear_updaters()

 def scene_14(self):
  full=self.frame(237);static=VGroup(*[m for j,m in enumerate(full) if j not in [9,10]])
  # Curves in the legacy frame are located after axes + four grid/label pairs.
  red=full[9];green=full[10];self.add(*static)
  self.at(226,Create(red),Create(green),label='같은 시간축에서 두 실제 에너지 궤적을 그림',linear_motion=True)
  band=Rectangle(width=10.3,height=.34,stroke_width=0,fill_color=GREEN,fill_opacity=.12).move_to(p(0,-1.23))
  self.at(232,FadeIn(band),Indicate(green,color=GREEN,scale_factor=1.01),label='에너지 오차가 제한되는 범위 표시')
  redprobe=Dot(red.get_start(),color=RED);greenprobe=Dot(green.get_start(),color=GREEN);self.add(redprobe,greenprobe)
  self.at(238,MoveAlongPath(redprobe,red),MoveAlongPath(greenprobe,green),label='오차의 성장과 진동을 따라 비교',linear_motion=True)
  self.at(242,Write(tx('Structure-preserving numerical methods',0,2.15,27,GREEN,w=11)),label='어떤 성질을 보존할지 선택하는 접근')

 def scene_15(self):
  a=tx('Approximation',-4,1,29,BLUE,w=3.8);b=tx('Error',0,1,29,RED);c=tx('Structure',4,1,29,GREEN,w=3.8)
  self.reveal(244,a,b,c,label='근사·오차·구조의 세 기준')
  targets=VGroup(eq(r'\sqrt2',-3,-1,55,GOLD),eq(r'\sqrt3',0,-1,55,GOLD),eq(r'\varphi',3,-1,55,GOLD))
  self.at(247,TransformFromCopy(a,targets[0]),TransformFromCopy(b,targets[1]),TransformFromCopy(c,targets[2]),label='같은 질문을 무리수의 구조로 이동')

 def scene_16(self):
  full=self.frame(267)
  self.reveal(253,full[0],full[4],full[8],label='정사각형·정삼각형·정오각형을 구성')
  self.at(257,Create(full[1]),Write(full[2]),FadeIn(full[3]),label='길이 1인 두 변에서 √2 대각선 생성')
  self.at(262,Create(full[5]),Write(full[6]),FadeIn(full[7]),label='한 변 2인 정삼각형의 √3 높이')
  self.at(266,Create(full[9]),Write(full[10]),FadeIn(full[11]),label='정오각형의 대각선과 변의 비율 φ')
  self.at(271,LaggedStart(*[Write(m) for m in list(full)[12:]],lag_ratio=.2),label='기하학적 길이를 비순환 소수로 표현')

 def scene_17(self):
  lines=[];rects=[]
  for x,r,label in [(-4.4,math.sqrt(2),r'\sqrt2'),(0,math.sqrt(3),r'\sqrt3'),(4.4,PHI,r'\varphi')]:
   rect=Rectangle(width=r*1.55,height=1.55,color=BLUE,stroke_width=1.5).move_to(p(x,.4));top=Line(rect.get_corner(UL),rect.get_corner(UR),color=GOLD,stroke_width=3)
   lines.append(VGroup(top,eq(label,x,1.85,39,GOLD)));rects.append(VGroup(rect,tx('Height = 1',x,-1,23,MUTED)))
  self.at(274,LaggedStart(*[Create(m) for m in lines],lag_ratio=.2),label='앞서 얻은 무리수 길이를 가로변으로 사용')
  self.at(278,LaggedStart(*[Create(m) for m in rects],lag_ratio=.2),label='높이 1의 직사각형으로 비율을 드러냄')
  self.at(283,rects[1].animate.set_opacity(.22),rects[2].animate.set_opacity(.22),Create(ring(rects[0][0],GREEN)),label='√2 직사각형의 분할에 집중')

 def division_cycle(self,ratio,q,target1,target2,left=-2.1,width=5.4,height=2.7,labels=True):
  h=min(height,width/ratio);w=ratio*h;x=left-w/2;y=.15
  outline=Rectangle(width=w,height=h,color=INK,stroke_width=1.5).move_to(p(left,y));self.add(outline)
  squares=VGroup(*[Square(side_length=h,color=BLUE,fill_color=BLUE,fill_opacity=.14).move_to(p(x+(k+.5)*h,y)) for k in range(q)])
  self.at(target1,LaggedStart(*[Create(m) for m in squares],lag_ratio=.2),label=f'긴 변에서 같은 정사각형 {q}개를 분리')
  remain=w-q*h;remainder=Rectangle(width=remain,height=h,color=GREEN,fill_color=GREEN,fill_opacity=.12).move_to(p(x+q*h+remain/2,y))
  self.add(remainder);next_ratio=h/remain;next_h=min(height,width/next_ratio)
  target=Rectangle(width=next_ratio*next_h,height=next_h,color=GREEN,fill_color=GREEN,fill_opacity=.12).move_to(p(left,y))
  # Rotate actual remainder, then scale uniformly: neither ratio is distorted.
  rotated=remainder.copy().rotate(PI/2).scale(next_h/remain).move_to(p(left,y))
  self.at(target2,Succession(Rotate(remainder,PI/2),Transform(remainder,rotated)),squares.animate.shift(LEFT*.7).set_opacity(0),FadeOut(outline),label='남은 직사각형을 90° 회전하고 짧은 변을 1로 정규화')
  self.remove(squares,remainder,outline)
  return next_ratio

 def scene_18(self):
  seq=tx('1 | 2 | 2 | 2 | …',3.6,1.7,30,GOLD,w=4.8);self.add(seq,eq(r'\frac1{\sqrt2-1}=\sqrt2+1',3.6,.1,33,w=4.8),tx('짧은 변 = 1',3.6,-1.2,24,GREEN,w=4.8),self.foot('최초 √2 이후 반복되는 비율은 √2 + 1'))
  self.division_cycle(math.sqrt(2),1,286,289)
  self.division_cycle(math.sqrt(2)+1,2,293,297)
  self.division_cycle(math.sqrt(2)+1,2,299,302)

 def scene_19(self):
  self.add(eq(r'\sqrt3=[1;\overline{1,2}]',3.65,.6,35,GOLD,w=4.9),self.foot('최초 1 이후에는 1개와 2개 제거가 번갈아 반복'))
  r=self.division_cycle(math.sqrt(3),1,303,304)
  r=self.division_cycle(r,1,305,306)
  self.division_cycle(r,2,307.5,309)

 def scene_20(self):
  self.add(eq(r'\varphi=1+\frac1\varphi',3.65,.6,43,GOLD,w=4.9),tx('1 | 1 | 1 | 1 | …',3.65,1.8,28,GOLD,w=4.9),self.foot('정사각형을 하나 제거할 때마다 동일한 비율'))
  for a,b in [(311,313),(315,317),(319,322)]:self.division_cycle(PHI,1,a,b)

 def scene_21(self):
  full=self.frame(330)
  for k,(a,b) in enumerate([(324,327),(330,333),(336,338)]):
   geom,arr,formula=full[3*k:3*k+3]
   self.at(a,Create(geom),label='정사각형 분할 묶음을 관찰')
   self.at(b,Create(arr),TransformFromCopy(geom,formula),label='제거한 정사각형 개수를 연분수 계수로 이동')
  self.add(full[-1])

 def scene_22(self):
  squares=VGroup(*[Square(side_length=2.3,color=BLUE,fill_color=BLUE,fill_opacity=.12).move_to(p(-3.15+k*2.3,.2)) for k in range(3)])
  remain=Rectangle(width=.9,height=2.3,color=GOLD,fill_color=GOLD,fill_opacity=.14).move_to(p(3.05,.2))
  whole=Rectangle(width=7.8,height=2.3,color=INK,stroke_width=1).move_to(p(-.4,.2))
  self.reveal(341,whole,label='긴 변 a와 짧은 변 b의 직사각형')
  self.at(345,LaggedStart(*[Create(m) for m in squares],lag_ratio=.3),Create(remain),Write(eq(r'a=3b+r',0,1.95,40)),label='b 크기의 정사각형 3개와 나머지 r로 분해')
  equation=eq(r'\frac ab=q+\frac1{b/r}',0,-2.1,43);self.at(348,Write(equation),TransformFromCopy(squares,eq('q',-1.0,-.9,35,BLUE)),label='정사각형 개수가 연분수의 정수 부분 q')
  self.at(351,remain.animate.rotate(PI/2).scale(.65).move_to(p(4.9,-1.8)),Create(arrow((4.8,-1.2),(2,-2))),label='회전한 나머지의 비율 b/r가 다음 분모가 됨')

 def scene_23(self):
  full=self.frame(360);self.reveal(354,full[0],label='공통된 2차방정식 형태')
  self.reveal(360,*list(full)[1:8],label='유리수 계수·무리수 해와 기존 세 예시 대응')
  self.reveal(363,*list(full)[8:10],label='√7로 예시를 확장하고 반복 부분을 드러냄')
  self.at(366,Write(full[-1]),Succession(*[Indicate(full[k],color=GOLD,scale_factor=1.03) for k in [3,5,7,9]]),label='반복 계수와 라그랑주 정리의 대응')

 def scene_24(self):
  invariant=eq(r'\varphi=1+\frac1\varphi',0,1.9,45,GOLD);self.at(370,Write(invariant),label='자기유사성에서 반복 함수를 추출')
  operator=box('1 + 1/x',0,.15,3.6,1.5,GOLD);left=box('1',-4,.15,1.7,1.1,BLUE);right=box('2',4,.15,1.7,1.1,GREEN)
  self.at(373,FadeIn(left),FadeIn(operator),Create(arrow((-3,.15),(-2,.15))),label='초기값 1을 역수와 덧셈 연산에 입력')
  self.at(375,TransformFromCopy(left,right),Create(arrow((2,.15),(3,.15))),label='출력 2를 계산')
  nextleft=box('2',-4,.15,1.7,1.1,BLUE);nextright=box('3/2',4,.15,1.7,1.1,GREEN)
  self.at(377,TransformFromCopy(right,nextleft),ReplacementTransform(right,nextright),FadeOut(left),Write(eq(r'x_{n+1}=1+\frac1{x_n}',0,-2,40)),label='출력을 다시 입력으로 순환하여 3/2 생성')

 def scene_25(self):
  ax=Axes(x_range=[0,12,1],y_range=[.9,2.1,.2],x_length=8,y_length=3.3,tips=False,axis_config={'include_ticks':False,'stroke_color':MUTED}).move_to(p(-1.7,.2));self.add(ax,DashedLine(ax.c2p(0,PHI),ax.c2p(12,PHI),color=GOLD),tx('φ',2.65,.6,25,GOLD))
  vals=[1.]
  for _ in range(12):vals.append(1+1/vals[-1])
  path=trace([ax.c2p(k,v) for k,v in enumerate(vals)],BLUE);probe=Dot(path.get_start(),color=BLUE);self.add(probe)
  self.at(382,Create(path),MoveAlongPath(probe,path),label='근사값이 φ의 위아래를 번갈아 오가며 수렴',linear_motion=True)
  self.add(eq(r'e_n=x_n-\varphi',4.1,1.5,32,w=3.8))
  errors=VGroup(*[Line(ax.c2p(k,PHI),ax.c2p(k,vals[k]),color=RED,stroke_width=4) for k in range(1,8)])
  self.at(385,LaggedStart(*[Create(m) for m in errors],lag_ratio=.2),label='매 단계의 부호와 오차 길이를 실제 값과 비교')
  self.at(389,Write(eq(r'\frac{e_{n+1}}{e_n}\to-\frac1{\varphi^2}',4.1,-.2,31,GREEN,w=3.8)),Write(tx('크기 → 약 38.2%',4.1,-1.3,22,GREEN,w=3.8)),Write(self.foot('황금비 근처의 점근적 감소율 · 음수 부호는 방향 반전')),label='방향 반전과 점근적 수축률을 수식에 연결')

 def scene_26(self):
  full=self.frame(394);self.add(full[2],full[5],full[6],full[7])
  self.at(392,Write(full[0]),Write(full[1]),label='φ와 √2의 서로 다른 반복 함수')
  self.at(396,Create(full[3]),Create(full[4]),label='같은 반복 깊이에서 실제 로그 오차를 비교',linear_motion=True)
  self.at(398,Write(full[-1]),label='각 고정점에서 도함수 크기가 다른 수렴 속도를 결정')

 def scene_27(self):
  full=self.frame(410);self.add(full[0],full[1]);pairs=[(full[2+2*k],full[3+2*k]) for k in range(5)]
  self.at(405,LaggedStart(*[Write(a) for a,b in pairs],lag_ratio=.3),label='왼쪽에서 소수점 자릿수를 하나씩 증가')
  self.at(412,LaggedStart(*[Write(b) for a,b in pairs],lag_ratio=.3),label='오른쪽에서 반복 함수로 다음 유리수 생성')
  self.at(416,TransformFromCopy(VGroup(*[a for a,b in pairs]),full[-3]),TransformFromCopy(VGroup(*[b for a,b in pairs]),full[-2]),label='자릿값 10^-n과 함수 합성 T^n의 다른 기준')
  self.at(419,Write(full[-1]),Indicate(full[-2],color=GOLD,scale_factor=1.06),label='반복의 수렴 성질도 정밀도 판단에 필요')

 def scene_28(self):
  formula=eq(r'x_{n+1}=1+\frac1{x_n}',0,.6,43,BLUE,w=5);self.add(formula)
  self.at(422,formula.animate.move_to(p(-3.5,.6)),LaggedStart(*[FadeIn(m,shift=RIGHT*.3) for m in strip('ABAAB',3.4,.6,4.7,1)],lag_ratio=.2),label='수의 근사 옆에 두 물질의 배열 문제를 놓음')
  self.at(425,Write(tx('?',0,.6,37,MUTED)),Write(tx('Numerical approximation',-3.5,-1,24,BLUE,w=5.7)),Write(tx('Physical structure',3.4,-1,24,GOLD,w=5.7)),label='수의 반복과 배열의 반복 사이의 관계를 질문')

 def scene_29(self):
  a=strip('A',-4,1.1,1,1);b=strip('B',-4,-.6,1,1);self.reveal(430,a,b,label='서로 다른 두 물질을 A와 B로 정의')
  ab=strip('AB',.2,1.1,2.1,1);dest=strip('A',-.35,-.6,1,1)
  self.at(434,TransformFromCopy(a[0],ab[0]),TransformFromCopy(a[0],ab[1]),Create(arrow((-3.3,1.1),(-1.7,1.1))),label='A 기호를 A와 B 두 블록으로 복제·재배치')
  self.at(437,TransformFromCopy(b[0],dest[0]),Create(arrow((-3.3,-.6),(-1.7,-.6))),Write(eq(r'A\mapsto AB,\quad B\mapsto A',0,-2.2,43,GOLD)),Write(self.foot('물질의 화학적 변화가 아닌 배열 설계용 기호 치환')),label='B 기호는 A로 치환')

 def scene_30(self):
  rows=[]
  for n in range(6):
   y=1.9-n*.76;s=word(n);row=strip(s,-5.2+len(s)*.32,y,len(s)*.64,.54);rows.append(row)
   self.add(tx(f'G{n}',-5.9,y,20,MUTED,w=.7))
  self.add(rows[0]);targets=[438.4,440,441.6,443.2,445]
  for n,t in enumerate(targets,1):
   animations=[];j=0
   for k,c in enumerate(word(n-1)):
    for _ in ('AB' if c=='A' else 'A'):
     animations.append(TransformFromCopy(rows[n-1][k],rows[n][j]));j+=1
   self.at(t,LaggedStart(*animations,lag_ratio=.08),Write(tx(f"{word(n).count('A')} : {word(n).count('B')}",5.3,1.9-n*.76,24,GOLD,w=1.5)),label=f'G{n-1} 각 기호를 치환해 G{n} 생성·개수 집계')
  self.at(446,Write(self.foot('1, 1, 2, 3, 5, 8, 13, …')),label='집계 결과를 Fibonacci 수열로 연결')

 def scene_31(self):
  a=eq(r'a_{n+1}=a_n+b_n',-3,1.65,38,GOLD,w=5.6);b=eq(r'b_{n+1}=a_n',3,1.65,38,BLUE,w=5.6)
  self.at(449,Write(a),Write(b),label='치환 규칙을 A·B 개수의 갱신식으로 번역')
  ratio=eq(r'r_n=\frac{a_n}{b_n}',0,.6,40);self.at(452,TransformFromCopy(VGroup(a,b),ratio),label='두 물질의 개수 비율을 r로 정의')
  step=eq(r'r_{n+1}=\frac{a_n+b_n}{a_n}',0,-.75,43,GOLD);self.at(454,TransformFromCopy(VGroup(a,b),step),label='다음 단계 개수식을 나누어 비율을 계산')
  expanded=eq(r'r_{n+1}=1+\frac{b_n}{a_n}=1+\frac1{r_n}',0,-.75,43,GOLD);self.at(456,TransformMatchingTex(step,expanded),label='역수에 1을 더하는 동일한 함수로 정리')
  self.at(457,FadeOut(VGroup(a,b,ratio)),expanded.animate.move_to(p(3.4,.3)).scale(.78),label='변수 이름을 비교할 자리를 확보')
  number=eq(r'x_{n+1}=1+\frac1{x_n}',-3.4,.3,39,BLUE,w=5.8)
  self.at(459,Write(number),Write(tx('Approximating a number',-3.4,1.6,23,BLUE,w=5.8)),Write(tx('Generating a structure',3.4,1.6,23,GOLD,w=5.8)),label='앞에서 사용한 황금비 근사 함수를 재등장')
  simplified=eq(r'r_{n+1}=1+\frac1{r_n}',3.4,.3,39,GOLD,w=5.8)
  self.at(460.5,ReplacementTransform(expanded,simplified),Write(eq('=',0,.3,42)),label='두 식의 구조를 나란히 정렬')
  self.at(462,Write(tx('Same mathematical structure',0,-1.7,33,GREEN)),Create(ring(VGroup(number,simplified),GREEN,.18)),label='수의 근사와 구조 생성이 같은 연산임을 결론')

 def scene_32(self):
  periodic=strip('AB'*12,0,1.2,11.5,.65);fib=strip(word(7)[:24],0,-.7,11.5,.65)
  self.reveal(465,periodic,fib,tx('Periodic',-4.8,2.05,23,MUTED,w=2),tx('Fibonacci',-4.5,.15,23,MUTED,w=3),label='주기적 배열과 Fibonacci 배열의 유한 구간')
  self.at(469,periodic.animate.shift(RIGHT*.9583),fib.animate.shift(RIGHT*.9583),label='같은 이동에서 주기 배열만 전체 패턴이 맞음')
  window=DashedVMobject(Rectangle(width=4.8,height=1.1,color=INK).move_to(p(0,-.7)))
  self.at(473,Create(window),periodic.animate.set_opacity(.35),label='무한 구조에서 실제 계산할 유한 영역을 선택')
  self.at(476,window.animate.stretch(.75,0),Write(tx('Infinite structure → Finite model',0,-2.25,29,GREEN)),Write(self.foot('화면에는 유한한 부분만 표시 · 무한 구조는 정확한 공간 주기가 없음')),label='모델 범위가 필요한 계산 정보가 됨')

 def scene_33(self):
  top=strip('A'*13+'B'*8,0,.55,11.5,.75);bottom=strip('A'*13+'B'*8,0,-1.2,11.5,.75)
  self.at(480,Write(eq(r'\frac{13}8=1.625',0,1.95,42)),label='두 배열에 동일한 개수 비율을 고정')
  self.reveal(483,top,bottom,label='같은 A 13개와 B 8개의 두 배열')
  self.at(488,Create(ring(top,GOLD)),Write(tx('Same counts',0,-2.4,24,MUTED)),label='비율만으로는 순서를 결정할 수 없음')
  target=strip(word(6),0,-1.2,11.5,.75);aidx=iter(range(13));bidx=iter(range(13,21));anims=[]
  for j,c in enumerate(word(6)):
   k=next(aidx if c=='A' else bidx);anims.append(bottom[k].animate.move_to(target[j].get_center()))
  self.at(492,LaggedStart(*anims,lag_ratio=.04),label='A·B 개수를 바꾸지 않고 Fibonacci 순서로 재배열')
  scan=Rectangle(width=.55,height=1.05,color=GREEN,stroke_width=2).move_to(p(-5.45,-1.2));self.add(scan)
  self.at(496,scan.animate.move_to(p(5.45,-1.2)),Write(self.foot('Same ratio / Different structure · 비율과 배열 정보를 구분')),label='생성 규칙이 정한 공간적 순서를 추적',linear_motion=True)

 def scene_34(self):
  one=strip(word(4),-4.1,.4,3.8,1.35);self.add(one)
  second=strip(word(4),0,.4,3.8,1.35);third=strip(word(4),4.1,.4,3.8,1.35)
  self.at(499,TransformFromCopy(one,second),label='유한 Fibonacci 블록을 하나의 반복 단위로 복제')
  self.at(501,TransformFromCopy(second,third),label='동일한 블록을 공간에 주기적으로 반복')
  boundaries=VGroup(*[DashedVMobject(Rectangle(width=3.96,height=1.8,color=GOLD).move_to(p(x,.4))) for x in [-4.1,0,4.1]])
  self.at(503,Create(boundaries),Write(tx('Finite periodic approximant',0,-1.6,29,MUTED)),Write(self.foot('원래의 무한 구조와 구분 · 인공적인 주기·경계 효과')),label='새로운 인공적 주기와 블록 경계 확인')

 def scene_35(self):
  layers=strip(word(5),0,.35,8.5,3.0);self.reveal(506,layers,label='배열의 A·B를 서로 다른 굴절률의 층으로 확장')
  clock=ValueTracker(0);self.add(clock)
  wave=always_redraw(lambda:trace([p(x,.35+.30*math.sin(7*x-clock.get_value())) for x in np.linspace(-6,6,200)],GREEN,2.6));self.add(wave)
  self.clocked(510,clock,9,'빛이 왼쪽에서 오른쪽으로 층을 통과하는 개념도')
  state=Dot(p(-5.7,.35),color=GREEN,radius=.09);self.add(state)
  self.at(513,state.animate.move_to(p(5.7,.35)),clock.animate.set_value(16),Write(eq(r'\mathbf u_{j+1}=M_j\mathbf u_j',0,2.15,35)),label='각 층에서 상태 벡터에 전달행렬을 적용',linear_motion=True)
  self.at(517,clock.animate.set_value(25),Write(eq(r'\mathbf u_{out}=M_N\cdots M_2M_1\mathbf u_{in}',0,-2.1,36)),Write(self.foot('진행 방향 개념도 · 실제 전기장 분포가 아님 · 행렬 곱 순서 유지')),label='통과 순서가 역순으로 쌓이는 전체 행렬 곱',linear_motion=True)
  wave.clear_updaters()

 def scene_36(self):
  s2=strip(word(2),-3.1,1.5,3.3,.75);s3=strip(word(3),-2,.1,5.5,.75);self.add(s2,s3,tx('S₂',-5.8,1.5,25,MUTED),tx('S₃',-5.8,.1,25,MUTED))
  outline2=ring(s2,PURPLE);outline3=ring(s3,GREEN)
  self.at(520,Create(outline2),Create(outline3),label='앞의 두 세대 전체를 재사용할 부분 구조로 묶음')
  target3=strip(word(3),-1.95,-1.5,5.5,.75);target2=strip(word(2),2.45,-1.5,3.3,.75)
  self.at(523,TransformFromCopy(s3,target3),TransformFromCopy(s2,target2),label='S₃ 다음에 S₂를 붙여 S₄ 구성')
  self.at(524,Write(eq(r'S_n=S_{n-1}S_{n-2}',0,-2.65,38,GREEN)),label='배열 결합을 재귀식으로 기록')

 def scene_37(self):
  matrices=VGroup(*[box('M'+c,-5.25+k*1.5,1.0,1.15,.8,GOLD if c=='A' else BLUE) for k,c in enumerate(word(4))]);self.add(matrices)
  scan=ring(matrices[0],GREEN);self.add(scan)
  self.at(528,scan.animate.move_to(matrices[-1].get_center()),Write(tx('7 matrix multiplications',0,-.1,26,MUTED)),label='8개 층의 순서 있는 직접 행렬 곱',linear_motion=True)
  m2=box('M₂',-2.1,-1.3,3.2,1.1,PURPLE);m3=box('M₃',2.1,-1.3,3.2,1.1,GREEN)
  self.at(530,TransformFromCopy(VGroup(*matrices[5:]),m2),TransformFromCopy(VGroup(*matrices[:5]),m3),FadeOut(scan),label='이미 계산한 두 부분 배열의 전체 전달행렬을 재사용')
  result=eq(r'M_4=M_2M_3',0,-2.55,39,GREEN)
  self.at(532,Write(result),Create(arrow((-2.1,-1.9),(-.6,-2.3))),Create(arrow((2.1,-1.9),(.6,-2.3))),label='빛의 진행 관례에 맞춰 M₂M₃ 한 번으로 합성')
  self.erase(532.3)
  direct=Rectangle(width=.01,height=.4,stroke_width=0,fill_color=BLUE,fill_opacity=1).move_to(p(-4.3,.1));recursive=direct.copy().set_fill(GREEN).move_to(p(-4.3,-1.2));self.add(direct,recursive,tx('Direct',-5.55,.1,22,BLUE,w=1.8),tx('Recursive',-5.55,-1.2,22,GREEN,w=1.8))
  self.at(535,direct.animate.stretch_to_fit_width(9.5).move_to(p(.45,.1)),recursive.animate.stretch_to_fit_width(9.5*10/143).move_to(p(-4.3+9.5*10/286,-1.2)),Write(tx('Generation 10 · 144 layers',0,1.8,30,GOLD)),Write(tx('143',5.5,.65,29,BLUE,w=1.4)),Write(tx('10',5.5,-.65,29,GREEN,w=1.4)),label='깊이 10에서 실제 필요한 곱셈 수 143 대 10으로 비교')
  self.at(537,Write(eq(r'O(N)\ \longrightarrow\ O(\log N)',0,-2.4,40,GREEN)),label='세대별 결과 재사용 시 전체 전달행렬 계산량의 차이')
  self.erase(537.3)
  chain=VGroup()
  for x,name,s,c in [(-4.3,'Number',r'r_{n+1}=1+\frac1{r_n}',BLUE),(0,'Structure',r'S_n=S_{n-1}S_{n-2}',GOLD),(4.3,'Computation',r'M_n=M_{n-2}M_{n-1}',GREEN)]:chain.add(VGroup(tx(name,x,1.6,25,c,w=3.9),eq(s,x,.3,31,c,w=3.9)))
  self.at(541,LaggedStart(*[Write(m) for m in chain],lag_ratio=.3),Create(arrow((-2.5,.3),(-1.9,.3),GREEN)),Create(arrow((1.9,.3),(2.5,.3),GREEN)),Write(tx('Structure-aware computation',0,-1.65,33,GREEN)),Write(self.foot('균일한 두 종류 층의 전체 전달행렬에 한정 · 모든 층 내부장 계산 비용과 구분')),label='수의 반복 구조가 배열을 거쳐 실제 계산 재사용으로 연결')

 def scene_38(self):
  left=VGroup(Circle(radius=1.4,color=BLUE).move_to(p(-3.6,.6)),Line(p(-3.6,.6),p(-2.2,.6),color=GOLD));right=strip(word(5),3.2,.6,5.5,2.6)
  self.reveal(547,left,right,label='수치 거리와 반복 구조의 두 계산 문제')
  self.at(553,Write(eq(r'C=2\pi r',-3.6,-1.25,39)),Create(Arc(radius=1.55,angle=TAU,color=RED,stroke_width=2).move_to(p(-3.6,.6))),Write(eq(r'|\widetilde\pi-\pi|',-3.6,-2.3,34,BLUE)),label='원의 둘레에서는 π의 수치 오차가 결과에 반영')
  self.at(558,Transform(right,strip(word(6),3.2,.6,5.5,2.6)),Write(eq(r'S_n=S_{n-1}S_{n-2}',3.2,-1.25,35,w=5.8)),label='반복 문제에서는 깊이가 증가하며 배열 구조도 생성')
  self.at(562,Write(tx('구조와 계산의 깊이 n',3.2,-2.3,25,GOLD,w=5.8)),Create(ring(VGroup(*self.mobjects[-2:]),GREEN)),label='문제별로 필요한 정보와 근사 기준을 선택')

 def scene_39(self):
  previous=None
  for j,(n,end) in enumerate(zip(range(3,7),[564,566,568,570])):
   s=word(n);y=1.7-j*1.05;row=strip(s,.8,y,10,.65);labels=VGroup(tx(f'G{n}',-6,y,21,MUTED,w=.6),eq(f"\\frac{{{s.count('A')}}}{{{s.count('B')}}}",-4.95,y,29,GOLD,w=.8))
   self.at(end,Create(row) if previous is None else TransformFromCopy(previous,row),Write(labels),label=f'깊이 {n}: 비율·층 수·계산 구조를 함께 갱신');previous=row
  self.add(self.foot('Approximation / Model size / Computation'))

 def scene_40(self):
  full=self.frame(576);matrix=VGroup(*list(full)[:12]);geom=full[12]
  self.at(574,LaggedStart(*[FadeIn(m,shift=UP*.15) for m in matrix],lag_ratio=.08),Create(geom),Write(full[13]),Write(full[14]),label='AI 수치 데이터와 수학적 구조를 나란히 재구성')
  self.at(578,Write(full[15]),Write(full[16]),LaggedStart(*[Indicate(m,color=BLUE,scale_factor=1.02) for m in matrix],lag_ratio=.07),label='데이터·연산별 표현 선택과 수의 구조별 연산 선택')
  self.at(582,TransformFromCopy(matrix,full[17]),Create(arrow((-3.7,-1.9),(-1,-2.45),GREEN)),Create(arrow((3.5,-1.9),(1,-2.45),GREEN)),label='두 관점을 문제에 맞는 표현이라는 질문으로 모음')

 def scene_41(self):
  digits=tx('1.6180339887498948482…',0,1.9,36,BLUE,w=11);self.at(585,Write(digits),label='많은 자릿수를 가진 하나의 수')
  geom=partition_view(PHI,7,x=0,y=-.05,width=4.5,height=2.45)
  self.at(588,Create(geom[0]),LaggedStart(*[TransformFromCopy(digits,m) for m in list(geom)[1:]],lag_ratio=.15),label='같은 수를 반복되는 기하학적 구조로 표현')
  self.at(591,Write(tx('Beyond numerical precision',0,-2,32)),Write(tx('A representation that explains the problem.',0,-2.9,24,MUTED,w=12)),label='문제를 설명하는 수의 표현으로 내레이션을 마무리')
