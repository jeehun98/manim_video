"""180-second Chapter 6: ETH and algebraic counting."""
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
sys.path.insert(0,str(HERE))
from math_data import T1,T2,T3,M,Z,ASSIGNMENTS,VALUES
DATA = json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

def t(s, x=0, y=0, size=30, color=INK, width=14.5):
    return text(s, x, y, size, color, width)

def eq(s, x=0, y=0, size=40, color=INK):
    return MathTex(s, font_size=size, color=color).move_to([x,y,0])

def box(label,x,y,color=CYAN,w=1.4,h=.65,size=27):
    return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.055,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.06).move_to([x,y,0]),t(label,x,y,size,color))

def arrow(a,b,color=GOLD):
    return Arrow([*a,0],[*b,0],buff=.12,color=color,stroke_width=2,max_tip_length_to_length_ratio=.14)

def network(copy=False):
    vp=[(-5,2.5),(-1.7,2.5),(1.7,2.5),(5,2.5)]
    cp=[(-4,-.6),(0,-.6),(4,-.6)]
    links=[(0,0),(1,0),(2,0),(0,1),(2,1),(3,1),(1,2),(2,2),(3,2)]
    lines=VGroup(*[Line([vp[v][0],vp[v][1]-.32,0],[cp[c][0],cp[c][1]+.45,0],color=GOLD if v==2 else DIM,stroke_width=2 if v==2 else 1.3) for v,c in links])
    nodes=VGroup()
    for i,(x,y) in enumerate(vp):
        nodes.add(Circle(.32,color=GOLD if copy else CYAN).move_to([x,y,0]),t('δ' if copy else 'ABCD'[i],x,y,28,GOLD if copy else CYAN))
        if copy:nodes.add(t('ABCD'[i],x,y+.65,22,MUTED))
    for i,(x,y) in enumerate(cp):nodes.add(box(f'T{i+1}',x,y,PURPLE,w=2,h=.9,size=34),t(['A, B, C','A, C, D','B, C, D'][i],x,y-.75,22,MUTED))
    return VGroup(lines,nodes)

