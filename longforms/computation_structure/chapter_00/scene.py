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
        g=grid();self.play(LaggedStart(*[FadeIn(n,shift=UP*.06) for n in g],lag_ratio=.008),run_time=1.5)
        self.play(Write(eq(r'1+2+3+\cdots+100\;=?',y=-1.9,size=42)),run_time=.7)
    def s02(self):
        g=grid();self.add(g)
        self.add(eq(r'1+2+3+\cdots+100\;=?',y=-1.9,size=42))
        counter=ValueTracker(1)
        display=VGroup();last=[None]
        def update(m,dt=0):
            k=min(100,max(1,int(counter.get_value()+1e-6)))
            if k==last[0]:return
            last[0]=k
            for j,n in enumerate(g):n.set_color(CYAN if j<k-1 else GOLD if j==k-1 else MUTED)
            before=k*(k-1)//2; total=k*(k+1)//2
            m.become(VGroup(t(f'{before} + {k} = {total}' if k>1 else '1',y=-1.85,size=39),t(f'덧셈 {k-1}회',y=-2.55,size=24,color=GOLD)))
        # Replace only the displayed sum; the numerical grid is the same state.
        self.remove(self.mobjects[-1]);display.add_updater(update);self.add(display)
        self.play(counter.animate.set_value(3),run_time=1,rate_func=linear)
        self.play(counter.animate.set_value(12),run_time=1,rate_func=linear)
        self.play(counter.animate.set_value(100),run_time=1.5,rate_func=linear)
        display.clear_updaters();update(display)
    def s03(self):
        g=grid().set_color(CYAN);self.add(g)
        p=paired();dots=t('···',0,0,33,MUTED)
        # Persist the ten visible endpoint numbers while compressing the interior.
        ids=[0,1,2,3,4,95,96,97,98,99]
        self.play(*[Transform(g[j],p[i][1]) for i,j in enumerate(ids)],*[FadeOut(g[j]) for j in range(100) if j not in ids],run_time=1.2)
        self.remove(g);self.add(p,dots)
        for i,d in enumerate([1.1,1,1,.8,.8]):self.play(Create(pair_arc(i)),run_time=d)
        labels=VGroup(*[VGroup(t(s,x,-1.13,25),t('101',x,-1.72,29,CYAN)) for s,x in [('1 + 100',-5.2),('2 + 99',-2.6),('3 + 98',0),('···',2.6),('50 + 51',5.2)]])
        self.play(FadeIn(labels),run_time=.6)
    def s04(self):
        p=paired();arcs=VGroup(*[pair_arc(i) for i in range(5)]);self.add(p,arcs,t('···',size=33,color=MUTED))
        b=blocks();self.play(ReplacementTransform(VGroup(p,arcs),b),FadeOut(self.mobjects[-1]),run_time=1.2)
        brace=Brace(b,DOWN,color=MUTED);self.play(GrowFromCenter(brace),FadeIn(t('50쌍',y=-.3,size=27,color=MUTED)),run_time=.6)
        f=eq(r'101\times50',y=-1.55,size=56)
        self.play(TransformFromCopy(b,f),run_time=.9)
        full=MathTex(r'101\times50=', '5050',font_size=56,color=INK).move_to([0,-1.55,0]);full[1].set_color(GREEN)
        self.play(Transform(f,full),run_time=.7)
    def s05(self):
        problem=eq(r'1+2+\cdots+100',y=3.3,size=42)
        result=t('5050',y=-2.35,size=48,color=GREEN)
        self.add(problem,result)
        self.play(Create(Line([0,2.85,0],[0,2.5,0],color=DIM)),run_time=.35)
        # Korean screen labels match the supplied narration.
        heads=VGroup(t('순서대로 더하기',-4,2.25,30,RED),t('짝의 구조 이용하기',4,2.25,30,CYAN))
        self.play(FadeIn(heads),run_time=.5)
        left=VGroup()
        for i,label in enumerate(['2','3','4','…','100']):
            y=1.5-i*.55;left.add(t(label,-5,y,24),Line([-4.65,y,0],[-4.1,y,0],color=MUTED),node(-3.85,y,'+',RED))
            if i:left.add(Line([-3.85,y+.22,0],[-3.85,y+.33,0],color=RED))
        left.add(t('초깃값 1',-2.8,1.5,20,MUTED),t('99회 덧셈',-4,-1.45,27,RED))
        right=VGroup(t('101',3,1.2,34),t('50',5,1.2,34),Line([3,.8,0],[4,.05,0],color=CYAN),Line([5,.8,0],[4,.05,0],color=CYAN),node(4,-.2,'×',CYAN,r=.32),t('최종 곱셈 1회',4,-1.1,27,CYAN),t('101·50을 얻는 준비 계산과 구분',4,-1.65,20,MUTED))
        self.play(LaggedStart(*[FadeIn(m) for m in left],lag_ratio=.05),run_time=1.65)
        self.play(FadeIn(right),run_time=1.1)
        paths=VGroup(Line([-4,-1.85,0],[-4,-2.35,0],color=DIM),Line([-4,-2.35,0],[-.85,-2.35,0],color=DIM),Line([4,-1.95,0],[4,-2.35,0],color=DIM),Line([4,-2.35,0],[.85,-2.35,0],color=DIM))
        self.play(Create(paths),run_time=.7)
    def s06(self):
        dots=VGroup(*[Dot([-5.8+(i%5)*.4,1.7-(i//5)*.4,0],radius=.065,color=MUTED) for i in range(25)])
        structure=VGroup()
        for i in range(5):
            x=.95-i*.19;y=1.8-i*.35
            structure.add(Dot([-x,y,0],radius=.055,color=GOLD),Dot([x,y,0],radius=.055,color=GOLD),ArcBetweenPoints([-x,y,0],[x,y,0],angle=-PI/2,color=GOLD,stroke_width=1.7))
        net=network(5,.85,.95)
        titles=VGroup(t('문제',-5,3.1,34),t('수학적 구조',0,3.1,34,GOLD),t('알고리즘',5,3.1,34,CYAN))
        self.add(titles,dots);self.play(TransformFromCopy(dots,structure),GrowArrow(Arrow([-3.4,.9,0],[-1.8,.9,0],color=MUTED)),run_time=1.6)
        self.play(TransformFromCopy(structure,net),GrowArrow(Arrow([1.8,.9,0],[3.4,.9,0],color=MUTED)),run_time=1.6)
        self.play(FadeIn(t('구조를 발견하고, 계산을 다시 설계한다',y=-1.75,size=33)),run_time=.7)
    def s07(self):
        levels=[];edges=[]
        for d in range(6):
            count=2**d; yy=3.2-d*.92
            pts=[np.array([-6.7+(i+.5)*13.4/count,yy,0]) for i in range(count)]
            levels.append(VGroup(*[Dot(p,radius=.065 if d<5 else .04,color=CYAN) for p in pts]))
            if d:
                prev=[n.get_center() for n in levels[d-1]]
                edges.append(VGroup(*[Line(prev[i//2],p,color=DIM,stroke_width=1) for i,p in enumerate(pts)]))
        self.add(levels[0])
        for d in range(1,6):self.play(Create(edges[d-1]),FadeIn(levels[d]),run_time=.65 if d<4 else .8)
        self.to(37)
        self.play(VGroup(*levels,*edges).animate.scale(.92).shift(UP*.15),run_time=1)
        self.play(FadeIn(eq(r'2^n',x=-2.25,y=-2.35,size=43,color=GOLD)),FadeIn(t('개의 후보 · 모두 확인해야 할까?',x=1.2,y=-2.35,size=29,color=GOLD)),run_time=.65)
    def s08(self):
        net=network(-5,.7,1.2);self.play(Create(net),FadeIn(t('Algorithm',-5,-2.3,30,CYAN)),run_time=.8)
        # Brief butterfly rewiring before introducing the other two subjects.
        butterfly=VGroup(*[Line([-6.2,y,0],[-3.8,z,0],color=CYAN,stroke_width=1.6) for y,z in [(1.9,1.9),(-.5,-.5),(1.9,-.5),(-.5,1.9)]],*[node(x,y,r=.15) for x in [-6.2,-3.8] for y in [1.9,-.5]])
        self.play(Transform(net,butterfly),run_time=1.1);self.to(45)
        diagram=complexity();self.play(Create(diagram),FadeIn(t('Complexity',0,-2.3,30,GOLD)),run_time=1.3)
        self.play(FadeIn(t('포함은 알려져 있지만, 같은지는 미해결',y=-2.85,size=20,color=MUTED)),run_time=.5);self.to(49)
        sphere=bloch(5);self.play(Create(sphere),FadeIn(t('Computation',5,-2.3,30,PURPLE)),run_time=1.3)
        circuit=VGroup(Line([3.75,-1.45,0],[6.3,-1.45,0],color=PURPLE),Square(side_length=.4,color=PURPLE).move_to([4.6,-1.45,0]),t('H',4.6,-1.45,18,PURPLE),Dot([5.6,-1.45,0],radius=.05,color=PURPLE))
        self.play(Create(circuit),run_time=.6)
    def s09(self):
        bg=network(0,1.9,1.35).set_opacity(.12);self.add(bg)
        self.play(FadeIn(t('결국 우리는 무엇을',y=-.3,size=49)),FadeIn(t('계산해야 하는가?',y=-1.15,size=49,color=CYAN)),run_time=.85)
        self.play(FadeIn(t('What do we really need to compute?',y=-2.15,size=24,color=MUTED)),run_time=.5)

class Shot01(IntroScene):shot=0
class Shot02(IntroScene):shot=1
class Shot03(IntroScene):shot=2
class Shot04(IntroScene):shot=3
class Shot05(IntroScene):shot=4
class Shot06(IntroScene):shot=5
class Shot07(IntroScene):shot=6
class Shot08(IntroScene):shot=7
class Shot09(IntroScene):shot=8
