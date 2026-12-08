"""User-timed 100-second chapter, independently replaceable sentence shots."""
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
config.tex_dir=ROOT/'media/algebraic_geometry_04/tex'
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

ROOT_X=np.sqrt((np.sqrt(5)-1)/2)
ROOT_Y=(np.sqrt(5)-1)/2

def example(x=-3.6,y=.15,unit=1.4,dim=False):
    a=NumberPlane(x_range=[-1.6,1.6,.5],y_range=[-1.6,1.6,.5],x_length=3.2*unit,y_length=3.2*unit,
        background_line_style={'stroke_color':DIM,'stroke_opacity':.35,'stroke_width':1},
        axis_config={'stroke_color':MUTED,'include_ticks':False,'stroke_width':1}).move_to([x,y,0])
    c=ParametricFunction(lambda u:a.c2p(np.cos(u),np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
    p=a.plot(lambda x:x*x,x_range=[-1.23,1.23,.015],color=GOLD,stroke_width=3)
    pts=VGroup(*[Dot(a.c2p(xx,ROOT_Y),color=ORANGE,radius=.075) for xx in [-ROOT_X,ROOT_X]])
    if dim:c.set_stroke(opacity=.35);p.set_stroke(opacity=.35)
    return a,c,p,pts

def originals(x=3.4):return VGroup(eq('f=x^2+y^2-1',x,1.5,36,CYAN),eq('g=y-x^2',x,.45,36,GOLD))

def generator_panels():
    g=VGroup(Ellipse(width=14.8,height=5,color=GREEN,stroke_width=1.5).move_to([0,.45,0]))
    for xx,new in [(-3.6,False),(3.6,True)]:
        g.add(RoundedRectangle(width=5.4,height=2.6,corner_radius=.1,color=MUTED,stroke_width=1).move_to([xx,.4,0]),
              t('새로운 생성원' if new else '기존 생성원',xx,2.05,26),
              eq('h=x^4+x^2-1' if new else 'f=x^2+y^2-1',xx,1,33,GREEN if new else CYAN),eq('g=y-x^2',xx,-.2,33,GOLD))
    g.add(eq(r'\longleftrightarrow',y=.5,size=54,color=MUTED),eq('(f,g)=(h,g)',y=-1.65,size=41,color=GREEN))
    return g

def projections(a,base=-1.9):
    g=VGroup(Line(a.c2p(-1.4,0)*np.array([1,0,0])+np.array([0,base,0]),a.c2p(1.4,0)*np.array([1,0,0])+np.array([0,base,0]),color=MUTED,stroke_width=1.5))
    for xx in [-ROOT_X,ROOT_X]:
        source=a.c2p(xx,ROOT_Y);target=np.array([source[0],base,0])
        g.add(DashedLine(source,target,color=ORANGE,stroke_width=1.2),Dot(target,color=GREEN,radius=.06),eq(f'{xx:+.3f}',target[0],base-.4,26,GREEN))
    return g

def gaussian(x=-3.6,after=False):
    a=NumberPlane(x_range=[-1,4,1],y_range=[-1,4,1],x_length=4.5,y_length=4.5,
        background_line_style={'stroke_color':DIM,'stroke_opacity':.25,'stroke_width':1},
        axis_config={'stroke_color':MUTED,'include_ticks':False,'stroke_width':1}).move_to([x,.2,0])
    l=a.plot(lambda u:3-u,x_range=[-.5,3.5],color=CYAN,stroke_width=3)
    other=Line(a.c2p(2,-.8),a.c2p(2,3.5),color=GREEN,stroke_width=3) if after else a.plot(lambda u:5-2*u,x_range=[.6,2.8],color=GOLD,stroke_width=3)
    return a,l,other,Dot(a.c2p(2,1),color=ORANGE,radius=.08)

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 4',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        a,c,p,pts=example();self.add(a,c,p,pts,eq('x^2+y^2-1=0',3.4,1.1,36,CYAN),eq('y-x^2=0',3.4,-.1,36,GOLD))
        self.play(FadeIn(t('교점을 계산한다',3.4,-1.7,29,ORANGE)),run_time=.7)
    def s02(self):
        a,c,p,pts=example();self.add(a,c,p,pts)
        self.play(Write(eq('x^2+y^2=1',3.4,1.2,41,CYAN)),run_time=.8);self.to(9)
        self.play(Write(eq('y=x^2',3.4,-.1,41,GOLD)),run_time=.8)
        self.play(FadeIn(t('두 조건을 동시에 만족하는 점',3.4,-1.6,25)),run_time=.5)
    def s03(self):
        a,c,p,pts=example();self.add(a,c,p,pts)
        f=eq('x^2+y^2=1',3.4,1.4,42,CYAN);g=eq('y=x^2',3.4,.1,42,GOLD);self.add(f,g)
        self.play(Circumscribe(g,color=GOLD,fade_out=True),run_time=.8)
        self.play(TransformMatchingTex(f,eq('x^2+(x^2)^2=1',3.4,1.4,39)),run_time=1.3)
        self.play(FadeIn(eq(r'y\longmapsto x^2',3.4,-1.3,34,GOLD)),run_time=.6)
    def s04(self):
        a,c,p,pts=example();self.add(a,c,p,pts)
        e=eq('x^2+(x^2)^2=1',3.4,1.4,39);self.add(e,eq('y=x^2',3.4,-.1,35,GOLD))
        mid=eq('x^2+x^4=1',3.4,1.4,39);final=eq('x^4+x^2-1=0',3.4,1.4,39,GREEN)
        self.play(TransformMatchingTex(e,mid),run_time=1)
        self.play(TransformMatchingTex(mid,final),run_time=1)
        self.play(FadeIn(t('y를 소거한 일변수 방정식',3.4,-1.5,25)),run_time=.4)
    def s05(self):
        a,c,p,pts=example(y=.5,unit=1.25);self.add(a,c,p,pts)
        self.play(Write(eq('x^4+x^2-1=0',3.4,1.5,39,GREEN)),FadeIn(t('먼저 x부터 계산',3.4,.5,27)),run_time=.8)
        self.play(Create(projections(a)),run_time=1)
        self.play(FadeIn(eq(r'x=\pm\sqrt{(\sqrt5-1)/2}',3.4,-.7,31,GREEN)),FadeIn(eq(r'(x,y)\longmapsto x',3.4,-1.9,34)),run_time=1)
    def s06(self):
        a,c,p,pts=example(y=.5,unit=1.25);self.add(a,c,p,pts,projections(a))
        self.play(FadeIn(t('소거법',3.4,1.7,36)),FadeIn(t('Elimination',3.4,1.05,23,MUTED)),run_time=.6)
        self.play(Write(eq('x^4+x^2-1=0',3.4,.05,36,GREEN)),Write(eq('y=x^2',3.4,-1.1,39,GOLD)),FadeIn(t('x를 구한 뒤 y를 복원',3.4,-2.1,25)),run_time=1)
    def s07(self):
        self.add(Ellipse(width=12,height=4.8,color=GREEN,stroke_width=1.5).move_to([0,.1,0]),eq('I=(f,g)',y=1.9,size=39,color=GREEN))
        self.play(Write(eq('f=x^2+y^2-1',-3.4,.7,39,CYAN)),Write(eq('g=y-x^2',3.4,.7,39,GOLD)),run_time=1)
        self.play(Write(eq(r'af+bg,\quad a,b\in\mathbb R[x,y]',y=-1.1,size=36)),run_time=.8)
    def s08(self):
        e=eq('h=f-(y+x^2)g',y=2.5,size=42,color=GREEN);self.add(e)
        self.play(Write(eq('h=(x^2+y^2-1)-(y+x^2)(y-x^2)',y=1.1,size=37)),run_time=1)
        line=eq('h=(x^2+y^2-1)-(y^2-x^4)',y=-.1,size=40);self.play(Write(line),run_time=.8)
        self.play(Transform(line,eq('h=x^2+y^2-1-y^2+x^4',y=-.1,size=40)),run_time=.7)
        self.play(Write(eq('h=x^4+x^2-1',y=-1.7,size=45,color=GREEN)),run_time=.9)
        self.play(FadeIn(t('y² 항이 서로 상쇄된다',y=-2.55,size=26)),run_time=.4)
    def s09(self):
        self.add(eq('h=f-(y+x^2)g',y=2.4,size=39,color=GREEN))
        self.play(Write(eq('f=h+(y+x^2)g',y=1.1,size=44)),run_time=.7)
        e=eq('f=(x^4+x^2-1)+(y^2-x^4)',y=-.2,size=39);self.play(Write(e),run_time=.7)
        self.play(Transform(e,eq('f=x^2+y^2-1',y=-.2,size=44,color=CYAN)),run_time=1)
        self.play(FadeIn(t('원래의 다항식을 다시 생성한다',y=-1.9,size=28)),run_time=.5)
    def s10(self):
        g=generator_panels();self.play(FadeIn(g),run_time=1)
        self.play(FadeIn(eq('V(f,g)=V(h,g)',y=-2.6,size=36,color=GREEN)),run_time=.6)
    def s11(self):
        a,l,b,point=gaussian();self.add(a,l,b,point)
        system=eq(r'\begin{cases}x+y=3\\2x+y=5\end{cases}',3.4,.8,43);self.add(system)
        self.to(65)
        self.play(ReplacementTransform(b,gaussian(after=True)[2]),Transform(system,eq(r'\begin{cases}x+y=3\\x=2\end{cases}',3.4,.8,43)),FadeIn(eq('(2,1)',-2.6,-.7,28,ORANGE)),run_time=.8)
        self.play(FadeIn(eq(r'R_2\leftarrow R_2-R_1',y=-2.6,size=34,color=GREEN)),run_time=.5)
    def s12(self):
        self.add(t('가우스 소거법',-3.8,2.5,29),t('다항식의 소거',3.8,2.5,29))
        self.add(eq(r'\left[\begin{array}{cc|c}1&1&3\\2&1&5\end{array}\right]',-3.8,1.1,40))
        self.play(FadeIn(eq(r'\left[\begin{array}{cc|c}1&1&3\\1&0&2\end{array}\right]',-3.8,-.9,40,GREEN)),Write(eq(r'f\longmapsto f-(y+x^2)g',3.8,.4,35,GREEN)),run_time=1)
        self.play(FadeIn(t('항을 상쇄하고 공통해를 유지한다',y=-2.55,size=27)),run_time=.5)
    def s13(self):
        system=eq(r'\begin{cases}x^2y+z^2-1=0\\xy^2+xz-2=0\\xyz+y^3-z=0\end{cases}',y=.8,size=43);self.add(system)
        self.play(FadeIn(eq(r'x^2y,\quad xy^2,\quad xyz,\quad y^3',y=-1.3,size=36,color=GOLD)),run_time=.8)
        self.play(FadeIn(t('어떤 항을, 어떤 순서로 제거할까?',y=-2.45,size=30)),run_time=.6)
    def s14(self):
        self.add(eq(r'F=\{f_1,\ldots,f_m\}',-3.8,1.3,40),eq(r'G=\{g_1,\ldots,g_s\}',3.8,1.3,40,GREEN))
        self.play(GrowArrow(Arrow([-1.2,1.3,0],[1.2,1.3,0],buff=0,color=MUTED,stroke_width=2)),FadeIn(t('그뢰브너 기저',y=-.1,size=43,color=GREEN)),run_time=.8)
        self.play(FadeIn(t('Gröbner Basis',y=-.9,size=27,color=MUTED)),Write(eq('(F)=(G)',y=-2,size=43,color=GREEN)),run_time=.7)
    def s15(self):
        panels=generator_panels();self.add(panels);self.to(84.5)
        self.clear_body(.5)
        self.add(eq(r'y\succ x\quad\mathrm{Lex}',y=2.5,size=40,color=GOLD))
        f=MathTex('f=','y^2','+x^2-1',font_size=45).move_to([0,1,0]);g=MathTex('g=','y','-x^2',font_size=45).move_to([0,-.4,0]);f[1].set_color(GOLD);g[1].set_color(GOLD)
        self.play(FadeIn(f),FadeIn(g),run_time=.6)
        self.play(Circumscribe(f[1],color=GOLD,fade_out=True),Circumscribe(g[1],color=GOLD,fade_out=True),FadeIn(t('선택한 순서가 선도 단항식을 결정한다',y=-2.1,size=27)),run_time=.7)
    def s16(self):
        self.add(eq(r'y\succ x\quad\mathrm{Lex}',y=2.6,size=35,color=GOLD),eq('g=y-x^2',4.8,1.5,30,GOLD))
        e=eq('f=y^2+x^2-1',y=1.2,size=43);self.add(e)
        self.play(TransformMatchingTex(e,eq('f-yg=x^2y+x^2-1',y=1.2,size=40)),run_time=1)
        self.play(Write(eq('(f-yg)-x^2g=x^4+x^2-1',y=-.2,size=39,color=GREEN)),run_time=1)
        self.play(Write(eq(r'G=\{y-x^2,\;x^4+x^2-1\}',y=-1.75,size=38,color=GREEN)),run_time=.7)
        self.play(FadeIn(t('y를 포함하는 항을 차례대로 소거',y=-2.55,size=25)),run_time=.5)
    def s17(self):
        a,c,p,pts=example(x=-3.6,y=.2,unit=1.3);self.add(a,c,p,pts)
        self.add(eq(r'\begin{cases}x^4+x^2-1=0\\y=x^2\end{cases}',3.4,1.5,37,GREEN))
        self.play(FadeIn(eq(r'P\approx(0.786,0.618)',3.4,-.1,31,ORANGE)),FadeIn(eq(r'Q\approx(-0.786,0.618)',3.4,-.8,31,ORANGE)),run_time=.8)
        self.play(FadeIn(eq('(f,g)=(h,g)',3.4,-2,34,GREEN)),run_time=.5)
        self.to(98);self.clear_body(.4)
        self.play(FadeIn(plane(scale=.9)),FadeIn(eq('f(x,y)=0',y=2.65,size=39)),FadeIn(eq(r'(x,y)\in\mathbb R^2',3.9,1.3,34,GOLD)),FadeIn(Dot([.8,.7,0],color=CYAN,radius=.07)),run_time=.6)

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
