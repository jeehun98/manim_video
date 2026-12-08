"""User-timed 98-second chapter with independently replaceable sentence shots."""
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
config.tex_dir=ROOT/'media/algebraic_geometry_06/tex'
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

from longforms.algebraic_geometry.chapter_06.math_utils import ec_add
AFFINE_POINTS=[(x,y) for x in range(5) for y in range(5) if (y*y-x*x*x+x-1)%5==0]
def finite_grid(x=0,y=.1,unit=.85):
    a=Axes(x_range=[0,4,1],y_range=[0,4,1],x_length=4*unit,y_length=4*unit,tips=False,axis_config={'stroke_opacity':0,'include_ticks':False}).move_to([x,y,0])
    lines=VGroup(*[Line(a.c2p(i,0),a.c2p(i,4),color=DIM,stroke_width=1) for i in range(5)],*[Line(a.c2p(0,i),a.c2p(4,i),color=DIM,stroke_width=1) for i in range(5)])
    labels=VGroup(*[t(str(i),*a.c2p(i,0)[:2]+np.array([0,-.27]),size=19,color=MUTED) for i in range(5)],*[t(str(i),*a.c2p(0,i)[:2]+np.array([-.27,0]),size=19,color=MUTED) for i in range(5)])
    dots=VGroup(*[Dot(a.c2p(xx,yy),radius=.04,color=DIM) for xx in range(5) for yy in range(5)])
    points=VGroup(*[Dot(a.c2p(xx,yy),radius=.075,color=CYAN) for xx,yy in AFFINE_POINTS])
    return a,VGroup(lines,labels,dots),points

def real_curve(x=-3.7,y=.1,scale=.75):
    a=plane(x,y,scale);root=-1.324717957244746
    # x=root+t^2 resolves the vertical tangent at the leftmost real point.
    upper=ParametricFunction(lambda u:a.c2p(root+u*u,np.sqrt(max(0,(root+u*u)**3-(root+u*u)+1))),t_range=[0,np.sqrt(1.65-root),.012],color=CYAN,stroke_width=3)
    lower=upper.copy().flip(RIGHT,about_point=a.c2p(0,0))
    return a,VGroup(upper,lower)


def point(a,xy,label,color=GOLD,offset=(0,.32)):
    pos=a.c2p(*xy)
    return VGroup(Dot(pos,color=color,radius=.075),eq(label,pos[0]+offset[0],pos[1]+offset[1],27,color))

def setup_curve(x=-3.5,scale=.85):
    a,c=real_curve(x=x,scale=scale)
    P=point(a,(0,1),'P');Q=point(a,(1,1),'Q')
    return a,c,P,Q

def horizontal(a):return Line(a.c2p(-2.6,1),a.c2p(2.6,1),color=GOLD,stroke_width=2.5)

