"""107-second Chapter 2: Wilson, Fermat, and computation structure."""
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

def box(label,x,y,color,w=1.5):
    return VGroup(RoundedRectangle(width=w,height=.65,corner_radius=.055,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.07).move_to([x,y,0]),t(label,x,y,26,color))

def table(n,x=0,y=.7,step=.6,highlight=True):
    cells=VGroup();heads=VGroup()
    for a in range(1,n):
        yy=y+((n-2)/2-(a-1))*step
        heads.add(t(str(a),x-(n/2)*step,yy,25,RED if n==8 and a%2==0 else MUTED))
        for b in range(1,n):
            xx=x+((b-1)-(n-2)/2)*step;v=a*b%n;col=GREEN if highlight and v==1 else RED if n==8 and v==0 else DIM
            cells.add(VGroup(Square(side_length=step*.9,color=col,stroke_width=1,fill_color=col,fill_opacity=.16 if col!=DIM else .03).move_to([xx,yy,0]),t(str(v),xx,yy,25,GREEN if highlight and v==1 else RED if n==8 and v==0 else INK)))
    for b in range(1,n):heads.add(t(str(b),x+((b-1)-(n-2)/2)*step,y+n/2*step,25,MUTED))
    return VGroup(cells,heads)

def residues(x=0,y=.55,r=1.8):
    g=VGroup(Circle(radius=r,color=DIM,stroke_width=1).move_to([x,y,0]))
    for k in range(7):
        angle=PI/2-TAU*k/7;xx=x+r*np.cos(angle);yy=y+r*np.sin(angle)
        g.add(VGroup(Circle(radius=.29,color=MUTED if k==0 else CYAN,stroke_width=1.2,fill_color=config.background_color,fill_opacity=1).move_to([xx,yy,0]),t(str(k),xx,yy,29,MUTED if k==0 else INK)))
    return g

