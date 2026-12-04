"""175-second portrait film: factoring, order finding and QFT interference."""
import os,sys,json
from pathlib import Path
import numpy as np
from manim import *
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
from longforms.computation_structure.chapter_08.math_data import conditional_state,qft,contributions
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists():os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('QCS_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30
config.background_color='#0d1117'
INK,CYAN,RED,GOLD,GREEN,PURPLE,DIM,MUTED='#d8dee9','#58c4dd','#fc8b83','#facc62','#83c167','#b58be5','#303b49','#8994a5'
COLS=[CYAN,PURPLE,GREEN,GOLD]
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))

def t(s,x=0,y=0,size=30,color=INK,width=7.6):return text(s,x,y,size,color,width)
def eq(s,x=0,y=0,size=40,color=INK):
    g=MathTex(s,font_size=size,color=color)
    if g.width>7.6:g.scale_to_fit_width(7.6)
    return g.move_to([x,y,0])
def box(s,x,y,color=CYAN,w=3,h=.75,size=30):
    return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.07,stroke_color=color,stroke_width=1.4,fill_color=color,fill_opacity=.06).move_to([x,y,0]),t(s,x,y,size,color,width=w-.15))
def arrow(a,b,color=GOLD):return Arrow([*a,0],[*b,0],buff=.12,color=color,stroke_width=2,max_tip_length_to_length_ratio=.16)
def phasor(z,x,y,r=.72,color=CYAN):
    return VGroup(Circle(r,color=MUTED,stroke_width=1).move_to([x,y,0]),Line([x-r-.1,y,0],[x+r+.1,y,0],color=DIM,stroke_width=.7),Line([x,y-r-.1,0],[x,y+r+.1,0],color=DIM,stroke_width=.7),Arrow([x,y,0],[x+z.real*r*.9,y+z.imag*r*.9,0],buff=0,color=color,stroke_width=3,max_tip_length_to_length_ratio=.2))
def chart(values,base=0,height=1.8,maximum=1,color=CYAN,label='',highlight=None,toplabels=None):
    g=VGroup(Line([-3.8,base,0],[3.8,base,0],color=MUTED,stroke_width=1),t(label,y=base+height+.65,size=24,color=MUTED))
    for i,v in enumerate(values):
        x=-3.55+7.1*i/(len(values)-1);h=max(.009,float(v)*height/maximum)
        col=COLS[i%4] if color=='residue' else (GOLD if i==highlight else color)
        g.add(Rectangle(width=.22,height=h,stroke_width=0,fill_color=col,fill_opacity=1).move_to([x,base+h/2,0]),t(str(i),x,base-.28,16,MUTED))
        if toplabels and v>1e-8:g.add(t(toplabels,x,base+h+.22,18,col))
    return g
