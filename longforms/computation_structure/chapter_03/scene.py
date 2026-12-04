"""112-second Chapter 3: computation reuse."""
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

def box(label,x,y,color=CYAN,w=1.35,h=.65,size=27):
    return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.055,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.06).move_to([x,y,0]),t(label,x,y,size,color))

FIB=[0,1]
for _ in range(26):FIB.append(FIB[-1]+FIB[-2])
F_COLORS=[MUTED,GREEN,CYAN,GOLD,PURPLE,RED,INK]
def f_label(n):return 'F'+str(n).translate(str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉'))

def fib_tree():
    records=[];leaf=[0]
    def build(n,depth=0,path='r',parent=None):
        row=dict(n=n,depth=depth,id=path,parent=parent);records.append(row)
        if n<2:x=-6+leaf[0];leaf[0]+=1
        else:x=(build(n-1,depth+1,path+'L',path)+build(n-2,depth+1,path+'R',path))/2
        row['x']=x;row['y']=3.2-depth*.87
        return x
    build(6)
    nodes={r['id']:box(f_label(r['n']),r['x'],r['y'],F_COLORS[r['n']],w=.68,h=.43,size=23) for r in records}
    edge_records=[r for r in records if r['parent']]
    edges=VGroup(*[Line(nodes[r['parent']].get_bottom(),nodes[r['id']].get_top(),color=DIM,stroke_width=1.2) for r in edge_records])
    return records,nodes,edge_records,edges

def fib_dag(x0=-6,step=2,y=.2):
    nodes=VGroup(*[box(f_label(n),x0+n*step,y,F_COLORS[n],w=.95,h=.7,size=29) for n in range(7)])
    edges=VGroup()
    for n in range(2,7):
        for src in [n-2,n-1]:
            above=src==n-2;shift=UP*.35 if above else DOWN*.35
            start=nodes[src].get_center()+shift;end=nodes[n].get_center()+shift
            arc=ArcBetweenPoints(start,end,angle=-PI/2 if above else PI/2,color=CYAN,stroke_width=1.4)
            arc.add_tip(tip_length=.12);edges.add(arc)
    return nodes,edges

def power_tree():
    leaves=VGroup(*[box('a',x,2.9,CYAN,w=.6,h=.45) for x in np.linspace(-6,6,8)])
    layers=[leaves];edges=VGroup()
    for depth,count in enumerate([4,2,1],1):
        prev=layers[-1];layer=VGroup()
        for i in range(count):
            x=(prev[2*i].get_x()+prev[2*i+1].get_x())/2;y=2.9-depth*1.13
            cell=box(['a²','a⁴','a⁸'][depth-1],x,y,RED,w=.9,h=.6)
            edges.add(Line(prev[2*i].get_bottom(),cell.get_top(),color=DIM),Line(prev[2*i+1].get_bottom(),cell.get_top(),color=DIM));layer.add(cell)
        layers.append(layer)
    return layers,edges

def double_inputs(source,target,color=CYAN):
    # Two distinct edges make the reuse of the same value as both inputs explicit.
    a=source.get_right();b=target.get_left()
    return VGroup(CubicBezier(a,a+UP*.45,b+UP*.45,b,color=color,stroke_width=1.6),CubicBezier(a,a+DOWN*.45,b+DOWN*.45,b,color=color,stroke_width=1.6))

def squaring_chain(y=.8,xs=(-5.4,-1.8,1.8,5.4)):
    nodes=VGroup(*[box(v,x,y,CYAN,w=1.7,h=.95,size=36) for v,x in zip(['a','a²','a⁴','a⁸'],xs)])
    edges=VGroup(*[double_inputs(nodes[i],nodes[i+1]) for i in range(3)])
    return nodes,edges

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
        xs=np.linspace(-6,6,8)
        top=VGroup(*[box(str(i+1),x,1.65,RED,w=1.25) for i,x in enumerate(xs)])
        lower=VGroup(*[box('a',x,-.9,CYAN,w=1.25) for x in xs])
        self.add(t('8!',6,2.7,42,RED),t('팩토리얼',-4.8,2.7,30,RED),top,eq('a^8',x=6,y=.1,size=43,color=CYAN),t('거듭제곱',-4.8,.1,30,CYAN),lower)
        self.to(4)
        self.play(LaggedStart(*[Indicate(n,color=GOLD,scale_factor=1.08) for n in top],lag_ratio=.1),run_time=1.5)
        self.play(FadeIn(t('서로 다른 피연산자',y=.9,size=26,color=MUTED)),run_time=.5);self.to(7)
        self.play(LaggedStart(*[Indicate(n,color=GOLD,scale_factor=1.08) for n in lower],lag_ratio=.1),run_time=1.5)
        self.play(FadeIn(t('동일한 피연산자',y=-1.7,size=26,color=CYAN)),FadeIn(t('같은 7회 곱셈에서도, 반복되는 구조는 다르다',y=-2.55,size=29,color=GOLD)),run_time=.6)
    def s02(self):
        layers,edges=power_tree();self.add(layers[0])
        self.play(Create(edges),run_time=.7)
        for layer,total in zip(layers[1:],[4,6,7]):
            self.play(LaggedStart(*[FadeIn(n) for n in layer],lag_ratio=.15),run_time=.7)
        self.play(FadeIn(t('4 + 2 + 1 = 7회 곱셈',y=-1.85,size=36,color=RED)),FadeIn(eq(r'a^8',y=-2.65,size=42,color=GREEN)),run_time=.6)
    def s03(self):
        layers,edges=power_tree();self.add(edges,*layers)
        self.play(*[n.animate.set_color(GOLD) for n in layers[1]],run_time=.6)
        self.play(Create(SurroundingRectangle(layers[1],color=GOLD,buff=.12)),run_time=.6)
        self.to(18)
        # Remove the other stages; the four actual a² nodes move to one shared state.
        others=[m for m in self.mobjects if m.z_index<40 and m is not layers[1]]
        self.play(*[FadeOut(m) for m in others],run_time=.4)
        self.play(*[n.animate.move_to([-2.5,.7,0]) for n in layers[1]],run_time=1.2)
        representative=layers[1][0]
        self.remove(layers[1]);self.add(representative)
        result=box('a⁴',2.5,.7,CYAN,w=1.6,h=.9,size=38)
        shared=box('a²',-2.5,.7,GOLD,w=1.6,h=.9,size=38)
        self.play(Transform(representative,shared),FadeIn(result),Create(double_inputs(shared,result)),run_time=.8)
        self.play(FadeIn(eq(r'a^4=a^2\cdot a^2',y=-.9,size=43,color=CYAN)),FadeIn(t('한 번 계산한 a²를 두 입력에 사용한다',y=-2.1,size=31,color=GOLD)),run_time=.6)
    def s04(self):
        nodes,edges=squaring_chain();self.add(nodes[0])
        for i in range(3):self.play(Create(edges[i]),FadeIn(nodes[i+1]),FadeIn(t(f'{i+1}회',nodes[i+1].get_x(),-.3,27,MUTED)),run_time=.7)
        self.play(FadeIn(t('직접 계산 7회 → 반복 제곱 3회',y=-1.6,size=39,color=GREEN)),FadeIn(eq(r'a^4=a^2\cdot a^2,\quad a^8=a^4\cdot a^4',y=-2.6,size=33)),run_time=.7)
    def s05(self):
        self.add(t('곱셈 횟수',-5.4,3.05,26,MUTED),t('계산 결과',-2.8,3.05,26,MUTED),t('직접 전개하면 나타나는 a의 개수',2.6,3.05,26,MUTED))
        rows=VGroup()
        for k in range(6):
            y=2.3-k*.72;v=2**k
            blocks=VGroup(*[Rectangle(width=.13,height=.29,stroke_width=0,fill_color=CYAN,fill_opacity=.85).move_to([-.8+i*.19,y,0]) for i in range(v)])
            row=VGroup(t(str(k),-5.4,y,29),eq(rf'a^{{{v}}}',x=-2.8,y=y,size=33,color=CYAN),blocks,t(str(v),6.3,y,27))
            rows.add(row)
        self.play(LaggedStart(*[FadeIn(r) for r in rows],lag_ratio=.3),run_time=3.6)
        self.play(FadeIn(eq(r'k\text{ multiplications}\ \longrightarrow\ a^{2^k}',y=-2.3,size=38,color=GOLD)),run_time=.6)
    def s06(self):
        self.add(eq(r'13=(1101)_2=8+4+1',y=3,size=43))
        xs=[-4.8,-1.6,1.6,4.8];powers=[8,4,2,1];bits=[1,1,0,1]
        cells=VGroup(*[VGroup(t(str(p),x,2,28,MUTED),box(str(b),x,1.15,GOLD if b else DIM,w=1.4),box('a' if p==1 else f'a{str(p).translate(str.maketrans("0123456789","⁰¹²³⁴⁵⁶⁷⁸⁹"))}',x,.05,CYAN if b else DIM,w=1.5)) for p,b,x in zip(powers,bits,xs)])
        self.play(FadeIn(cells),run_time=.8)
        selected=VGroup(*[cells[i][2] for i in [0,1,3]])
        self.play(Indicate(selected,color=GOLD,scale_factor=1.04),run_time=.8)
        self.play(FadeIn(eq(r'a^{13}=a^8\cdot a^4\cdot a',y=-1.15,size=44,color=GREEN)),run_time=.7)
        self.play(FadeIn(t('제곱 3회 + 결합 2회 = 5회 곱셈',y=-2,size=29,color=CYAN)),FadeIn(eq(r'O(n)\longrightarrow O(\log n)',y=-2.7,size=34,color=GOLD)),run_time=.6)
    def s07(self):
        old=None
        for n,target in [(17,42),(65537,44),(1000000007,46.4)]:
            exponent=n-1;count=exponent.bit_length()+exponent.bit_count()-2
            g=VGroup(eq(rf'2^{{{exponent:,}}}\bmod {n:,}',y=2.7,size=39),t('직접적인 거듭제곱',-3.7,1.3,28,RED),t('이진 거듭제곱',3.7,1.3,28,CYAN),t(f'{exponent-1:,}회',-3.7,.4,43,RED,width=6.5),t(f'{count}회',3.7,.4,43,CYAN),t('모듈러 곱셈 횟수',y=-.5,size=25,color=MUTED),eq(r'O(\log N)',y=-1.35,size=40,color=CYAN),t('각 곱셈 뒤 mod N · 통과해도 소수 확정은 아님',y=-2.35,size=26,color=GOLD),t('산술 연산 횟수 기준 · 비트 비용과 구분',y=-2.85,size=21,color=MUTED))
            if old:self.play(ReplacementTransform(old,g),run_time=.4)
            else:self.play(FadeIn(g),run_time=.6)
            old=g;self.to(target)
    def s08(self):
        xs=np.linspace(-6,6,8);g=VGroup(*[VGroup(box(str(FIB[n]),x,.75,GREEN if n==5 else CYAN,w=1.3,h=.9,size=37),t(f_label(n),x,-.08,24,MUTED)) for n,x in enumerate(xs)])
        self.play(LaggedStart(*[FadeIn(n) for n in g],lag_ratio=.1),run_time=1.3);self.to(50)
        self.play(Indicate(g[3],color=GOLD),Indicate(g[4],color=GOLD),run_time=.6)
        self.play(FadeIn(eq(r'2+3=5',y=2.35,size=46,color=GREEN)),FadeIn(eq(r'F_n=F_{n-1}+F_{n-2}\quad(n\geq2)',y=-1.55,size=43)),FadeIn(eq(r'F_0=0,\qquad F_1=1',y=-2.6,size=33,color=MUTED)),run_time=.8)
    def s09(self):
        rows,nodes,ers,edges=fib_tree();self.add(nodes['r'])
        for depth in range(1,6):
            ns=[nodes[r['id']] for r in rows if r['depth']==depth]
            es=[edges[i] for i,r in enumerate(ers) if r['depth']==depth]
            self.play(*[Create(e) for e in es],*[FadeIn(n) for n in ns],run_time=.7)
        self.play(FadeIn(t('F₆의 전체 호출 트리 · 25개 호출 노드 · 12회 덧셈',y=-2.35,size=29,color=MUTED)),run_time=.6)
    def s10(self):
        rows,nodes,ers,edges=fib_tree();self.add(edges,*nodes.values())
        for n,count,x in [(4,2,-4),(3,3,0),(2,5,4)]:
            targets=[nodes[r['id']] for r in rows if r['n']==n]
            self.play(*[Indicate(m,color=F_COLORS[n],scale_factor=1.18) for m in targets],FadeIn(t(f'{f_label(n)}  {count}회',x,-2.35,34,F_COLORS[n])),run_time=1.2)
        self.play(FadeIn(t('같은 항의 계산 과정 전체가 반복된다',y=-2.8,size=23,color=MUTED)),run_time=.5)
    def s11(self):
        rows,nodes,ers,edges=fib_tree();self.add(edges,*nodes.values());self.to(70)
        for e,r in zip(edges,ers):
            parent=nodes[r['parent']];child=nodes[r['id']]
            e.add_updater(lambda m,dt=0,p=parent,c=child:m.put_start_and_end_on(p.get_bottom(),c.get_top()))
        self.play(*[nodes[r['id']].animate.move_to([-6+2*r['n'],.2,0]) for r in rows],run_time=2.5)
        edges.clear_updaters(recursive=True)
        representatives={}
        for r in rows:representatives.setdefault(r['n'],nodes[r['id']])
        duplicates=[nodes[r['id']] for r in rows if nodes[r['id']] is not representatives[r['n']]]
        self.remove(edges,*duplicates)
        dag_nodes,dag_edges=fib_dag()
        self.play(*[Transform(representatives[n],dag_nodes[n]) for n in range(7)],Create(dag_edges),run_time=1)
        self.play(FadeIn(VGroup(*[t(str(FIB[n]),-6+2*n,-.85,32) for n in range(7)])),run_time=.5)
        self.play(FadeIn(t('25개 호출 → 7개 상태 · 덧셈 12회 → 5회',y=-2.1,size=34,color=CYAN)),FadeIn(t('화살표는 이미 계산된 결과의 전달 방향',y=-2.8,size=23,color=MUTED)),run_time=.5)
    def s12(self):
        axes=Axes(x_range=[3,25,5],y_range=[0,6,1],x_length=11.4,y_length=2.25,tips=False,axis_config=dict(color=DIM,stroke_width=1)).move_to([0,-.35,0])
        labels=VGroup(*[eq(rf'10^{k}',size=21,color=MUTED).move_to(axes.c2p(3,k)+LEFT*.5) for k in range(6)],*[t(str(n),size=21,color=MUTED).move_to(axes.c2p(n,0)+DOWN*.3) for n in [3,10,20,25]])
        red=VMobject(color=RED,stroke_width=2).set_points_as_corners([axes.c2p(n,math.log10(FIB[n+1]-1)) for n in range(3,26)])
        blue=VMobject(color=CYAN,stroke_width=2).set_points_as_corners([axes.c2p(n,math.log10(n-1)) for n in range(3,26)])
        self.add(axes,labels,red,blue)
        old=None
        for n,target in [(6,77.3),(10,78.5),(20,79.6),(25,80.4)]:
            g=VGroup(t(f'{f_label(n)} 계산',y=3,size=33),t(f'단순 재귀  {FIB[n+1]-1:,}회',-3.4,2.05,30,RED),t(f'재사용  {n-1}회',3.6,2.05,30,CYAN),Dot(axes.c2p(n,math.log10(FIB[n+1]-1)),radius=.065,color=RED),Dot(axes.c2p(n,math.log10(n-1)),radius=.065,color=CYAN))
            if old:self.play(ReplacementTransform(old,g),run_time=.3)
            else:self.play(FadeIn(g),run_time=.3)
            old=g;self.to(target)
        self.add(eq(r'O(\varphi^n)\longrightarrow O(n)',y=-2.22,size=34,color=GOLD),t('세로축은 로그 눈금 · 실제 덧셈 횟수 · 산술 연산 기준',y=-2.82,size=22,color=MUTED))
    def s13(self):
        xs=np.linspace(-6,6,7);store=VGroup(*[VGroup(box(str(FIB[n]) if n<5 else '–',x,.1,CYAN if n<5 else DIM,w=1.45,h=.95,size=37),t(f_label(n),x,.95,25,MUTED)) for n,x in enumerate(xs)])
        self.add(store,t('저장된 계산 결과',y=-1.15,size=29,color=MUTED))
        self.play(FadeIn(box('F₅ 계산',0,2.7,INK,w=3,h=.7,size=32)),run_time=.6)
        self.play(Indicate(store[3],color=GOLD),Indicate(store[4],color=GOLD),run_time=.9)
        self.play(FadeIn(eq(r'F_5=F_4+F_3=3+2=5',y=1.7,size=39,color=GREEN)),run_time=.7)
        self.play(Transform(store[5][0],box('5',xs[5],.1,GREEN,w=1.45,h=.95,size=37)),run_time=.8)
        self.play(FadeIn(t('동적 계획법',y=-2,size=37,color=GOLD)),FadeIn(t('계산 → 저장 → 읽기 → 재사용',y=-2.75,size=28,color=CYAN)),run_time=.6)
    def s14(self):
        pnodes=VGroup(*[box(v,-4.2,2.5-i*.95,CYAN,w=1.2,h=.65,size=31) for i,v in enumerate(['a','a²','a⁴','a⁸'])])
        pedges=VGroup(*[VGroup(CubicBezier(pnodes[i].get_bottom(),pnodes[i].get_bottom()+LEFT*.6,pnodes[i+1].get_top()+LEFT*.6,pnodes[i+1].get_top(),color=CYAN),CubicBezier(pnodes[i].get_bottom(),pnodes[i].get_bottom()+RIGHT*.6,pnodes[i+1].get_top()+RIGHT*.6,pnodes[i+1].get_top(),color=CYAN)) for i in range(3)])
        positions=[(2.8,2.5),(5.4,2.5),(4.1,1.25),(2.8,0),(5.4,-.6)]
        fnodes=VGroup(*[box(f_label(n),x,y,F_COLORS[n],w=.9,h=.65) for n,(x,y) in enumerate(positions)])
        fedges=VGroup(*[Arrow(fnodes[src].get_center(),fnodes[n].get_center(),buff=.43,color=CYAN,stroke_width=1.5,max_tip_length_to_length_ratio=.12) for n in range(2,5) for src in [n-2,n-1]])
        self.add(t('거듭제곱',-4.2,3.35,29,CYAN),t('피보나치',4.1,3.35,29,CYAN))
        self.play(Create(pedges),FadeIn(pnodes),run_time=1);self.play(Create(fedges),FadeIn(fnodes),run_time=1)
        self.play(FadeIn(t('서로 다른 문제, 계산 결과의 재사용',y=-2.1,size=37,color=GOLD)),FadeIn(t('반복되는 연산 구조와 중복되는 부분 문제를 활용한다',y=-2.8,size=25,color=MUTED)),run_time=.8)
    def s15(self):
        xs=[-5.8,-3.8,-1.8]
        inputs=VGroup(*[box('x',x,2.25,INK,w=.65,h=.5) for x in xs]);funcs=VGroup(*[box('f(x)',x,.8,RED,w=1.3,h=.75,size=32) for x in xs]);consumers=VGroup(*[box(f'g{i+1}',x,-.8,MUTED,w=.8,h=.5) for i,x in enumerate(xs)])
        leftedges=VGroup(*[Line(inputs[i].get_bottom(),funcs[i].get_top(),color=DIM) for i in range(3)],*[Line(funcs[i].get_bottom(),consumers[i].get_top(),color=DIM) for i in range(3)])
        self.add(inputs,funcs,consumers,leftedges,t('중복 계산: 3회 평가',-3.8,-1.7,29,RED))
        self.to(99)
        before=VGroup(inputs.copy(),funcs.copy(),consumers.copy(),leftedges.copy()).fade(.65)
        self.add(before)
        self.play(FadeOut(leftedges),run_time=.4)
        self.play(*[n.animate.move_to([4,.8,0]).set_color(CYAN) for n in funcs],*[n.animate.move_to([4,2.25,0]) for n in inputs],run_time=1.2)
        shared=funcs[0];inp=inputs[0];self.remove(funcs,inputs);self.add(shared,inp)
        self.play(*[c.animate.move_to([2+2*i,-.8,0]) for i,c in enumerate(consumers)],run_time=.6)
        self.play(Create(Line(inp.get_bottom(),shared.get_top(),color=CYAN)),*[Create(Arrow(shared.get_bottom(),c.get_top(),buff=0,color=CYAN,stroke_width=1.7,max_tip_length_to_length_ratio=.1)) for c in consumers],run_time=.7)
        self.play(FadeIn(t('공유 계산: 1회 평가',4,-1.7,29,CYAN)),FadeIn(t('동일 입력 · 결정적이며 부수 효과 없는 계산',y=-2.7,size=25,color=MUTED)),run_time=.6)
    def s16(self):
        left=VGroup(*[Dot([-6.4,y,0],radius=.055,color=MUTED) for y in np.linspace(2.5,-1.7,8)],*[Dot([-2.2,y,0],radius=.055,color=MUTED) for y in np.linspace(2.5,-1.7,8)])
        dense=VGroup(*[Line([-6.4,a,0],[-2.2,b,0],color=DIM,stroke_width=.6,stroke_opacity=.55) for a in np.linspace(2.5,-1.7,8) for b in np.linspace(2.5,-1.7,8)])
        self.add(left,dense,t('입력과 출력 사이의 직접 계산',-4.3,3.15,26,MUTED));self.to(107)
        ys=np.linspace(2.5,-1.7,8);xs=[1.6,3.4,5.2,7]
        dots=VGroup(*[Dot([x,y,0],radius=.045,color=CYAN) for x in xs for y in ys])
        layers=[]
        for k in range(3):
            layer=VGroup(*[Line([xs[k],ys[i],0],[xs[k+1],ys[j],0],color=CYAN,stroke_width=1.1) for i in range(8) for j in [i,i^(1<<k)]])
            layers.append(layer)
        self.play(GrowArrow(Arrow([-1.6,.4,0],[.8,.4,0],color=GOLD)),FadeIn(dots),run_time=.7)
        for layer in layers:self.play(Create(layer),run_time=.5)
        self.play(FadeIn(t('중간 결과를 공유하는 계층적 구조',4.3,3.15,26,CYAN)),FadeIn(t('문제 전체를 재사용하기 좋은 형태로 분해할 수 있을까?',y=-2.65,size=31,color=GOLD)),run_time=.7)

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
