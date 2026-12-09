"""Euler power sums, exact 170-second narration."""
import json,sys
from pathlib import Path
from bisect import bisect_right
from manim import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import longforms.qcs01_speed.direction as shared
from longforms.qcs01_speed.direction import QCSScene,label,FONT
shared.FPS=30
config.frame_rate=30
config.background_color='#0B1020'
config.tex_dir=HERE.parents[1]/'media/euler02/tex'
import manim.utils.tex_file_writing as tex_writer
_compile_tex=tex_writer.compile_tex
def compile_checked(tex_file,compiler,output_format):
    try:return _compile_tex(tex_file,compiler,output_format)
    except ValueError:
        produced=tex_file.with_suffix(output_format)
        log=tex_file.with_suffix('.log').read_text(encoding='utf-8',errors='replace')
        if produced.exists() and produced.stat().st_size>0 and 'Output written on' in log and not any(line.startswith('!') for line in log.splitlines()):return produced
        raise
tex_writer.compile_tex=compile_checked
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
BLUE,GOLD,PURPLE,GREEN,RED,INK,MUTED='#61A6E8','#DFB957','#AC94E5','#53C8B3','#ED7E83','#E8EDF5','#8B9CB7'
def txt(s,y=0,size=32,color=INK,x=0,width=7.3):return label(s,x=x,y=y,size=size,color=color,width=width)
def eq(s,y=0,size=47,color=INK,x=0,width=7.3):
 m=MathTex(s,font_size=size,color=color)
 if m.width>width:m.scale_to_fit_width(width)
 return m.move_to([x,y,0])
def dots(rows=5,cols=9,y=0):return VGroup(*[Dot([-.0+(c-(cols-1)/2)*.62,y+(r-(rows-1)/2)*.5,0],radius=.055,color=BLUE) for r in range(rows) for c in range(cols)])
def bars(power=4,y=1):
 g=VGroup()
 for off,w,col,name,exp in [(0,6 if power==5 else 3.4,BLUE,'조합의 개수',power),(-1.6,6,GOLD,'값의 범위',5)]:
  g.add(txt(name,y+off+.45,25,col,x=-1.9,width=3),Rectangle(width=w,height=.25,stroke_width=0,fill_color=col,fill_opacity=.9).move_to([-3+w/2,y+off,0]),eq(fr'N^{exp}',y+off+.45,31,col,x=2.7))
 return g
FIVE=r'a^5+b^5+c^5+d^5=e^5'
EX=r'27^5+84^5+110^5+133^5=144^5'
class EulerScene(QCSScene):
 data=DATA
 def setup(self):
  super().setup();self.remove(self.mobjects[0]);self.add(txt('MATHEMATICS  /  EQUAL SUMS OF POWERS',7.05,17,MUTED))
  self.caption_panel.move_to(DOWN*6)
 def clear(self):
  obs=[m for m in self.mobjects if m not in [self.title,self.caption,self.caption_panel] and m.get_center()[1]<6.5]
  if obs:self.play(*[FadeOut(m) for m in obs],run_time=.3)
 def update_caption(self,mob,dt=0):
  now=self.offset+self.time;i=max(0,bisect_right([s['start'] for s in DATA['sentences']],now+1e-7)-1);s=DATA['sentences'][i]
  words=s['text'].split();lines=[];line=''
  for w in words:
   if line and len(line)+len(w)+1>25:lines.append(line);line=w
   else:line=(line+' '+w).strip()
  lines.append(line);cards=['\n'.join(lines[j:j+2]) for j in range(0,len(lines),2)]
  card=min(len(cards)-1,int((now-s['start'])/(s['end']-s['start'])*len(cards)));key=(i,card)
  if self.caption_index==key:return
  self.caption_index=key
  c=Text(cards[card],font=FONT,font_size=30,color=INK,line_spacing=1.1)
  if c.width>7.3:c.scale_to_fit_width(7.3)
  c.move_to(DOWN*6)
  assert c.get_bottom()[1]>-7 and c.get_top()[1]<-5
  self.caption_records.append(dict(sentence=i+1,card=card,at=round(now,4),bottom=float(c.get_bottom()[1]),top=float(c.get_top()[1])))
  mob.become(c).set_z_index(40)
class Shot01(EulerScene):
 shot=0
 def s01(self):
  self.show(eq(r'3^2+4^2=5^2',3.5,49,BLUE),eq(r'3^3+4^3+5^3=6^3',1.9,43,GOLD),eq(r'a_1^n+\cdots+a_k^n=b^n',-.1),txt('오일러의 추측',-1.4,30),eq(r'k\ge n',-2.5,55,GOLD));self.to(3)
  self.clear();self.show(eq(r'a_1^n+\cdots+a_k^n=b^n',3),eq('n',.7,65,GOLD,x=-1.9),eq('k+1',.7,65,BLUE,x=1.9),txt('거듭제곱의 차수',-.5,27,GOLD,x=-1.9,width=3.4),txt('전체 변수의 개수',-.5,27,BLUE,x=1.9,width=3.4),txt('두 증가 규모 사이의 관계는?',-2.6,34))
