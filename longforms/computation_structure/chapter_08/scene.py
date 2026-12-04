"""188-second Chapter 8: Shor order finding and quantum interference."""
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
from math_data import order, conditional_state, qft, qubit, contributions
DATA = json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

def t(s, x=0, y=0, size=30, color=INK, width=14.5):
    return text(s, x, y, size, color, width)

def eq(s, x=0, y=0, size=40, color=INK):
    return MathTex(s, font_size=size, color=color).move_to([x,y,0])

def box(label,x,y,color=CYAN,w=1.4,h=.65,size=27):
    return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.055,color=color,stroke_width=1.2,fill_color=color,fill_opacity=.06).move_to([x,y,0]),t(label,x,y,size,color))

def arrow(a,b,color=GOLD):
    return Arrow([*a,0],[*b,0],buff=.1,color=color,stroke_width=2,max_tip_length_to_length_ratio=.14)

def node(label,x,y,color=CYAN,r=.32,size=30):
    return VGroup(Circle(r,color=color,stroke_width=1.4).move_to([x,y,0]),t(label,x,y,size,color))

def phasor(z,x,y,r=.8,color=CYAN):
    return VGroup(Circle(r,color=DIM).move_to([x,y,0]),Line([x-r,y,0],[x+r,y,0],color=DIM,stroke_width=.7),Line([x,y-r,0],[x,y+r,0],color=DIM,stroke_width=.7),Arrow([x,y,0],[x+z.real*r,y+z.imag*r,0],buff=0,color=color,stroke_width=2,max_tip_length_to_length_ratio=.2))

def bars(values,center_y=0,height=1.4,color=CYAN,label='',highlight=None):
    g=VGroup();n=len(values);base=center_y-height/2
    g.add(Line([-6.3,base,0],[6.3,base,0],color=MUTED,stroke_width=1),t(label,-4.9,base+height+.35,21,MUTED))
    for i,v in enumerate(values):
        x=-6+12*i/(n-1);h=max(.008,float(v)*height)
        g.add(Rectangle(width=min(.27,9/n),height=h,stroke_width=0,fill_color=GOLD if i==highlight else color,fill_opacity=1).move_to([x,base+h/2,0]))
        if n<=16 or i%4==0:g.add(t(str(i),x,base-.25,15,MUTED))
    return g