def assignment_grid():
    g=VGroup()
    for j,(bits,value) in enumerate(zip(ASSIGNMENTS,VALUES)):
        x=-6.3+(j%8)*1.8;y=1.2-(j//8)*1.65
        col=GREEN if value else MUTED
        g.add(RoundedRectangle(width=1.55,height=1.3,corner_radius=.05,color=col,stroke_width=1).move_to([x,y,0]),t(''.join(map(str,bits)),x,y+.32,20),t(str(value),x,y-.2,35,col))
    return g

def branch():
    edges=VGroup();rows=[]
    for d in range(4):
        row=VGroup(*[Dot([(-3+6*(j+.5)/2**d),2.4-d*1.1,0],radius=.06,color=CYAN) for j in range(2**d)])
        if d:
            for j,node in enumerate(row):edges.add(Line(rows[-1][j//2].get_center(),node.get_center(),color=DIM))
        rows.append(row)
    return VGroup(edges,*rows)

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
        self.add(t('일반 SAT',-4,3.2,31),t('3-SAT',4,3.2,31,CYAN))
        left=['(A ∨ B ∨ C ∨ D ∨ E)','(¬A ∨ C)','(B ∨ ¬C ∨ D ∨ F)','(A ∨ ¬E ∨ F)']
        right=['(A ∨ B ∨ ¬C)','(¬A ∨ C ∨ D)','(¬B ∨ ¬C ∨ D)','(A ∨ ¬D)']
        for j,(a,b) in enumerate(zip(left,right)):
            self.play(FadeIn(box(a,-4,2-j*.95,RED if j in (0,2) else INK,w=6.2,size=25)),FadeIn(box(b,4,2-j*.95,CYAN,w=6.2,size=25)),run_time=.4)
        self.add(t('절 길이가 다양함',-4,-2,27,MUTED),t('각 절은 최대 3개의 리터럴',4,-2,27,CYAN),t('리터럴 = 변수 또는 그 부정 · 각 절을 AND로 연결',y=-2.7,size=24,color=MUTED))
        self.to(8);self.play(FadeIn(t('형식 비교 · 양쪽 식이 서로 동치라는 의미는 아님',y=3.8,size=18,color=MUTED)),run_time=.4)
    def s02(self):
        self.add(Ellipse(width=13,height=4.4,color=GOLD).move_to([0,.5,0]),t('NP',y=3.1,size=36,color=GOLD))
        for x,label,col in [(-4.3,'SAT',GOLD),(0,'3-SAT',CYAN),(4.3,'3-Coloring',GOLD)]:self.play(FadeIn(box(label,x,.8,col,w=3.3,h=1,size=33)),FadeIn(t('NP-complete',x,-.3,24,MUTED)),run_time=.6)
        self.add(t('절을 단순하게 제한해도 NP-완전성은 유지된다',y=-2.5,size=31))
    def s03(self):
        for i,n in enumerate([1,2,3,4]):
            x=-5.4+i*3.6;g=VGroup(t(f'변수 {n}개',x,2.8,26),t(str(2**n),x,-1.7,37,RED))
            for j in range(2**n):g.add(Square(.36,color=RED,fill_opacity=.1).move_to([x-.8+(j%4)*.51,1.5-(j//4)*.51,0]))
            self.play(FadeIn(g),run_time=.5)
        self.add(eq(r'2^n\ \mathrm{possible\ assignments}',y=-2.6,size=36,color=RED))
    def s04(self):
        g=branch().shift(LEFT*3.5);self.play(Create(g),run_time=1)
        self.add(t('조건 위반 후보 제거',-3.5,3.2,29),t('반복 계산 재사용',4,3.2,29))
        invalid=SurroundingRectangle(VGroup(g[2][0],*g[3][:2],*g[4][:4]),color=RED,buff=.2)
        self.play(Create(invalid),FadeIn(t('×',-5,-.3,56,RED)),run_time=.6)
        self.add(t('이 부분은 모두 조건 위반',-3.5,-2,24,RED))
        shared=VGroup(*[box('C(A, B)',x,1.8,GOLD,w=1.9,size=23) for x in [1.5,4,6.5]])
        self.play(FadeIn(shared),run_time=.5)
        self.to(27)
        for node in shared:self.play(node.animate.move_to([4,0,0]),run_time=.3)
        self.play(FadeOut(shared),FadeIn(box('C(A, B)',4,0,CYAN,w=3,size=31)),run_time=.4)
        for x in [2,4,6]:self.add(arrow((4,-.5),(x,-1.6),CYAN),Dot([x,-1.9,0],color=CYAN))
    def s05(self):
        ax=Axes(x_range=[0,8,2],y_range=[0,260,50],x_length=12,y_length=4.1,tips=False,axis_config={'color':MUTED}).move_to([0,.7,0]);self.add(ax)
        for c,col in [(1,RED),(.8,PURPLE),(.6,CYAN)]:self.play(Create(ax.plot(lambda x:2**(c*x),x_range=[0,8,.1],color=col)),run_time=.7)
        self.add(t('2ⁿ',6.5,2.8,25,RED),t('2⁰·⁸ⁿ',6.5,1.4,23,PURPLE),t('2⁰·⁶ⁿ',6.5,.4,23,CYAN))
        self.to(39);self.play(FadeIn(t('Exponential Time Hypothesis',y=-1.9,size=36,color=GOLD)),FadeIn(t('ETH · 2001',y=-2.65,size=32,color=GOLD)),run_time=.7)
        self.add(t('상수 계수를 줄이는 개선을 넘어, 지수적 증가를 피할 수 있는가?',y=3.5,size=23,color=MUTED))
    def s06(self):
        self.add(t('Polynomial',-4.7,3.2,27,CYAN),t('Exponential',0,3.2,27,RED),t('Subexponential',4.7,3.2,27,GOLD))
        a=eq(r'n^2',-4.7,1.9,65,CYAN);b=eq(r'2^n',0,1.9,65,RED)
        self.play(Write(a),Write(b),run_time=1);self.add(t('입력 크기가 밑에',-4.7,.8,24,MUTED),t('입력 크기가 지수에',0,.8,24,MUTED))
        self.to(48)
        self.add(t('n',-6.2,-.3,25,MUTED),t('n²',-6.2,-1.2,25,CYAN),t('2ⁿ',-6.2,-2.1,25,RED))
        for x,n in [(-3.8,16),(0,64),(3.8,256)]:self.add(t(str(n),x,-.3,25),t(f'{n*n:,}',x,-1.2,27,CYAN),t('65,536' if n==16 else ('1.84 × 10¹⁹' if n==64 else '1.16 × 10⁷⁷'),x,-2.1,26,RED))
        self.to(55)
        c=eq(r'2^{\sqrt n}',4.7,1.9,65,GOLD);self.play(TransformFromCopy(b,c),run_time=.8)
        self.add(t('지수의 증가율이 감소',4.7,.8,24,MUTED),t('2^√n:  n=16 → 16     n=64 → 256     n=256 → 65,536',y=-2.75,size=23,color=GOLD))
    def s07(self):
        ax=Axes(x_range=[0,1024,256],y_range=[0,1024,256],x_length=12,y_length=3.6,tips=False,axis_config={'color':MUTED}).move_to([0,1,0]);self.add(ax)
        fs=[(lambda x:2*math.log2(max(x,1)),CYAN,'n²'),(lambda x:math.sqrt(x),GOLD,'2^√n'),(lambda x:x,RED,'2ⁿ')]
        for j,(f,col,label) in enumerate(fs):self.add(ax.plot(f,x_range=[1,1024,2],color=col),t(label,6.6,[-.9,-.2,2.8][j],23,col))
        self.add(t('세로축: log₂ 계산량 · 가로축: 변수 수 n',y=3.5,size=22,color=MUTED))
        marker=VGroup()
        for n,end in [(256,64),(864,67)]:
            g=VGroup(DashedLine(ax.c2p(n,0),ax.c2p(n,n),color=MUTED),t(f'n = {n}',y=-1.4,size=27))
            for f,col,_ in fs:g.add(Dot(ax.c2p(n,f(n)),color=col))
            self.play(FadeOut(marker),FadeIn(g),run_time=.5);marker=g;self.to(end)
        self.add(eq(r'2^{\sqrt n}=2^{n\cdot(1/\sqrt n)}\quad\frac1{\sqrt n}\to0',y=-2.25,size=34,color=GOLD),t('충분히 큰 n에서: 모든 고정 차수 다항식보다 빠르고, 2ᶜⁿ보다 느리게 증가',y=-2.8,size=20,color=MUTED))
    def s08(self):
        self.add(t('ETH가 예상했던 것',y=2.7,size=33),eq(r'\text{3-SAT}\notin\mathrm{TIME}(2^{o(n)})',y=.9,size=53,color=GOLD),t('변수 수 n에 대해 준지수 시간 알고리즘이 없다',y=-.5,size=31),t('n은 전체 입력 길이가 아닌 변수 개수 · 입력 길이의 다항 인자 생략',y=-2.1,size=23,color=MUTED),t('지수의 상수 계수를 줄이는 알고리즘까지 금지하는 주장은 아님',y=-2.75,size=24,color=MUTED))
    def s09(self):
        self.add(t('October 2026 · 공개 연구',y=3.2,size=27,color=MUTED))
        left=VGroup(box('',-3.7,.8,INK,w=6.5,h=3.8),t('OpenAI',-3.7,2.1,32),t('The Exponential Time\nHypothesis is False',-3.7,.7,27),eq(r'2^{o(n)}',-3.7,-.5,40,GOLD),t('공식 발표 · 10월 26일',-3.7,-1.7,23,MUTED))
        right=VGroup(box('',3.7,.8,INK,w=6.5,h=3.8),t('Anthropic',3.7,2.1,32),t('A 2ᵒ⁽ⁿ⁾ Time Algorithm\nfor 3-SAT',3.7,.7,27),eq(r'2^{o(n)}',3.7,-.5,40,GOLD),t('공개 원고 · 10월 27일',3.7,-1.7,23,MUTED))
        self.to(80);self.play(FadeIn(left),run_time=.5);self.to(82);self.play(FadeIn(right),run_time=.5)
        self.add(t('공개 원고와 Lean 형식화 자료 · 작은 텐서 예시와 구분',y=-2.7,size=23,color=MUTED))
    def s10(self):
        formulas=['A ∨ B ∨ ¬C','¬A ∨ C ∨ D','¬B ∨ ¬C ∨ D']
        left=VGroup(*[box(s,-4.6,2-i*1.2,INK,w=4.6,size=29) for i,s in enumerate(formulas)])
        self.play(FadeIn(left),run_time=.6)
        net=network().scale(.52).shift(RIGHT*3.3+UP*.6);self.play(GrowArrow(arrow((-2,.6),(-.8,.6))),FadeIn(net),run_time=1.2)
        self.add(t('조건 → 0/1 배열 → 공유 인덱스를 가진 구조',y=-2.1,size=30),t('이후의 작은 예시는 표현과 결합 원리를 설명한다',y=-2.75,size=23,color=MUTED))
    def s11(self):
        self.add(eq(r'T_1(A,B,C)=A\vee B\vee\neg C',y=3.3,size=35),t('A B C    T₁',-4.6,2.55,25,MUTED))
        for j in range(8):
            bits=tuple(map(int,format(j,'03b')));val=int(T1[bits]);y=1.95-j*.52
            self.add(t(' '.join(map(str,bits)),-5.1,y,23),t(str(val),-3.5,y,27,GREEN if val else RED))
        panels=VGroup()
        for c,x in [(0,1.5),(1,5)]:
            panels.add(t(f'C = {c}',x,2.25,28,GOLD),t('B →',x,.0,22,MUTED),t('A ↓',x-1.35,1.25,22,MUTED))
            for a in range(2):
                for b in range(2):
                    v=int(T1[a,b,c]);panels.add(box(str(v),x+(b-.5)*.9,1.5-a*.9,GREEN if v else RED,w=.8,h=.8,size=35))
        self.play(FadeIn(panels),run_time=1)
        self.add(t('조건을 만족하면 1, 만족하지 않으면 0',y=-2.3,size=31),t('2 × 2 × 2 텐서의 두 단면 · 유일한 0은 (A,B,C)=(0,0,1)',y=-2.8,size=22,color=MUTED))
    def s12(self):
        g=network();self.play(Create(g),run_time=1.3);self.add(t('공통 변수 C가 세 조건을 연결한다',y=-2.15,size=29,color=GOLD));self.to(104)
        ng=network(True);self.play(ReplacementTransform(g,ng),run_time=.8)
        self.add(eq(r'\delta(i_1,\ldots,i_d)=1\ \Longleftrightarrow\ i_1=\cdots=i_d',y=-2.8,size=28,color=GOLD))
    def s13(self):
        first=VGroup(t('A=1, B=0, C=1, D=1',y=2.7,size=32,color=CYAN),eq(r'C_1\wedge C_2\wedge C_3\quad\longleftrightarrow\quad T_1T_2T_3',y=1.2,size=43),eq(r'1\times1\times1=1',y=-.3,size=58,color=GREEN),t('모든 조건의 동시 만족 → 0/1 값의 곱',y=-1.7,size=30))
        self.play(FadeIn(first),run_time=.5);self.to(112)
        self.play(FadeOut(first),FadeIn(assignment_grid()),run_time=.5)
        self.add(eq(r'Z=\sum_{A,B,C,D\in\{0,1\}}T_1(A,B,C)T_2(A,C,D)T_3(B,C,D)',y=3.15,size=33),eq(r'Z=10',y=-2.3,size=48,color=GREEN),t('존재 여부는 Z > 0 · 각 조합의 0/1 결과를 더하면 만족하는 조합의 개수',y=-2.75,size=21,color=MUTED))
    def s14(self):
        self.add(box('직접 조합 나열\n2ⁿ',-4,1,INK,w=5.7,h=2.6,size=37),arrow((-1,1),(1,1)),box('텐서 곱의 합을 직접 나열\n2ⁿ개 항',4,1,PURPLE,w=5.7,h=2.6,size=34),t('표현을 바꾸는 것 ≠ 계산을 줄이는 것',y=-1.5,size=35,color=GOLD),t('다른 형태로 옮긴 뒤 계산 구조를 추가로 바꾸어야 한다',y=-2.65,size=26,color=MUTED))
    def s15(self):
        a=box('Uᵢⱼ',-3,1.7,CYAN,w=2.4,h=1,size=39);b=box('Vⱼₖ',3,1.7,PURPLE,w=2.4,h=1,size=39)
        g=VGroup(a,b,Line([-1.8,1.7,0],[1.8,1.7,0],color=GOLD),t('j에 대해 합산',0,2.5,25,GOLD),eq(r'M_{ik}=\sum_j U_{ij}V_{jk}',y=-.4,size=50),t('행렬 곱은 텐서 결합의 익숙한 예시',y=-2,size=27))
        self.play(FadeIn(g),run_time=.5);self.to(124)
        h=VGroup(t('A: 20×2    B: 2×20    C: 20×2',y=2.8,size=32),box('(AB)C',-3.5,1.2,RED,w=5,size=36),box('A(BC)',3.5,1.2,CYAN,w=5,size=36),t('AB: 20×20 = 400원소',-3.5,0,27,RED),t('BC: 2×2 = 4원소',3.5,0,27,CYAN),t('곱셈 1,600회',-3.5,-1,29,RED),t('곱셈 160회',3.5,-1,29,CYAN),t('같은 결과를 만드는 서로 다른 중간 계산 구조',y=-2.1,size=27))
        self.play(FadeOut(g),FadeIn(h),run_time=.4);self.to(127)
        k=VGroup(t('공개 연구는 더 깊은 대수적 분해를 사용한다',y=2.6,size=31),box('원래 네트워크',-4,.7,PURPLE,w=4.5,h=1.5,size=29),arrow((-1.6,.7),(1.1,.7)),box('여러 항의 부호 있는 합',4,.7,CYAN,w=5.5,h=1.5,size=28),t('각 항에서 행·열 결합을 다르게 선택하는 재귀적 구조',y=-1.2,size=27,color=GOLD),t('교육용 결합 예시 자체가 준지수 알고리즘이라는 뜻은 아님',y=-2.65,size=24,color=MUTED))
        self.play(FadeOut(h),FadeIn(k),run_time=.4)
    def s16(self):
        self.add(t('Anthropic · October 2026 · 공개 원고의 #3-SAT 상한',y=3.2,size=26,color=MUTED),eq(r'2^{O\left(\frac{n\log\log n}{\sqrt{\log n}}\right)}',y=1.8,size=60),t('지수에 곱해지는 계수',y=.5,size=25,color=GOLD))
        self.to(133);self.play(Write(eq(r'\frac{\log\log n}{\sqrt{\log n}}\longrightarrow0',y=-.5,size=44,color=GOLD)),run_time=.7)
        self.to(136);self.play(Write(eq(r'2^{o(n)}',y=-1.85,size=54,color=GREEN)),run_time=.6)
        self.add(t('log = log₂ · Big-O의 상수와 입력 길이의 다항 인자를 생략한 점근적 상한',y=-2.8,size=21,color=MUTED))
    def s17(self):
        self.add(t('직접 확인',-4,3.2,31,RED),t('공유 인덱스를 순차 소거',4,3.2,31,CYAN))
        grid=VGroup()
        for j,(bits,value) in enumerate(zip(ASSIGNMENTS,VALUES)):
            x=-6.1+(j%4)*1.4;y=1.9-(j//4)*.9;col=GREEN if value else MUTED
            grid.add(box('',x,y,col,w=1.2,h=.75),t(''.join(map(str,bits)),x,y+.17,17),t(str(value),x,y-.15,25,col))
        self.add(grid)
        self.add(eq(r'M_{ABC}=\sum_D T_2(A,C,D)T_3(B,C,D)',3.6,1.8,26,PURPLE),box('T₂ + T₃',3.6,.6,PURPLE,w=3.8,size=31),arrow((3.6,.1),(3.6,-.5)),box('M: 2×2×2',3.6,-1,CYAN,w=4,size=28))
        self.to(141);self.play(FadeIn(eq(r'Z=10',-4,-2.2,45,GREEN)),FadeIn(eq(r'\sum_{A,B,C}T_1M=10',3.6,-2.0,36,GREEN)),run_time=.6)
        self.add(t('작은 예시의 정확한 계산 · 공개 준지수 알고리즘의 구현은 아님',y=-2.75,size=21,color=MUTED))
    def s18(self):
        self.add(t('다항 시간은 준지수 시간에 포함된다',y=3.2,size=29,color=MUTED),eq(r'n^k=2^{k\log_2 n}=2^{o(n)}',y=2.1,size=46,color=GOLD),box('공개된 준지수 상한',-3.6,.5,GOLD,w=5.6,h=1.4,size=30),box('다항 시간 알고리즘?',3.6,.5,CYAN,w=5.6,h=1.4,size=30),t('⇒ ?',0,-.7,41,GOLD),t('준지수 알고리즘의 발견만으로는 다항 시간 알고리즘이 따라오지 않는다',y=-1.7,size=25))
        self.to(151);self.play(FadeIn(t('P vs NP를 해결한 것은 아니다',y=-2.2,size=33,color=GOLD)),run_time=.5)
        self.add(t('점근적 결과이며, 현재 규모의 SAT를 실용적으로 더 빠르게 푼다는 보장은 없음',y=-2.75,size=20,color=MUTED))
    def s19(self):
        self.add(t('역사적 가설',-4,2.7,28,RED),t('공개 연구의 상한',4,2.7,28,CYAN))
        barrier=VGroup(box('지수적 계산은 피할 수 없을 것',-4,.7,RED,w=6,h=1.6,size=28),arrow((-.8,.7),(.8,.7)),box('준지수 시간 알고리즘',4,.7,CYAN,w=6,h=1.6,size=30))
        self.play(FadeIn(barrier),run_time=1);self.to(160);self.play(FadeIn(t('예상했던 한계는 새로운 구조의 발견으로 바뀔 수 있다',y=-1.5,size=32,color=GOLD)),run_time=.7)
        self.add(t('가설과 증명된 하한을 구분해야 한다',y=-2.65,size=25,color=MUTED))
    def s20(self):
        self.add(t('정해진 계산 모형 안의 모든 유효한 계산 구조',y=3.1,size=28),RoundedRectangle(width=13.5,height=3.7,corner_radius=.1,color=MUTED).move_to([0,.6,0]))
        for i in range(4):
            x=-5+i*3.3
            for j,(dx,dy) in enumerate([(-.5,1),(.5,1),(0,0),(0,-1)]):
                self.add(Circle(.14,color=CYAN).move_to([x+dx,.6+dy,0]))
            self.add(Line([x-.5,1.6,0],[x,.6,0],color=CYAN),Line([x+.5,1.6,0],[x,.6,0],color=CYAN),Line([x,.6,0],[x,-.4,0],color=CYAN),t(f'구조 {i+1}',x,-.95,22,MUTED))
        self.add(t('이 크기보다 작은 구조는 존재할 수 없음을 증명할 수 있을까?',y=-2.1,size=29,color=GOLD),t('하나의 알고리즘이 아니라 모든 유효한 계산 방법에 대한 주장',y=-2.8,size=23,color=MUTED))
    def s21(self):
        self.add(eq(r'(a+b)(c+d)',y=3.2,size=48))
        for x,label in [(-5,'a'),(-2,'b'),(2,'c'),(5,'d')]:self.add(Circle(.32,color=INK).move_to([x,2,0]),t(label,x,2,30))
        for x,y in [(-5,-3.5),(-2,-3.5),(2,3.5),(5,3.5)]:self.play(Create(Line([x,1.65,0],[y,.5,0],color=CYAN)),run_time=.15)
        adds=VGroup(Circle(.4,color=CYAN).move_to([-3.5,.3,0]),t('+',-3.5,.3,37,CYAN),Circle(.4,color=CYAN).move_to([3.5,.3,0]),t('+',3.5,.3,37,CYAN))
        self.play(FadeIn(adds),run_time=.5)
        self.play(Create(Line([-3.5,-.1,0],[0,-1.1,0],color=CYAN)),Create(Line([3.5,-.1,0],[0,-1.1,0],color=CYAN)),run_time=.6)
        self.play(FadeIn(Circle(.4,color=CYAN).move_to([0,-1.5,0])),FadeIn(t('×',0,-1.5,37,CYAN)),run_time=.4)
        self.add(t('Arithmetic circuit · 연산 게이트 3개',y=-2.7,size=31,color=GOLD))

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
class Shot11(IntroScene):shot=10
class Shot12(IntroScene):shot=11
class Shot13(IntroScene):shot=12
class Shot14(IntroScene):shot=13
class Shot15(IntroScene):shot=14
class Shot16(IntroScene):shot=15
class Shot17(IntroScene):shot=16
class Shot18(IntroScene):shot=17
class Shot19(IntroScene):shot=18
class Shot20(IntroScene):shot=19
class Shot21(IntroScene):shot=20