class Shot02(EulerScene):
 shot=1
 def s02(self):
  self.show(txt('자연수 → 거듭제곱수',4,32))
  top=NumberLine(x_range=[0,8,1],length=7,include_numbers=True,font_size=23).move_to(UP*2.2)
  bottom=NumberLine(x_range=[0,64,16],length=7,include_numbers=True,font_size=23).move_to(DOWN*.7)
  self.show(top,bottom,eq(r'x\mapsto x^2',-2.4,43,GOLD))
  self.play(LaggedStart(*[Create(Line(top.n2p(x),bottom.n2p(x*x),color=BLUE,stroke_opacity=.5)) for x in range(1,9)],lag_ratio=.12),run_time=2);self.to(19)
  self.clear()
  for y,k in [(3,1),(1,2),(-1,3)]:
   line=Line([-3,y,0],[3,y,0],color=MUTED);self.show(line,eq(fr'x^{k}',y+.5,28,GOLD,x=-3))
   self.show(*[Dot([-3+6*(x/8)**k,y,0],radius=.06,color=BLUE) for x in range(1,9)],run_time=.4)
  self.show(txt('같은 입력, 더 벌어지는 출력',-3,29,GOLD))
class Shot03(EulerScene):
 shot=2
 def s03(self):
  self.show(eq(r'a^5+b^5+c^5=d^5',3.7),txt('각 변수의 선택 범위',2.4,28,MUTED))
  cards=VGroup(*[VGroup(RoundedRectangle(width=1.5,height=2.5,corner_radius=.1,color=BLUE,stroke_width=1),eq(v, .75,35,BLUE),eq(r'1,2,\ldots,N',-.4,23,width=1.3)) for v in 'abcd']).arrange(RIGHT,buff=.25).move_to(UP*.3)
  self.show(cards);self.to(28)
  self.show(eq(r'(a,b,c,d)\in\{1,\ldots,N\}^4',-2.2,36,BLUE),eq(r'N\times N\times N\times N=N^4',-3.5,37,BLUE))
class Shot04(EulerScene):
 shot=3
 def s04(self):
  self.show(dots(y=3),eq(r'F=a^5+b^5+c^5-d^5',1.1,43),Arrow([0,.4,0],[0,-.4,0],color=MUTED))
  line=NumberLine(x_range=[-3,3,1],length=7,include_numbers=False).move_to(DOWN*1.3);self.show(line,Dot(line.n2p(0),color=GREEN),eq('0',-2,32,GREEN),txt('결과값 범위의 규모 ~ N⁵',-3.1,30,GOLD));self.to(43)
  self.clear();self.show(txt('고르게 분포한다고 가정하면',3.8,31,MUTED),bars(4,2),eq(r'\frac{N^4}{N^5}=\frac1N',-1.8,63),txt('해의 희소성에 대한 직관적 추정',-3.3,27,GREEN),txt('실제 누적 해 개수의 공식은 아님',-4.3,22,MUTED));self.to(51)
class Shot05(EulerScene):
 shot=4
 def s05(self):
  self.show(eq(FIVE,3.7,43),bars(5,1.8),eq(r'\frac{N^5}{N^5}=N^0',-1.8,58,PURPLE),txt('증가 차수의 균형',-3.4,34,PURPLE))
class Shot06(EulerScene):
 shot=5
 def s06(self):
  self.show(eq(r'N\longrightarrow2N',4,53),txt('전체 변수 4개',2.6,31,BLUE),eq(r'2^4=16',1.5,46,BLUE,x=-1.8),eq(r'2^5=32',1.5,46,GOLD,x=1.8),txt('조합',.5,25,BLUE,x=-1.8),txt('값의 범위',.5,25,GOLD,x=1.8));self.to(70)
  self.show(txt('전체 변수 5개',-1,31,PURPLE),eq(r'2^5=32',-2.2,46,BLUE,x=-1.8),eq(r'2^5=32',-2.2,46,GOLD,x=1.8),txt('동일한 증가 속도',-3.7,31,GREEN))
class Shot07(EulerScene):
 shot=6
 def s07(self):
  self.show(eq(FIVE,3.9,42),eq(EX,1.9,38,GREEN),txt('1966 · Lander & Parkin',.6,25,MUTED));self.to(82)
  self.show(eq(r'4+1=5',-1,68,PURPLE),txt('전체 변수 5개  =  거듭제곱 차수 5',-2.7,30,PURPLE));self.to(87)
  self.show(txt('균형 ≠ 해 존재의 보장',-4.2,30,RED))
