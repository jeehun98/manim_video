"""145-second Chapter 4: radix-2 FFT decomposition."""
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

def w(n,k):return np.exp(-2j*np.pi*k/n)
def point(z,x=0,y=0,r=1):return np.array([x+r*z.real,y+r*z.imag,0])

def roots(x=0,y=.6,r=1.8,n=8,labels=True):
    g=VGroup(Circle(radius=r,color=DIM,stroke_width=1.2).move_to([x,y,0]),Line([x-r-.15,y,0],[x+r+.15,y,0],color=DIM,stroke_width=1),Line([x,y-r-.15,0],[x,y+r+.15,0],color=DIM,stroke_width=1))
    for j in range(n):
        z=w(n,j);g.add(Dot(point(z,x,y,r),radius=.055,color=CYAN))
        if labels:g.add(eq(rf'W_{{{n}}}^{{{j}}}',size=21,color=MUTED).move_to(point(z,x,y,r+.37)))
    return g

def vector(n,k,x=0,y=.6,r=1.8,color=GOLD):
    return Arrow([x,y,0],point(w(n,k),x,y,r),buff=0,color=color,stroke_width=3,max_tip_length_to_length_ratio=.08)

def input_row(y=2.4):
    return VGroup(*[box(f'x[{n}]',x,y,CYAN if n%2==0 else PURPLE,w=1.2,h=.65,size=26) for n,x in enumerate(np.linspace(-6,6,8))])

def fft_graph():
    xs=[-5.5,-1.85,1.85,5.5];ys=np.linspace(2.6,-1.45,8)
    cols=VGroup(*[VGroup(*[Dot([x,y,0],radius=.065,color=INK if j==0 else GREEN if j==3 else CYAN) for y in ys]) for j,x in enumerate(xs)])
    layers=VGroup()
    for stage in range(3):
        layers.add(VGroup(*[Line([xs[stage],ys[i],0],[xs[stage+1],ys[j],0],color=CYAN if i==j else PURPLE,stroke_width=1.4) for i in range(8) for j in [i,i^(1<<stage)]]))
    rev=[0,4,2,6,1,5,3,7]
    labels=VGroup(*[t(f'x[{n}]',-6.5,y,23,MUTED) for n,y in zip(rev,ys)],*[t(f'X[{n}]',6.5,y,23,GREEN) for n,y in enumerate(ys)],*[t(name,x,3.3,24,MUTED) for name,x in zip(['입력','단계 1','단계 2','단계 3'],xs)])
    return cols,layers,labels

