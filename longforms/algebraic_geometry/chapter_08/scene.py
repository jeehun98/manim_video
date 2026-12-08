"""User-timed 132-second chapter with independently replaceable sentence shots."""
import os, sys, json, math, hashlib
from pathlib import Path
import numpy as np
from manim import *

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists(): os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
config.frame_width,config.frame_height=16,9
config.pixel_width,config.pixel_height=(640,360) if os.getenv('QCS_PREVIEW')=='1' else (1920,1080)
config.frame_rate=30
config.tex_dir=ROOT/'media/algebraic_geometry_08/tex'
config.background_color='#0d1117'
INK,CYAN,GOLD,ORANGE,GREEN,DIM,MUTED='#d8dee9','#32bfee','#f4cc45','#ff9b42','#72d5a0','#303b49','#8994a5'
DATA=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
import manim.utils.tex_file_writing as tex_writer
_compile_tex=tex_writer.compile_tex
def compile_checked(tex_file,compiler,output_format):
    try:return _compile_tex(tex_file,compiler,output_format)
    except ValueError:
        produced=tex_file.with_suffix(output_format)
        log=tex_file.with_suffix('.log').read_text(encoding='utf-8',errors='replace')
        if produced.exists() and produced.stat().st_size>0 and 'Output written on' in log and not any(line.startswith('!') for line in log.splitlines()):return produced
        raise
tex_writer.compile_tex=compile_checked
def t(s,x=0,y=0,size=30,color=INK,width=14.4):return text(s,x,y,size,color,width)
def eq(s,x=0,y=0,size=38,color=INK):
    return MathTex(s,font_size=size,color=color).move_to([x,y,0])

from longforms.algebraic_geometry.chapter_08.math_utils import PRIMES,contains,closed

def numline(y=1.7):
    a=NumberLine(x_range=[0,5,1],length=10,include_numbers=True,font_size=25,color=MUTED).move_to([0,y,0])
    return a

def ideal(n=2):
    return VGroup(RoundedRectangle(width=8.2,height=3,corner_radius=.12,color=DIM,stroke_width=1.2).move_to([0,-.1,0]),eq(r'\mathbb R[x]',-3.3,1,27,MUTED),Ellipse(width=5.5,height=2.3,color=GREEN,stroke_width=1.7).move_to([0,-.1,0]),eq(f'I_{n}=(x-{n})',0,.6,36,GREEN),eq(f'x-{n}',0,-.1,33),eq(fr'(x-{n})(x+1),\quad(x-{n})^2',0,-.8,30))

def spectrum():
    pts={0:VGroup(Dot([0,1.25,0],radius=.09,color=ORANGE),eq('(0)',0,1.65,29,ORANGE))}
    for i,p in enumerate(PRIMES):
        x=-5+i*2;pts[p]=VGroup(Dot([x,-.35,0],radius=.085,color=CYAN),eq(f'({p})',x,-.85,29,CYAN))
    group=VGroup(Ellipse(width=12.7,height=3.6,color=DIM,stroke_width=1.1).move_to([0,.3,0]),*[pts[p] for p in [0]+PRIMES],eq(r'\cdots',6.1,-.35,32,MUTED),eq(r'\operatorname{Spec}(\mathbb Z)',y=-1.8,size=31))
    return group,pts

def marked(pts,selected,color=GREEN):
    return VGroup(*[SurroundingRectangle(pts[p],buff=.17,color=color,corner_radius=.1,stroke_width=1.8) for p in selected])

