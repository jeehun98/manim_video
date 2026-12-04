"""213-second Chapter 7: arithmetic circuits and VP versus VNP."""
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
from math_data import PERMS, parity, permanent, gaussian_steps, vnp_terms
DATA = json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

def t(s, x=0, y=0, size=30, color=INK, width=14.5):
    return text(s, x, y, size, color, width)

def eq(s, x=0, y=0, size=40, color=INK):
    return MathTex(s, font_size=size, color=color).move_to([x,y,0])

def box(label,x,y,color=CYAN,w=1.4,h=.65,size=27):
    return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.055,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.06).move_to([x,y,0]),t(label,x,y,size,color))

def arrow(a,b,color=GOLD):
    return Arrow([*a,0],[*b,0],buff=.13,color=color,stroke_width=2,max_tip_length_to_length_ratio=.14)

def node(label,x,y,color=CYAN,r=.32,size=30):
    return VGroup(Circle(r,color=color,stroke_width=1.4,fill_color=config.background_color,fill_opacity=1).move_to([x,y,0]),t(label,x,y,size,color))

def circuit(factored=False,values=None):
    ip=[(-5,2.6),(-1.7,2.6),(1.7,2.6),(5,2.6)]
    if factored:
        ops=[(-3.35,.6,'+'),(3.35,.6,'+'),(0,-1.5,'×')]
        links=[(ip[0],ops[0]),(ip[1],ops[0]),(ip[2],ops[1]),(ip[3],ops[1]),(ops[0],ops[2]),(ops[1],ops[2])]
        nums=None if values is None else [values[0]+values[1],values[2]+values[3],(values[0]+values[1])*(values[2]+values[3])]
    else:
        ops=[(-5,1,'×'),(-1.7,1,'×'),(1.7,1,'×'),(5,1,'×'),(-3.35,-.5,'+'),(3.35,-.5,'+'),(0,-1.9,'+')]
        links=[(ip[a],ops[b]) for a,b in [(0,0),(2,0),(0,1),(3,1),(1,2),(2,2),(1,3),(3,3)]]+[(ops[a],ops[b]) for a,b in [(0,4),(1,4),(2,5),(3,5),(4,6),(5,6)]]
        if values is None:nums=None
        else:
            a,b,c,d=values;nums=[a*c,a*d,b*c,b*d,a*c+a*d,b*c+b*d,(a+b)*(c+d)]
    wires=VGroup(*[Line([a[0],a[1]-.28,0],[b[0],b[1]+.32,0],color=DIM,stroke_width=1.6) for a,b in links])
    inputs=VGroup(*[node(str(values[i]) if values is not None else 'abcd'[i],x,y,INK) for i,(x,y) in enumerate(ip)])
    gates=VGroup(*[node(str(nums[i]) if nums is not None else op,x,y,GOLD if op=='×' else CYAN,r=.36,size=27) for i,(x,y,op) in enumerate(ops)])
    return VGroup(wires,inputs,gates)

def matrix_display(entries,x=0,y=0,cell=.9,selected=(),symbolic=False):
    g=VGroup();n=len(entries)
    for i,row in enumerate(entries):
        for j,value in enumerate(row):
            px=x+(j-(n-1)/2)*cell;py=y+((n-1)/2-i)*cell
            col=CYAN if (i,j) in selected else DIM
            square=Square(cell*.9,color=col,stroke_width=1.2,fill_color=col,fill_opacity=.12 if col==CYAN else .035).move_to([px,py,0]);g.add(square)
            if symbolic:g.add(eq(fr'x_{{{i+1}{j+1}}}',px,py,27,CYAN if col==CYAN else MUTED))
            elif value is not None:g.add(t(str(value),px,py,31,INK))
    return g

def matching(p,x=0):
    g=VGroup();col=CYAN if parity(p)==1 else RED
    for i in range(3):
        y=2-i*1.2;g.add(node(str(i+1),x-1.5,y,INK,r=.23,size=23),node(str(i+1),x+1.5,y,INK,r=.23,size=23))
        g.add(Line([x-1.25,y,0],[x+1.25,2-p[i]*1.2,0],color=col,stroke_width=2))
    return g

