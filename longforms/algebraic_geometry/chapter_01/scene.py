"""User-timed 93-second chapter, fifteen independently replaceable shots."""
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
def plane(x=0,y=.15,scale=1):
    a=NumberPlane(x_range=[-3,3,1],y_range=[-2.4,2.4,1],x_length=6*scale,y_length=4.8*scale,
        background_line_style={'stroke_color':DIM,'stroke_opacity':.38,'stroke_width':1},
        axis_config={'stroke_color':MUTED,'stroke_opacity':.65,'stroke_width':1.3,'include_ticks':False})
    return a.move_to([x,y,0])
def initial(x=0,scale=1):
    a=plane(x,scale=scale)
    return VGroup(a,a.plot(lambda x:x,x_range=[-2.3,2.3],color=GOLD,stroke_width=3),
                  ParametricFunction(lambda u:a.c2p(2*np.cos(u),2*np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3))

def cubic(x):return 2*x**3-3*x**2+x+1

def cubic_plot(x=0,y=.25,width=7.5,height=4.1):
    a=Axes(x_range=[-.75,2.2,.5],y_range=[-3,9,2],x_length=width,y_length=height,tips=False,
           axis_config={'stroke_color':MUTED,'stroke_width':1.2,'include_ticks':False}).move_to([x,y,0])
    c=a.plot(cubic,x_range=[-.6,2.08,.015],color=CYAN,stroke_width=3)
    return a,c

def coeffs(x=0,y=0):
    g=VGroup()
    for i,(n,power) in enumerate([(2,3),(-3,2),(1,1),(1,0)]):
        xx=x+(i-1.5)*1.28
        g.add(VGroup(RoundedRectangle(width=1.1,height=.85,corner_radius=.08,color=GOLD,stroke_width=1.4).move_to([xx,y,0]),
                     eq(str(n),xx,y,33,GOLD),eq(f'x^{power}',xx,y-.8,25,MUTED)))
    return g

def sine_axes():
    a=NumberPlane(x_range=[-3.2,3.2,1],y_range=[-3.2,3.2,1],x_length=10,y_length=4.2,
        background_line_style={'stroke_color':DIM,'stroke_opacity':.4,'stroke_width':1},
        axis_config={'stroke_color':MUTED,'stroke_width':1.2,'include_ticks':False}).move_to([0,.2,0])
    return a

def tay(x,n):return sum((-1)**j*x**(2*j+1)/math.factorial(2*j+1) for j in range((n+1)//2))

def tay_eq(n):
    return {1:r'P_1(x)=x',3:r'P_3(x)=x-\frac{x^3}{3!}',5:r'P_5(x)=x-\frac{x^3}{3!}+\frac{x^5}{5!}',7:r'P_7(x)=x-\frac{x^3}{3!}+\frac{x^5}{5!}-\frac{x^7}{7!}'}[n]

def sine_state(n=None):
    a=sine_axes();c=a.plot(np.sin,x_range=[-3,3,.025],color=CYAN,stroke_width=3)
    label=eq(r'\sin x',-5.7,2.7,30,CYAN)
    g=VGroup(a,c,label)
    if n:
        poly=DashedVMobject(a.plot(lambda x:tay(x,n),x_range=[-3,3,.025],color=GOLD,stroke_width=3),num_dashes=80)
        g.add(poly,eq(tay_eq(n),y=-2.45,size=32,color=GOLD))
    return g

def error_area(a,n):
    g=VGroup()
    for lo,hi in [(-3,0),(0,3)]:
        xx=np.linspace(lo,hi,101)
        pts=[a.c2p(x,np.sin(x)) for x in xx]+[a.c2p(x,tay(x,n)) for x in xx[::-1]]
        g.add(Polygon(*pts,stroke_width=0,fill_color=ORANGE,fill_opacity=.24))
    return g

def continuous(x):return abs(x)+.15*x

def bernstein(x,n):
    u=(x+1)/2
    return sum(continuous(2*k/n-1)*math.comb(n,k)*u**k*(1-u)**(n-k) for k in range(n+1))

def approximation_axes():
    return NumberPlane(x_range=[-1.15,1.15,.5],y_range=[-.5,1.65,.5],x_length=10.5,y_length=3.5,
        background_line_style={'stroke_color':DIM,'stroke_opacity':.35,'stroke_width':1},
        axis_config={'stroke_color':MUTED,'stroke_width':1.2,'include_ticks':False}).move_to([0,.2,0])

def band(a,eps):
    xs=np.linspace(-1,1,101)
    p=[a.c2p(x,continuous(x)+eps) for x in xs]+[a.c2p(x,continuous(x)-eps) for x in xs[::-1]]
    return VGroup(Polygon(*p,stroke_width=0,fill_color=CYAN,fill_opacity=.10),
        *[DashedVMobject(a.plot(lambda x:continuous(x)+sign*eps,x_range=[-1,1,.02],color=CYAN,stroke_width=1.2),num_dashes=60) for sign in [-1,1]])

def operations_state(results=False):
    g=VGroup(eq('f(x)=x^2+1',-3.6,2.5,34,CYAN),eq('g(x)=x-1',3.6,2.5,34,GOLD))
    for x,func,color in [(-3.6,lambda z:z*z+1,CYAN),(3.6,lambda z:z-1,GOLD)]:
        a=Axes(x_range=[-1.6,1.6,1],y_range=[-2.8,3.5,1],x_length=5,y_length=2.8,tips=False,
               axis_config={'include_ticks':False,'stroke_color':MUTED,'stroke_width':1}).move_to([x,.5,0])
        g.add(a,a.plot(func,x_range=[-1.45,1.45,.03],color=color,stroke_width=3))
    if results:
        g.add(eq('f+g=x^2+x',-3.6,-1.65,32,GREEN),eq('fg=x^3-x^2+x-1',3.6,-1.65,32,GREEN))
    return g

def ring_state():
    g=VGroup(Ellipse(width=12.8,height=4.5,color=GREEN,stroke_width=1.8).move_to([0,.15,0]),
             eq(r'\mathbb R[x]',y=1.95,color=GREEN),eq('f',-2,1,38,CYAN),eq('g',2,1,38,GOLD),
             eq('f+g',-2,-.8,38,GREEN),eq('fg',2,-.8,38,GREEN))
    for xx,yy,lab in [(-4.7,.8,'1'),(4.8,.8,'-x'),(-4.5,-.7,'x^2'),(4.7,-.7,'x^4+2'),(0,-1.65,r'\cdots')]:g.add(eq(lab,xx,yy,26,MUTED))
    return g

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 1',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        left=plane(-3.8,.35,.85);right=plane(3.8,.35,.85)
        line=left.plot(lambda x:.7*x+.3,x_range=[-2.6,2.6],color=GOLD,stroke_width=3)
        circle=ParametricFunction(lambda u:right.c2p(2*np.cos(u),2*np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
        self.add(left,right,line,circle)
        self.play(Write(eq('y=mx+b',-3.8,-2.2,36,GOLD)),run_time=1)
        tri=VGroup(DashedLine(left.c2p(0,.3),left.c2p(1.5,.3),color=GOLD),DashedLine(left.c2p(1.5,.3),left.c2p(1.5,1.35),color=GOLD),Dot(left.c2p(0,.3),color=GOLD,radius=.06))
        self.play(Create(tri),FadeIn(eq('m=\\Delta y/\\Delta x',-3.8,2.75,27,GOLD)),run_time=1)
        self.to(5)
        radius=DashedLine(right.c2p(0,0),right.c2p(1.6,1.2),color=CYAN)
        self.play(Create(radius),Write(eq('x^2+y^2=r^2',3.8,-2.2,36,CYAN)),run_time=1)
        self.play(FadeIn(eq('r',4.5,1.1,26,CYAN)),FadeIn(t('1차',-3.8,-2.75,21,MUTED)),FadeIn(t('2차',3.8,-2.75,21,MUTED)),run_time=.5)
    def s02(self):
        l=eq('y=mx+b',-3.8,1.5,43,GOLD);r=eq('x^2+y^2=r^2',3.8,1.5,43,CYAN)
        self.add(l,r)
        self.play(TransformMatchingTex(l,eq('y-mx-b=0',-3.8,1.5,43,GOLD)),TransformMatchingTex(r,eq('x^2+y^2-r^2=0',3.8,1.5,43,CYAN)),run_time=1.2)
        self.play(Write(eq('f(x,y)=0',y=-.4,size=48)),run_time=1)
    def s03(self):
        l=eq('y-mx-b=0',-3.8,1.8,40,GOLD);r=eq('x^2+y^2-r^2=0',3.8,1.8,40,CYAN)
        self.add(l,r)
        term=MathTex(r'a_{ij}',r'x^iy^j',font_size=58).move_to([0,.4,0])
        term[0].set_color(GOLD);term[1].set_color(CYAN)
        self.play(Write(term),run_time=1)
        self.play(FadeIn(t('계수 × 변수의 거듭제곱',y=-.65,size=27)),Write(eq(r'i,j=0,1,2,\ldots',y=-1.45,size=34,color=CYAN)),run_time=1)
        self.play(Write(eq(r'f(x,y)=\sum_{\text{finite }(i,j)}a_{ij}x^iy^j',y=-2.3,size=34)),run_time=1)
    def s04(self):
        self.add(eq(r'f(x,y)=\sum_{\text{finite }(i,j)}a_{ij}x^iy^j',y=.8,size=46))
        self.play(FadeIn(t('다항식',y=-.5,size=46)),FadeIn(t('Polynomial',y=-1.25,size=27,color=MUTED)),run_time=.6)
    def s05(self):
        a,c=cubic_plot(-2.8,width=7.5)
        self.add(a);self.play(Write(eq('f(x)=2x^3-3x^2+x+1',y=2.65,size=42)),Create(c),run_time=2)
        self.play(FadeIn(coeffs(4.1,.4).scale(.75,about_point=[4.1,.4,0])),FadeIn(t('계수',4.1,-1.15,24,GOLD)),run_time=1)
    def s06(self):
        e=eq('f(x)=2x^3-3x^2+x+1',y=2.5,size=42);self.add(e)
        co=coeffs(y=.8)
        self.play(LaggedStart(*[FadeIn(m,shift=DOWN*.2) for m in co],lag_ratio=.15),run_time=1.5)
        self.to(33)
        self.play(co.animate.scale(.65).move_to([0,1.5,0]),Transform(e,eq('f(x)=((2x-3)x+1)x+1',y=2.65,size=35)),run_time=.5)
        xs=[-5.1,-1.7,1.7,5.1];vals=[2,1,3,7]
        boxes=VGroup(*[VGroup(RoundedRectangle(width=1.5,height=1,corner_radius=.09,color=GREEN if i==3 else GOLD).move_to([x,-.6,0]),eq(str(v),x,-.6,42,GREEN if i==3 else GOLD)) for i,(x,v) in enumerate(zip(xs,vals))])
        self.play(FadeIn(boxes[0]),FadeIn(eq('x=2',y=.65,size=28)),run_time=.4)
        for i,lab in enumerate([r'\times2-3',r'\times2+1',r'\times2+1']):
            self.play(GrowArrow(Arrow([xs[i]+.8,-.6,0],[xs[i+1]-.8,-.6,0],buff=0,color=MUTED)),FadeIn(eq(lab,(xs[i]+xs[i+1])/2,.05,25)),FadeIn(boxes[i+1]),run_time=.5)
        self.play(Write(eq('f(2)=7',y=-2,size=38,color=GREEN)),run_time=.4)
    def s07(self):
        co=coeffs(-3.8,.3).scale(.8,about_point=[-3.8,.3,0]);a,c=cubic_plot(3.5,width=5.7,height=4)
        self.add(co,a,c,eq('f(x)=2x^3-3x^2+x+1',y=2.65,size=38))
        self.play(GrowArrow(Arrow([-1,.3,0],[.3,.3,0],color=MUTED,buff=0)),FadeIn(t('유한한 계수',-3.8,-1.5,26,GOLD)),FadeIn(t('연속적인 함수',3.5,-2.25,26,CYAN)),run_time=1)
        dot=Dot(a.c2p(2,7),color=GREEN,radius=.07)
        self.play(FadeIn(dot),FadeIn(eq('(2,7)',5,1.55,25,GREEN)),run_time=.5)
    def s08(self):
        g=sine_state();self.add(g[0]);self.play(Create(g[1]),FadeIn(g[2]),run_time=1.2)
        self.play(FadeIn(t('다항식으로 근사할 수 있을까?',3.2,2.7,25,GOLD)),run_time=.5)
    def s09(self):
        g=sine_state(1);self.add(*g[:3]);poly=g[3];label=g[4]
        self.play(Create(poly),Write(label),run_time=1.1);self.to(49.5)
        for n,end in [(3,51.5),(5,53.2),(7,55)]:
            new=sine_state(n)
            self.play(Transform(poly,new[3]),Transform(label,new[4]),run_time=1)
            self.to(end)
    def s10(self):
        g=sine_state(7);a=g[0];self.add(*g[:3]);poly=g[3];label=g[4]
        first=sine_state(1)
        self.add(first[3],first[4]);area=error_area(a,1)
        self.play(FadeIn(area),run_time=.5)
        self.play(Transform(first[3],poly),Transform(first[4],label),Transform(area,error_area(a,7)),run_time=2.2)
        self.play(FadeIn(t('같은 구간 · 같은 배율',4.6,2.7,22,MUTED)),run_time=.5)
    def s11(self):
        a=approximation_axes();f=a.plot(continuous,x_range=[-1,1,.012],color=CYAN,stroke_width=3)
        self.add(a);self.play(Create(f),Write(eq(r'f(x)=|x|+0.15x',y=2.65,size=34,color=CYAN)),run_time=1)
        limits=VGroup(*[DashedLine(a.c2p(x,-.4),a.c2p(x,1.6),color=MUTED) for x in [-1,1]])
        self.play(Create(limits),FadeIn(eq('a=-1',-4.5,-1.95,24)),FadeIn(eq('b=1',4.5,-1.95,24)),run_time=.5)
        self.to(63)
        b=band(a,.4);poly=a.plot(lambda x:bernstein(x,8),x_range=[-1,1,.016],color=GOLD,stroke_width=3)
        ep=eq(r'\varepsilon=0.4',4.9,2.65,28,GOLD)
        self.play(FadeIn(b),Create(poly),FadeIn(ep),run_time=.8)
        self.play(Transform(b,band(a,.2)),Transform(poly,a.plot(lambda x:bernstein(x,32),x_range=[-1,1,.016],color=GOLD,stroke_width=3)),Transform(ep,eq(r'\varepsilon=0.2',4.9,2.65,28,GOLD)),run_time=1.2)
        self.to(67)
        self.play(Write(eq(r'\forall\varepsilon>0\ \exists P\in\mathbb R[x]:\quad\max_{x\in[a,b]}|f(x)-P(x)|<\varepsilon',y=-2.55,size=29)),run_time=.8)
    def s12(self):
        g=operations_state();self.play(FadeIn(g),run_time=1)
        self.play(FadeIn(t('표현에서 연산으로',y=-2.2,size=28)),run_time=.6)
    def s13(self):
        g=operations_state();self.add(g)
        plus=eq('(x^2+1)+(x-1)',-3.6,-1.2,30)
        times=eq('(x^2+1)(x-1)',3.6,-1.2,30)
        self.play(Write(plus),Write(times),run_time=.8)
        self.play(Transform(plus,eq('f+g=x^2+x',-3.6,-1.65,34,GREEN)),Transform(times,eq('fg=x^3-x^2+x-1',3.6,-1.65,34,GREEN)),run_time=1)
        self.play(FadeIn(t('두 연산의 결과도 다항식',y=-2.5,size=25,color=GREEN)),run_time=.5)
    def s14(self):
        g=ring_state();self.play(Create(g[0]),FadeIn(VGroup(*g[1:])),run_time=1)
        self.play(GrowArrow(Arrow([-2,.6,0],[-2,-.3,0],buff=0,color=MUTED)),GrowArrow(Arrow([2,.6,0],[2,-.3,0],buff=0,color=MUTED)),run_time=.6)
        self.play(Create(Line([-2,.6,0],[2,-.3,0],color=MUTED,stroke_width=1)),Create(Line([2,.6,0],[-2,-.3,0],color=MUTED,stroke_width=1)),FadeIn(eq(r'f,g\in\mathbb R[x]\ \Longrightarrow\ f+g,fg\in\mathbb R[x]',y=-2.5,size=30,color=GREEN)),run_time=.7)
        self.play(FadeIn(t('실수의 덧셈·곱셈 법칙을 따르는 다항식환',y=2.9,size=21,color=MUTED)),run_time=.6)
    def s15(self):
        ring=eq(r'\mathbb R[x]',y=2.6,size=38,color=GREEN);self.add(ring)
        self.play(Transform(ring,eq(r'\mathbb R[x,y]',y=2.6,size=38,color=GREEN)),run_time=.6)
        a=plane(-3.6,.1,.85)
        c=ParametricFunction(lambda u:a.c2p(np.cos(u),np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
        line=a.plot(lambda x:x,x_range=[-1.65,1.65],color=GOLD,stroke_width=3)
        f=eq('f=x^2+y^2-1',3.4,1.4,34,CYAN);g=eq('g=y-x',3.4,.5,34,GOLD)
        self.play(FadeIn(a),Create(c),Create(line),Write(f),Write(g),run_time=1)
        self.play(FadeIn(eq(r'V(f),V(g)',-3.6,-2.45,30)),FadeIn(eq(r'f+g,\quad fg',3.4,-1.5,34,GREEN)),FadeIn(t('연산으로 관계를 연구한다',3.4,-2.3,23,MUTED)),run_time=.6)
        self.to(91)
        keep=[a,c]
        self.play(*[FadeOut(m) for m in self.body() if m not in keep],run_time=.4)
        self.play(a.animate.shift(RIGHT*3.6),c.animate.shift(RIGHT*3.6),FadeIn(eq('x^2+y^2-1=0',y=2.6,size=40,color=CYAN)),run_time=.7)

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