class Shot08(EulerScene):
 shot=7
 def s08(self):
  self.show(eq(r'a^3+b^3=c^3',3.7,54),txt('전체 변수 3개 · 차수 3',2.4,30,PURPLE),eq(r'\frac{N^3}{N^3}=1',.7,58),txt('양의 정수 해는 존재하지 않는다',-1.2,34,RED),txt('페르마의 마지막 정리',-2.4,27,MUTED));self.to(101)
  self.show(txt('생략된 정수의 구조는 무엇일까?',-4,30,GOLD))
class Shot09(EulerScene):
 shot=8
 def s09(self):
  self.show(eq(r'x\mapsto x^5\pmod{11}',4,43))
  circle=Circle(radius=2.35,color=MUTED,stroke_width=1).move_to(DOWN*.1);self.show(circle)
  pts=[circle.get_center()+2.35*np.array([np.sin(TAU*i/11),np.cos(TAU*i/11),0]) for i in range(11)]
  self.show(*[VGroup(Dot(v,color=BLUE,radius=.06),txt(str(i),size=23).move_to(circle.get_center()+1.2*(v-circle.get_center()))) for i,v in enumerate(pts)])
  self.to(111)
  self.play(*[Create(ArcBetweenPoints(pts[i],pts[pow(i,5,11)],angle=.45,color=PURPLE,stroke_opacity=.7)) for i in range(2,10)],run_time=1.3)
  self.show(eq(r'x^5\equiv0,1,-1\pmod{11}',-3.7,38,GOLD))
class Shot10(EulerScene):
 shot=9
 def s10(self):
  self.show(eq(r'a^5+b^5+c^5+d^5-e^5\equiv0',4.2,38),txt('모든 변수가 11의 배수가 아니라면',3,28,MUTED))
  cards=VGroup(*[eq('-1',1.3,45,PURPLE,x=(i-2)*1.4) for i in range(5)]);self.show(cards)
  line=NumberLine(x_range=[-5,5,1],length=7,include_numbers=True,font_size=23).move_to(DOWN*.6);self.show(line)
  mark=Dot(line.n2p(-5),radius=.14,color=BLUE);self.show(mark)
  for j in range(1,6):
   self.play(Transform(cards[j-1],eq('+1',1.3,45,BLUE,x=(j-3)*1.4)),mark.animate.move_to(line.n2p(2*j-5)),run_time=1)
  self.show(eq(r'-5,-3,-1,1,3,5',-2.1,37,BLUE),txt('11의 배수에 도달할 수 없음',-3.4,30,RED));self.to(126)
  self.clear();self.show(eq(r'\exists x:\quad x\equiv0\pmod{11}',2.7,45,GOLD),eq(r'1-1+0+1-1=0',.5,43,GREEN),txt('적어도 한 변수는 11의 배수',-1.4,34,GOLD),txt('해가 되기 위한 필요조건',-3.2,28,MUTED))
class Shot11(EulerScene):
 shot=10
 def s11(self):
  self.show(eq(EX,3.7,38),eq(r'1-1+0+1=1\pmod{11}',2,39,BLUE),eq(r'110=11\times10',.3,53,GOLD));self.to(135)
  self.clear();g=dots(5,11,2.5);self.show(txt('전체 조합 공간',4.3,31,BLUE),g,Polygon([-3.5,.8,0],[3.5,.8,0],[2,-.3,0],[-2,-.3,0],color=PURPLE,fill_opacity=.1),txt('산술적 제약 · mod 11',.25,27,PURPLE))
  filtered=dots(3,11,-1.7);self.show(filtered,txt('필요조건을 만족하는 후보',-3.3,28,GREEN),txt('개념도 · 후보가 모두 해인 것은 아님',-4.3,21,MUTED))
  self.play(*[d.animate.set_opacity(.08) for i,d in enumerate(filtered) if i%3],run_time=1)
class Shot12(EulerScene):
 shot=11
 def s12(self):
  self.show(eq(r'a_1^n+\cdots+a_k^n=b^n',3.5),eq(r'k\ge n',1.9,52,RED),txt('오일러의 추측 · 반례로 반박됨',.6,28,RED));self.to(150)
  self.clear();self.show(eq(r'a_1^n+\cdots+a_k^n-b^n=0',2.7,43),eq(r'k+1\quad\mathrm{vs.}\quad n',.5,55,PURPLE),txt('좌변과 우변을 합친 전체 항의 개수',-1.5,30,PURPLE),txt('방정식 전체를 하나의 조합 공간으로',-3.4,30))
class Shot13(EulerScene):
 shot=12
 def s13(self):
  self.show(eq(r'a_1^n+\cdots+a_p^n=b_1^n+\cdots+b_q^n',3.7,40),txt('Lander–Parkin–Selfridge conjecture',2.3,25,MUTED),eq(r'p+q\ge n',.7,76,PURPLE),txt('양의 정수 · 양변의 공통 항 없음',-1,27,GOLD),txt('전체 항의 개수와 차수의 관계',-2.5,30));self.to(166)
  self.show(txt('여전히 미해결인 정수론의 문제',-4,31,GREEN))