def small_circuit(x=0,y=0,scale=1):
    return circuit(True).scale(scale).shift([x,y,0])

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
        self.add(t('Repeated squaring',-4.8,3.1,24,MUTED),t('Dynamic programming',0,3.1,24,MUTED),t('FFT',4.8,3.1,24,MUTED))
        group=VGroup()
        for i,label in enumerate(['a','a²','a⁴','a⁸']):
            x=-6.4+i*1.05;group.add(node(label,x,1.8,r=.25,size=24))
            if i:group.add(Line([x-.8,1.8,0],[x-.3,1.8,0],color=CYAN))
        for i in range(4):
            x=-1.6+i*1.05;group.add(node(f'F{i}',x,1.8,r=.25,size=22))
            if i:group.add(Line([x-.8,1.8,0],[x-.3,1.8,0],color=CYAN))
        for i in range(4):group.add(Line([3.1,2.6-i*.55,0],[6.5,.95+i*.55,0],color=CYAN,stroke_width=1.3))
        self.play(Create(group),run_time=1.8);self.to(6)
        self.play(FadeIn(box('Computation structure',0,-.8,GOLD,w=7,h=1,size=36)),run_time=.6)
        for x in [-4.8,0,4.8]:self.add(arrow((x,1.1),(0,-.2),MUTED))
        self.add(t('계산 과정 자체가 수학적 연구 대상이 된다',y=-2.4,size=33))
    def s02(self):
        self.add(eq(r'f(a,b,c,d)=ac+ad+bc+bd',y=3.1,size=47))
        self.to(15)
        cards=VGroup()
        for x,label in zip([-5.4,-1.8,1.8,5.4],['ac','ad','bc','bd']):
            card=box(label,x,1.6,GOLD,w=2.6,h=.9,size=36);self.play(FadeIn(card),run_time=.4);cards.add(card)
        for x in [-3.6,3.6]:self.play(FadeIn(node('+',x,-.1)),run_time=.4)
        self.play(FadeIn(node('+',0,-1.5)),run_time=.4)
        self.add(t('곱셈 4회 + 덧셈 3회 = 연산 7회',y=-2.6,size=35,color=GOLD))
    def s03(self):
        g=circuit();self.play(FadeIn(g[1]),run_time=.6);self.play(Create(g[0]),FadeIn(g[2]),run_time=1.6)
        self.add(t('입력: a, b, c, d     출력: ac + ad + bc + bd',y=-2.7,size=29),t('연산 게이트 7개 · 입력 노드는 세지 않음',y=3.5,size=21,color=MUTED))
    def s04(self):
        a=eq(r'ac+ad+bc+bd',y=2.4,size=58);self.add(a)
        self.to(30);b=eq(r'a(c+d)+b(c+d)',y=.6,size=58,color=CYAN);self.play(TransformFromCopy(a,b),run_time=.7)
        self.to(32);c=eq(r'(a+b)(c+d)',y=-1.3,size=65,color=GOLD);self.play(TransformFromCopy(b,c),run_time=.8)
        self.add(t('분배법칙으로 공통 부분을 묶는다',y=-2.65,size=28,color=MUTED))
    def s05(self):
        left=circuit().scale(.53).shift(LEFT*3.8+UP*.2);right=circuit(True).scale(.53).shift(RIGHT*3.8+UP*.2)
        self.add(t('전개한 회로',-3.8,3,29),t('인수분해한 회로',3.8,3,29));self.play(FadeIn(left),FadeIn(right),run_time=.7)
        self.add(t('연산 게이트 7개',-3.8,-1.9,28,GOLD),t('연산 게이트 3개',3.8,-1.9,28,CYAN))
        self.to(38)
        for values,end in [((2,3,4,5),41),((3,3,4,5),46)]:
            nl=circuit(values=values).scale(.53).shift(LEFT*3.8+UP*.2);nr=circuit(True,values).scale(.53).shift(RIGHT*3.8+UP*.2)
            self.play(ReplacementTransform(left,nl),ReplacementTransform(right,nr),run_time=.6);left,right=nl,nr
            result=t(f'입력 {values} → 두 출력 모두 {(values[0]+values[1])*(values[2]+values[3])}',y=-2.65,size=27,color=GREEN)
            self.play(FadeIn(result),run_time=.3);self.to(end);self.remove(result)
    def s06(self):
        self.add(box('다항식 f',0,2.8,INK,w=4,size=34))
        for x,n in [(-4.8,7),(0,5),(4.8,3)]:
            self.add(arrow((0,2.3),(x,1.7),MUTED),RoundedRectangle(width=3.9,height=2.7,corner_radius=.08,color=CYAN if n==3 else MUTED).move_to([x,.1,0]))
            for j in range(n):self.add(node('+' if j%2 else '×',x-.95+(j%3)*.95,.9-(j//3)*.8,r=.2,size=20))
            self.add(t(f'{n}개 연산',x,-1.8,28,CYAN if n==3 else MUTED))
        self.to(55);self.play(FadeIn(t('모든 다항식에 작은 회로가 존재할까?',y=-2.65,size=33,color=GOLD)),run_time=.5)
    def s07(self):
        for x,name,col,sign in [(-4,'Determinant',CYAN,'-'),(4,'Permanent',PURPLE,'+')]:
            self.add(t(name,x,3,31,col),eq(r'\begin{pmatrix}a&b\\c&d\end{pmatrix}',x,1.2,58),eq('ad'+sign+'bc',x,-1,53,col))
        self.add(t('예시는 ℚ 또는 ℝ 위에서 · 표수 2에서는 det = perm',y=-2.65,size=24,color=MUTED))
    def s08(self):
        grid=matrix_display([[0]*3 for _ in range(3)],-3.7,.6,1.2,symbolic=True);self.add(grid,t('각 행과 각 열에서 정확히 하나',y=3.3,size=29))
        self.add(t('각 선택 방법은 하나의 순열에 대응한다',y=-2.65,size=28))
        term=VGroup()
        for p,end in [(PERMS[0],68),(PERMS[3],71),(PERMS[5],73)]:
            ng=matrix_display([[0]*3 for _ in range(3)],-3.7,.6,1.2,[(i,j) for i,j in enumerate(p)],True)
            formula=''.join(fr'x_{{{i+1}{j+1}}}' for i,j in enumerate(p));nt=VGroup(eq(formula,3.3,.7,45,CYAN),t('σ = '+str(tuple(j+1 for j in p)),3.3,-.6,28,MUTED))
            self.play(ReplacementTransform(grid,ng),FadeOut(term),FadeIn(nt),run_time=.5);grid,term=ng,nt
            self.to(end)
    def s09(self):
        self.play(Create(matching((0,1,2),-3.7)),Create(matching((1,0,2),3.7)),run_time=1.2)
        self.add(t('짝순열',-3.7,3.2,30,CYAN),t('홀순열',3.7,3.2,30,RED),t('행렬식 계수 +1',-3.7,-1.6,31,CYAN),t('행렬식 계수 −1',3.7,-1.6,31,RED),t('퍼머넌트: 두 항의 계수 모두 +1',y=-2.3,size=32,color=PURPLE),t('원소가 음수라면 항의 값도 음수일 수 있음',y=-2.8,size=23,color=MUTED))
    def s10(self):
        self.add(eq(r'\det_2=ad-bc\qquad\operatorname{perm}_2=ad+bc',y=3.3,size=33))
        current=VGroup()
        for n,end in [(2,86),(4,88),(8,91)]:
            g=VGroup(matrix_display([[None]*n for _ in range(n)],-4,.8,3.6/n,[(i,i) for i in range(n)]),t(f'{n} × {n}',-4,-1.6,31,CYAN),t(f'{n*n}개 원소',-4,-2.4,27,CYAN),t(f'{n}! = {math.factorial(n):,}개 항',3.7,-1.6,32,RED))
            for j in range(min(math.factorial(n),160)):g.add(Rectangle(width=.19,height=.28,color=RED,fill_opacity=.55,stroke_width=.7).move_to([1.3+(j%20)*.25,2.5-(j//20)*.38,0]))
            if n==8:g.add(t('160개만 표시 · 나머지 생략',3.7,-2.4,24,MUTED))
            self.play(FadeOut(current),FadeIn(g),run_time=.4);current=g;self.to(end)
    def s11(self):
        self.add(t('순열 전개: 6개 항',-4,3.2,28,RED),t('가우스 소거법',3.5,3.2,28,CYAN))
        for j,p in enumerate(PERMS):self.add(eq(('+' if parity(p)==1 else '-')+''.join(fr'x_{{{i+1}{k+1}}}' for i,k in enumerate(p)),-4,2.2-j*.6,25,RED))
        self.add(t('수치 소거는 나눗셈을 사용할 수 있음 · det 다항식에는 나눗셈 없는 다항 규모 회로도 존재',y=-2.75,size=20,color=MUTED))
        steps=gaussian_steps();grid=matrix_display(steps[0],3.5,.9,1.1);self.add(grid)
        self.to(96)
        for i,(label,end) in enumerate([('R₂ ← R₂ − 2R₁',98),('R₃ ← R₃ − 3R₁',100),('R₃ ← R₃ − 2R₂',102)]):
            ng=matrix_display(steps[i+1],3.5,.9,1.1);lab=t(label,3.5,-1.25,28,GOLD);self.play(ReplacementTransform(grid,ng),FadeIn(lab),run_time=.4);grid=ng
            if i==2:self.add(eq(r'\det A=1\cdot1\cdot1=1',3.5,-2,34,GREEN))
            self.to(end);self.remove(lab)
    def s12(self):
        old=[[1,2],[3,4]];new=[[1,2],[0,-2]]
        l=matrix_display(old,-3.6,1.3,1.2);r=matrix_display(old,3.6,1.3,1.2)
        self.add(l,r,t('Determinant',-3.6,3.1,30,CYAN),t('Permanent',3.6,3.1,30,PURPLE),t('R₂ ← R₂ − 3R₁',y=3.75,size=25,color=GOLD))
        ld=eq(r'4-6=-2',-3.6,-.6,46,CYAN);rp=eq(r'4+6=10',3.6,-.6,46,PURPLE);self.add(ld,rp);self.to(105)
        self.play(ReplacementTransform(l,matrix_display(new,-3.6,1.3,1.2)),ReplacementTransform(r,matrix_display(new,3.6,1.3,1.2)),ReplacementTransform(ld,eq(r'-2-0=-2',-3.6,-.6,46,GREEN)),ReplacementTransform(rp,eq(r'-2+0=-2',3.6,-.6,46,RED)),run_time=.8)
        self.add(t('값 보존',-3.6,-1.6,30,GREEN),t('값이 바뀜: 10 → −2',3.6,-1.6,30,RED),eq(r'tab-tab=0\qquad tab+tab=2tab',y=-2.65,size=32,color=GOLD))
    def s13(self):
        self.add(t('Algebraic Complexity Theory',y=1.7,size=45),t('대수적 계산 복잡도',y=.4,size=35,color=CYAN),eq(r'\det(X)\qquad\operatorname{perm}(X)',y=-1,size=44),t('어떤 다항식을 작은 산술 회로로 계산할 수 있는가?',y=-2.5,size=31,color=GOLD))
    def s14(self):
        for i,n in enumerate([2,3,4,5]):
            x=-5.4+i*3.6;g=VGroup(matrix_display([[None]*n for _ in range(n)],x,1.6,1.8/n,[(j,j) for j in range(n)]),t(f'det{str(n).translate(str.maketrans("0123456789","₀₁₂₃₄₅₆₇₈₉"))}',x,-.1,32,CYAN),t(f'perm{str(n).translate(str.maketrans("0123456789","₀₁₂₃₄₅₆₇₈₉"))}',x,-1,30,PURPLE))
            self.play(FadeIn(g),run_time=.4)
        self.add(eq(r'\mathcal F=(f_1,f_2,f_3,\ldots,f_n,\ldots)',y=-2,size=38,color=GOLD),t('n × n 행렬 다항식: 변수 n²개 · 차수 n',y=-2.75,size=26,color=MUTED))
    def s15(self):
        for x,label in [(-5.4,'f₁'),(-1.8,'f₂'),(1.8,'f₃'),(5.4,'fₙ')]:self.add(t(label,x,3.2,29),small_circuit(x,.9,.23))
        self.play(FadeIn(eq(r'\mathrm{size}(C_n)=n^{O(1)}',y=-.7,size=49,color=CYAN)),run_time=.8)
        self.add(t('VP',y=-1.8,size=61,color=CYAN),t('변수 개수와 차수도 n에 대한 다항식으로 제한 · 고정된 체 위에서',y=-2.75,size=24,color=MUTED))
    def s16(self):
        toy=VGroup(t('x: 남는 기호 변수     y₁,y₂: 0 또는 1을 대입하는 보조 변수',y=3.3,size=25),eq(r'g(x,y_1,y_2)=(x+y_1)(x+y_2)',y=2.3,size=43))
        self.play(FadeIn(toy),run_time=.5);self.to(130)
        cards=VGroup()
        for x,bits,formula in [(-5.4,'00',r'x^2'),(-1.8,'01',r'x^2+x'),(1.8,'10',r'x^2+x'),(5.4,'11',r'x^2+2x+1')]:cards.add(box('',x,.7,PURPLE,w=3.2,h=1.5),t('y = '+bits,x,1.15,24,PURPLE),eq(formula,x,.25,29,CYAN))
        self.play(FadeIn(cards),run_time=.7);result=eq(r'f(x)=4x^2+4x+1',y=-1.5,size=50,color=GREEN);self.play(Write(result),run_time=.6)
        self.add(t('네 다항식을 합산 · 유리수 또는 실수 계수 예시',y=-2.6,size=25,color=MUTED));self.to(135)
        body=Group(*[m for m in self.mobjects if m.z_index<40]);self.play(FadeOut(body),run_time=.3)
        self.add(eq(r'f_n(x)=\sum_{y\in\{0,1\}^{m(n)}}g_n(x,y)',y=1.6,size=49),t('g의 가족은 VP · 보조 변수 수 m(n)도 다항식으로 제한',y=-.2,size=28),t('VNP',y=-1.6,size=62,color=PURPLE),t('VP ⊆ VNP · 합산 뒤에도 x에 대한 다항식이 남는다',y=-2.65,size=26,color=MUTED))
    def s17(self):
        self.add(box('각 항을 계산하는 작은 회로 g',0,2.7,CYAN,w=7,size=31))
        for i in range(8):self.add(box('g(x,'+format(i,'03b')+')',-6.3+i*1.8,.4,PURPLE,w=1.6,size=17),Line([0,2.3,0],[-6.3+i*1.8,.8,0],color=DIM))
        self.add(eq(r'\sum_{y\in\{0,1\}^{m}}g(x,y)',y=-1.3,size=42,color=GOLD),t('각 항의 쉬운 계산 ≠ 전체 합의 쉬운 계산',y=-2.65,size=29))
    def s18(self):
        p=(1,2,0);sym=matrix_display([[0]*3 for _ in range(3)],-3.7,1,1,[(i,j) for i,j in enumerate(p)],True)
        mask=[[int(j==p[i]) for j in range(3)] for i in range(3)];self.add(sym,matrix_display(mask,3.7,1,1,[(i,j) for i,j in enumerate(p)]),t('변수 행렬 X',-3.7,3.2,29,CYAN),t('이진 선택 마스크 Y',3.7,3.2,29,GOLD))
        self.play(Write(eq(r'x_{12}x_{23}x_{31}',y=-1.1,size=43,color=GREEN)),run_time=.7)
        self.add(t('한 행·한 열에 하나씩 고른 유효한 마스크 → 퍼머넌트의 한 항',y=-2.05,size=26),t('모든 이진 선택의 합: 유효하지 않은 마스크의 기여는 0',y=-2.75,size=24,color=MUTED))
    def s19(self):
        self.add(t('가정 ①  VP = VNP',-4,3.1,30,CYAN),t('가정 ②  VP ≠ VNP',4,3.1,30,PURPLE))
        left=VGroup(Circle(1.8,color=CYAN).move_to([-4,.6,0]),t('VP = VNP',-4,.6,37,CYAN),t('모든 VNP 가족에 다항 규모 회로',-4,-1.7,23))
        self.play(FadeIn(left),run_time=.6);self.to(156)
        right=VGroup(Circle(1.8,color=PURPLE).move_to([4,.6,0]),Circle(1.05,color=CYAN).move_to([3.55,.35,0]),t('VP',3.55,.35,37,CYAN),t('VNP',4.7,1.7,28,PURPLE),Dot([5.2,-.15,0],color=GOLD),t('다항 규모 회로가 없는 가족',4,-1.7,23,GOLD))
        self.play(FadeIn(right),run_time=.6);self.add(t('어떤 상수 k를 택해도 모든 n을 nᵏ 규모로 처리하는 회로 가족은 없는가?',y=-2.65,size=25,color=MUTED))
    def s20(self):
        self.add(t('November 23, 2026 · 공개 원고',y=3.2,size=27,color=MUTED))
        for x,name,title in [(-3.7,'OpenAI','VP and VNP are different'),(3.7,'Anthropic','VP ≠ VNP over every field')]:
            g=VGroup(box('',x,.8,INK,w=6.5,h=3.8),t(name,x,2.2,33),t(title,x,.8,26),eq(r'\mathrm{VP}\ne\mathrm{VNP}',x,-.4,43,GOLD));self.play(FadeIn(g),run_time=.7)
        self.add(t('초다항 산술 회로 하한',y=-1.8,size=32,color=GOLD),t('공개 연구 원고·Lean 형식화 자료의 결과 소개',y=-2.65,size=24,color=MUTED))
    def s21(self):
        self.add(t('ETH 연구',-4,3.2,33,CYAN),t('VP vs VNP 연구',4,3.2,33,PURPLE))
        self.add(box('더 빠른 알고리즘 발견',-4,1.4,CYAN,w=5.5,h=1.3,size=29),t('준지수 시간 상한',-4,-.1,30,CYAN),t('예상했던 지수 장벽에 도전',-4,-1.3,25,MUTED))
        self.to(180)
        self.play(FadeIn(box('모든 산술 회로에 대한 제한',4,1.4,PURPLE,w=5.5,h=1.3,size=29)),FadeIn(t('회로 규모의 초다항 하한',4,-.1,29,GOLD)),run_time=.7)
        self.add(t('정해진 크기 이하의 어떤 회로도 불가능',4,-1.3,24,MUTED),t('계산 방법의 발견과 계산 모형 전체의 한계는 다른 종류의 주장',y=-2.65,size=29))
    def s22(self):
        self.add(box('',-4,.5,CYAN,w=6,h=4.7),box('',4,.5,PURPLE,w=6,h=4.7),t('Boolean 판별',-4,2.3,31,CYAN),t('산술 회로',4,2.3,31,PURPLE),t('0 / 1 · AND / OR / NOT',-4,1,27),t('고정된 체 · 상수 · + / ×',4,1,27),t('Yes / No',-4,-.1,31,MUTED),t('다항식',4,-.1,31,MUTED),t('P = ? NP',-4,-1.2,39,GOLD),t('VP ≠ VNP',4,-1.2,39,GOLD),t('서로 다른 계산 모형 · 일반 P vs NP 문제가 해결된 것은 아님',y=-2.65,size=28))
    def s23(self):
        self.add(RoundedRectangle(width=13.5,height=5.2,corner_radius=.1,color=MUTED).move_to([0,.7,0]),t('주어진 규칙 안에서 계산한다',y=3.5,size=28,color=MUTED))
        for x,y,label in [(-3.5,2,'반복 제곱'),(3.5,2,'FFT'),(-3.5,-.5,'SAT'),(3.5,-.5,'산술 회로')]:self.add(box(label,x,y,CYAN if y==2 else PURPLE,w=5.5,h=1.5,size=34))
        self.to(200);self.play(FadeIn(t('연산을 줄이거나, 효율적인 구조가 존재하는지를 묻는다',y=-2.65,size=28,color=GOLD)),run_time=.6)
    def s24(self):
        self.add(t('Classical computation',-4,3.2,29),t('Quantum computation',4,3.2,29,CYAN),node('0',-5,1.1,INK,r=.55,size=48),node('1',-3,1.1,INK,r=.55,size=48),t('Bit',-4,-.3,33),t('0 또는 1',-4,-1.2,25,MUTED),arrow((-1.5,1),(1.2,1)))
        sphere=VGroup(Circle(1.55,color=MUTED).move_to([4,1,0]),Ellipse(width=3.1,height=.7,color=DIM).move_to([4,1,0]),Ellipse(width=1.1,height=3.1,color=DIM).move_to([4,1,0]),Line([4,-.55,0],[4,2.55,0],color=DIM),arrow((4,1),(4.8,2.1),CYAN),t('|0⟩',4,2.9,23,MUTED),t('|1⟩',4,-.9,23,MUTED))
        self.play(Create(sphere),run_time=.9);self.add(t('Qubit',4,-1.6,33,CYAN),t('규칙이 달라지면, 계산의 한계도 달라질까?',y=-2.65,size=31,color=GOLD))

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