def algebra_geometry():
    box=VGroup(RoundedRectangle(width=4.8,height=3.3,corner_radius=.12,color=GOLD,stroke_width=1.5).move_to([-4.1,.4,0]),eq(r'\mathbb R[x,y]',-4.1,1.4,42,GOLD),eq('x^2+y^2-1',-4.1,.25,35),eq('y-x^2',-4.1,-.7,35))
    geo=VGroup(Line([2,.4,0],[6.3,.4,0],color=DIM),Line([4.1,-1.4,0],[4.1,2.2,0],color=DIM),Circle(radius=1.4,color=CYAN,stroke_width=3).move_to([4.1,.4,0]))
    return box,geo

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 8',y=4.12,size=16,color=MUTED).set_z_index(70),
                 t(self.info['title'],y=3.5,size=29).set_z_index(70))
        words=DATA['sentences'][self.shot]['text'].split();lines=[];line=''
        for w in words:
            if len(line)+len(w)+1>47:lines.append(line);line=w
            else:line=(line+' '+w).strip()
        lines.append(line)
        cap=t('\n'.join(lines),y=-3.65,size=26,width=14.4).set_z_index(60)
        assert cap.height<1.35 and cap.get_bottom()[1]>-4.4
        self.add(Rectangle(width=16,height=1.45,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-3.72,0]).set_z_index(50),cap)
        self.audit=[dict(sentence=self.shot+1,left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1]))]
    def to(self,absolute):
        frames=round((absolute-self.offset-self.time)*30)
        if frames<0:raise RuntimeError(f'Overrun {self.offset+self.time} > {absolute}')
        if frames:self.wait(frames/30,frozen_frame=False)
    def body(self):return [m for m in self.mobjects if m.z_index<40]
    def clear_body(self,duration=.4):self.play(*[FadeOut(m) for m in self.body()],run_time=duration)
    def play(self,*args,**kwargs):
        super().play(*args,**kwargs)
        for m in self.body():
            if not m.width or not m.height:continue
            assert m.get_left()[0]>-7.7 and m.get_right()[0]<7.7,(self.shot,'x',m)
            assert m.get_bottom()[1]>-2.92 and m.get_top()[1]<3.15,(self.shot,'y',m,m.get_bottom(),m.get_top())
    def construct(self):
        getattr(self,'s'+self.info['id'])();self.to(self.info['end'])
        out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
        (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
    def s01(self):
        a,g=algebra_geometry();self.add(a,g)
        self.play(Create(Arrow([-1.3,.4,0],[1.4,.4,0],buff=0,color=MUTED)),FadeIn(t('방정식에서 해집합으로',y=-2.35,size=29)),run_time=.8)
    def s02(self):
        a,g=algebra_geometry();self.add(a,g)
        self.play(Create(Arrow([1.4,.4,0],[-1.3,.4,0],buff=0,color=GREEN)),FadeIn(t('대수적 구조 자체에서 공간을 만든다',y=-2.35,size=30,color=GREEN)),run_time=.9)
    def s03(self):
        self.play(Write(eq(r'\mathbb R[x]',y=1.65,size=68,color=GOLD)),run_time=.7)
        self.play(Write(eq(r'a_0+a_1x+\cdots+a_nx^n',y=.2,size=48)),FadeIn(eq(r'a_i\in\mathbb R',y=-1.05,size=35,color=MUTED)),run_time=.7)
        self.play(FadeIn(t('한 변수 다항식의 덧셈과 곱셈',y=-2.4,size=29)),run_time=.5)
    def s04(self):
        a=numline(2.25);self.add(a)
        self.play(FadeIn(Dot(a.n2p(2),color=GOLD,radius=.09)),Write(eq('x=2',y=1.5,size=36,color=GOLD)),run_time=.7)
        self.play(FadeIn(ideal(2).shift(DOWN*.4)),run_time=.8)
        self.play(Write(eq(r'I_2=\{f\in\mathbb R[x]\mid f(2)=0\}',y=-2.4,size=35,color=GREEN)),run_time=.7)
    def s05(self):
        self.add(ideal(2),eq('f(2)=0',y=2.4,size=40,color=GOLD))
        self.play(Write(eq(r'f(x)=(x-2)q(x)',y=-2.1,size=43,color=GREEN)),run_time=.9)
        self.play(FadeIn(t('공통 인수 x−2의 모든 배수',y=-2.65,size=23,color=MUTED)),run_time=.4)
    def s06(self):
        a=numline(2.25);self.add(a,Dot(a.n2p(2),color=GOLD,radius=.09));dot=Dot(a.n2p(2),color=GREEN,radius=.1);self.add(dot)
        self.play(dot.animate.move_to(a.n2p(3)),run_time=.8)
        self.play(FadeIn(ideal(3).shift(DOWN*.35)),Write(eq(r'I_3=\{f\mid f(3)=0\}=(x-3)',y=-2.4,size=35,color=GREEN)),run_time=.8)
    def s07(self):
        self.add(ideal(2))
        self.play(Write(eq(r'f(x)=x-2,\quad g(x)=x+1',y=2.4,size=38)),run_time=.7)
        self.play(FadeIn(eq(r'f(2)=0,\quad g(2)=3',y=-2.25,size=39,color=GOLD)),run_time=.6)
    def s08(self):
        graphs=VGroup()
        for x,fn,label,color in [(-4.8,lambda u:u-2,'f(x)',CYAN),(0,lambda u:u+1,'g(x)',GOLD),(4.8,lambda u:(u-2)*(u+1),'f(x)g(x)',GREEN)]:
            a=Axes(x_range=[-.5,3,1],y_range=[-3,4,1],x_length=3.5,y_length=2.8,tips=False,axis_config={'include_ticks':False,'stroke_color':DIM}).move_to([x,.9,0])
            graphs.add(VGroup(a,a.plot(fn,x_range=[-.5,3],color=color,stroke_width=2.4),DashedLine(a.c2p(2,-3),a.c2p(2,4),color=MUTED),Dot(a.c2p(2,fn(2)),color=GREEN if fn(2)==0 else ORANGE,radius=.075),eq(label,x,-1,30,color)))
        self.play(FadeIn(graphs),run_time=.8)
        self.play(Write(eq('(fg)(2)=f(2)g(2)=0',y=-1.85,size=38,color=GREEN)),run_time=.7)
        self.play(FadeIn(eq(r'f(2)g(2)=0\Rightarrow f(2)=0\ \text{or}\ g(2)=0',y=-2.65,size=31)),run_time=.6)
    def s09(self):
        cases=[(-4.7,r'f\in\mathfrak p,\ g\notin\mathfrak p',r'fg\in\mathfrak p'),(0,r'f,g\in\mathfrak p',r'fg\in\mathfrak p'),(4.7,r'f,g\notin\mathfrak p',r'fg\notin\mathfrak p')]
        for x,condition,result in cases:
            self.play(FadeIn(VGroup(RoundedRectangle(width=4.2,height=2.6,corner_radius=.1,color=DIM,stroke_width=1.2).move_to([x,.8,0]),eq(condition,x,1.4,28),eq(result,x,.25,34,GREEN))),run_time=.5)
        self.play(Write(eq(r'fg\in\mathfrak p\Rightarrow f\in\mathfrak p\ \text{or}\ g\in\mathfrak p',y=-1.55,size=41,color=GREEN)),FadeIn(eq(r'\mathfrak p=(x-2)',y=-2.5,size=31,color=MUTED)),run_time=.7)
    def s10(self):
        self.add(eq(r'\mathfrak p\subsetneq R',y=2.3,size=40,color=MUTED))
        self.play(Write(eq(r'ab\in\mathfrak p\Rightarrow a\in\mathfrak p\ \text{or}\ b\in\mathfrak p',y=.8,size=47,color=GREEN)),run_time=.9)
        self.play(FadeIn(t('소 이데알',y=-.9,size=42)),FadeIn(t('Prime ideal',y=-1.8,size=27,color=MUTED)),FadeIn(t('R은 단위원을 갖는 가환환',y=-2.65,size=22,color=MUTED)),run_time=.6)
    def s11(self):
        for i in range(1,5):
            x=-5.4+(i-1)*3.6
            members=VGroup(Ellipse(width=2.8,height=1.8,color=GREEN,stroke_width=1.5).move_to([x,1.25,0]),eq(f'(x-{i})q(x)',x,1.25,28,GREEN))
            pt=VGroup(Dot([x,-.9,0],radius=.1,color=CYAN),eq(f'(x-{i})',x,-1.45,31,CYAN))
            self.play(FadeIn(members),Create(Arrow([x,.2,0],[x,-.6,0],buff=0,color=MUTED)),TransformFromCopy(members,pt),run_time=.6)
        self.play(FadeIn(t('다항식환 스펙트럼의 일부 점들',y=-2.6,size=25,color=MUTED)),run_time=.5)
    def s12(self):
        self.play(Write(eq(r'\operatorname{Spec}(R)=\{\mathfrak p\subsetneq R\mid\mathfrak p\text{ is prime}\}',y=1.35,size=43,color=CYAN)),run_time=.8)
        self.play(FadeIn(t('환의 스펙트럼',y=-.2,size=40)),FadeIn(t('소 이데알을 점으로 보는 공간',y=-1.3,size=29)),FadeIn(t('단위원을 갖는 가환환 R',y=-2.5,size=23,color=MUTED)),run_time=.6)
    def s13(self):
        self.add(eq(r'\mathbb R[x]',-4.1,1.3,62,GOLD))
        self.play(Create(Arrow([-1.6,1.3,0],[1.6,1.3,0],buff=0,color=MUTED)),Write(eq(r'\mathbb Z',4.1,1.3,68,CYAN)),run_time=.8)
        self.play(Write(eq(r'R\longmapsto\operatorname{Spec}(R)',y=-.7,size=49,color=GREEN)),FadeIn(t('정수의 덧셈과 곱셈에서도 공간을 구성한다',y=-2.3,size=28)),run_time=.7)
    def s14(self):
        for i,p in enumerate([2,3,5]):
            y=2.1-i*1.45
            self.play(Write(eq(fr'({p})={p}\mathbb Z',-4.7,y,37,CYAN)),Write(eq(fr'\ldots,-{2*p},-{p},0,{p},{2*p},\ldots',1.8,y,35)),run_time=.7)
        self.play(Write(eq(r'p\mid ab\Rightarrow p\mid a\ \text{or}\ p\mid b',y=-2.55,size=37,color=GREEN)),run_time=.7)
    def s15(self):
        g,pts=spectrum();self.play(FadeIn(g),run_time=.8)
        self.play(FadeIn(eq(r'\operatorname{Spec}(\mathbb Z)=\{(0),(2),(3),(5),(7),\ldots\}',y=2.7,size=35,color=CYAN)),FadeIn(t('(0)도 소 이데알: 정수환은 정역이다',y=-2.6,size=24,color=MUTED)),run_time=.7)
    def s16(self):
        g,pts=spectrum();self.add(g)
        self.play(FadeIn(t('어떤 점들의 집합을 닫힌 집합으로 정할까?',y=2.7,size=31,color=GOLD)),run_time=.7)
        self.play(FadeIn(t('그림의 거리나 경계 모양이 아니라 대수적 조건으로 결정한다',y=-2.6,size=24,color=MUTED)),run_time=.7)
    def s17(self):
        g,pts=spectrum();self.add(g)
        self.play(Write(eq('6',y=2.7,size=55,color=GOLD)),run_time=.7)
        self.play(FadeIn(t('이 원소를 포함하는 소 이데알을 찾는다',y=-2.6,size=28)),run_time=.5)
    def s18(self):
        g,pts=spectrum();g.remove(g[-1]);self.add(g,eq('6',y=2.7,size=49,color=GOLD))
        self.play(Create(DashedLine([0,2.3,0],pts[2][0].get_center(),color=GREEN)),Create(DashedLine([0,2.3,0],pts[3][0].get_center(),color=GREEN)),Create(marked(pts,[2,3])),run_time=1)
        self.play(Write(eq(r'6\in(2),\quad6\in(3)',y=-1.9,size=37,color=GREEN)),run_time=.7)
        self.play(Write(eq(r'V(6)=\{(2),(3)\}',y=-2.65,size=39,color=GREEN)),run_time=.7)
    def s19(self):
        self.add(eq(r'V(I)=\{\mathfrak p\in\operatorname{Spec}(R)\mid I\subseteq\mathfrak p\}',y=2.35,size=38,color=GREEN))
        self.play(Write(eq(r'V(6)=\{(2),(3)\}',y=1.15,size=38)),Write(eq(r'V(10)=\{(2),(5)\}',y=.15,size=38)),run_time=.9)
        self.play(Write(eq(r'V(6)\cap V(10)=V(2)',y=-1,size=36,color=CYAN)),Write(eq(r'V(6)\cup V(10)=V(30)',y=-1.85,size=36,color=GOLD)),run_time=.8)
        self.play(FadeIn(t('자리스키 위상: V(I)들을 닫힌 집합으로 정의',y=-2.65,size=26,color=GREEN)),run_time=.6)
    def s20(self):
        g,pts=spectrum();g.scale(.55).shift(LEFT*3.7+DOWN*.3);self.add(g)
        selected=[p for p in [0]+PRIMES if not contains(6,p)]
        self.play(*[pts[p][0].animate.set_color(GREEN) for p in selected],*[pts[p].animate.set_opacity(.25) for p in [2,3]],run_time=.6)
        self.play(Write(eq(r'D(6)=\operatorname{Spec}(\mathbb Z)\setminus V(6)',y=2.7,size=34,color=GREEN)),Write(eq(r'\mathcal O_X(D(6))=\mathbb Z[1/6]',3.8,.85,34,GREEN)),run_time=.7);self.to(107)
        self.play(FadeIn(t('6의 역원을 사용할 수 있는 환',3.8,-.4,26)),FadeIn(t('열린 집합마다 대수 정보를 호환되게 부여',y=-2.5,size=25,color=MUTED)),run_time=.6);self.to(110)
        self.clear_body(.3)
        self.play(FadeIn(eq(r'(\operatorname{Spec}(R),\mathcal O_{\operatorname{Spec}(R)})',y=.9,size=47,color=GREEN)),FadeIn(t('아핀 스킴',y=-.7,size=42)),FadeIn(t('공간의 위상 + 국소화로 정의한 구조층',y=-2.2,size=27,color=MUTED)),run_time=.5)
    def s21(self):
        a=Ellipse(width=7,height=3.2,color=CYAN,stroke_width=2).move_to([-2.2,.6,0]);b=Ellipse(width=7,height=3.2,color=GOLD,stroke_width=2).move_to([2.2,.6,0])
        self.play(Create(a),Create(b),FadeIn(eq(r'U_0=\operatorname{Spec}(A)',-3.6,.6,33,CYAN)),FadeIn(eq(r'U_1=\operatorname{Spec}(B)',3.6,.6,33,GOLD)),run_time=.8)
        overlap=Intersection(a,b,color=GREEN,fill_opacity=.16,stroke_width=1)
        self.play(FadeIn(overlap),FadeIn(t('열린 부분에서\n구조가 호환',y=.6,size=23,color=GREEN)),run_time=.7)
        self.play(Write(eq(r'X=U_0\cup U_1',y=-1.8,size=40,color=GREEN)),FadeIn(t('스킴: 국소적으로 아핀 스킴인 공간',y=-2.65,size=27)),run_time=.7)
    def s22(self):
        line=NumberLine(x_range=[0,13,1],length=12,include_numbers=True,font_size=22,color=MUTED).move_to([0,1.9,0]);self.add(line,t('수직선 위에서 수를 연구',y=2.7,size=29))
        self.play(*[FadeIn(Dot(line.n2p(p),radius=.08,color=GOLD)) for p in PRIMES],run_time=.7)
        g,pts=spectrum();g.remove(g[-1]);g.scale(.72).shift(DOWN*1.1)
        self.play(FadeIn(g),Create(Arrow([0,1.2,0],[0,.6,0],buff=0,color=GREEN)),run_time=.8)
        self.play(FadeIn(t('정수환의 대수적 구조에서 공간을 구성',y=-2.65,size=29,color=GREEN)),run_time=.7)
    def s23(self):
        self.play(FadeIn(t('기하학',-4.3,2.2,37,CYAN)),FadeIn(t('정수론',4.3,2.2,37,GOLD)),run_time=.6)
        self.play(Write(eq(r'\operatorname{Spec}(\mathbb R[x])',-4.3,.9,39,CYAN)),Write(eq(r'\operatorname{Spec}(\mathbb Z)',4.3,.9,39,GOLD)),run_time=.7)
        self.play(Create(Line([-4.3,.2,0],[0,-1.1,0],color=CYAN)),Create(Line([4.3,.2,0],[0,-1.1,0],color=GOLD)),FadeIn(t('대수기하학',y=-1.6,size=42,color=GREEN)),FadeIn(t('대수적 구조로 정의하는 공간의 언어',y=-2.65,size=28)),run_time=.7)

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