def residue_plot(n=15,count=32):
    maxval=max(pow(2,x,n) for x in range(count))
    g=VGroup(Line([-6.4,-1.4,0],[6.4,-1.4,0],color=MUTED),Line([-6.4,-1.4,0],[-6.4,2,0],color=MUTED),t(str(maxval),-6.85,2,19,MUTED),t('0',-6.85,-1.4,19,MUTED))
    for x in range(count):
        val=pow(2,x,n);px=-6.1+12.2*x/(count-1);py=-1.4+3.4*val/maxval;col=[CYAN,PURPLE,GREEN,GOLD][x%4] if n==15 else CYAN
        g.add(Line([px,-1.4,0],[px,py,0],color=col,stroke_width=1.3),Dot([px,py,0],radius=.035,color=col))
        if count<=16:g.add(t(str(x),px,-1.8,18,MUTED))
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
        getattr(self,'s'+self.info['id'])();self.check_layout();self.to(self.info['end'])
        self.caption.clear_updaters()
        out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
        (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
    def s01(self):
        self.add(RoundedRectangle(width=13.5,height=4.5,corner_radius=.1,color=MUTED).move_to([0,1,0]),t('주어진 계산 규칙',y=3.5,size=29,color=MUTED))
        for x,label in [(-5,'반복 제곱'),(-1.7,'FFT'),(1.7,'SAT'),(5,'산술 회로')]:self.play(FadeIn(box(label,x,1.5,CYAN if x<0 else PURPLE,w=2.8,h=1.5,size=26)),run_time=.3)
        self.add(t('+    ×    mod    AND    OR',y=-.5,size=34));self.to(8)
        self.play(FadeIn(t('기본적인 연산 자체가 달라진다면?',y=-2.3,size=37,color=GOLD)),run_time=.6)
    def s02(self):
        current=VGroup()
        for a,b,end in [(1,0,14),(1,1,16),(0,1,18),(0,0,19)]:
            g=VGroup()
            for x,label,v in [(-4.6,'AND',a&b),(0,'OR',a|b),(4.6,'XOR',a^b)]:g.add(box(str(a),x-.7,2.4,INK),box(str(b),x+.7,2.4,INK),arrow((x,1.9),(x,1.1),CYAN),box(label,x,.6,CYAN,w=2.8,h=.8,size=32),arrow((x,.1),(x,-.7),CYAN),box(str(v),x,-1.2,GREEN,w=1.3,h=.8,size=36))
            self.play(FadeOut(current),FadeIn(g),run_time=.4);current=g;self.to(end)
    def s03(self):
        self.add(eq(r'|\psi\rangle=\alpha|0\rangle+\beta|1\rangle,\quad |\alpha|^2+|\beta|^2=1',y=3.25,size=38))
        current=VGroup()
        for th,ph,end in [(np.pi/2,np.pi/4,24),(3*np.pi/4,190*np.pi/180,29)]:
            a,b=qubit(th,ph);g=VGroup(phasor(a,-3.5,1.2,1,CYAN),phasor(b,3.5,1.2,1,PURPLE),t('α',-3.5,2.6,33,CYAN),t('β',3.5,2.6,33,PURPLE),t(f'P(0) = {abs(a)**2:.1%}',-3.5,-.3,31,CYAN),t(f'P(1) = {abs(b)**2:.1%}',3.5,-.3,31,PURPLE),t(f'θ = {th*180/np.pi:.0f}°     φ = {ph*180/np.pi:.0f}°',y=-1.3,size=30),eq(r'\alpha=\cos\frac\theta2,\quad\beta=e^{i\phi}\sin\frac\theta2',y=-2.25,size=37))
            self.play(FadeOut(current),FadeIn(g),run_time=.7);current=g;self.to(end)
    def s04(self):
        self.add(t('계산 기저의 측정 확률은 둘 다 50% / 50%',y=3.3,size=29,color=MUTED))
        for y,sign,label,out in [(1.8,1,'+',0),(-.6,-1,'−',1)]:
            self.add(phasor(1/np.sqrt(2),-5.5,y,.55,CYAN),phasor(sign/np.sqrt(2),-3.6,y,.55,PURPLE),box('H',-.7,y,GOLD,w=1.4,h=1.1,size=42),arrow((-2.7,y),(-1.5,y)),arrow((.1,y),(1.4,y)),eq(fr'|{out}\rangle',2.5,y,49,GREEN),t(f'측정 {out}: 100%',5,y,27,GREEN),t('|'+label+'⟩',-4.6,y-.8,26))
        self.add(t('같은 확률, 다른 상대 위상 → 이후 연산에서 다른 결과',y=-2.55,size=30,color=GOLD))
    def s05(self):
        self.add(t("Shor’s Algorithm",y=3,size=37),t('Integer factorization',y=1.9,size=30,color=MUTED));self.to(40)
        self.play(FadeIn(t('15',y=.5,size=95)),run_time=.6)
        self.add(arrow((0,-.2),(-2,-1.4)),arrow((0,-.2),(2,-1.4)),box('?',-2,-1.9,GOLD,w=2,size=49),box('?',2,-1.9,GOLD,w=2,size=49))
    def s06(self):
        self.add(t('Trial division',y=3,size=33))
        for j,d in enumerate(range(2,9)):
            x=-5.7+j*1.9;r=15%d;self.play(FadeIn(box(str(d),x,1.6,GREEN if r==0 else INK,w=1.5,h=.9,size=34)),FadeIn(t(str(r),x,0,37,GREEN if r==0 else RED)),run_time=.3)
            self.add(t(f'15 mod {d}',x,.7,19,MUTED),t('약수' if r==0 else '×',x,-1.1,25,GREEN if r==0 else MUTED))
        self.add(t('나머지가 0인 수를 찾는다',y=-2.45,size=31))
    def s07(self):
        self.add(eq(r'f(x)=2^x\bmod15',y=3.2,size=46))
        for y,label in [(1.8,'x'),(.5,'2ˣ'),(-.8,'mod 15')]:self.add(t(label,-6.8,y,24,MUTED))
        for x in range(9):
            px=-5.5+x*1.4;col=[CYAN,PURPLE,GREEN,GOLD][x%4]
            self.play(FadeIn(VGroup(box(str(x),px,1.8,INK,w=1.15,size=25),box(str(2**x),px,.5,INK,w=1.15,size=24),box(str(pow(2,x,15)),px,-.8,col,w=1.15,size=29))),run_time=.3)
        self.add(t('약수 후보가 아니라 지수 x에 따른 나머지를 본다',y=-2.5,size=30))
    def s08(self):
        self.play(Create(residue_plot(15,16)),run_time=1.5);self.add(eq(r'f(x+4)=f(x)',y=3.2,size=45,color=GOLD),t('최소 반복 간격 r = 4',y=-2.6,size=34,color=GOLD))
    def s09(self):
        pts=[(-4,2.2),(-2.1,.3),(-4,-1.6),(-5.9,.3)];cols=[CYAN,PURPLE,GREEN,GOLD];nodes=[]
        for i,(x,y) in enumerate(pts):
            n=node(str(2**i),x,y,cols[i],.4,35);nodes.append(n);self.add(n)
            nxt=pts[(i+1)%4];self.add(arrow((x*.8-.8,y*.8+.06),(nxt[0]*.8-.8,nxt[1]*.8+.06),DIM))
        self.add(t('× 2 mod 15',-4,.3,25))
        for k in range(5):
            self.play(Circumscribe(nodes[k%4],color=GOLD),FadeIn(eq(fr'2^{k}\equiv {pow(2,k,15)}\pmod{{15}}',3.1,2.3-k*.75,31,cols[k%4])),run_time=.5)
        self.to(70);self.play(Write(eq(r'2^4\equiv1\pmod{15}\ \Longrightarrow\ 15\mid(2^4-1)',y=-2.65,size=34,color=GOLD)),run_time=.6)
        self.add(t('r = 4는 2ʳ ≡ 1을 만족하는 가장 작은 양의 정수',y=3.5,size=23,color=MUTED))
    def s10(self):
        self.add(eq(r'2^4-1=(2^2-1)(2^2+1)',y=3.1,size=48))
        self.play(FadeIn(box('2² − 1',-3.7,1.6,CYAN,w=4,size=41)),FadeIn(box('2² + 1',3.7,1.6,PURPLE,w=4,size=41)),run_time=.7)
        self.add(t('3',-3.7,.4,50,CYAN),t('5',3.7,.4,50,PURPLE));self.to(80)
        for x,num in [(-3.7,3),(3.7,5)]:self.add(box(f'gcd({num}, 15)',x,-.7,GOLD,w=4.2,size=34),node(str(num),x,-1.9,GREEN,.42,42))
        self.play(FadeIn(eq(r'15=3\times5',y=-2.7,size=37,color=GREEN)),run_time=.5)
    def s11(self):
        self.add(t('Factoring → Order finding',y=3,size=37,color=GOLD))
        for x,label,col in [(-5.4,'N, a',CYAN),(-1.8,'주기 r',GOLD),(1.8,'GCD',CYAN),(5.4,'인수',GREEN)]:self.add(box(label,x,1,col,w=2.8,h=1,size=32))
        for x in [-3.6,0,3.6]:self.add(arrow((x-.3,1),(x+.3,1)))
        self.add(eq(r'\gcd(a,N)=1,\quad r\text{ even},\quad a^{r/2}\not\equiv-1\pmod N',y=-.7,size=33),t('조건을 만족하지 않으면 a를 다시 선택한다',y=-2.2,size=29,color=MUTED))
    def s12(self):
        self.add(t('N이 증가할 때 위수가 항상 증가하는 것은 아님',y=-2.8,size=23,color=MUTED))
        current=VGroup()
        for n,end in [(15,98),(31,101),(77,105)]:
            g=VGroup(residue_plot(n,64),eq(fr'2^x\bmod {n}',y=3.2,size=40),t(f'최소 위수 r = {order(2,n)}',y=-2.2,size=33,color=GOLD))
            self.play(FadeOut(current),FadeIn(g),run_time=.4);current=g;self.to(end)
    def s13(self):
        ax=Axes(x_range=[0,32,8],y_range=[-1.5,1.5,1],x_length=5.4,y_length=3,tips=False,axis_config={'color':DIM}).move_to([-4,.7,0])
        self.add(ax,ax.plot(lambda x:np.cos(2*np.pi*4*x/32)+.35*np.cos(2*np.pi*8*x/32),x_range=[0,32,.1],color=CYAN),t('주기 신호의 실수부',-4,3,28,MUTED),box('DFT',0,.7,GOLD,w=1.5,h=1,size=32),arrow((-1.2,.7),(-.9,.7)))
        vals=np.zeros(16);vals[4]=1;vals[8]=.35
        for k,v in enumerate(vals):self.add(Rectangle(width=.18,height=max(.01,v*2.8),stroke_width=0,fill_color=CYAN,fill_opacity=1).move_to([1.6+k*.3,-.8+max(.01,v*2.8)/2,0]))
        self.add(t('주파수 구조',4,3,28,MUTED),t('변환으로 반복 구조에 관한 정보를 드러낸다',y=-2.55,size=31,color=GOLD))
    def s14(self):
        self.add(eq(r'|\Psi\rangle=\frac14\sum_{x=0}^{15}|x\rangle|2^x\bmod15\rangle',y=3.1,size=40),t('입력 레지스터',-4.5,2.2,25,MUTED),t('함수 레지스터',4.5,2.2,25,MUTED))
        for j in range(16):
            y=1.5-(j//4)*.85;x=-6.2+(j%4)*1.15
            self.add(box(format(j,'04b'),x,y,CYAN,w=1.05,size=18),box(str(pow(2,j,15)),x+9,y,[CYAN,PURPLE,GREEN,GOLD][j%4],w=1.05,size=23))
        self.add(box('Uᶠ',0,.3,GOLD,w=1.8,h=1,size=35),t('여러 고전적 표가 아닌 하나의 공동 양자 상태',y=-2.15,size=29),t('Q=16의 단순화된 예시 · 일반적으로 정밀도에 맞는 더 큰 레지스터 사용',y=-2.8,size=21,color=MUTED))
    def s15(self):
        self.add(t('함수 레지스터 측정 결과가 1인 경우',y=3.2,size=30,color=GOLD),eq(r'|\psi\rangle=\frac12(|0\rangle+|4\rangle+|8\rangle+|12\rangle)',y=2,size=41))
        self.play(FadeIn(bars(abs(conditional_state()),0,1.7,CYAN,'입력 기저 x의 진폭 크기 (최대 1/2)')),run_time=.7)
        self.add(t('각 봉우리의 진폭 1/2 · 측정 확률은 각각 1/4',y=-2.15,size=28),t('가능한 측정 결과 하나의 조건부 예시 · 다른 함수값에서도 간격 4',y=-2.8,size=23,color=MUTED))
    def s16(self):
        for k,end in [(1,126),(4,130)]:
            g=VGroup(t(f'QFT₁₆의 출력 기저 k = {k}',y=3.4,size=29,color=GOLD));vecs=VGroup();zs=contributions(conditional_state(),k)[::4]
            for j,z in enumerate(zs):
                x=-5.1+j*3.4;g.add(phasor(z*8,x,1.5,.65,[CYAN,PURPLE,GREEN,GOLD][j]),t(f'x = {j*4}',x,2.6,24,MUTED));vecs.add(Arrow([x,1.5,0],[x+z.real*5.2,1.5+z.imag*5.2,0],buff=0,color=[CYAN,PURPLE,GREEN,GOLD][j],stroke_width=3))
            self.add(g);self.play(FadeIn(vecs),run_time=.4)
            targets=VGroup();total=0j
            for j,z in enumerate(zs):
                a=total;total+=z;targets.add(Arrow([-1.3+a.real*5.2,-.6+a.imag*5.2,0],[-1.3+total.real*5.2,-.6+total.imag*5.2,0],buff=0,color=[CYAN,PURPLE,GREEN,GOLD][j],stroke_width=3))
            self.play(ReplacementTransform(vecs,targets),run_time=.7)
            formula=r'\frac18(1+i-1-i)=0' if k==1 else r'\frac18(1+1+1+1)=\frac12'
            result=VGroup(eq(formula,y=-1.6,size=39,color=RED if k==1 else GREEN),t('측정 확률 = 0%' if k==1 else '측정 확률 = |1/2|² = 25%',y=-2.65,size=31,color=RED if k==1 else GREEN))
            self.add(result);self.to(end)
            if k==1:self.remove(g,targets,result)
    def s17(self):
        probs=abs(qft(conditional_state()))**2
        self.add(bars(probs*4,.8,2,GREEN,'출력 k의 측정 확률 (최대 1/4)',4),eq(r'\frac{k}{Q}=\frac4{16}=\frac14\ \Rightarrow\ r=4',y=-1.7,size=38,color=GOLD),t('일반적으로 연분수로 복원 · 후보 검증과 반복이 필요',y=-2.7,size=26,color=MUTED))
    def s18(self):
        current=VGroup()
        for r,end in [(2,139),(8,143)]:
            psi=conditional_state(32,r);p=abs(qft(psi))**2
            g=VGroup(bars(abs(psi)*2,1.6,1.2,CYAN,'입력 진폭 크기 (세로 최대 1/2)'),bars(p*2,-.7,1.2,GREEN,'출력 측정 확률 (세로 최대 1/2)'),t(f'Q=32 · 입력 간격 r={r} → 출력 봉우리 간격 Q/r={32//r}',y=-2.45,size=28,color=GOLD),t('Q=32, r이 Q를 나누는 이상적 예시 · 개별 값 대신 반복 구조 추출',y=3.5,size=21,color=MUTED))
            self.play(FadeOut(current),FadeIn(g),run_time=.5);current=g;self.to(end)
    def s19(self):
        self.add(t('Shor’s algorithm',y=3.2,size=35),box('N=15, a=2',-4.8,1.8,INK,w=3.4,size=29),box('중첩 → 모듈러 거듭제곱 → QFT',2,1.8,PURPLE,w=8.5,size=28),arrow((-3,1.8),(-2.3,1.8)),box('측정 → 연분수·후보 검증',0,.3,CYAN,w=7.5,size=28),arrow((0,1.2),(0,.8)),box('r=4 → gcd(3,15), gcd(5,15) → 3,5',0,-1,GREEN,w=10,size=28),arrow((0,-.2),(0,-.5)),eq(r'T(L)=\operatorname{poly}(L),\quad L=\lfloor\log_2N\rfloor+1',y=-2.2,size=33),t('양자 연산과 고전적 후처리의 결합 · 실패 후보의 재시도는 생략',y=-2.8,size=22,color=MUTED))
    def s20(self):
        self.add(t('모든 어려운 문제를 효율적으로 푼다는 뜻은 아니다',y=3.2,size=30,color=GOLD));self.to(156)
        self.add(box('판별 문제 입력 x',0,2,INK,w=5,size=30),arrow((0,1.5),(0,.9)),box('다항 시간 양자 알고리즘',0,.4,PURPLE,w=7,h=.8,size=32),arrow((0,-.1),(-3.6,-.8)),arrow((0,-.1),(3.6,-.8)),box('정답 ≥ 2/3',-3.6,-1.3,GREEN,w=4,size=31),box('오답 ≤ 1/3',3.6,-1.3,RED,w=4,size=31),t('BQP',y=-2.25,size=44,color=PURPLE),t('모든 입력에서의 성공 조건 · 입력 길이에 따라 균일하게 구성되는 회로',y=-2.75,size=21,color=MUTED))
    def s21(self):
        self.add(box('BQP',-4,2,PURPLE,w=4,h=1,size=42),box('NP',4,2,GOLD,w=4,h=1,size=42),box('P',0,-.5,CYAN,w=3,h=1,size=42),arrow((-1,-.1),(-3.5,1.4),CYAN),arrow((1,-.1),(3.5,1.4),CYAN),t('알려진 포함',-3,.2,22,MUTED),t('알려진 포함',3,.2,22,MUTED),t('NP ⊆ BQP ?',y=3.5,size=32,color=GOLD),t('NP의 모든 문제를 효율적인 양자 계산으로 판별할 수 있는지는 미해결',y=-2.2,size=29),t('엄격한 포함이나 두 집합의 비교 불가능성을 단정하지 않음',y=-2.8,size=23,color=MUTED))
    def s22(self):
        self.add(box('수학적 문제',0,2.8,INK,w=5,size=35))
        for x,label,col,detail in [(-4,'고전적 계산 모형',CYAN,'비트 · 논리/산술 연산'),(4,'양자 계산 모형',PURPLE,'복소 진폭 · 유니터리 연산')]:self.add(arrow((0,2.3),(x,1.6),MUTED),box(label,x,1,col,w=6,h=1.4,size=31),t(detail,x,-.4,27,col))
        self.add(t('문제의 구조 + 정보 표현 + 허용되는 연산',y=-1.7,size=35,color=GOLD),t('계산 모형에 따라 가능한 계산 방식과 비용이 달라진다',y=-2.7,size=28))
    def s23(self):
        for y,head,q,col in [(2.4,'Algorithms','무엇을 계산해야 하는가?',CYAN),(.4,'Computational complexity','무엇을 반드시 계산해야 하는가?',GOLD),(-1.6,'Computational models','무엇을 계산이라고 정의할 것인가?',PURPLE)]:
            g=VGroup(box('',0,y,col,w=12.5,h=1.5),t(head,0,y+.4,23,col),t(q,0,y-.2,34));self.play(FadeIn(g),run_time=.7)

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