def product_layer(y,repeated=False):
    xs=np.linspace(-6,6,8);col=CYAN if repeated else RED
    operands=VGroup(*[VGroup(Circle(radius=.27,color=col,stroke_width=1.4).move_to([x,y,0]),t('a' if repeated else str(i+1),x,y,25)) for i,x in enumerate(xs)])
    outputs=VGroup();edges=VGroup()
    for i in range(4):
        x=(xs[2*i]+xs[2*i+1])/2
        outputs.add(box('a²' if repeated else str((2*i+1)*(2*i+2)),x,y-1.1,col,w=1.1))
        edges.add(Line([xs[2*i],y-.28,0],[x,y-.76,0],color=DIM),Line([xs[2*i+1],y-.28,0],[x,y-.76,0],color=DIM))
    return VGroup(operands,edges,outputs)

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
        q=t('N은 소수인가?',y=3,size=39)
        left=VGroup(t('약수 탐색',-3.7,1.85,30,CYAN),*[box(f'% {d}',-5.8+(d-2)*1.03,.65,CYAN,w=.9) for d in range(2,7)],t('2부터 ⌊√N⌋까지',-3.7,-.45,27,MUTED))
        self.add(q,left);self.to(4)
        right=VGroup(RoundedRectangle(width=5.5,height=3.5,corner_radius=.1,color=GOLD).move_to([3.7,.5,0]),t('다른 수학적 표현',3.7,1.8,30,GOLD),t('?',3.7,.2,88,GOLD),t('약수를 직접 찾지 않고?',3.7,-.9,26,GOLD))
        self.play(FadeIn(right),GrowArrow(Arrow([-1,.5,0],[.6,.5,0],color=GOLD)),run_time=1.3)
    def s02(self):
        r=residues(x=1.1,y=.45,r=2);self.play(Create(r),run_time=1.1)
        self.add(t('mod 7',1.1,.6,42),t('나머지 체계',1.1,-.1,23,MUTED))
        self.play(FadeIn(eq(r'7\equiv0',x=-4.8,y=1.3,size=34)),FadeIn(eq(r'8\equiv1',x=-4.8,y=.4,size=34)),FadeIn(eq(r'9\equiv2',x=-4.8,y=-.5,size=34)),run_time=.7)
        self.play(r[1].animate.fade(.65),run_time=.5)
    def s03(self):
        tab=table(7,x=-2.8,y=.45,step=.67,highlight=False)
        self.add(t('mod 7',-2.8,3.4,31,CYAN),tab[1])
        self.play(LaggedStart(*[FadeIn(c) for c in tab[0]],lag_ratio=.025),run_time=2)
        self.to(17)
        for a in range(1,7):
            b=pow(a,-1,7);cell=tab[0][(a-1)*6+b-1]
            self.play(cell[0].animate.set_stroke(GREEN).set_fill(GREEN,.22),cell[1].animate.set_color(GREEN),run_time=.45)
        examples=VGroup(eq(r'2\cdot4\equiv1\pmod7',x=3.6,y=1.7,size=34,color=CYAN),eq(r'3\cdot5\equiv1\pmod7',x=3.6,y=.6,size=34,color=PURPLE),eq(r'6\cdot6\equiv1\pmod7',x=3.6,y=-.5,size=34,color=GOLD))
        self.play(FadeIn(examples),run_time=.7);self.to(21)
        self.play(FadeIn(t('곱셈 역원',3.6,-1.7,35,GREEN)),FadeIn(eq(r'a\cdot b\equiv1\pmod7',y=-2.6,size=34,color=GREEN)),run_time=.65)
    def s04(self):
        xs=np.linspace(-6,6,6);colors=[GOLD,CYAN,PURPLE,CYAN,PURPLE,GOLD]
        nums=VGroup(*[VGroup(Circle(radius=.4,color=c,stroke_width=1.8).move_to([x,.2,0]),t(str(i+1),x,.2,37)) for i,(x,c) in enumerate(zip(xs,colors))])
        self.play(FadeIn(nums),run_time=.7);self.to(25)
        a=CubicBezier([xs[1],.6,0],[xs[1],2.75,0],[xs[3],2.75,0],[xs[3],.6,0],color=CYAN,stroke_width=2)
        b=CubicBezier([xs[2],-.2,0],[xs[2],-2.1,0],[xs[4],-2.1,0],[xs[4],-.2,0],color=PURPLE,stroke_width=2)
        self.play(Create(a),FadeIn(eq(r'2\cdot4\equiv1',x=-1.2,y=2.5,size=29,color=CYAN)),run_time=.8)
        self.play(Create(b),FadeIn(eq(r'3\cdot5\equiv1',x=1.2,y=-1.9,size=29,color=PURPLE)),run_time=.8);self.to(27)
        loops=VGroup(*[CubicBezier([x-.23,.55,0],[x-1.3,2.9,0],[x+1.3,2.9,0],[x+.23,.55,0],color=GOLD,stroke_width=2) for x in [xs[0],xs[5]]])
        self.play(Create(loops),FadeIn(eq(r'1^2\equiv1',x=-6,y=2.55,size=29,color=GOLD)),FadeIn(eq(r'6^2\equiv1',x=6,y=2.55,size=29,color=GOLD)),run_time=.8)
        self.play(FadeIn(t('자기 역원',-6,-1.1,25,GOLD)),FadeIn(t('자기 역원',6,-1.1,25,GOLD)),FadeIn(eq(r'6\equiv-1\pmod7',x=4.6,y=-2.6,size=29,color=GOLD)),run_time=.6)
    def s05(self):
        first=eq(r'6!=1\times2\times3\times4\times5\times6',y=2.6,size=40)
        paired=eq(r'=1\times(2\times4)\times(3\times5)\times6',y=1.15,size=40)
        reduced=eq(r'\equiv1\times1\times1\times6\pmod7',y=-.3,size=40,color=CYAN)
        result=eq(r'\equiv6\equiv-1\pmod7',y=-1.95,size=49,color=GREEN)
        self.add(first);self.play(TransformFromCopy(first,paired),run_time=1)
        self.play(TransformFromCopy(paired,reduced),run_time=1)
        self.play(TransformFromCopy(reduced,result),run_time=.8)
    def s06(self):
        prime=table(7,x=-3.8,y=.9,step=.52);composite=table(8,x=3.8,y=.9,step=.47)
        self.add(t('소수 · mod 7',-3.8,3.4,29,CYAN))
        self.play(FadeIn(prime),run_time=.8);self.to(37)
        self.play(FadeIn(t('합성수 · mod 8',3.8,3.4,29,RED)),FadeIn(composite),run_time=.8);self.to(39)
        self.play(FadeIn(eq(r'6!\equiv-1\pmod7',x=-3.8,y=-1.25,size=31,color=GREEN)),FadeIn(eq(r'7!\equiv0\pmod8',x=3.8,y=-1.25,size=31,color=RED)),run_time=.5)
        self.add(t('2·4·6에는 곱셈 역원이 없다',3.8,-1.83,23,RED));self.to(41)
        theorem=VGroup(t('윌슨의 정리',y=-2.07,size=29,color=GOLD),eq(r'N\geq2:\quad N\text{ prime}\iff(N-1)!\equiv-1\pmod N',y=-2.72,size=31))
        self.play(prime.animate.fade(.5),composite.animate.fade(.5),FadeIn(theorem),run_time=.65)
    def s07(self):
        self.add(t('N은 소수인가?',y=3,size=39))
        left=VGroup(t('약수의 존재 여부',-3.9,1.9,31,RED),*[box(f'% {d}',-5.9+(d-2)*1.05,.8,RED,w=.94) for d in range(2,7)],t('약수를 찾는다',-3.9,-.35,27,MUTED))
        right=VGroup(t('나머지 체계의 곱셈 구조',3.9,1.9,30,CYAN),eq(r'(N-1)!\equiv-1\pmod N',x=3.9,y=.5,size=34,color=CYAN),t('역원 관계를 이용한다',3.9,-.6,27,MUTED))
        self.add(left);self.play(GrowArrow(Arrow([-1,.6,0],[.8,.6,0],color=GOLD)),FadeIn(right),run_time=1.1)
        self.play(FadeIn(t('같은 문제, 다른 수학적 표현',y=-2.15,size=37,color=GOLD)),run_time=.7)
    def s08(self):
        self.add(t('36! mod 37',y=3,size=39))
        factors=VGroup(*[box(s,-6+i*2,1.7,INK,w=1.45) for i,s in enumerate(['1','2','3','4','5','…','36'])])
        ops=VGroup()
        for i in range(6):
            x=-4.9+i*1.95
            ops.add(Line([-6+2*i,1.35,0],[x,.2,0],color=DIM),Line([x-.55,.2,0],[x,.2,0],color=RED),VGroup(Circle(radius=.22,color=RED).move_to([x,.2,0]),t('×',x,.2,25,RED)))
        self.play(FadeIn(factors),run_time=.8)
        self.play(LaggedStart(*[Create(o) for o in ops],lag_ratio=.08),run_time=2)
        update=eq(r'r\leftarrow(r\cdot k)\bmod37,\qquad k=2,\ldots,36',y=-1.15,size=35,color=CYAN)
        self.play(FadeIn(update),FadeIn(t('35회 곱셈 · 각 단계에서 mod 37',y=-2.1,size=29,color=RED)),run_time=.7);self.to(57)
        old=Group(*[m for m in self.mobjects if m.z_index<40])
        comparison=cost_compare(37)
        self.play(FadeOut(old),FadeIn(comparison),run_time=.4)
        for n in [101,1009]:
            nxt=cost_compare(n);self.play(ReplacementTransform(comparison,nxt),run_time=.4);comparison=nxt;self.wait(.45)
    def s09(self):
        left=VGroup(t('정확한 수학적 조건',-3.8,2.35,34,GREEN),eq(r'(N-1)!\equiv-1\pmod N',x=-3.8,y=.9,size=35),t('소수 판별의 필요충분조건',-3.8,-.2,28,GREEN))
        right=VGroup(t('효율적인 계산인가?',3.8,2.35,34,RED),eq(r'O(N)\quad\text{vs.}\quad O(\sqrt N)',x=3.8,y=.9,size=35,color=RED),t('직접 순차 구현은 반복 횟수가 더 많다',3.8,-.2,27,RED,width=6.3))
        self.play(FadeIn(left),run_time=.8);self.play(FadeIn(right),run_time=.8)
        self.play(FadeIn(t('정확한 수학적 표현 ≠ 효율적인 계산 구조',y=-1.7,size=37,color=GOLD)),FadeIn(t('새로운 표현을 발견한 뒤에도, 계산 방법을 설계해야 한다',y=-2.6,size=25,color=MUTED)),run_time=.8)
    def s10(self):
        xs=np.linspace(-5.5,5.5,6)
        top=VGroup(*[box(str(a),x,1.75,CYAN) for a,x in enumerate(xs,1)])
        bottom=VGroup(*[box(str(3*a%7),x,-.65,PURPLE) for a,x in enumerate(xs,1)])
        self.add(t('3을 곱하고, 7로 나눈 나머지',y=3,size=33),top)
        arrows=VGroup(*[VGroup(DashedLine([x,1.35,0],[x,-.2,0],color=DIM),t('× 3',x,.6,24,GOLD)) for x in xs])
        self.play(Create(arrows),FadeIn(bottom),run_time=1.2)
        self.play(*[b.animate.move_to([xs[(3*a%7)-1],-.65,0]) for a,b in enumerate(bottom,1)],run_time=1.1)
        self.play(FadeIn(t('원소는 같고, 순서만 달라진다',y=-2.1,size=32,color=CYAN)),run_time=.6)
    def s11(self):
        top=eq(r'(3\cdot1)(3\cdot2)\cdots(3\cdot6)\equiv6!\pmod7',y=2.7,size=36)
        factored=eq(r'3^6\cdot6!\equiv6!\pmod7',y=1.4,size=44,color=CYAN)
        reduced=eq(r'3^6\equiv1\pmod7',y=.05,size=48,color=GREEN)
        self.add(top);self.play(TransformFromCopy(top,factored),run_time=1.2);self.to(77)
        self.play(TransformFromCopy(factored,reduced),FadeIn(t('6!의 곱셈 역원이 존재하므로 약분 가능',y=-.82,size=25,color=MUTED)),run_time=.8);self.to(79)
        self.play(FadeIn(t('페르마의 소정리',y=-1.6,size=31,color=GOLD)),FadeIn(eq(r'a^{p-1}\equiv1\pmod p',y=-2.3,size=43,color=GREEN)),FadeIn(t('p는 소수, gcd(a, p) = 1',y=-2.78,size=22,color=MUTED)),run_time=.7)
    def s12(self):
        self.add(t('밑 2로 같은 조건을 검사하면',y=3,size=33))
        left=VGroup(t('7',-3.9,1.9,62,CYAN),t('소수',-3.9,1.05,28,CYAN),eq(r'2^6\equiv1\pmod7',x=-3.9,y=.1,size=36,color=GREEN))
        right=VGroup(t('341',3.9,1.9,62,RED),t('합성수',3.9,1.05,28,RED),eq(r'2^{340}\equiv1\pmod{341}',x=3.9,y=.1,size=36,color=GREEN))
        self.play(FadeIn(left),run_time=.7);self.play(FadeIn(right),run_time=.7)
        self.play(FadeIn(eq(r'341=11\times31',y=-1.05,size=43,color=RED)),run_time=.8)
        self.play(FadeIn(t('조건 만족 ≠ 소수 확정',y=-2.1,size=39,color=GOLD)),FadeIn(t('341은 밑 2에 대한 페르마 유사소수',y=-2.8,size=24,color=MUTED)),run_time=.6)
    def s13(self):
        self.add(t('윌슨의 정리에서 계산하는 식',y=3,size=30,color=RED),eq(r'(N-1)!',y=2.2,size=48,color=RED))
        top=VGroup(*[box(s,-6+i*2,1.15,RED,w=1.4) for i,s in enumerate(['1','2','3','4','5','…','N−1'])])
        self.play(FadeIn(top),run_time=.8)
        self.play(FadeIn(t('페르마의 소정리에서 계산하는 식',y=-.05,size=30,color=CYAN)),FadeIn(eq(r'a^{N-1}',y=-.85,size=48,color=CYAN)),run_time=.7)
        bottom=VGroup(*[box('…' if i==5 else 'a',-6+i*2,-1.85,CYAN,w=1.4) for i in range(7)])
        self.play(TransformFromCopy(top,bottom),run_time=1.1)
        self.play(FadeIn(t('판별 조건의 논리적 강도는 서로 다르다',y=-2.78,size=23,color=MUTED)),run_time=.5)
    def s14(self):
        a=product_layer(2.35);b=product_layer(-.6,True)
        self.add(t('서로 다른 피연산자',y=3.05,size=27,color=RED))
        self.play(FadeIn(a),run_time=1)
        self.play(FadeIn(t('동일한 피연산자',y=.13,size=27,color=CYAN)),FadeIn(b),run_time=1.1)
        self.play(FadeIn(t('같은 중간값 a²가 반복된다',y=-2.65,size=30,color=GOLD)),run_time=.7)
    def s15(self):
        layer=product_layer(2.6,True);self.add(layer)
        xs=[-5.14,-1.71,1.71,5.14]
        nextnodes=VGroup(box('a⁴',-3.43,-.05,CYAN,w=1.1),box('a⁴',3.43,-.05,CYAN,w=1.1),box('a⁸',0,-1.48,CYAN,w=1.1))
        edges=VGroup(*[Line([x,1.17,0],[-3.43 if i<2 else 3.43,.28,0],color=DIM) for i,x in enumerate(xs)],Line([-3.43,-.38,0],[0,-1.15,0],color=DIM),Line([3.43,-.38,0],[0,-1.15,0],color=DIM))
        self.play(Create(edges),FadeIn(nextnodes),run_time=1.1);self.to(103)
        self.play(*[n.animate.set_color(GOLD) for n in layer[2]],run_time=.6)
        self.play(Create(SurroundingRectangle(layer[2],buff=.16,color=GOLD)),run_time=.6);self.to(105)
        self.play(FadeIn(t('동일한 계산을 반복할 필요가 있을까?',y=-2.65,size=34,color=GOLD)),run_time=.7)

def cost_compare(n):
    full=n-2;reduced=math.isqrt(n)-1;ratio=reduced/full
    return VGroup(t(f'N = {n:,}',y=3,size=39),t('윌슨 · 팩토리얼 직접 계산',-3.8,2.05,27,RED),Rectangle(width=12,height=.6,color=RED,fill_color=RED,fill_opacity=.16).move_to([0,1.32,0]),t(f'{full:,}회 곱셈',0,1.32,30,RED),t('제곱근 이하 시험 나눗셈',-3.8,.38,27,CYAN),Rectangle(width=12,height=.6,color=DIM).move_to([0,-.35,0]),Rectangle(width=12*ratio,height=.6,color=CYAN,fill_color=CYAN,fill_opacity=.3).move_to([-6+6*ratio,-.35,0]),t(f'{reduced}회 나눗셈',0,-.35,30,CYAN),eq(r'O(N)\quad\text{vs.}\quad O(\sqrt N)',y=-1.48,size=39),t('직접 구현의 연산 횟수 · 연산 하나의 비용은 같다고 가정하지 않음',y=-2.4,size=23,color=MUTED),t('N의 값 기준 · 비트 복잡도와 구분',y=-2.83,size=21,color=MUTED))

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