def infinity_panel():
    return VGroup(RoundedRectangle(width=2.5,height=1.35,corner_radius=.1,color=GREEN,stroke_width=1.3).move_to([4.4,1.45,0]),Dot([3.8,1.55,0],color=GREEN,radius=.075),eq(r'\mathcal O',4.6,1.55,43,GREEN),t('무한원점',4.4,1.0,22,GREEN))

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 6',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        a,c,P,Q=setup_curve();self.add(a,c,P,Q,eq(r'E:\quad y^2=x^3-x+1',y=2.7,size=40,color=CYAN))
        self.play(FadeIn(t('타원곡선',3.7,1.2,38)),FadeIn(t('Elliptic Curve',3.7,.45,25,MUTED)),run_time=.7)
        self.play(FadeIn(t('실수·F5에서 특이점이 없는 예시',y=-2.55,size=22,color=MUTED)),run_time=.5)
    def s02(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q,eq(r'E:\quad y^2=x^3-x+1',y=2.7,size=40,color=CYAN))
        self.play(Write(eq(r'P+Q\;?',3.5,.6,56,GREEN)),run_time=.8)
        self.play(Circumscribe(P[0],color=GOLD,fade_out=True),Circumscribe(Q[0],color=GOLD,fade_out=True),run_time=.7)
    def s03(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q,eq('y^2=x^3-x+1',y=2.7,size=40,color=CYAN))
        self.play(Write(eq('P=(0,1)',3.4,1.2,39,GOLD)),Write(eq('Q=(1,1)',3.4,.1,39,GOLD)),run_time=.9)
        self.play(Create(DashedLine(a.c2p(0,1),a.c2p(0,0),color=MUTED)),Create(DashedLine(a.c2p(1,1),a.c2p(1,0),color=MUTED)),run_time=.6)
    def s04(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q)
        segment=Line(a.c2p(0,1),a.c2p(1,1),color=GOLD,stroke_width=2.5)
        self.play(Create(segment),run_time=.6)
        self.play(Transform(segment,horizontal(a)),run_time=.8)
    def s05(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q,horizontal(a))
        self.play(Write(eq(r'm=\frac{1-1}{1-0}=0',3.4,1.1,39)),Write(eq('y=1',3.4,-.3,48,GOLD)),run_time=.8)
    def s06(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q,horizontal(a))
        e=eq('1=x^3-x+1',3.4,1.1,42);self.play(Write(e),run_time=.8)
        self.play(TransformMatchingTex(e,eq('x^3-x=0',3.4,1.1,43,GREEN)),run_time=1)
        self.play(FadeIn(t('직선의 조건을 곡선에 대입',3.4,-.7,27)),run_time=.5)
    def s07(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q,horizontal(a))
        e=eq('x(x-1)(x+1)=0',3.4,1.5,36);self.play(Write(e),run_time=.9)
        self.play(FadeIn(eq(r'x=0,\;1,\;-1',3.4,.3,35)),FadeIn(point(a,(-1,1),'R',ORANGE)),run_time=.7)
        self.play(Write(eq('R=(-1,1)',3.4,-1.1,42,ORANGE)),run_time=.6)
    def s08(self):
        a,c,P,Q=setup_curve();R=point(a,(-1,1),'R',ORANGE);self.add(a,c,P,Q,horizontal(a),R)
        moving=Dot(a.c2p(-1,1),radius=.09,color=GREEN)
        self.play(FadeIn(moving),Create(DashedLine(a.c2p(-1,1),a.c2p(-1,-1),color=GREEN,stroke_width=1.7)),run_time=.8)
        self.play(moving.animate.move_to(a.c2p(-1,-1)),R.animate.set_opacity(.4),run_time=1.6)
        self.play(Write(eq('P+Q=-R=(-1,-1)',3.3,.5,37,GREEN)),FadeIn(eq(r'(x,y)\longmapsto(x,-y)',3.3,-1,31)),run_time=.8)
    def s09(self):
        a,c,P,Q=setup_curve();self.add(a,c,Q)
        x=ValueTracker(.4)
        def yy():return np.sqrt(x.get_value()**3-x.get_value()+1)
        def slope():return (1-yy())/(1-x.get_value())
        moving=always_redraw(lambda:Dot(a.c2p(x.get_value(),yy()),radius=.08,color=GOLD))
        secant=always_redraw(lambda:a.plot(lambda u:slope()*(u-1)+1,x_range=[-1.65,1.65],color=GOLD,stroke_width=2.5))
        self.add(moving,secant,eq(r'P\longrightarrow Q',3.7,1.6,37,GOLD))
        self.play(x.animate.set_value(.999),run_time=2,rate_func=linear)
        moving.clear_updaters();secant.clear_updaters();self.remove(moving,secant)
        tangent=a.plot(lambda u:u,x_range=[-1.65,1.65],color=GOLD,stroke_width=2.5)
        self.play(Create(tangent),FadeIn(point(a,(-1,-1),"R'",ORANGE,offset=(-.35,-.2))),FadeIn(eq(r'y=x,\quad m=1',3.7,.4,35)),run_time=.7)
        result=Dot(a.c2p(-1,-1),color=GREEN,radius=.085);self.add(result)
        self.play(Create(DashedLine(a.c2p(-1,-1),a.c2p(-1,1),color=GREEN)),result.animate.move_to(a.c2p(-1,1)),run_time=1)
        self.play(Write(eq('2Q=(-1,1)',3.7,-1.2,42,GREEN)),run_time=.5)
    def s10(self):
        a,c,P,Q=setup_curve();neg=point(a,(1,-1),'-Q',GOLD,offset=(.2,-.3));self.add(a,c,Q,neg)
        self.play(Create(Line(a.c2p(1,-2.2),a.c2p(1,2.2),color=GOLD,stroke_width=2.5)),run_time=.8)
        self.play(Write(eq(r'Q+(-Q)=\;?',3.6,.7,43)),FadeIn(t('세 번째 아핀 교점이 없다',3.6,-.7,26)),run_time=.8)
    def s11(self):
        a,c,P,Q=setup_curve();self.add(a,c,Q,point(a,(1,-1),'-Q',GOLD,offset=(.2,-.3)),Line(a.c2p(1,-2.2),a.c2p(1,2.2),color=GOLD,stroke_width=2.5))
        self.play(FadeIn(infinity_panel()),run_time=.6)
        self.play(Write(eq(r'Q+(-Q)=\mathcal O',3.8,-.1,40,GREEN)),FadeIn(t('사영적으로 완성할 때 포함되는 특별한 점',y=-2.55,size=23,color=MUTED)),run_time=.7)
    def s12(self):
        self.add(t('수의 덧셈',-3.7,2.3,30),t('타원곡선의 점 덧셈',3.7,2.3,30))
        self.play(Write(eq('3+0=3',-3.7,1,43)),Write(eq(r'P+\mathcal O=P',3.7,1,43,GREEN)),run_time=.8)
        self.to(64)
        self.play(Write(eq('3+(-3)=0',-3.7,-.5,40)),Write(eq(r'P+(-P)=\mathcal O',3.7,-.5,40,GREEN)),run_time=.8)
        self.play(FadeIn(eq(r'P=(x,y),\quad-P=(x,-y)',y=-2.15,size=35,color=GOLD)),run_time=.6)
    def s13(self):
        cards=VGroup()
        specs=[(-3.6,1.7,'닫힘성',r'P,Q\in E(K)\Rightarrow P+Q\in E(K)'),(3.6,1.7,'항등원',r'P+\mathcal O=P'),(-3.6,-.1,'역원',r'P+(-P)=\mathcal O'),(3.6,-.1,'교환법칙','P+Q=Q+P')]
        for x,y,label,formula in specs:cards.add(VGroup(RoundedRectangle(width=6.5,height=1.5,corner_radius=.08,color=DIM,stroke_width=1).move_to([x,y,0]),t(label,x,y+.45,22),eq(formula,x,y-.2,26,GREEN)))
        cards.add(eq('(P+Q)+S=P+(Q+S)',y=-1.75,size=38,color=GREEN),t('결합법칙',y=-2.45,size=24))
        self.play(FadeIn(cards),run_time=.8);self.to(73)
        self.clear_body(.4)
        self.play(FadeIn(eq('(E(K),+)',y=.6,size=66,color=GREEN)),FadeIn(t('아벨 군',y=-.6,size=42)),FadeIn(eq(r'K=\mathbb R\ \text{or}\ \mathbb F_5',y=-2,size=32)),run_time=.7)
    def s14(self):
        a,c,P,Q=setup_curve();self.add(a,c,eq('y^2=x^3-x+1',y=2.7,size=42,color=CYAN))
        self.play(FadeIn(eq(r'f\longmapsto V(f)',3.6,1.2,42)),run_time=.8);self.to(80)
        R=point(a,(-1,1),'R',ORANGE)
        self.play(FadeIn(P),FadeIn(Q),Create(horizontal(a)),FadeIn(R),run_time=.7)
        result=Dot(a.c2p(-1,1),color=GREEN,radius=.09);self.add(result)
        self.play(result.animate.move_to(a.c2p(-1,-1)),Create(DashedLine(a.c2p(-1,1),a.c2p(-1,-1),color=GREEN)),run_time=.8)
        self.play(Write(eq(r'(P,Q)\longmapsto P+Q',3.6,-.3,36,GREEN)),run_time=.6);self.to(84)
        self.play(FadeIn(eq(r'E(K)\longrightarrow(E(K),+)',y=-2.55,size=39,color=GREEN)),run_time=.7)
    def s15(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q,horizontal(a),point(a,(-1,-1),'P+Q',GREEN,offset=(-.35,-.3)))
        self.add(eq(r'x_1\ne x_2',y=2.7,size=31,color=MUTED))
        self.play(Write(eq(r'm=\frac{y_2-y_1}{x_2-x_1}',3.7,1.65,39,GOLD)),run_time=.8)
        self.play(Write(eq('x_3=m^2-x_1-x_2',3.7,.3,37,GREEN)),run_time=.8)
        self.play(Write(eq('y_3=m(x_1-x_3)-y_1',3.7,-.95,34,GREEN)),FadeIn(eq('P+Q=(x_3,y_3)',y=-2.55,size=37)),run_time=.8)
    def s16(self):
        a,grid,pts=finite_grid(-2.2,unit=.88);self.add(eq(r'E(\mathbb F_5):\ y^2=x^3-x+1',y=2.7,size=38,color=CYAN))
        self.play(FadeIn(grid),FadeIn(pts),FadeIn(infinity_panel()),run_time=.5)
        self.play(FadeIn(point(a,(0,1),'P')),FadeIn(point(a,(1,1),'Q')),run_time=.3)
        self.play(Create(DashedLine(a.c2p(0,1),a.c2p(4,1),color=GOLD)),FadeIn(Dot(a.c2p(4,1),color=ORANGE,radius=.085)),run_time=.4)
        target=ec_add((0,1),(1,1));assert target==(4,4)
        self.play(Create(DashedLine(a.c2p(4,1),a.c2p(*target),color=GREEN)),FadeIn(Dot(a.c2p(*target),color=GREEN,radius=.105)),run_time=.4)
        self.play(Write(eq('P+Q=(4,4)',3.9,-.4,37,GREEN)),FadeIn(eq(r'-1\equiv4\pmod5',3.9,-1.4,30)),run_time=.5)
        self.play(Circumscribe(Dot(a.c2p(0,1),radius=.12),color=GOLD,fade_out=True),FadeIn(eq('P=(0,1)',y=-2.55,size=33,color=GOLD)),run_time=.4)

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