def decomposition():
    groups=[[[0,1,2,3,4,5,6,7]],[[0,2,4,6],[1,3,5,7]],[[0,4],[2,6],[1,5],[3,7]],[[0],[4],[2],[6],[1],[5],[3],[7]]]
    levels=[];edges=[]
    for depth,rows in enumerate(groups):
        xs=np.linspace(-6+6/len(rows),6-6/len(rows),len(rows));y=3-depth*1.3
        layer=VGroup(*[box(f'x[{a[0]}]' if len(a)==1 else f'{len(a)}-point DFT',x,y,CYAN if j%2==0 else PURPLE,w=min(3,10.8/len(rows)),h=.66,size=24) for j,(a,x) in enumerate(zip(rows,xs))]);levels.append(layer)
        if depth:edges.append(VGroup(*[Line(levels[depth-1][j//2].get_bottom(),m.get_top(),color=CYAN if j%2==0 else PURPLE,stroke_width=1.5) for j,m in enumerate(layer)]))
    return levels,edges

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
        xs=[-5.8,-3.9,-2]
        duplicates=VGroup(*[box('f(x)',x,1.9,GOLD,w=1.5) for x in xs])
        shared=box('f(x)',-3.9,.2,CYAN,w=1.7)
        self.add(t('이미 있는 중복을 찾는다',-3.9,3.05,29,GOLD),duplicates)
        self.play(*[n.animate.move_to(shared.get_center()) for n in duplicates],run_time=1.8)
        self.remove(duplicates);self.add(shared)
        consumers=VGroup(*[Dot([x,-1.5,0],radius=.09,color=GREEN) for x in xs])
        self.play(Create(VGroup(*[Line(shared.get_bottom(),c.get_center(),color=CYAN) for c in consumers])),FadeIn(consumers),run_time=1);self.to(7)
        problem=box('문제',3.7,2.1,INK,w=4,h=.8,size=34)
        sub=VGroup(box('부분 문제 1',2.1,.4,CYAN,w=2.5),box('부분 문제 2',5.3,.4,PURPLE,w=2.5))
        result=VGroup(*[Dot([x,-1.5,0],radius=.09,color=GREEN) for x in [1.3,2.9,4.5,6.1]])
        self.play(FadeIn(problem),FadeIn(t('재사용할 구조를 만든다',3.7,3.05,29,CYAN)),GrowArrow(Arrow([-1,.2,0],[.5,.2,0],color=GOLD)),run_time=.8)
        self.play(FadeIn(sub),Create(VGroup(*[Line(problem.get_bottom(),s.get_top(),color=CYAN) for s in sub])),run_time=.8)
        self.play(FadeIn(result),Create(VGroup(*[Line(s.get_bottom(),p.get_center(),color=CYAN,stroke_width=1) for s in sub for p in result])),run_time=.8)
    def s02(self):
        self.add(t('Discrete Fourier Transform',y=3.1,size=34,color=GOLD));self.to(16)
        ax=Axes(x_range=[0,7,1],y_range=[-2,2,1],x_length=5.4,y_length=3,tips=False,axis_config=dict(color=DIM,stroke_width=1)).move_to([-3.9,.35,0])
        signal=lambda n:np.sin(TAU*n/8)+.6*np.cos(3*TAU*n/8)
        curve=ax.plot(signal,x_range=[0,7,.04],color=MUTED,stroke_width=1.4)
        values=signal(np.arange(8));points=VGroup(*[Dot(ax.c2p(n,v),radius=.065,color=INK) for n,v in enumerate(values)])
        mag=np.abs(np.fft.fft(values));right=Axes(x_range=[0,8,1],y_range=[0,4.5,1],x_length=5.4,y_length=3,tips=False,axis_config=dict(color=DIM,stroke_width=1)).move_to([3.9,.35,0])
        bars=VGroup(*[Line(right.c2p(k+.5,0),right.c2p(k+.5,max(v,.003)),color=CYAN,stroke_width=10) for k,v in enumerate(mag)])
        labels=VGroup(*[t(str(n),size=21,color=MUTED).move_to(ax.c2p(n,-2)+DOWN*.3) for n in range(8)],*[t(str(n),size=21,color=MUTED).move_to(right.c2p(n+.5,0)+DOWN*.3) for n in range(8)])
        self.play(Create(ax),Create(curve),FadeIn(points),run_time=1.3)
        self.play(Create(right),Create(bars),FadeIn(labels),GrowArrow(Arrow([-.8,.35,0],[.8,.35,0],color=GOLD)),run_time=1)
        self.play(FadeIn(t('입력 샘플 x[n]',-3.9,-2.05,26,MUTED)),FadeIn(t('주파수 성분의 크기 |X[k]|',3.9,-2.05,26,CYAN)),FadeIn(t('8개 샘플 · 비정규화 DFT 절댓값',y=-2.8,size=22,color=MUTED)),run_time=.6)
    def s03(self):
        row=input_row(2.7);self.add(row)
        old=None
        for k,end in [(1,27),(5,30.4)]:
            vectors=VGroup()
            for n,x in enumerate(np.linspace(-6,6,8)):
                vectors.add(roots(x,.95,.43,n=8,labels=False),vector(8,k*n,x,.95,.43,CYAN),t('×',x,-.1,30,GOLD),Line([x,-.4,0],[0,-.95,0],color=DIM,stroke_width=1))
            vectors.add(box(f'X[{k}]',0,-1.35,GREEN,w=2,h=.65,size=35),eq(rf'X[{k}]=\sum_{{n=0}}^7x[n]W_8^{{{k}n}}',y=-2.4,size=35),t(f'주파수 인덱스 k = {k}',y=3.4,size=25,color=GOLD))
            if old:self.play(ReplacementTransform(old,vectors),run_time=.7)
            else:self.play(FadeIn(vectors),run_time=1.7)
            old=vectors;self.to(end)
    def s04(self):
        ys=np.linspace(2.8,-1.5,8)
        inputs=VGroup(*[box(f'x[{n}]',-5.7,y,MUTED,w=1.1,h=.45,size=23) for n,y in enumerate(ys)])
        outputs=VGroup(*[box(f'X[{k}]',5.7,y,CYAN if k==1 else MUTED,w=1.1,h=.45,size=23) for k,y in enumerate(ys)])
        lines=VGroup(*[Line([-5.15,a,0],[5.15,b,0],color=CYAN if k==1 else RED,stroke_width=1.1 if k==1 else .6,stroke_opacity=1 if k==1 else .18) for a in ys for k,b in enumerate(ys)])
        self.add(inputs,outputs);self.play(Create(lines),run_time=1.6)
        label=VGroup(box('8 × 8 = 64',0,.7,RED,w=4.5,h=1,size=42))
        label[0][0].set_fill(config.background_color,opacity=1)
        self.play(FadeIn(label),FadeIn(t('가중 입력 항의 수',y=-.1,size=25,color=MUTED)),run_time=.7)
        self.play(FadeIn(eq(r'O(N^2)',y=-2.3,size=45,color=RED)),FadeIn(t('직접 표현의 항 수 · 최적화된 실제 명령어 수가 아님',y=-2.78,size=21,color=MUTED)),run_time=.6)
    def s05(self):
        self.add(roots(-3.3,.55,1.9))
        arrow=vector(8,0,-3.3,.55,1.9);self.add(arrow)
        self.play(FadeIn(eq(r'W_8=e^{-2\pi i/8}',x=3.5,y=2.2,size=41,color=CYAN)),FadeIn(t('시계 방향으로 45°씩',3.5,1.1,31,GOLD)),run_time=.7)
        for j in range(1,9):self.play(Rotate(arrow,angle=-PI/4,about_point=[-3.3,.55,0]),run_time=.45)
        self.play(FadeIn(eq(r'W_8^8=1',x=3.5,y=.1,size=40)),run_time=.5)
        self.play(FadeIn(eq(r'W_8^{kn}=e^{-2\pi i kn/8}',y=-2.45,size=36)),FadeIn(t('k = 1: −45° / 샘플     k = 3: −135° / 샘플',y=-2.8,size=21,color=MUTED)),run_time=.6)
    def s06(self):
        row=input_row(2.55);self.add(row)
        self.play(*[row[n].animate.move_to([-4.8+(n//2)*3.2,.65 if n%2==0 else -1.15,0]) for n in range(8)],run_time=1.7)
        self.play(FadeIn(t('짝수 인덱스',-5.8,1.5,27,CYAN)),FadeIn(t('홀수 인덱스',-5.8,-.3,27,PURPLE)),run_time=.5)
        self.play(FadeIn(eq(r'X[k]=\sum_{m=0}^3x[2m]W_8^{2km}+\sum_{m=0}^3x[2m+1]W_8^{k(2m+1)}',y=-2.4,size=31)),run_time=.7)
    def s07(self):
        self.add(roots(-3.8,.65,1.65,labels=False),roots(3.8,.65,1.65,n=4,labels=False),t('8점 회전',-3.8,3.05,30,MUTED),t('짝수 인덱스의 회전',3.8,3.05,30,CYAN))
        a=vector(8,0,-3.8,.65,1.65,GOLD);b=vector(4,0,3.8,.65,1.65,CYAN);self.add(a,b)
        self.play(Rotate(a,-PI/4,about_point=[-3.8,.65,0]),Rotate(b,-PI/2,about_point=[3.8,.65,0]),run_time=1.4)
        self.play(FadeIn(t('−45°',-3.8,-1.6,36,GOLD)),FadeIn(t('−90°',3.8,-1.6,36,CYAN)),run_time=.6)
        self.play(FadeIn(eq(r'W_8^2=W_4,\qquad W_8^{2km}=W_4^{km}',y=-2.6,size=38,color=GREEN)),run_time=.6)
    def s08(self):
        xs=[-5.4,-1.8,1.8,5.4]
        inputs=VGroup(*[box(f'x[{2*m}]',x,2.7,CYAN,w=2.2) for m,x in enumerate(xs)])
        block=box('4-point DFT',0,.75,CYAN,w=5.5,h=1,size=39)
        outputs=VGroup(*[box(f'E[{k}]',x,-1.15,CYAN,w=2.2) for k,x in enumerate(xs)])
        self.add(inputs);self.play(FadeIn(block),Create(VGroup(*[Line(a.get_bottom(),block.get_top(),color=CYAN) for a in inputs])),run_time=1)
        self.play(FadeIn(outputs),Create(VGroup(*[Line(block.get_bottom(),a.get_top(),color=CYAN) for a in outputs])),run_time=1)
        self.play(FadeIn(eq(r'E[k]=\sum_{m=0}^3x[2m]W_4^{km}',y=-2.35,size=38)),run_time=.7)
    def s09(self):
        left=roots(-3.7,.9,1.6,n=4,labels=False);right=roots(3.7,.9,1.6,labels=False)
        square=Polygon(*[point(w(4,j),-3.7,.9,1.6) for j in range(4)],color=CYAN,stroke_width=2)
        copy=square.copy();self.add(left,right,square,t('짝수 위치 · k = 1',-3.7,3.1,28,CYAN),t('홀수 위치 · k = 1',3.7,3.1,28,PURPLE))
        self.play(copy.animate.shift(RIGHT*7.4).set_color(PURPLE),run_time=1)
        self.play(Rotate(copy,-PI/4,about_point=[3.7,.9,0]),run_time=1.1)
        self.play(GrowArrow(Arrow([-1.5,.9,0],[1.5,.9,0],color=GOLD)),FadeIn(t('× W₈',0,1.6,29,GOLD)),run_time=.6)
        self.play(FadeIn(eq(r'W_8^{k(2m+1)}=W_8^kW_4^{km}',y=-1.35,size=40)),FadeIn(eq(r'X[k]=E[k]+W_8^kO[k]',y=-2.2,size=39,color=GREEN)),FadeIn(t('도형은 k = 1의 예 · 일반적인 추가 회전은 W₈ᵏ',y=-2.8,size=20,color=MUTED)),run_time=.7)
    def s10(self):
        self.add(eq(r'E[k+4]=E[k],\qquad O[k+4]=O[k]',y=3.15,size=34,color=MUTED))
        old=None
        for k,target in [(1,74),(2,77.4)]:
            cells=VGroup(*[VGroup(box(f'E[{j}]',x,1.9,CYAN if j==k else DIM,w=2.15),box(f'O[{j}]',x,.85,PURPLE if j==k else DIM,w=2.15)) for j,x in enumerate([-5.4,-1.8,1.8,5.4])])
            g=VGroup(cells,eq(rf'X[{k}]=E[{k}]+W_8^{k}O[{k}]',x=-3.65,y=-1.25,size=31,color=GREEN),eq(rf'X[{k+4}]=E[{k}]-W_8^{k}O[{k}]',x=3.65,y=-1.25,size=31,color=GREEN),Line([[-5.4,-1.8,1.8,5.4][k],.5,0],[-3.65,-.7,0],color=GOLD),Line([[-5.4,-1.8,1.8,5.4][k],.5,0],[3.65,-.7,0],color=GOLD),t('같은 두 부분 변환의 결과를 공유한다',y=-2.5,size=32,color=GOLD))
            if old:self.play(ReplacementTransform(old,g),run_time=.7)
            else:self.play(FadeIn(g),run_time=.9)
            old=g;self.to(target)
    def s11(self):
        self.add(roots(-3.5,.6,1.9))
        a=vector(8,1,-3.5,.6,1.9,CYAN);b=vector(8,1,-3.5,.6,1.9,PURPLE);self.add(a,b)
        self.play(Rotate(b,PI,about_point=[-3.5,.6,0]),run_time=1.3)
        self.play(FadeIn(t('반 바퀴 · 180°',3.7,2,33,GOLD)),FadeIn(eq(r'W_8^4=-1',x=3.7,y=.8,size=41)),FadeIn(eq(r'W_8^{k+4}=-W_8^k',x=3.7,y=-.55,size=40,color=PURPLE)),run_time=.7)
        self.play(FadeIn(t('크기는 같고, 방향은 반대',y=-2.55,size=30,color=MUTED)),run_time=.6)
    def s12(self):
        e=box('E[k]',-3.5,2.7,CYAN,w=2.5,h=.8,size=35);o=box('O[k]',3.5,2.7,PURPLE,w=2.5,h=.8,size=35)
        mult=box('× W₈ᵏ',3.5,1.35,GOLD,w=2.15,h=.65,size=32)
        plus=box('+',-3.5,-.55,GREEN,w=.9,h=.75,size=39);minus=box('−',3.5,-.55,GREEN,w=.9,h=.75,size=39)
        self.add(e,o);self.play(Create(Line(o.get_bottom(),mult.get_top(),color=PURPLE)),FadeIn(mult),run_time=1)
        self.play(FadeIn(t('T[k]',4.35,.55,26,GOLD)),Create(Line(mult.get_bottom(),[3.5,.55,0],color=PURPLE)),run_time=.7)
        self.play(Create(VGroup(Line(e.get_bottom(),plus.get_top(),color=CYAN),Line(e.get_bottom(),minus.get_top(),color=CYAN),Line([3.5,.55,0],plus.get_top(),color=PURPLE),Line([3.5,.55,0],minus.get_top(),color=PURPLE))),FadeIn(plus),FadeIn(minus),run_time=1.1)
        self.play(Create(Line(plus.get_bottom(),[-3.5,-1.14,0],color=GREEN)),Create(Line(minus.get_bottom(),[3.5,-1.14,0],color=GREEN)),FadeIn(t('X[k]',-3.5,-1.5,35,GREEN)),FadeIn(t('X[k+4]',3.5,-1.5,35,GREEN)),run_time=.6)
        self.play(FadeIn(eq(r'X[k]=E[k]+T[k],\quad X[k+4]=E[k]-T[k]',y=-2.35,size=34)),FadeIn(t('T[k] = W₈ᵏ O[k] · k = 0,1,2,3 · 버터플라이 4개 → 출력 8개',y=-2.78,size=20,color=MUTED)),run_time=.7)
    def s13(self):
        levels,edges=decomposition();self.add(levels[0])
        for i in range(3):self.play(Create(edges[i]),FadeIn(levels[i+1]),run_time=1)
        self.play(FadeIn(t('같은 짝수·홀수 분해를 반복한다',y=-2.2,size=31,color=GOLD)),FadeIn(t('마지막 입력 순서: 0, 4, 2, 6, 1, 5, 3, 7',y=-2.8,size=24,color=MUTED)),run_time=.6)
    def s14(self):
        self.add(t('깊이',-6.4,3.1,25,MUTED),t('부분 문제의 크기',0,3.1,25,MUTED),t('전체 크기',6.3,3.1,25,MUTED))
        for depth in range(4):
            count=2**depth;size=8//count;y=2.15-depth*1.05
            blocks=VGroup(*[box(str(size),-4.8+(i+.5)*9.6/count,y,CYAN if depth%2==0 else PURPLE,w=9.6/count-.08,h=.72,size=30) for i in range(count)])
            self.play(FadeIn(blocks),FadeIn(t(str(depth),-6.4,y,30)),FadeIn(t('8',6.3,y,34,GOLD)),run_time=.6)
        self.play(FadeIn(eq(r'2^j\cdot\frac{N}{2^j}=N,\qquad\log_2N\text{ stages}',y=-2.05,size=34,color=GREEN)),FadeIn(t('각 단계의 결합은 크기당 상수 연산 → 단계 전체 O(N)',y=-2.78,size=24,color=MUTED)),run_time=.6)
    def s15(self):
        a=Axes(x_range=[1,16,1],y_range=[0,10,2],x_length=11.4,y_length=2.45,tips=False,axis_config=dict(color=DIM,stroke_width=1)).move_to([0,-.25,0])
        red=VMobject(color=RED,stroke_width=2).set_points_as_corners([a.c2p(q,math.log10(2**(2*q))) for q in np.linspace(1,16,60)])
        blue=VMobject(color=CYAN,stroke_width=2).set_points_as_corners([a.c2p(q,math.log10((2**q)*q)) for q in np.linspace(1,16,60)])
        labels=VGroup(*[t(f'{2**q:,}',size=20,color=MUTED).move_to(a.c2p(q,0)+DOWN*.28) for q in [1,4,8,12,16]],*[eq(rf'10^{{{q}}}',size=20,color=MUTED).move_to(a.c2p(1,q)+LEFT*.55) for q in [0,2,4,6,8,10]])
        self.add(a,red,blue,labels);old=None
        for n,target in [(8,105.5),(256,107),(4096,108.6),(65536,110.3)]:
            lg=int(math.log2(n));g=VGroup(t(f'N = {n:,}',y=3.05,size=34),t(f'N² = {n*n:,}',-3.2,1.8,31,RED),t(f'N log₂N = {n*lg:,}',3.25,1.8,31,CYAN),Dot(a.c2p(lg,math.log10(n*n)),radius=.06,color=RED),Dot(a.c2p(lg,math.log10(n*lg)),radius=.06,color=CYAN))
            if old:self.play(ReplacementTransform(old,g),run_time=.3)
            else:self.play(FadeIn(g),run_time=.3)
            old=g;self.to(target)
        self.add(t('양축 로그 · 성장률 비교 지표이며 정확한 연산 명령 수가 아님',y=-2.6,size=24,color=MUTED))
    def s16(self):
        cols,layers,labels=fft_graph();self.add(labels,cols[0])
        for j in range(3):self.play(Create(layers[j]),FadeIn(cols[j+1]),run_time=.55)
        self.play(FadeIn(t('Radix-2 Fast Fourier Transform',y=-2.2,size=31,color=GOLD)),FadeIn(t('8점 DFT 연결 구조 · 회전 계수와 덧셈·뺄셈 기호는 개략화',y=-2.78,size=21,color=MUTED)),run_time=.6)
    def s17(self):
        self.add(t('피보나치',-3.8,3.1,30,CYAN),t('푸리에 변환',3.8,3.1,30,CYAN))
        duplicates=VGroup(box('F₃',-5.1,1.9,GOLD),box('F₃',-2.5,1.9,GOLD));self.add(duplicates)
        self.play(*[d.animate.move_to([-3.8,.6,0]) for d in duplicates],run_time=1.2)
        self.remove(duplicates);self.add(box('F₃',-3.8,.6,CYAN))
        roots_graph=roots(3.8,1.15,1.15,labels=False);self.play(FadeIn(roots_graph),run_time=.7)
        branches=VGroup(Line([3.8,-.05,0],[2.5,-1.2,0],color=CYAN),Line([3.8,-.05,0],[5.1,-1.2,0],color=PURPLE),box('작은 DFT',2.5,-1.5,CYAN,w=2),box('작은 DFT',5.1,-1.5,PURPLE,w=2))
        self.play(Create(branches),run_time=.8)
        self.play(FadeIn(t('존재하던 중복을 발견',-3.8,-1.5,29,GOLD)),FadeIn(t('대칭성으로 재사용할 구조를 만든다',y=-2.6,size=34,color=GOLD)),run_time=.7)
    def s18(self):
        labels=['탐색 공간','문제의 재표현','계산 재사용','계산의 분해'];symbols=[r'N\to\sqrt N',r'(N-1)!\quad a^{N-1}',r'\text{Tree}\to\text{DAG}',r'N^2\to N\log N']
        cards=VGroup()
        for x,name,symbol in zip([-5.55,-1.85,1.85,5.55],labels,symbols):
            cards.add(VGroup(RoundedRectangle(width=3.4,height=3.7,corner_radius=.08,color=DIM).move_to([x,.8,0]),t(name,x,2.05,28,CYAN),eq(symbol,x=x,y=.4,size=29,color=GOLD)))
        self.play(LaggedStart(*[FadeIn(c) for c in cards],lag_ratio=.2),run_time=1.7)
        self.play(FadeIn(t('수학적 구조를 발견하고, 계산을 다시 설계한다',y=-2.15,size=34,color=GREEN)),run_time=.7)
    def s19(self):
        levels=[];edges=[]
        for d in range(5):
            count=2**d;ys=2.8-d*.9;pts=[[-6+(i+.5)*12/count,ys,0] for i in range(count)]
            layer=VGroup(*[Dot(p,radius=.055,color=MUTED) for p in pts]);levels.append(layer)
            if d:edges.append(VGroup(*[Line(levels[d-1][i//2].get_center(),p,color=DIM,stroke_width=1) for i,p in enumerate(pts)]))
        self.add(levels[0]);self.play(*[Create(e) for e in edges],*[FadeIn(l) for l in levels[1:]],run_time=1.6)
        question=t('?',y=.8,size=106,color=GOLD);question.add_background_rectangle(color=config.background_color,opacity=1,buff=.35)
        self.play(FadeIn(question),FadeIn(t('아직 발견하지 못한 계산 구조가 있을까?',y=-2.3,size=35,color=GOLD)),run_time=.8)
    def s20(self):
        a=Axes(x_range=[0,10,2],y_range=[0,6,1],x_length=11.8,y_length=3.6,tips=False,axis_config=dict(color=MUTED,stroke_width=1)).move_to([0,.4,0])
        funcs=[lambda x:.045*x*x+.04*x+.35,lambda x:.03*x*x+.09*x+.3,lambda x:.013*x*x+.15*x+.25]
        self.add(a,t('입력 크기',-3.8,-1.88,23,MUTED),t('계산량',-6.65,.4,23,MUTED).rotate(PI/2))
        for f,col,name in zip(funcs,[RED,PURPLE,CYAN],['알고리즘 A','알고리즘 B','알고리즘 C']):
            line=VMobject(color=col,stroke_width=2).set_points_as_corners([a.c2p(x,f(x)) for x in np.linspace(0,10,60)])
            self.play(Create(line),FadeIn(t(name,size=23,color=col).move_to(a.c2p(8.8,f(8.8))+UP*.25)),run_time=.5)
        lower=DashedVMobject(VMobject(color=GOLD,stroke_width=2).set_points_as_corners([a.c2p(x,.012*x*x+.08) for x in np.linspace(0,10,60)]),num_dashes=30)
        self.play(Create(lower),FadeIn(t('가능한 모든 알고리즘의 하한?',3.2,-1.75,28,GOLD)),run_time=.7)
        self.play(FadeIn(t('극복할 수 없는 계산의 한계가 있을까?',y=-2.4,size=32,color=GOLD)),run_time=.6)
        self.add(t('개념도 · 특정 문제에 대해 증명된 하한을 나타내는 그래프가 아님',y=-2.78,size=20,color=MUTED))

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
