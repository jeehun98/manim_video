"""User-timed 58-second chapter with independently replaceable sentence shots."""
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
config.tex_dir=ROOT/'media/algebraic_geometry_09/tex'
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

PRIMES=[2,3,5,7,11,13]
def plane(x=0,y=.15,scale=1):
    a=NumberPlane(x_range=[-3,3,1],y_range=[-2.4,2.4,1],x_length=6*scale,y_length=4.8*scale,
        background_line_style={'stroke_color':DIM,'stroke_opacity':.38,'stroke_width':1},
        axis_config={'stroke_color':MUTED,'stroke_opacity':.65,'stroke_width':1.3,'include_ticks':False})
    return a.move_to([x,y,0])
def initial(x=0,scale=1):
    a=plane(x,scale=scale)
    return VGroup(a,a.plot(lambda x:x,x_range=[-2.3,2.3],color=GOLD,stroke_width=3),
                  ParametricFunction(lambda u:a.c2p(2*np.cos(u),2*np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3))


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


def spectrum():
    pts={0:VGroup(Dot([0,1.25,0],radius=.09,color=ORANGE),eq('(0)',0,1.65,29,ORANGE))}
    for i,p in enumerate(PRIMES):
        x=-5+i*2;pts[p]=VGroup(Dot([x,-.35,0],radius=.085,color=CYAN),eq(f'({p})',x,-.85,29,CYAN))
    group=VGroup(Ellipse(width=12.7,height=3.6,color=DIM,stroke_width=1.1).move_to([0,.3,0]),*[pts[p] for p in [0]+PRIMES],eq(r'\cdots',6.1,-.35,32,MUTED),eq(r'\operatorname{Spec}(\mathbb Z)',y=-1.8,size=31))
    return group,pts


class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 9',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        self.play(FadeIn(initial(scale=.95)),run_time=.6)
    def s02(self):
        self.add(initial(x=-3.6,scale=.85))
        self.play(Write(eq('y=x',3.6,1.2,48,GOLD)),Write(eq('x^2+y^2=4',3.6,-.3,45,CYAN)),run_time=.8)
        self.play(FadeIn(t('도형의 관계를 좌표의 조건으로 표현',y=-2.5,size=29)),run_time=.6)
    def s03(self):
        geo=initial(x=-4.9,scale=.65);self.add(geo)
        a=geo[0]
        self.play(*[FadeIn(Dot(a.c2p(v,v),radius=.08,color=ORANGE)) for v in [-np.sqrt(2),np.sqrt(2)]],run_time=.5)
        self.play(Write(eq(r'I=(x^2+y^2-4,\ y-x)',2.4,1.75,38,GREEN)),run_time=.7);self.to(10)
        self.play(Write(eq(r'I=(x^2-2,\ y-x)',2.4,.45,40,GREEN)),FadeIn(t('그뢰브너 기저',2.4,-.45,28,MUTED)),run_time=.7)
        self.play(Write(eq(r'x=\pm\sqrt2,\quad y=x',2.4,-1.45,37,ORANGE)),FadeIn(t('기하학적 문제를 대수적으로 계산한다',y=-2.65,size=27,color=GREEN)),run_time=.7)
    def s04(self):
        a,c,P,Q=setup_curve();self.add(a,c,P,Q)
        self.play(Create(horizontal(a)),FadeIn(point(a,(-1,1),'R',ORANGE)),run_time=.6)
        dot=Dot(a.c2p(-1,1),radius=.09,color=GREEN);self.add(dot)
        self.play(Create(DashedLine(a.c2p(-1,1),a.c2p(-1,-1),color=GREEN)),dot.animate.move_to(a.c2p(-1,-1)),Write(eq('P+Q=(-1,-1)',3.6,.8,39,GREEN)),run_time=.9)
        self.play(Write(eq(r'E(K)\longmapsto(E(K),+)',3.6,-.6,34)),run_time=.6);self.to(20)
        self.clear_body(.3)
        a,g,pts=finite_grid(-4.1,.3,.72)
        self.play(FadeIn(g),FadeIn(pts),FadeIn(eq(r'P+Q\quad\longrightarrow\quad nP',y=-2.2,size=38,color=GREEN)),run_time=.6)
        self.play(FadeIn(eq('a',2.2,1.5,48,CYAN)),FadeIn(eq('b',5.5,1.5,48,GOLD)),Create(Arrow([2.6,.8,0],[5.1,.8,0],buff=0,color=CYAN)),FadeIn(eq('aP',3.8,1.1,25,CYAN)),run_time=.6)
        self.play(Create(Arrow([5.1,.1,0],[2.6,.1,0],buff=0,color=GOLD)),FadeIn(eq('bP',3.8,.4,25,GOLD)),Write(eq('a(bP)=b(aP)',3.8,-.7,36,GREEN)),FadeIn(t('ECDH 키 교환',3.8,-1.5,29)),run_time=.6)
    def s05(self):
        self.add(eq(r'\mathbb Z',y=2.65,size=53,color=GOLD))
        g,pts=spectrum();g.scale(.75).shift(DOWN*.1)
        self.play(FadeIn(g),run_time=.8)
        self.play(Create(Arrow([0,2.2,0],[0,1.6,0],buff=0,color=GREEN)),run_time=.6);self.to(30)
        self.play(FadeIn(eq(r'R\longmapsto(\operatorname{Spec}(R),\mathcal O_{\operatorname{Spec}(R)})',y=-2.55,size=38,color=GREEN)),run_time=.7)
    def s06(self):
        self.add(t('Algebra',-4.6,2.4,37,GOLD),t('Geometry',4.6,2.4,37,CYAN))
        left=VGroup(*[eq(v,-4.6,1.3-i*1.05,35,GOLD if i==0 else INK) for i,v in enumerate([r'\mathbb R[x,y]',r'I,\quad\mathbb R[x,y]/I',r'(E(K),+)',r'\mathbb Z'])])
        right=VGroup(initial(4.6,.48).shift(UP*.5))
        self.play(FadeIn(left),FadeIn(right),Create(Arrow([-1.8,1.2,0],[1.8,1.2,0],buff=0,color=GOLD)),FadeIn(t('표현·계산·구성',y=1.65,size=24,color=GOLD)),run_time=.8);self.to(36)
        self.play(Create(Arrow([1.8,-.7,0],[-1.8,-.7,0],buff=0,color=CYAN)),FadeIn(t('구조의 발견·연산의 정의',y=-1.2,size=23,color=CYAN)),run_time=.8)
        self.play(FadeIn(t('대수학과 기하학은 서로의 연구 도구가 된다',y=-2.65,size=28,color=GREEN)),run_time=.6)
    def s07(self):
        a=initial(-4.1,.65);self.add(a,t('Geometry',-4.1,2.5,29,CYAN),t('Algebra',4.1,2.5,29,GOLD))
        self.play(FadeIn(eq(r'V(f,g)=V(I),\quad I=(f,g)',4.1,.5,32,GREEN)),Create(Arrow([-1.6,.4,0],[1.2,.4,0],buff=0,color=MUTED)),FadeIn(t('공통 영점과 이데알',y=-2.5,size=29,color=GREEN)),run_time=.6);self.to(43)
        self.clear_body(.3)
        a,c,P,Q=setup_curve(-4.1,.65);self.add(a,c,P,Q,horizontal(a))
        self.play(FadeIn(eq('(E(K),+)',4.1,.5,47,GREEN)),FadeIn(t('기하학적 관계에서 군의 연산으로',y=-2.5,size=29,color=GREEN)),run_time=.6);self.to(46)
        self.clear_body(.3)
        g,pts=spectrum();g.scale(.48).shift(LEFT*3.8)
        self.play(FadeIn(g),FadeIn(eq(r'\mathbb Z\longmapsto\operatorname{Spec}(\mathbb Z)',3.7,.5,35,GREEN)),FadeIn(t('정수환의 구조에서 공간으로',y=-2.5,size=29,color=GREEN)),run_time=.6)
    def s08(self):
        cards=VGroup(*[RoundedRectangle(width=6.5,height=2.4,corner_radius=.1,color=DIM,stroke_width=1.2).move_to([x,y,0]) for x in [-3.6,3.6] for y in [1.6,-1.15]])
        geo=initial(-3.6,.35).shift(UP*1.45)
        a,c=real_curve(3.6,1.6,.35)
        a2,g,pts=finite_grid(-3.6,-1,.3);g.remove(g[1])
        sp,p=spectrum();sp.remove(sp[-1]);sp.scale(.32).move_to([3.6,-1.15,0])
        self.play(FadeIn(cards),FadeIn(geo),FadeIn(VGroup(a,c)),FadeIn(VGroup(g,pts)),FadeIn(sp),run_time=.8)
        for x,y,label in [(-3.6,.65,'직선과 원'),(3.6,.65,'대수곡선'),(-3.6,-2.1,'유한체 위의 공간'),(3.6,-2.1,'환의 스펙트럼')]:self.add(t(label,x,y,24))
    def s09(self):
        self.add(initial(-4.2,.55),eq(r'f,\ I,\ R/I',4.2,1.6,42,GOLD),eq(r'(E(K),+)',4.2,.5,38,GREEN),eq(r'\operatorname{Spec}(R)',4.2,-.6,38))
        self.play(Create(Arrow([-1.6,1.1,0],[1.4,1.1,0],buff=0,color=GOLD)),Create(Arrow([1.4,-.3,0],[-1.6,-.3,0],buff=0,color=CYAN)),run_time=.7)
        self.play(FadeIn(t('대수기하학',y=-1.9,size=46)),FadeIn(t('ALGEBRAIC GEOMETRY',y=-2.65,size=22,color=MUTED)),run_time=.7)

class Shot01(IntroScene):shot=0
class Shot02(IntroScene):shot=1
class Shot03(IntroScene):shot=2
class Shot04(IntroScene):shot=3
class Shot05(IntroScene):shot=4
class Shot06(IntroScene):shot=5
class Shot07(IntroScene):shot=6
class Shot08(IntroScene):shot=7
class Shot09(IntroScene):shot=8
