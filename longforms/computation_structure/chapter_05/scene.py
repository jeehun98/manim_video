"""225-second Chapter 5: computational complexity and P versus NP."""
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

def arrow(a,b,color=GOLD):
    return Arrow([*a,0],[*b,0],buff=.12,color=color,stroke_width=2,max_tip_length_to_length_ratio=.12)

def tree(depth=5,width=12,top=2.6,bottom=-1.8,labels=False):
    edges=VGroup(); rows=[]
    for d in range(depth+1):
        xs=[0] if d==0 else np.linspace(-width/2+width/(2**(d+1)),width/2-width/(2**(d+1)),2**d)
        y=top+(bottom-top)*d/depth
        row=VGroup(*[Dot([x,y,0],radius=.045 if d<depth else .06,color=RED if d==depth else INK) for x in xs]);rows.append(row)
        if d:
            for j,p in enumerate(row):edges.add(Line(rows[d-1][j//2].get_center(),p.get_center(),color=DIM,stroke_width=1))
    g=VGroup(edges,*rows)
    if labels:
        for j,p in enumerate(rows[-1]):g.add(t(format(j,f'0{depth}b'),p.get_x(),bottom-.45,19))
    return g,rows

def clauses(values):
    a,b,c=values;return (a or b,(not a) or c,(not b) or (not c))

def sat(values,substitute=False):
    g=VGroup();a,b,c=values
    for x,label,v in zip([-4.6,0,4.6],'ABC',values):g.add(box(f'{label} = {int(v)}',x,2.4,w=2.8))
    formulas=['A ∨ B','¬A ∨ C','¬B ∨ ¬C']
    numeric=[f'{int(a)} ∨ {int(b)}',f'{int(not a)} ∨ {int(c)}',f'{int(not b)} ∨ {int(not c)}']
    for i,x in enumerate([-4.6,0,4.6]):
        g.add(box(formulas[i],x,.8,PURPLE,w=3.5))
        if substitute:g.add(t(numeric[i],x,-.05,27))
        ok=clauses(values)[i];g.add(t('TRUE' if ok else 'FALSE',x,-.9,25,GREEN if ok else RED))
    valid=all(clauses(values));g.add(box('모든 조건 만족' if valid else '만족하지 않는 조건이 있음',0,-2,GREEN if valid else RED,w=7,size=27))
    return g

def worlds(equal,x):
    g=VGroup(t('P = NP' if equal else 'P ≠ NP',x,2.6,31))
    outer=Circle(radius=1.9,color=CYAN if equal else GOLD,stroke_width=2).move_to([x,0,0]);g.add(outer)
    if equal:g.add(t('P = NP',x,0,40,CYAN))
    else:g.add(Circle(radius=1.15,color=CYAN).move_to([x-.35,-.2,0]),t('P',x-.35,-.2,38,CYAN),t('NP',x+.65,1.3,29,GOLD),Dot([x+1.3,-.55,0],color=GOLD),t('NP ∖ P',x+1.25,-1,20,GOLD))
    return g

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
        getattr(self,'s'+self.info['id'])();self.to(self.info['end'])
        self.caption.clear_updaters()
        out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
        (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
    def s01(self):
        self.play(FadeIn(box('같은 문제',0,2.6,w=3)),run_time=.5)
        for x,label,color,cost in [(-4.7,'Algorithm A',RED,20),(0,'Algorithm B',CYAN,5),(4.7,'미발견 알고리즘',GOLD,0)]:
            g=VGroup(arrow((0,2.2),(x,1.4)),box(label,x,1,color,w=3.5))
            if cost:
                for j in range(cost):g.add(Square(.28,color=color,fill_opacity=.5).move_to([x+(j%5-2)*.39,-.1-(j//5)*.4,0]))
            else:g.add(t('?',x,-.7,70,GOLD))
            self.play(FadeIn(g),run_time=.7)
        self.to(12);self.play(FadeIn(t('느린 알고리즘 ≠ 어려운 문제',y=-2.4,size=36)),run_time=.6)
    def s02(self):
        self.add(t('입력의 표현 길이 n',y=3.1,size=24,color=MUTED))
        current=VGroup()
        for n,end in [(2,22),(4,25),(7,28),(9,30)]:
            g=VGroup(t('선형  n',-4,2.3,31,CYAN),t('제곱  n²',3.5,2.3,31,PURPLE),t(f'n = {n}',-4,-2.5,34,CYAN),t(f'n² = {n*n}',3.5,-2.5,34,PURPLE))
            for j in range(n):g.add(Square(.32,color=CYAN,fill_opacity=.2).move_to([-5.7+j*.4,0,0]))
            for j in range(n*n):g.add(Square(.29,color=PURPLE,fill_opacity=.15).move_to([2+(j%n)*.36,1.4-(j//n)*.36,0]))
            self.play(FadeOut(current),FadeIn(g),run_time=.5);current=g;self.to(end)
    def s03(self):
        g,rows=tree();self.add(g[0])
        for d,row in enumerate(rows):self.play(FadeIn(row),FadeIn(t(str(2**d),6.6,2.6-4.4*d/5,22,RED)),run_time=.4)
        self.add(t('각 깊이의 후보 수: 1 → 2 → 4 → 8 → 16 → 32',y=-2.6,size=28,color=RED))
    def growth(self,log=False):
        ax=Axes(x_range=[0,25 if log else 8,5 if log else 2],y_range=[0,9 if log else 260,1 if log else 50],x_length=12,y_length=4.4,tips=False,axis_config={'color':MUTED,'include_numbers':False}).move_to([0,.3,0]);g=VGroup(ax)
        functions=[(lambda x:x,CYAN,'n'),(lambda x:x*x,PURPLE,'n²')]
        if log:functions.append((lambda x:x**3,GREEN,'n³'))
        functions.append((lambda x:2**x,RED,'2ⁿ'))
        for f,col,label in functions:
            curve=ax.plot(lambda x:math.log10(max(1,f(x))) if log else f(x),x_range=[0,25 if log else 8,.1],color=col);g.add(curve,t(label,6.6,curve.get_end()[1],23,col))
        g.add(t('입력 크기 n',y=-2.3,size=24,color=MUTED),t('log₁₀ 계산량' if log else '계산량',-6.8,2.9,20,MUTED))
        return g
    def s04(self):
        self.play(Create(self.growth()),run_time=2);self.add(t('입력 크기에 따른 증가율',y=-2.75,size=29))
    def s05(self):
        self.add(t('Φ = (A ∨ B) ∧ (¬A ∨ C) ∧ (¬B ∨ ¬C)',y=3.3,size=31))
        g=sat((0,0,0));self.play(FadeIn(g),run_time=.7);self.to(49)
        ng=sat((1,1,1));self.play(ReplacementTransform(g,ng),run_time=.7);g=ng;self.to(55)
        ng=sat((1,0,1));self.play(ReplacementTransform(g,ng),run_time=.7)
        self.add(t('모든 조건을 만족하는 조합이 존재하는가?',y=1.65,size=23,color=GOLD))
        self.to(58);self.add(t('설명용 2-CNF 예시 · 뒤의 NP-완전성은 일반 SAT에 관한 주장',y=-2.72,size=20,color=MUTED))
    def s06(self):
        g,rows=tree(3,12,2.7,-1.6,True);self.play(Create(g),run_time=2)
        self.add(t('2 × 2 × 2 = 2³ = 8',y=-2.65,size=34,color=GOLD))
        self.add(t('모든 조합을 직접 확인하는 방식',y=3.3,size=24,color=MUTED))
    def s07(self):
        g=VGroup(t('가능한 조합',-4,2.2,28,MUTED))
        for j in range(8):g.add(box(format(j,'03b'),-5.2+(j%2)*2.3,1.2-(j//2)*.8,DIM,w=1.9,size=25))
        self.play(FadeIn(g),run_time=.6);self.play(GrowArrow(arrow((-1.3,0),(1.2,0))),FadeIn(box('후보  A=1, B=0, C=1',4,0,GOLD,w=5,h=1.7,size=29)),run_time=.8)
        self.add(t('이 후보는 조건을 만족하는가?',y=-2.4,size=32))
    def s08(self):
        g=sat((1,0,1),True);self.play(FadeIn(g),run_time=1.5);self.add(t('모든 후보를 다시 탐색할 필요가 없다',y=-2.7,size=26,color=MUTED))
    def s09(self):
        self.add(t('해결',-4,3,36,RED),t('검증',4,3,36,CYAN))
        g,rows=tree(3,5,1.7,-.8);g.shift(LEFT*4);self.play(Create(g),run_time=1.2)
        self.add(box('해가 존재하는가?  Yes / No',-4,-1.8,w=6,color=RED,size=25),box('문제 + 주어진 후보',4,1.8,w=5,color=GOLD),arrow((4,1.3),(4,.5)),box('검증기',4,0,w=4),arrow((4,-.5),(4,-1.2)),box('이 후보가 유효한가?',4,-1.8,GREEN,w=5,size=25))
        self.to(92);self.play(FadeIn(t('이 차이를 기준으로 문제를 분류한다면?',y=-2.7,size=29)),run_time=.5)
    def s10(self):
        self.add(self.growth(True));numbers=t('n = 9     n³ = 729     2ⁿ = 512',y=-2.75,size=27);self.play(FadeIn(numbers),run_time=.5);self.to(101)
        self.play(ReplacementTransform(numbers,t('n = 25     n³ = 15,625     2ⁿ = 33,554,432',y=-2.75,size=27)),run_time=.5)
        self.add(t('장기적인 증가율의 기준 · 모든 작은 입력에서 더 빠르다는 뜻은 아님',y=3.2,size=21,color=MUTED))
    def s11(self):
        self.add(box('문제 x',-5,1,w=2.5),box('다항 시간 판별 알고리즘',0,1,w=5.5),box('Yes / No',5.3,1,GREEN,w=2.5),arrow((-3.6,1),(-2.9,1)),arrow((2.9,1),(3.9,1)),t('P',y=-1.2,size=76,color=CYAN),t('다항 시간 안에 판별하는 알고리즘이 존재하는 문제의 집합',y=-2.55,size=27))
    def s12(self):
        self.add(box('입력 x',-3,2.5,w=3),box('증거 w',3,2.5,GOLD,w=3),arrow((-3,2),(0,1.3)),arrow((3,2),(0,1.3)),box('검증기 V(x, w) · 다항 시간',0,.7,w=7),arrow((0,.2),(-3,-.5)),arrow((0,.2),(3,-.5)),box('Accept',-3,-1,GREEN,w=3),box('Reject',3,-1,RED,w=3))
        self.to(118);self.play(FadeIn(t('NP',y=-2,size=47,color=GOLD)),FadeIn(t('증거 길이 |w|와 검증 시간은 입력 길이 |x|의 다항식 이내',y=3.4,size=21,color=MUTED)),run_time=.5)
        self.add(t('Yes 입력: 승인 증거가 하나 이상     No 입력: 승인 증거가 없음',y=-2.75,size=24))
    def s13(self):
        self.add(box('입력 x',-4,2,w=3),box('증거 w',4,2,DIM,w=3),t('사용하지 않아도 됨',4,1.2,22,MUTED),arrow((-4,1.5),(0,.6)),box('P의 판별 알고리즘을 검증기로 사용',0,0,w=8),arrow((0,-.5),(0,-1.1)),box('Accept / Reject',0,-1.6,GREEN,w=4))
        self.play(FadeIn(eq(r'P\subseteq NP',y=-2.65,size=43,color=GOLD)),run_time=.7)
    def s14(self):
        self.add(box('P\n효율적인 판별',-4,1,CYAN,w=4.5,h=2,size=32),box('NP\n효율적인 검증',4,1,GOLD,w=4.5,h=2,size=32),arrow((-1.6,1.5),(1.6,1.5),GREEN),t('알려진 포함 관계',0,2.1,21,GREEN),DashedLine([1.6,.2,0],[-1.6,.2,0],color=GOLD),t('역방향도 성립할까?',0,-.6,29,GOLD),t('효율적인 검증 ⇒ 효율적인 해결 ?',y=-2.2,size=35))
    def s15(self):
        left=worlds(True,-4);self.play(FadeIn(left),run_time=.7);self.to(147)
        self.play(FadeIn(worlds(False,4)),run_time=.7);self.add(t('가정 ①',-4,-2.4,24,MUTED),t('가정 ②',4,-2.4,24,MUTED),t('어느 쪽이 성립하는지는 아직 알려져 있지 않다',y=3.4,size=23,color=MUTED))
    def s16(self):
        self.add(t('P  = ?  NP',y=.7,size=65,color=GOLD),t('P versus NP',y=-.7,size=34),t('미해결 문제',y=-1.7,size=26,color=MUTED))
    def s17(self):
        self.add(Ellipse(width=13,height=5,color=GOLD),t('NP',y=2.7,size=36,color=GOLD),box('일반 SAT',0,0,GOLD,w=3.5,h=1,size=40))
        for x,y,label in [(-4,1.2,'Hamiltonian Path'),(4,1.2,'Clique'),(-4,-1.4,'Graph Coloring'),(4,-1.4,'Subset Sum')]:self.play(FadeIn(box(label,x,y,INK,w=3.8,size=25)),run_time=.35)
    def s18(self):
        points=[(-5,2),(-6.4,-.9),(-3.6,-.9),(-5,.4)];edges=[(0,1),(0,2),(1,2),(0,3),(1,3)]
        for a,b in edges:self.add(Line([*points[a],0],[*points[b],0],color=MUTED))
        for i,(x,y) in enumerate(points):self.add(Circle(.32,color=INK).move_to([x,y,0]),t('ABCD'[i],x,y,23))
        self.add(t('그래프 3색칠',-5,3,29),arrow((-2.8,.5),(-.7,.5)),RoundedRectangle(width=6.7,height=4.8,corner_radius=.08,color=GOLD,stroke_width=1.2).move_to([3.4,.7,0]),t('SAT 식',3.4,2.75,30,GOLD))
        self.add(t('정점마다 정확히 한 색',3.4,1.7,26,CYAN),eq(r'(A_r\vee A_g\vee A_b)',3.4,.9,29),eq(r'(\neg A_r\vee\neg A_g)\wedge\cdots',3.4,.1,26),t('인접한 정점은 다른 색',3.4,-.7,26,PURPLE),eq(r'(\neg A_r\vee\neg B_r)\wedge\cdots',3.4,-1.4,26),t('3색칠 가능 ⇔ SAT 식이 충족 가능',y=-2.65,size=31,color=GOLD))
    def s19(self):
        for y,label in [(2.5,'그래프 문제'),(1,'부분집합 문제'),(-.5,'논리 문제'),(-2,'다른 NP 문제')]:self.add(box(label,-5.3,y,PURPLE,w=3.3,size=25),arrow((-3.5,y),(-1,.4),PURPLE))
        self.add(box('SAT',.2,.4,GOLD,w=2.4,h=1.3,size=42),arrow((1.5,.4),(2.5,.4)),box('가상의 다항 시간\nSAT 알고리즘',4.7,.4,CYAN,w=4.1,h=1.6,size=28),arrow((4.7,-.5),(4.7,-1.5)),box('Yes / No',4.7,-2,GREEN,w=3),t('다항 시간 환원',-3.1,3.3,25,PURPLE),t('이 알고리즘이 존재한다면 모든 NP 문제를 다항 시간에 판별',y=-2.75,size=25))
    def s20(self):
        self.add(Ellipse(width=12,height=4.5,color=GOLD).move_to([0,.7,0]),t('NP',y=3.2,size=34,color=GOLD),box('일반 SAT',0,.5,GOLD,w=3.4,h=1,size=36))
        for x,y,label in [(-4,2,'L₁'),(4,2,'L₂'),(-4,-.6,'L₃'),(4,-.6,'L₄')]:self.add(box(label,x,y,PURPLE,w=1.5),arrow((x*.8,y),(.9*np.sign(x),.5),PURPLE))
        self.add(t('NP-완전',y=-1.9,size=36,color=GOLD),t('① NP에 속함   ② 모든 L ∈ NP에 대해 L ≤ₚ SAT',y=-2.65,size=28))
    def s21(self):
        self.add(t('한 문제의 표현을 바꾼다',-4,3,29),t('서로 다른 문제의 관계를 밝힌다',3.7,3,29))
        for y,label,col in [(1.8,'문제 A',INK),(.1,'새로운 수학적 표현',CYAN),(-1.6,'새로운 알고리즘',GREEN)]:self.add(box(label,-4,y,col,w=5,size=28))
        self.add(arrow((-4,1.3),(-4,.6)),arrow((-4,-.4),(-4,-1.1)))
        self.to(189)
        for y,label in [(1.8,'문제 A'),(.1,'문제 B'),(-1.6,'문제 C')]:self.add(box(label,2,y,PURPLE,w=2.7,size=26),arrow((3.5,y),(5,.1),PURPLE))
        self.add(box('SAT',6,.1,GOLD,w=1.8,h=1,size=30),t('표현의 변환 → 문제 사이의 환원',y=-2.7,size=30))
    def s22(self):
        self.add(t('알고리즘 분석',-4,3,31),t('계산 복잡도',4,3,31),box('주어진 알고리즘',-4,1,CYAN,w=5,h=2,size=31),box('가능한 모든 알고리즘',4,1,GOLD,w=5,h=2,size=31),arrow((-1.3,1),(1.3,1)),t('얼마나 많은 계산이 필요한가?',-4,-1.2,26),t('다항 시간 알고리즘이 존재하는가?',4,-1.2,26,GOLD),t('특정한 풀이의 비용 → 효율적인 풀이 자체의 존재',y=-2.6,size=30))
    def s23(self):
        g,_=tree();self.play(Create(g),run_time=2);self.add(t('SAT의 가능한 변수 조합',y=3.3,size=28),eq(r'2^n\ \mathrm{candidates}',y=-2.6,size=40,color=RED))
    def s24(self):
        self.add(t('후보 수',-4,2.8,31),t('반드시 필요한 계산량',4,2.8,31))
        for j in range(64):self.add(Square(.26,color=RED,fill_opacity=.16).move_to([-5.5+(j%8)*.42,1.7-(j//8)*.42,0]))
        self.add(eq(r'2^n',-4,-2,44,RED),t('≠',0,0,65,GOLD),box('?',4,0,GOLD,w=4,h=3.7,size=90),t('모든 알고리즘에 대한 하한은 별도의 증명이 필요하다',y=-2.7,size=29))
    def s25(self):
        self.add(t('정말 모든 후보를 직접 확인해야 할까?',y=2.8,size=37),t('후보의 수만으로 계산의 하한을 결론낼 수 없다',y=1.4,size=28,color=MUTED))
        self.to(222);self.play(FadeIn(t('Exponential Time Hypothesis',y=-.1,size=41,color=GOLD)),FadeIn(t('지수 시간 가설 · ETH',y=-1.4,size=36,color=GOLD)),run_time=.6)
        self.add(t('지수적 계산을 피할 수 있는가를 묻는 대표적인 가설',y=-2.6,size=25,color=MUTED))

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
class Shot22(IntroScene):shot=21
class Shot23(IntroScene):shot=22
class Shot24(IntroScene):shot=23
class Shot25(IntroScene):shot=24
