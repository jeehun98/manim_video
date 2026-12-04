"""57-second introduction: shared visual states, independently renderable shots."""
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

def grid():
    return VGroup(*[t(str(i+1), (i%10-4.5)*.91, 3.25-(i//10)*.46, 23) for i in range(100)])

def paired():
    values=[1,2,3,4,5,96,97,98,99,100]
    xs=[-6.65,-5.6,-4.55,-3.5,-2.45,2.45,3.5,4.55,5.6,6.65]
    g=VGroup()
    for i,(v,x) in enumerate(zip(values,xs)):
        c=[CYAN,GREEN,GOLD,PURPLE,RED][min(i,9-i)]
        g.add(VGroup(Circle(radius=.29,color=c,stroke_width=1.4,fill_color=c,fill_opacity=.1).move_to([x,0,0]),t(str(v),x,0,24)))
    return g

def pair_arc(i):
    x=6.65-i*1.05; h=3.05-i*.48; col=[CYAN,GREEN,GOLD,PURPLE,RED][i]
    arc=CubicBezier([-x,.3,0],[-x,h,0],[x,h,0],[x,.3,0],color=col,stroke_width=2)
    # Keep the repeated sum separate from the curve, for legibility.
    label=t('101',0,.3+.75*(h-.3),26,col)
    label.add_background_rectangle(color=config.background_color,opacity=1,buff=.055)
    return VGroup(arc,label)

def blocks():
    g=VGroup()
    for i in range(50):
        x=(i%10-4.5)*1.04;y=3.05-(i//10)*.53
        g.add(VGroup(RoundedRectangle(width=.94,height=.43,corner_radius=.05,color=CYAN,stroke_width=1,fill_color=CYAN,fill_opacity=.07).move_to([x,y,0]),t('101',x,y,22,CYAN)))
    return g

def node(x,y,label='',color=CYAN,r=.21):
    g=VGroup(Circle(radius=r,color=color,stroke_width=1.5,fill_color=color,fill_opacity=.1).move_to([x,y,0]))
    if label:g.add(t(label,x,y,23,color))
    return g

def network(x=0,y=0,scale=1):
    pts=[(-1,1),(1,1),(0,0),(-1,-1),(1,-1)]
    edges=VGroup(*[Line([x+pts[a][0]*scale,y+pts[a][1]*scale,0],[x+pts[b][0]*scale,y+pts[b][1]*scale,0],color=CYAN,stroke_width=1.7) for a,b in [(0,2),(1,2),(2,3),(2,4)]])
    return VGroup(edges,*[node(x+a*scale,y+b*scale,r=.16*scale) for a,b in pts])

def complexity(x=0):
    return VGroup(Circle(radius=1.72,color=GOLD,stroke_width=1.6).move_to([x,.65,0]),Circle(radius=.77,color=CYAN,stroke_width=1.6).move_to([x-.48,.2,0]),t('P',x-.48,.2,36,CYAN),t('NP',x+.5,1.6,34,GOLD),t('P = NP ?',x,-1.55,26,GOLD))

def bloch(x=0):
    c=np.array([x,.7,0]); r=1.65
    g=VGroup(Circle(radius=r,color=PURPLE,stroke_width=1.4).move_to(c),Ellipse(width=2*r,height=.9,color=PURPLE,stroke_width=1).move_to(c),Ellipse(width=.85,height=2*r,color=PURPLE,stroke_width=1).move_to(c),Line(c+DOWN*1.85,c+UP*1.85,color=DIM,stroke_width=1),Arrow(c,c+np.array([1.08,1.22,0]),buff=0,color=PURPLE,stroke_width=3),Dot(c+np.array([1.08,1.22,0]),radius=.055,color=INK))
    return g


PAIRS=[(1,36),(2,18),(3,12),(4,9),(6,6)]
def box(label,x,y,color,w=1.5):
    return VGroup(RoundedRectangle(width=w,height=.65,corner_radius=.055,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.07).move_to([x,y,0]),t(label,x,y,25,color))
def candidates(mod=False):
    g=VGroup()
    for i,d in enumerate(range(2,37)):
        x=(i%12-5.5)*1.05;y=1.65-(i//12)*.85
        cell=box(f'% {d}' if mod else str(d),x,y,RED if mod else MUTED,w=.92)
        cell.add(Line([x-.35,y-.24,0],[x+.35,y+.24,0],color=RED,stroke_width=1.5).set_opacity(0))
        g.add(cell)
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
        number=t('37',y=1.8,size=86)
        branches=VGroup(Line([0,1.1,0],[0,.55,0],color=MUTED),Line([-3.3,.55,0],[3.3,.55,0],color=MUTED),Line([-3.3,.55,0],[-3.3,-.15,0],color=MUTED),Line([3.3,.55,0],[3.3,-.15,0],color=MUTED))
        choices=VGroup(RoundedRectangle(width=3.5,height=1.1,corner_radius=.08,color=CYAN).move_to([-3.3,-.7,0]),t('소수',-3.3,-.7,35,CYAN),RoundedRectangle(width=3.5,height=1.1,corner_radius=.08,color=RED).move_to([3.3,-.7,0]),t('합성수',3.3,-.7,35,RED),t('?',y=-.7,size=48,color=GOLD))
        self.play(FadeIn(number),run_time=.6);self.play(Create(branches),FadeIn(choices),run_time=.8)
    def s02(self):
        g=candidates();self.add(t('N = 37',y=3,size=40))
        self.play(FadeIn(g),run_time=.7)
        k=ValueTracker(2);display=VGroup();last=[None]
        def update(m,dt=0):
            v=min(36,int(k.get_value()+1e-6))
            if last[0]==v:return
            last[0]=v
            for j,cell in enumerate(g):
                d=j+2;cell[0].set_stroke(GOLD if d==v else RED if d<v else DIM);cell[1].set_color(GOLD if d==v else RED if d<v else MUTED);cell[2].set_opacity(1 if d<v else 0)
            m.become(VGroup(eq(rf'37\bmod {v}={37%v}',y=-1.3,size=43),t(f'검사 {v-1} / 35회',y=-2.2,size=28,color=RED)))
        display.add_updater(update);self.add(display)
        self.play(k.animate.set_value(4),run_time=1.5,rate_func=linear)
        self.play(k.animate.set_value(36),run_time=2.1,rate_func=linear)
        display.clear_updaters();update(display)
    def s03(self):
        self.add(t('N = 36',y=3,size=39),t('약수의 관계를 보기 위한 예시',y=2.4,size=23,color=MUTED))
        rows=VGroup()
        for i,(a,b) in enumerate(PAIRS):
            y=1.6-i*.9
            label=eq(rf'{a}\times {b}=36',x=-3.5,y=y,size=34,color=GREEN if a==b else CYAN)
            u=.105;tiles=VGroup(*[Square(side_length=u*.85,stroke_width=0,fill_color=GREEN if a==b else CYAN,fill_opacity=.85).move_to([1.1+(j%b)*u,y+(a-1)*u/2-(j//b)*u,0]) for j in range(36)])
            rows.add(VGroup(label,tiles))
        self.play(LaggedStart(*[FadeIn(r,shift=RIGHT*.2) for r in rows],lag_ratio=.17),run_time=2.5)
    def s04(self):
        vals=[1,2,3,4,6,9,12,18,36];xs=np.linspace(-6.6,6.6,9)
        nums=VGroup(*[VGroup(Circle(radius=.29,color=GREEN if v==6 else CYAN,stroke_width=1.2).move_to([x,-.1,0]),t(str(v),x,-.1,25,GREEN if v==6 else INK)) for v,x in zip(vals,xs)])
        self.play(FadeIn(nums),run_time=.7)
        arcs=VGroup(*[CubicBezier([xs[i],.2,0],[xs[i],3.2-i*.58,0],[xs[-1-i],3.2-i*.58,0],[xs[-1-i],.2,0],color=[CYAN,PURPLE,GOLD,RED][i],stroke_width=2) for i in range(4)])
        self.play(LaggedStart(*[Create(a) for a in arcs],lag_ratio=.2),run_time=1.8)
        boundary=DashedLine([0,.3,0],[0,2.9,0],color=GREEN)
        self.play(Create(boundary),FadeIn(eq(r'6=\sqrt{36}',y=-1.1,size=37,color=GREEN)),run_time=.65)
        self.play(FadeIn(eq(r'a\cdot b=N,\quad a\leq\sqrt N\leq b\quad(a\leq b)',y=-2,size=33)),FadeIn(t('약수의 크기순 배열 · 실제 거리 비율이 아님',y=-2.7,size=22,color=MUTED)),run_time=.65)
    def s05(self):
        self.add(t('N = 36',y=3,size=40))
        left=VGroup(*[box(str(a),-4.6,1.7-i*.82,CYAN) for i,(a,b) in enumerate(PAIRS)])
        self.add(left)
        for i,(a,b) in enumerate(PAIRS):
            y=1.7-i*.82
            inferred=VGroup(eq(rf'36\div {a}={b}',y=y,size=31),box(str(b),4.6,y,GREEN if a==b else MUTED),DashedLine([-3.75,y,0],[-1.9,y,0],color=DIM),DashedLine([1.9,y,0],[3.75,y,0],color=DIM))
            self.play(FadeIn(inferred),run_time=.55)
            if a!=b:self.play(Create(Line([4.05,y-.21,0],[5.15,y+.21,0],color=RED,stroke_width=2)),run_time=.25)
        self.play(FadeIn(t('확인한 작은 약수',-4.6,-2.65,24,CYAN)),FadeIn(t('큰 약수의 별도 검사는 중복',4.1,-2.65,24,MUTED)),run_time=.5)
    def s06(self):
        old=None
        for n,end in [(37,27),(101,29),(997,30.3)]:
            full=n-2;reduced=math.isqrt(n)-1;frac=reduced/full
            g=VGroup(t(f'N = {n}',y=2.8,size=40),t('2부터 N−1까지',-4.85,1.85,26,RED),Rectangle(width=12,height=.64,color=RED,fill_color=RED,fill_opacity=.12).move_to([0,1.13,0]),t(f'{full}회',0,1.13,29),t('2부터 ⌊√N⌋까지',-4.85,.04,26,CYAN),Rectangle(width=12,height=.64,color=DIM).move_to([0,-.72,0]),Rectangle(width=12*frac,height=.64,color=CYAN,fill_color=CYAN,fill_opacity=.4).move_to([-6+6*frac,-.72,0]),t(f'{reduced}회',0,-.72,29,CYAN),eq(rf'\lfloor\sqrt{{{n}}}\rfloor={math.isqrt(n)}',y=-1.65,size=31,color=GREEN))
            if old:self.play(ReplacementTransform(old,g),run_time=.4)
            else:self.play(FadeIn(g),run_time=.5)
            old=g;self.to(end)
        self.play(FadeIn(eq(r'O(N)\longrightarrow O(\sqrt N)',y=-2.47,size=35)),run_time=.4)
        self.add(t('N의 값에 대한 나눗셈 횟수 · 입력 비트 복잡도와 구분',y=-2.8,size=19,color=MUTED))
    def s07(self):
        g=candidates(mod=True);self.add(t('37은 소수인가?',y=3,size=38))
        self.play(LaggedStart(*[FadeIn(c) for c in g],lag_ratio=.02),run_time=1.6)
        self.to(33)
        relation=eq(r'a\cdot b=N\ \Rightarrow\ \min(a,b)\leq\sqrt N',y=-1.45,size=34,color=GOLD)
        self.play(FadeIn(relation),run_time=.7);self.to(35)
        self.play(LaggedStart(*[FadeOut(c,shift=DOWN*.18) for c in g[5:]],lag_ratio=.025),run_time=1.5)
        self.play(*[c.animate.set_color(CYAN).move_to([(i-2)*2.1,.6,0]) for i,c in enumerate(g[:5])],FadeOut(relation),run_time=.9)
        self.play(FadeIn(t('35회 → 5회',y=-.65,size=38,color=CYAN)),run_time=.6)
        self.play(FadeIn(t('수행해야 하는 계산을 줄인다',y=-1.75,size=38,color=CYAN)),FadeIn(t('각 나눗셈의 방식은 그대로',y=-2.5,size=25,color=MUTED)),run_time=.6)
    def s08(self):
        number=t('37',y=2.8,size=55);self.add(number)
        g=VGroup()
        for i,d in enumerate(range(2,7)):
            x=(i-2)*2.25
            g.add(Line([0,2.2,0],[x,1.05,0],color=DIM),box(f'mod {d}',x,.65,CYAN),t(str(37%d),x,-.45,38,GOLD))
        self.play(Create(g),run_time=1.2)
        boundary=SurroundingRectangle(VGroup(*[g[i] for i in range(len(g)) if i%3==1]),color=GOLD,buff=.18)
        self.play(Create(boundary),FadeIn(t('시험 나눗셈  /  Trial Division',y=-1.7,size=31,color=GOLD)),run_time=.8)
    def s09(self):
        question=t('N은 소수인가?',y=2.9,size=37);self.add(question)
        left=VGroup(RoundedRectangle(width=6.1,height=3.05,corner_radius=.1,color=MUTED).move_to([-3.6,.15,0]),t('약수 탐색',-3.6,1.2,30,MUTED))
        for i in range(5):left.add(box('%',-5.7+i*1.05,.1,MUTED,w=.8))
        left.add(t('나머지를 검사한다',-3.6,-.9,25,MUTED))
        right=VGroup(RoundedRectangle(width=6.1,height=3.05,corner_radius=.1,color=CYAN).move_to([3.6,.15,0]),t('다른 수학적 표현',3.6,1.2,30,CYAN),t('?',3.6,-.15,88,GOLD))
        self.play(FadeIn(left),run_time=.8);self.play(FadeIn(right),run_time=1.2)
        self.play(left.animate.fade(.6),run_time=1)
        self.play(FadeIn(t('탐색을 다른 연산으로 바꿀 수 있을까?',y=-2.3,size=34)),run_time=.7)

class Shot01(IntroScene):shot=0
class Shot02(IntroScene):shot=1
class Shot03(IntroScene):shot=2
class Shot04(IntroScene):shot=3
class Shot05(IntroScene):shot=4
class Shot06(IntroScene):shot=5
class Shot07(IntroScene):shot=6
class Shot08(IntroScene):shot=7
class Shot09(IntroScene):shot=8