def state_grid(joint=False,selected=None):
    g=VGroup()
    for j in range(16):
        x=-2.85+(j%4)*1.9;y=4.45-(j//4)*1.12;col=COLS[j%4]
        label=f'|{j}⟩ |{pow(2,j,15)}⟩' if joint else f'|{j:04b}⟩'
        cell=box(label,x,y,col,w=1.72,h=.83,size=22)
        if selected is not None and pow(2,j,15)!=selected:cell.fade(.85)
        g.add(cell)
    return g
def vector_chain(k,y=-1.55):
    zs=contributions(conditional_state(),k)[::4];g=VGroup();total=0j
    start=np.array([-2.4 if k==4 else -.8,y,0.])
    for j,z in enumerate(zs):
        a=start+np.array([total.real,total.imag,0])*11.2;total+=z;b=start+np.array([total.real,total.imag,0])*11.2
        g.add(Arrow(a,b,buff=0,color=COLS[j],stroke_width=4,max_tip_length_to_length_ratio=.18))
    g.add(Dot(start,radius=.055,color=RED if k==1 else MUTED))
    return g

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.cap_index=-1;self.audit=[]
        self.add(t('FACTORING  /  QUANTUM FOURIER TRANSFORM',y=7.35,size=17,color=MUTED).set_z_index(70),t(self.info['title'],y=6.55,size=30).set_z_index(70))
        self.add(Rectangle(width=9,height=2.5,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-6.1,0]).set_z_index(50))
        self.caption=VGroup().set_z_index(60);self.caption.add_updater(self.update_caption);self.add(self.caption);self.update_caption(self.caption)
    def update_caption(self,m,dt=0):
        now=self.offset+self.time
        idx=next((i for i,s in enumerate(DATA['sentences']) if s['start']<=now+1e-6<s['end']),len(DATA['sentences'])-1)
        if idx==self.cap_index:return
        self.cap_index=idx;lines=[];line=''
        for word in DATA['sentences'][idx]['text'].split():
            if line and len(line)+len(word)+1>24:lines.append(line);line=word
            else:line=(line+' '+word).strip()
        lines.append(line)
        cap=t('\n'.join(lines),x=-.15,y=-5.9 if len(lines)>=4 else -6,size=29,width=7.4)
        assert cap.height<=2.1,(idx,cap.height,lines)
        m.become(cap).set_z_index(60)
        self.audit.append(dict(sentence=idx+1,left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1])))
    def to(self,target):
        frames=round((target-self.offset-self.time)*30)
        if frames<0:raise RuntimeError(f'Overrun {self.offset+self.time}>{target}')
        if frames:self.wait(frames/30)
    def play(self,*a,**kw):
        super().play(*a,**kw);self.check_layout()
    def check_layout(self):
        for m in self.mobjects:
            if m.z_index>=40 or not m.width or not m.height:continue
            assert m.get_left()[0]>=-4.12 and m.get_right()[0]<=4.12,('horizontal',self.info['id'],m)
            assert m.get_bottom()[1]>=-4.8 and m.get_top()[1]<=5.85,('vertical',self.info['id'],m,m.get_bottom()[1],m.get_top()[1])
    def construct(self):
        getattr(self,'s'+self.info['id'])();self.check_layout();self.to(self.info['end']);self.caption.clear_updaters()
        out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
        (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
    def s01(self):
        tree=VGroup(t('소인수분해',y=4.8,size=32),t('15',y=3.6,size=70),Line([0,3,0],[-1.6,2,0],color=MUTED),Line([0,3,0],[1.6,2,0],color=MUTED),t('?',-1.6,1.6,47,GOLD),t('?',1.6,1.6,47,GOLD))
        self.play(FadeIn(tree),run_time=.8);self.to(4)
        ax=Axes(x_range=[0,12,3],y_range=[-1.5,1.5,1],x_length=7.2,y_length=1.9,tips=False,axis_config={'color':DIM,'stroke_width':1}).move_to([0,-1.5,0])
        wave=ax.plot(lambda x:np.sin(2*np.pi*x/4)+.3*np.sin(2*np.pi*x/2),x_range=[0,12,.05],color=CYAN)
        spectrum=np.zeros(16);spectrum[4]=1;spectrum[8]=.3
        self.play(Create(wave),FadeIn(t('푸리에 변환',y=-.1,size=32)),run_time=.8)
        self.add(chart(spectrum,-4.25,.8,1,CYAN,'주파수 구조'));self.to(6)
        self.play(FadeIn(t('?',y=.5,size=54,color=GOLD)),run_time=.5)
    def s02(self):
        first=VGroup(eq(r'15=?\times ?',y=4.5,size=63),*[box(str(v),-3+(v-2)*1.2,2.5,MUTED,w=1,h=.8,size=32) for v in range(2,8)])
        self.add(first);self.to(14)
        self.play(first.animate.fade(.8),Write(eq(r'f(x)=2^x\bmod15',y=.8,size=48,color=CYAN)),run_time=.7)
        for j in range(5):
            x=-3.1+j*1.55
            self.play(FadeIn(VGroup(t(f'x={j}',x,-.7,23,MUTED),t(str(2**j),x,-1.8,36),t('↓',x,-2.6,25,MUTED),t(str(pow(2,j,15)),x,-3.6,40,COLS[j%4]))),run_time=.3)
    def s03(self):
        self.add(eq(r'f(x)=2^x\bmod15',y=5.1,size=40),t('2ˣ · 로그 눈금',y=4.25,size=26,color=MUTED))
        up=VGroup(Line([-3.6,1.9,0],[3.6,1.9,0],color=MUTED))
        for j in range(12):
            x=-3.5+j*7/11;y=2+j*.16
            up.add(Line([x,1.9,0],[x,y,0],color=DIM),Dot([x,y,0],radius=.04,color=INK))
        self.play(Create(up),run_time=1)
        vals=[pow(2,j,15) for j in range(16)]
        self.play(FadeIn(chart(vals,-2.1,2.1,8,'residue','나머지 f(x) · 1, 2, 4, 8 반복')),run_time=1)
        self.to(24);self.play(Write(eq(r'2^4=16\equiv1\pmod{15}',y=-3.25,size=37,color=GOLD)),run_time=.6)
        self.add(t('최소 반복 간격 r = 4',y=-4.3,size=31,color=GOLD))
    def s04(self):
        self.add(eq(r'2^4\equiv1\pmod{15}',y=4.7,size=43));self.to(31)
        self.play(Write(eq(r'15\mid(2^4-1)',y=3.2,size=48,color=GOLD)),run_time=.6);self.to(33)
        self.play(Write(eq(r'2^4-1=(2^2-1)(2^2+1)',y=1.6,size=35)),run_time=.8)
        for x,n,sign,col in [(-1.9,3,'−',CYAN),(1.9,5,'+',PURPLE)]:
            self.add(arrow((0,1),(x,.2),MUTED),box(f'2² {sign} 1',x,-.2,col,w=3.1,size=35),t(str(n),x,-1.4,48,col))
        self.to(36)
        self.play(FadeIn(VGroup(box('gcd(3, 15)',-1.9,-2.5,GOLD,w=3.3,size=27),box('gcd(5, 15)',1.9,-2.5,GOLD,w=3.3,size=27),eq(r'15=3\times5',y=-4,size=54,color=GREEN))),run_time=.7)
    def s05(self):
        for y,label,col in [(4.1,'소인수분해',INK),(1.7,'반복 주기 찾기',GOLD),(-.7,'최대공약수 → 인수',GREEN)]:
            self.play(FadeIn(box(label,0,y,col,w=6.5,h=1.1,size=34)),run_time=.4)
        self.add(arrow((0,3.45),(0,2.35)),arrow((0,1.05),(0,-.05)),eq(r'a^r\equiv1\pmod N',y=-2.1,size=36,color=GOLD),eq(r'\gcd(a,N)=1,\quad r\ \mathrm{even}',y=-3.4,size=29),eq(r'a^{r/2}\not\equiv-1\pmod N',y=-4.25,size=30))
    def s06(self):
        first=VGroup(chart([pow(2,j,15) for j in range(16)],2.2,1.7,8,'residue','주기적인 함수값'),box('FFT',0,.6,PURPLE,w=3,h=.9,size=35),t('반복 구조를 분석한다',y=-.7,size=33,color=CYAN))
        self.add(first);self.to(49);self.play(FadeOut(first),run_time=.4)
        current=VGroup()
        for count,end in [(16,51),(64,53),(144,55)]:
            cols=12 if count>16 else 4;rows=(count+cols-1)//cols;w=6.7/cols;h=min(.5,4.3/rows)
            g=VGroup(*[Rectangle(width=w*.8,height=h*.75,color=RED,stroke_width=1,fill_color=RED,fill_opacity=.08).move_to([-(cols-1)*w/2+(j%cols)*w,3.9-(j//cols)*h,0]) for j in range(count)],t(f'분석할 데이터 {count}개',y=5,size=31,color=RED),t('먼저 함수값을 생성해야 한다',y=-1.4,size=32,color=RED),t('직접 데이터 생성 후 FFT를 적용하는 접근',y=-2.4,size=23,color=MUTED))
            self.play(FadeOut(current),FadeIn(g),run_time=.4);current=g;self.to(end)
        self.to(56);self.play(FadeIn(t('Quantum Computing',y=-3.7,size=37,color=PURPLE)),run_time=.6)
    def s07(self):
        first=VGroup(eq(r'|\psi\rangle=\alpha|0\rangle+\beta|1\rangle',y=4.7,size=40),phasor(1,-1.7,2.8,.8,CYAN),phasor(1j,1.7,2.8,.8,PURPLE),t('α',-1.7,1.5,35,CYAN),t('β',1.7,1.5,35,PURPLE),t('복소수 진폭으로 표현한 하나의 상태',y=-.1,size=29))
        self.play(FadeIn(first),run_time=.8);self.to(64);self.play(FadeOut(first),run_time=.4)
        register=VGroup(*[box('|0⟩',x,4.9,INK,w=1.3,h=.8,size=33) for x in [-2.7,-.9,.9,2.7]],*[box('H',x,3.7,PURPLE,w=1.3,h=.7,size=29) for x in [-2.7,-.9,.9,2.7]])
        self.play(FadeIn(register),run_time=.6);self.to(66);self.play(FadeOut(register),FadeIn(state_grid()),run_time=.6)
        self.add(eq(r'|\psi\rangle=\frac14\sum_{x=0}^{15}|x\rangle',y=-1.4,size=41),t('4개 입력 큐비트 · 16개 기저 성분',y=-2.8,size=29,color=CYAN),t('각 진폭 1/4 · 하나의 중첩 상태',y=-3.8,size=28,color=MUTED))
    def s08(self):
        g=state_grid();self.add(g);self.add(t('입력 레지스터 + 별도의 함수값 레지스터',y=5.55,size=24,color=MUTED));self.to(73)
        self.play(ReplacementTransform(g,state_grid(True)),run_time=1)
        self.add(eq(r'U_f:|x\rangle|0\rangle\mapsto|x\rangle|f(x)\rangle',y=-1.1,size=35,color=GOLD),eq(r'|\Psi\rangle=\frac14\sum_{x=0}^{15}|x\rangle|f(x)\rangle',y=-2.7,size=35),t('지수와 나머지가 연결된 공동 상태',y=-4.1,size=28))
    def s09(self):
        g=state_grid(True);self.add(g,t('함수값 측정 결과 = 1',y=5.5,size=30,color=GOLD));self.to(81)
        self.play(ReplacementTransform(g,state_grid(True,1)),run_time=.8)
        self.play(FadeIn(chart(abs(conditional_state()),-2.7,1.65,.5,CYAN,'조건부 입력 진폭 αₓ',toplabels='1/2')),run_time=.8)
        self.add(eq(r'|\psi\rangle=\frac12(|0\rangle+|4\rangle+|8\rangle+|12\rangle)',y=-4.15,size=30))
    def s10(self):
        g=chart(abs(conditional_state()),2.2,1.8,.5,CYAN,'입력 진폭 αₓ',toplabels='1/2');self.add(g)
        self.play(FadeIn(box('QFT₁₆',0,.6,PURPLE,w=3.7,h=.9,size=35)),run_time=.6);self.to(93)
        self.play(Write(eq(r'\theta_{x,k}=\frac{2\pi xk}{16}',y=-.8,size=49)),run_time=.8)
        for j in range(4):
            x=-1.8+(j%2)*3.6;y=-2.6-(j//2)*1.2
            self.add(phasor(1,x,y,.5,COLS[j]),t(f'x = {j*4}',x,y-.7,21,MUTED))
    def s11(self):
        self.add(t('k = 1',y=5.3,size=42,color=GOLD),eq(r'\theta=2\pi x/16',y=4.5,size=31))
        vecs=VGroup();centers=[]
        for j in range(4):
            x=-1.75+(j%2)*3.5;y=3-(j//2)*2.6;centers.append((x,y))
            circle=phasor(1,x,y,.72,COLS[j]);self.add(circle[0:3],t(f'x = {j*4}',x,y+.98,23,MUTED));vecs.add(circle[3])
        self.add(vecs)
        for j,(x,y) in enumerate(centers):
            z=np.exp(2j*np.pi*j*4/16)
            self.play(Transform(vecs[j],phasor(z,x,y,.72,COLS[j])[3]),run_time=.7)
            self.add(t(f'{j*90}°',x,y-1.02,24,COLS[j]))
        self.to(107)
        self.play(ReplacementTransform(vecs,vector_chain(1)),run_time=.8)
        self.play(FadeIn(eq(r'\frac18(1+i-1-i)=0',y=-3.1,size=39,color=RED)),FadeIn(t('상쇄 간섭 · 측정 확률 0%',y=-4.3,size=30,color=RED)),run_time=.5)
    def s12(self):
        self.add(t('k = 4',y=5.3,size=42,color=GOLD));vecs=VGroup()
        for j in range(4):
            x=-1.75+(j%2)*3.5;y=3.7-(j//2)*2.25
            g=phasor(1,x,y,.64,COLS[j]);self.add(g[0:3],t(f'x = {j*4} · {j*360}°',x,y-.95,23,COLS[j]));vecs.add(g[3])
        self.add(vecs);self.to(112)
        self.play(*[Rotate(vecs[j],angle=2*np.pi*j,about_point=vecs[j].get_start()) for j in range(1,4)],run_time=1.5)
        self.to(114);self.play(ReplacementTransform(vecs,vector_chain(4,-.9)),run_time=.8)
        self.add(eq(r'\widetilde\alpha_4=\frac18(1+1+1+1)=\frac12',y=-1.9,size=31,color=GREEN));self.to(116)
        self.play(Write(eq(r'P(4)=\left|\frac12\right|^2=25\%',y=-2.85,size=38,color=GREEN)),run_time=.8)
        vals=np.zeros(16);vals[4]=.25
        self.play(FadeIn(chart(vals,-4.25,.65,.25,GREEN,'',4)),run_time=.6)
    def s13(self):
        amp=abs(qft(conditional_state()));prob=amp**2
        self.add(chart(amp,2.4,1.8,.5,PURPLE,'QFT 후 진폭 |α̃ₖ|',toplabels='1/2'),box('|α̃ₖ|²',0,.8,GOLD,w=3,h=.9,size=35))
        self.play(FadeIn(chart(prob,-2.9,1.8,.25,GREEN,'측정 확률 P(k)',toplabels='25%')),run_time=1)
        self.add(t('확률의 합 = 100%',y=-4.4,size=31,color=GREEN),t('한 번의 측정에서는 하나의 결과',y=-3.65,size=27,color=MUTED))
    def s14(self):
        probs=abs(qft(conditional_state()))**2
        self.add(chart(probs,2.2,2,.25,GREEN,'출력 측정 확률',4),box('k = 4',0,.6,GOLD,w=3.6,h=1,size=43));self.to(131)
        self.play(Write(eq(r'\frac{k}{Q}=\frac4{16}=\frac14',y=-1.25,size=58)),run_time=.9);self.to(134)
        self.play(FadeIn(t('주기 후보 r = 4',y=-3,size=42,color=GOLD)),run_time=.7)
        self.add(t('이번 예시: r이 Q를 나누므로 정확히 일치',y=-4.25,size=24,color=MUTED))
    def s15(self):
        self.add(t('측정값 → 약분한 비율 → 주기 후보',y=5.05,size=28,color=MUTED))
        for j,(k,ratio,result,col) in enumerate([(0,'0/16 = 0','정보 부족',MUTED),(4,'4/16 = 1/4','r = 4  ✓',GREEN),(8,'8/16 = 1/2','r = 2  ×',RED),(12,'12/16 = 3/4','r = 4  ✓',GREEN)]):
            y=3.35-j*1.65
            self.play(FadeIn(VGroup(box(str(k),-3,y,INK,w=1,h=.85,size=34),t(ratio,-.5,y,30),t(result,2.5,y,27,col))),run_time=.4)
        self.add(t('연분수 → 후보 검증 → 필요하면 반복',y=-3.8,size=28,color=GOLD))
    def s16(self):
        self.add(t('r = 4',y=5,size=45,color=GOLD),eq(r'2^{r/2}=2^2=4',y=3.7,size=45))
        for x,s,n,col in [(-1.9,'−',3,CYAN),(1.9,'+',5,PURPLE)]:
            self.add(arrow((0,2.9),(x,2),MUTED),box(f'gcd(4 {s} 1, 15)',x,1.4,col,w=3.45,h=1,size=28))
            self.play(FadeIn(t(str(n),x,-.2,65,GREEN)),run_time=.5)
        self.add(arrow((-1.9,-1),(0,-2.1),GREEN),arrow((1.9,-1),(0,-2.1),GREEN));self.play(Write(eq(r'15=3\times5',y=-3.3,size=59,color=GREEN)),run_time=.8)
    def s17(self):
        pipeline=VGroup(t("Shor's Algorithm",y=5.2,size=38))
        for j,(s,col) in enumerate([('N, a 선택',INK),('중첩 상태',PURPLE),('모듈러 거듭제곱',PURPLE),('QFT · 측정',PURPLE),('주기 복원',CYAN),('GCD → 소인수',GREEN)]):
            y=3.9-j*1.38;pipeline.add(box(s,0,y,col,w=5.7,h=.85,size=29))
            if j<5:pipeline.add(arrow((0,y-.48),(0,y-.9),MUTED))
        self.play(FadeIn(pipeline),run_time=.8);self.to(160);self.play(FadeOut(pipeline),run_time=.4)
        self.add(eq(r'L=\lfloor\log_2N\rfloor+1',y=5,size=39),eq(r'15=1111_2,\quad L=4',y=3.8,size=35))
        ax=Axes(x_range=[0,6,1],y_range=[0,8,2],x_length=6.7,y_length=4.5,tips=False,axis_config={'color':DIM,'stroke_width':1}).move_to([0,.1,0])
        self.play(Create(ax),Create(ax.plot(lambda z:.11*(2**z-1),x_range=[0,6,.05],color=RED)),Create(ax.plot(lambda z:.055*z*z,x_range=[0,6,.05],color=CYAN)),run_time=1)
        self.add(VGroup(t('직접 약수 탐색',-1.6,2.8,26,RED),eq(r'O(2^{L/2})',1.9,2.8,32,RED)),t('쇼어 알고리즘 · poly(L)',y=-2.8,size=33,color=CYAN),t('입력 비트 수에 따른 점근적 증가율 개념도',y=-3.7,size=23,color=MUTED),t('최선의 고전 알고리즘과의 성능 비교가 아님',y=-4.4,size=22,color=MUTED))
    def s18(self):
        grid=state_grid(True);self.add(grid);self.to(168)
        self.play(grid.animate.fade(.84),run_time=.5)
        for j in range(4):self.add(phasor(np.exp(1j*j*np.pi/2),-2.7+j*1.8,-.7,.5,COLS[j]))
        self.to(170);self.play(FadeIn(chart(abs(qft(conditional_state()))**2,-3.4,1.4,.25,GREEN,'주기 정보가 담긴 측정 확률',4)),run_time=.7)
        self.to(172)
        body=Group(*[m for m in self.mobjects if m.z_index<40]);self.play(FadeOut(body),run_time=.6)
        self.play(FadeIn(t('개별적인 계산 결과가 아닌',y=1.2,size=34)),FadeIn(t('수학적 구조의 추출',y=-.1,size=43,color=GOLD)),FadeIn(t("Shor’s Algorithm",y=-1.5,size=25,color=MUTED)),run_time=.6)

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
