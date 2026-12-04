"""73-second Chapter 9: the final question."""
import os, sys, json, math
from pathlib import Path
import numpy as np
from manim import *

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from quantum_series.shared.theme import text
from longforms.computation_structure.layout import ChapterCamera
TEX = ROOT / '.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists(): os.environ['PATH'] = str(TEX) + os.pathsep + os.environ.get('PATH', '')
config.frame_width, config.frame_height = 16, 9
config.pixel_width, config.pixel_height = (640, 360) if os.getenv('QCS_PREVIEW') == '1' else (1920, 1080)
config.frame_rate = 30
config.background_color = '#0d1117'
INK, CYAN, RED, GOLD, GREEN, PURPLE, DIM, MUTED = '#d8dee9','#58c4dd','#fc8b83','#facc62','#83c167','#b58be5','#303b49','#8994a5'
DATA = json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

def t(s, x=0, y=0, size=30, color=INK, width=14.5):
    return text(s, x, y, size, color, width)

def eq(s, x=0, y=0, size=40, color=INK):
    return MathTex(s, font_size=size, color=color).move_to([x,y,0])

def box(label,x,y,color=CYAN,w=1.4,h=.65,size=27):
    return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.055,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.06).move_to([x,y,0]),t(label,x,y,size,color))

def grid():
    return VGroup(*[t(str(i+1), (i%10-4.5)*.91, 3.25-(i//10)*.46, 23) for i in range(100)])

def arrow(a,b,color=GOLD):
    return Arrow([*a,0],[*b,0],buff=.1,color=color,stroke_width=2,max_tip_length_to_length_ratio=.14)

def node(label,x,y,color=CYAN,r=.25,size=26):
    return VGroup(Circle(r,color=color,stroke_width=1.3).move_to([x,y,0]),t(label,x,y,size,color))

def small_circuit(x=0,y=0,scale=1):
    pts=[(-1.4,1),(-.5,1),(.5,1),(1.4,1),(-.95,0),(.95,0),(0,-1)]
    edges=[(0,4),(1,4),(2,5),(3,5),(4,6),(5,6)]
    g=VGroup(*[Line([*pts[a],0],[*pts[b],0],color=CYAN,stroke_width=1.5) for a,b in edges])
    for i,(px,py) in enumerate(pts):g.add(node('abcd'[i] if i<4 else ('+' if i<6 else '×'),px,py,GOLD if i==6 else CYAN,r=.22,size=23))
    return g.scale(scale).shift([x,y,0])

def lower_chart(x=0,small=False):
    ax=Axes(x_range=[0,4,1],y_range=[0,4,1],x_length=4.9,y_length=3,tips=False,axis_config={'color':DIM,'stroke_width':1}).move_to([x,.6,0])
    curve=ax.plot(lambda z:.18*z*z+.1*z,x_range=[0,4,.05],color=GOLD)
    area=ax.get_area(curve,x_range=[0,4],color=RED,opacity=.08)
    g=VGroup(ax,area,curve,t('모형 안의 하한',x,2.6,23,GOLD),t('불가능 영역',x+.8,-.5,20,RED))
    for z in [.5,1.5,2.5,3.5]:g.add(Dot(ax.c2p(z,.18*z*z+.1*z+.6),radius=.045,color=PURPLE))
    return g

def closing_panels():
    panels=[]
    for x,title,col in [(-4.8,'생략',CYAN),(0,'대체',PURPLE),(4.8,'필수',GOLD)]:
        g=VGroup(RoundedRectangle(width=4.35,height=4.6,corner_radius=.08,color=col,stroke_width=1.2).move_to([x,.5,0]),t(title,x,3.3,32,col))
        if x<0:
            for j in range(12):
                px=x-1.35+(j%4)*.9;py=1.8-(j//4)*.7
                g.add(node('' if j<4 else '×',px,py,CYAN if j<4 else DIM,r=.19,size=20))
            g.add(arrow((x,-.2),(x,-.8),CYAN))
            for j in range(4):g.add(node('',x-1.35+j*.9,-1.2,CYAN,r=.19))
            g.add(t('불필요한 단계 제거',x,-2.1,23,CYAN))
        elif x==0:
            g.add(eq(r'ac+ad+bc+bd',x,1.8,27),arrow((x,1.1),(x,.5),PURPLE),eq(r'(a+b)(c+d)',x,-.1,32,PURPLE),small_circuit(x,-1.25,.43),t('다른 형태로 계산',x,-2.1,23,PURPLE))
        else:
            g.add(lower_chart().scale(.63).shift([x,.3,0]),t('정해진 모형의 하한',x,-2.1,23,GOLD))
        panels.append(g)
    return panels

class IntroScene(Scene):
    shot=0
    def __init__(self,**kwargs):
        super().__init__(camera_class=ChapterCamera,**kwargs)
    def setup(self):
        self.info=DATA['scenes'][self.shot]; self.offset=self.info['start']; self.cap_index=-1; self.audit=[]
        self.header=t(f'ALGORITHMS & COMPLEXITY  /  CHAPTER {DATA.get("chapter",0)}',y=4.12,size=16,color=MUTED).set_z_index(70)
        self.title=t(self.info['title'],y=3.42,size=30).set_z_index(70)
        self.panel=Rectangle(width=16,height=1.35,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.7,0]).set_z_index(50)
        self.caption=VGroup().set_z_index(60)
        self.caption.add_updater(self.update_caption)
        self.add(self.header,self.title,self.panel,self.caption)
        self.update_caption(self.caption)
    def update_caption(self,m,dt=0):
        now=self.offset+self.time
        idx=next((i for i,s in enumerate(DATA['sentences']) if s['start']<=now+1e-6<s['end']),len(DATA['sentences'])-1)
        if idx==self.cap_index:return
        self.cap_index=idx; s=DATA['sentences'][idx]['text']; lines=[]; line=''
        for w in s.split():
            if line and len(line)+len(w)+1>53:lines.append(line);line=w
            else:line=(line+' '+w).strip()
        lines.append(line)
        cap=t('\n'.join(lines),y=-3.65,size=25,width=14.2)
        assert cap.height<=1.3,(idx,cap.height)
        m.become(cap).set_z_index(60)
        self.audit.append({'sentence':idx+1,'left':float(cap.get_left()[0]),'right':float(cap.get_right()[0]),'bottom':float(cap.get_bottom()[1]),'top':float(cap.get_top()[1])})
    def to(self,absolute):
        remaining=round((absolute-self.offset-self.time)*30)
        if remaining<0:raise RuntimeError(f'Overrun {self.offset+self.time} > {absolute}')
        if remaining:self.wait(remaining/30)
    def play(self,*args,**kwargs):
        super().play(*args,**kwargs)
        self.check_layout()
    def check_layout(self):
        for m in self.mobjects:
            if m.z_index>=40 or not m.width or not m.height:continue
            assert m.get_left()[0]>=-7.65 and m.get_right()[0]<=7.65,(self.info['id'],'horizontal',m)
            assert m.get_bottom()[1]>=-3.0 and m.get_top()[1]<=4.25,(self.info['id'],'vertical',m)
            assert m.get_top()[1]*.86-.35<=3.12,(self.info['id'],'title overlap',m)
    def construct(self):
        getattr(self,'s'+self.info['id'])();self.check_layout();self.to(self.info['end'])
        self.caption.clear_updaters()
        out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
        (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
    def s01(self):
        self.play(FadeIn(grid()),run_time=.8);self.play(Write(eq(r'1+2+3+\cdots+100\;=?',y=-1.9,size=42)),run_time=.7)
    def s02(self):
        first=VGroup(eq(r'1+2+3+\cdots+100',y=2.4,size=49),t('차례로 더하면 이항 덧셈 99회',y=.7,size=34,color=RED),t('5050',y=-1,size=62,color=GREEN))
        self.add(first);self.to(6)
        pairs=VGroup()
        for j,v in enumerate([1,2,3,4,47,48,49,50]):
            x=-6.1+j*1.74;pairs.add(box(str(v),x,2,CYAN,w=1.35,size=28),node('+',x,1.05,CYAN,r=.18,size=22),box(str(101-v),x,.1,CYAN,w=1.35,size=28),box('101',x,-1.1,GOLD,w=1.35,size=27))
        pairs.add(t('합이 101인 50쌍 · 중간의 일부 쌍은 생략해 표시',y=-2.5,size=26,color=MUTED))
        self.play(FadeOut(first),FadeIn(pairs),run_time=.6);self.to(9)
        grouped=VGroup()
        for j in range(50):grouped.add(box('101',-6.2+(j%10)*.54,2-(j//10)*.6,CYAN,w=.49,h=.48,size=13))
        result=VGroup(grouped,arrow((-.5,.7),(1,.7)),eq(r'50\times101',3.8,1.2,55,GOLD),t('5050',3.8,-.2,67,GREEN),t('같은 문제를 다른 계산으로 바꾼다',y=-2.35,size=31))
        self.play(FadeOut(pairs),FadeIn(result),run_time=.6)
    def s03(self):
        for x,title,col in [(-4.8,'탐색 범위 축소',CYAN),(0,'계산 재사용',GOLD),(4.8,'문제 재표현',PURPLE)]:self.add(RoundedRectangle(width=4.3,height=4.7,corner_radius=.08,color=col).move_to([x,.6,0]),t(title,x,3.3,28,col))
        for j in range(12):self.add(Square(.4,color=CYAN if j<4 else DIM,stroke_width=1).move_to([-6.15+(j%4)*.9,2-(j//4)*.7,0]))
        self.add(t('약수 검사',-4.8,-.7,26,MUTED),eq(r'N\to\sqrt N',-4.8,-1.6,35,CYAN))
        repeated=VGroup(*[box('Fₖ',x,1.8,GOLD,w=.8,size=24) for x in [-1.2,0,1.2]])
        self.add(repeated);self.play(*[m.animate.move_to([0,.2,0]) for m in repeated],run_time=.7)
        self.add(t('피보나치 재귀 → 저장',0,-.7,23,MUTED),t('지수적 → 선형',0,-1.6,28,GOLD))
        for j in range(4):self.add(Line([3.3,2-j*.65,0],[6.3,.05+j*.65,0],color=PURPLE))
        self.add(t('DFT, 길이 2ᵐ',4.8,-.7,25,MUTED),eq(r'N^2\to N\log N',4.8,-1.6,32,PURPLE),t('대표 예시의 연산 수를 비교',y=-2.7,size=23,color=MUTED))
    def s04(self):
        self.add(t('각 연산을 더 빠르게',-4,3.2,30,RED),t('필요한 계산을 바꾼다',4,3.2,30,CYAN))
        for side in [-4,4]:
            for j in range(8):self.add(box('+',side-2+j*.56,1.9,RED,w=.47,h=.6,size=23))
            self.add(t('8개 연산',side,1,25,MUTED),arrow((side,.5),(side,-.2),MUTED))
        same=VGroup(*[box('+',-6+j*.56,-.9,RED,w=.47,h=.6,size=23) for j in range(8)])
        self.play(FadeIn(same),run_time=.5)
        self.add(box('+',2.2,-.9,CYAN,w=.6,h=.6,size=27),box('×',3.1,-.9,CYAN,w=.6,h=.6,size=27),t('연산당 실행 비용',-4,-1.9,28,RED),t('연산의 종류와 개수',4,-1.9,28,CYAN),t('실행 비용과 알고리즘의 구조를 구분하는 개념도',y=-2.7,size=24,color=MUTED))
    def s05(self):
        self.add(t('특정한 알고리즘',-4,3.2,31,CYAN),small_circuit(-4,.7,1.15),arrow((-.9,.7),(.9,.7)))
        self.add(RoundedRectangle(width=5.5,height=4.2,corner_radius=.1,color=GOLD).move_to([4,.8,0]),t('가능한 모든 풀이 방법',4,3.2,30,GOLD))
        for x,y in [(2.5,1.8),(4.9,1.8),(2.5,.0),(4.9,.0)]:self.add(small_circuit(x,y,.45))
        self.add(t('…',4,-1.1,35,MUTED),t('이 풀이를 개선한다',-4,-2,29,CYAN),t('효율적인 풀이가 존재하는가?',4,-2,27,GOLD))
    def s06(self):
        self.add(t('새 알고리즘의 구성',-3.8,3.3,30,CYAN),t('하한의 증명',3.8,3.3,30,GOLD))
        ax=Axes(x_range=[0,4,1],y_range=[0,4,1],x_length=4.9,y_length=3,tips=False,axis_config={'color':DIM,'stroke_width':1}).move_to([-3.8,.6,0]);self.add(ax)
        old=ax.plot(lambda z:.25*z*z,x_range=[0,4,.1],color=MUTED)
        conjecture=DashedVMobject(ax.plot(lambda z:.16*z*z+.1*z,x_range=[0,4,.1],color=RED),num_dashes=22)
        new=ax.plot(lambda z:.06*z*z+.1*z,x_range=[0,4,.1],color=CYAN)
        self.play(Create(old),Create(conjecture),run_time=.8);self.to(39)
        self.play(Create(new),run_time=.8);self.add(t('가설적 장벽',-4,2.3,21,RED),t('새로운 상한',-3.1,-.5,22,CYAN))
        self.to(40);self.play(FadeIn(lower_chart(3.8)),run_time=.9)
        self.add(t('서로 다른 문제·계산 모형의 연구 방향을 비교한 개념도',y=-2.1,size=25),t('특정 논문의 실제 복잡도 곡선이나 같은 문제의 상·하한 비교가 아님',y=-2.75,size=22,color=MUTED))
    def s07(self):
        self.add(box('수학적 구조',0,3,INK,w=4.5,size=33))
        for x,title,col in [(-4,'고전적 계산',CYAN),(4,'양자 계산',PURPLE)]:self.add(arrow((0,2.5),(x,2),MUTED),RoundedRectangle(width=6,height=4.4,corner_radius=.08,color=col).move_to([x,-.1,0]),t(title,x,1.8,30,col))
        for j,v in enumerate([1,0,1,1]):self.add(box(str(v),-5.7+j*1.1,.7,INK,w=.8,size=28))
        self.add(box('논리 · 산술 연산',-4,-.6,CYAN,w=4.8,size=28))
        for j,z in enumerate([1,1j,-1,-1j]):
            x=2.2+j*1.2;self.add(Circle(.42,color=DIM).move_to([x,.7,0]),Arrow([x,.7,0],[x+z.real*.3,.7+z.imag*.3,0],buff=0,color=PURPLE,stroke_width=2))
        self.add(box('양자 게이트 · 간섭',4,-.6,PURPLE,w=4.8,size=28),t('정보 표현과 허용되는 연산이 달라진다',y=-2.65,size=31,color=GOLD))
    def s08(self):
        self.add(t('주어진 단계의 실행',-4,3.1,30,MUTED),t('계산 과정 자체의 이해',4,3.1,30,CYAN))
        for j,label in enumerate(['+','×','+','×','+']):self.add(box(label,-6+j*1.05,1.2,INK,w=.85,size=28))
        self.add(arrow((-6,-.1),(-1.6,-.1),MUTED),small_circuit(4,.9,1.3),node('?',4,-1.8,GOLD,r=.4,size=43),t('빠르게 수행하는 것에서, 무엇을 수행해야 하는지를 묻는 것으로',y=-2.7,size=29))
    def s09(self):
        panels=closing_panels();shown=VGroup()
        for i,end in [(0,63),(1,66),(2,68)]:
            state=VGroup(*[p.copy() if j==i else p.copy().fade(.76) for j,p in enumerate(panels)])
            self.play(FadeOut(shown),FadeIn(state),run_time=.5);shown=state;self.to(end)
        self.play(ReplacementTransform(shown,VGroup(*panels)),run_time=.4)
    def s10(self):
        background=grid().fade(.88);self.add(background)
        self.add(RoundedRectangle(width=13,height=3.4,corner_radius=.1,stroke_width=0,fill_color=config.background_color,fill_opacity=.95).move_to([0,.4,0]))
        self.play(FadeIn(t('결국 우리는 문제를 해결하기 위해',y=1.1,size=37)),FadeIn(t('무엇을 계산해야 하는가?',y=-.2,size=48,color=GOLD)),run_time=.8)
        self.add(t('What should we compute?',y=-1.6,size=28,color=MUTED))

class Shot01(IntroScene):shot=0
class Shot02(IntroScene):shot=1
class Shot03(IntroScene):shot=2
class Shot04(IntroScene):shot=3
class Shot05(IntroScene):shot=4
class Shot06(IntroScene):shot=5
class Shot07(IntroScene):shot=6
class Shot08(IntroScene):shot=7
class Shot09(IntroScene):shot=8
class Shot10(IntroScene):shot=9
