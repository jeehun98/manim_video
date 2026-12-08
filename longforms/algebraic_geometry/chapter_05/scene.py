"""User-timed 90-second chapter with independently replaceable sentence shots."""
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
config.tex_dir=ROOT/'media/algebraic_geometry_05/tex'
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

AFFINE_POINTS=[(x,y) for x in range(5) for y in range(5) if (y*y-x*x*x+x-1)%5==0]

def residues(x=0,y=.1,r=1.65):
    pts=[np.array([x+r*np.cos(PI/2-TAU*k/5),y+r*np.sin(PI/2-TAU*k/5),0]) for k in range(5)]
    g=VGroup(Circle(radius=r,color=MUTED,stroke_width=1.2).move_to([x,y,0]),eq(r'\bmod\ 5',x,y,30,MUTED))
    for k,pos in enumerate(pts):g.add(Circle(radius=.28,color=GOLD,stroke_width=1.4,fill_color=config.background_color,fill_opacity=1).move_to(pos),eq(str(k),pos[0],pos[1],30,GOLD))
    return g,pts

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

def comparison():
    a,c=real_curve();fa,grid,pts=finite_grid(3.7,unit=.72)
    return a,c,fa,grid,pts

def complex_roots(x=3.7):
    a=NumberPlane(x_range=[-1.6,1.6,1],y_range=[-1.6,1.6,1],x_length=3.6,y_length=3.6,background_line_style={'stroke_color':DIM,'stroke_opacity':.35,'stroke_width':1},axis_config={'stroke_color':MUTED,'include_ticks':False,'stroke_width':1}).move_to([x,.1,0])
    g=VGroup(a,t('Re',x+2,.1,22,MUTED),t('Im',x,2.15,22,MUTED))
    for yy,lab in [(1,'i'),(-1,'-i')]:
        pos=a.c2p(0,yy);g.add(Dot(pos,color=GREEN,radius=.085),eq(lab,pos[0]+.45,pos[1],33,GREEN))
    return g

def real_no_roots(x=-3.7):
    a=Axes(x_range=[-2,2,1],y_range=[0,4,1],x_length=4.3,y_length=3.6,tips=False,axis_config={'stroke_color':MUTED,'include_ticks':False,'stroke_width':1}).move_to([x,.1,0])
    graph=a.plot(lambda u:u*u+1,x_range=[-1.6,1.6,.02],color=CYAN,stroke_width=3)
    return VGroup(a,graph,Dot(a.c2p(0,1),color=ORANGE,radius=.07),eq('1',x+.4,a.c2p(0,1)[1],27,ORANGE))

def multiplication_table():
    x,y,cell=-3.5,.2,.64;g=VGroup()
    for r in range(5):
        g.add(eq(str(r),x-1.95,y+(2-r)*cell,25,GOLD),eq(str(r),x+(r-2)*cell,y+1.95,25,GOLD))
        for c in range(5):
            xx,yy=x+(c-2)*cell,y+(2-r)*cell;is_one=(r*c)%5==1
            g.add(RoundedRectangle(width=.6,height=.6,corner_radius=.045,color=GREEN if is_one else DIM,stroke_width=2 if is_one else 1).move_to([xx,yy,0]),eq(str(r*c%5),xx,yy,25,GREEN if is_one else INK))
    return g

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 5',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        a=plane(scale=.9);point=a.c2p(.9,.8)
        self.add(a,Dot(point,color=CYAN,radius=.07),eq('f(x,y)=0',y=2.65,size=39),eq(r'(x,y)\in\mathbb R^2',3.9,1.3,34,GOLD))
        self.play(Create(DashedLine(point,a.c2p(.9,0),color=GOLD)),Create(DashedLine(point,a.c2p(0,.8),color=GOLD)),FadeIn(eq(r'x,y\in\mathbb R',3.9,.2,32,GOLD)),run_time=.9)
    def s02(self):
        self.add(plane(scale=.9),eq('f(x,y)=0',y=2.65,size=39),eq(r'(x,y)\in\mathbb R^2',3.9,1.3,34,GOLD))
        self.play(FadeIn(t('좌표를 구성하는 수를 바꾸면?',3.8,-.4,28)),run_time=.6)
        self.play(FadeIn(eq(r'f\in K[x,y],\quad(x,y)\in K^2',y=-2.4,size=36,color=GOLD)),run_time=.8)
    def s03(self):
        e=eq('x^2+1=0',y=.8,size=57);self.play(Write(e),run_time=.7)
        self.play(Write(eq('x^2=-1',y=-.9,size=49)),run_time=.7)
    def s04(self):
        self.add(eq('x^2+1=0',y=2.7,size=43),real_no_roots())
        self.play(Write(eq(r'x^2+1\geq1',-3.7,-2.2,34,CYAN)),run_time=.6)
        self.to(15)
        self.play(FadeIn(complex_roots()),run_time=.8)
        self.play(Write(eq(r'i^2=(-i)^2=-1',3.7,-2.2,33,GREEN)),run_time=.6)
    def s05(self):
        self.add(eq('x^2+1=0',y=2.7,size=43),real_no_roots(),complex_roots())
        self.play(Write(eq(r'V_{\mathbb R}=\varnothing',-3.7,-2.2,36)),Write(eq(r'V_{\mathbb C}=\{i,-i\}',3.7,-2.2,36,GREEN)),run_time=.9)
    def s06(self):
        line=NumberLine(x_range=[-2,8,1],length=12,include_numbers=True,font_size=24,color=MUTED).move_to([0,.7,0]);self.add(line)
        self.play(LaggedStart(*[FadeIn(Dot(line.n2p(i),color=GOLD,radius=.08)) for i in range(5)],lag_ratio=.08),run_time=.7)
        self.play(Write(eq(r'\{0,1,2,3,4\}',y=-1.2,size=43,color=GOLD)),run_time=.6)
    def s07(self):
        top=VGroup(*[eq(str(k),(k-4.5)*1.2,2.1,28) for k in range(10)])
        lower=VGroup(*[eq(str(k),(k-2)*2.4,.2,40,GOLD) for k in range(5)])
        self.add(top,lower)
        self.play(LaggedStart(*[GrowArrow(Arrow([(k-4.5)*1.2,1.75,0],[(k%5-2)*2.4,.6,0],buff=0,color=MUTED,stroke_width=1.1,max_tip_length_to_length_ratio=.07)) for k in range(10)],lag_ratio=.035),run_time=1)
        self.play(FadeIn(eq(r'0\equiv5\pmod5,\qquad1\equiv6\pmod5',y=-1.2,size=35)),run_time=.6)
        self.to(31);self.clear_body(.4)
        clock,pts=residues();self.play(FadeIn(clock),FadeIn(eq(r'4+1\equiv0\pmod5',y=-2.5,size=35,color=GREEN)),run_time=.7)
    def s08(self):
        clock,pts=residues(-3.7);self.add(clock)
        dot=Dot(pts[3],radius=.1,color=GREEN);self.add(dot)
        first=eq('3+4=7',3.4,1.3,43);second=eq(r'7\equiv2\pmod5',3.4,-.1,38,GREEN);self.add(first)
        for a,b in zip([3,4,0,1],[4,0,1,2]):self.play(MoveAlongPath(dot,ArcBetweenPoints(pts[a],pts[b],angle=-TAU/5)),run_time=.3,rate_func=linear)
        self.play(Write(second),run_time=.4);self.to(37)
        self.play(Transform(first,eq(r'3\times4=12',3.4,1.3,43)),Transform(second,eq(r'12\equiv2\pmod5',3.4,-.1,38,GREEN)),run_time=.4)
        dot.move_to(pts[0])
        for a,b in zip([0,3,1,4],[3,1,4,2]):self.play(MoveAlongPath(dot,ArcBetweenPoints(pts[a],pts[b],angle=-3*TAU/5)),run_time=.3,rate_func=linear)
        self.play(FadeIn(eq(r'3+4=3\times4=2\quad\text{in }\mathbb F_5',y=-2.55,size=32,color=GREEN)),run_time=.4)
    def s09(self):
        self.add(multiplication_table(),t('곱셈표 mod 5',-3.5,2.7,27))
        self.play(Write(eq(r'1^{-1}=1,\quad2^{-1}=3',3.4,1.6,33,GREEN)),Write(eq(r'3^{-1}=2,\quad4^{-1}=4',3.4,.5,33,GREEN)),run_time=.8)
        self.to(43)
        self.play(Write(eq(r'3\div2=3\times3=4',3.4,-1,36,GREEN)),run_time=.6)
        self.play(FadeIn(eq(r'2\times4\equiv3\pmod5',3.4,-2.1,29)),run_time=.4)
    def s10(self):
        self.add(eq(r'\mathbb F_5=\mathbb Z/5\mathbb Z=\{0,1,2,3,4\}',y=2.4,size=40,color=GOLD))
        for i,(symbol,label) in enumerate([('+','덧셈'),('-','뺄셈'),(r'\times','곱셈'),(r'\div','나눗셈')]):
            x=(i-1.5)*3.2
            box=VGroup(RoundedRectangle(width=2.8,height=1.65,corner_radius=.1,color=GREEN,stroke_width=1.3).move_to([x,.6,0]),eq(symbol,x,.95,46,GREEN),t(label,x,.15,26))
            self.play(FadeIn(box),run_time=.4)
        self.play(FadeIn(t('0으로 나누는 경우는 제외',y=-1,size=27)),FadeIn(t('유한체',y=-2.05,size=38,color=GREEN)),run_time=.6)
    def s11(self):
        a,grid,pts=finite_grid(unit=.95);self.add(grid[0],grid[1],eq(r'\mathbb F_5^2',y=2.7,size=41,color=GOLD))
        dots=grid[2];dots.set_color(CYAN)
        for k in range(5):self.play(FadeIn(VGroup(*dots[k*5:k*5+5])),run_time=.35)
        self.play(FadeIn(eq(r'5\times5=25',4.7,.6,36,CYAN)),FadeIn(t('격자선은 좌표를 읽는 보조선',y=-2.55,size=23,color=MUTED)),run_time=.5)
    def s12(self):
        a,grid,pts=finite_grid(-3.7,unit=.72);self.add(grid,eq('y^2=x^3-x+1',y=2.7,size=41,color=CYAN),eq(r'\mathbb F_5^2',3.6,2.1,34,GOLD))
        for yy,lab,result,color in [(1,'(0,1)','1=1',GREEN),(2,'(0,2)',r'4\ne1',ORANGE)]:
            self.play(FadeIn(Dot(a.c2p(0,yy),color=color,radius=.09)),FadeIn(eq(lab+r':\ '+result,3.5,1.1-(yy-1)*1.1,33,color)),run_time=.6)
        self.play(FadeIn(Dot(a.c2p(3,0),color=GREEN,radius=.09)),Write(eq(r'(3,0):\quad0\equiv25\pmod5',3.5,-1.1,29,GREEN)),run_time=.7)
        self.play(FadeIn(t('유한체에서는 나머지로 계산',3.5,-2.1,24)),run_time=.4)
    def s13(self):
        a,c,fa,grid,pts=comparison();self.add(eq('y^2=x^3-x+1',y=2.85,size=40,color=CYAN),a,grid,eq(r'\mathbb R^2',-3.7,2.1,31),eq(r'\mathbb F_5^2',3.7,2.1,31,GOLD))
        self.play(Create(c),run_time=1.3)
        self.play(LaggedStart(*[FadeIn(p) for p in pts],lag_ratio=.1),run_time=1.2)
        self.play(FadeIn(t('연속적인 곡선',-3.7,-2.25,26,CYAN)),FadeIn(t('7개의 아핀 해',3.7,-2.25,26,CYAN)),run_time=.5)
    def s14(self):
        a,c,fa,grid,pts=comparison();self.add(a,c,grid,pts,eq('y^2=x^3-x+1',y=2.85,size=40,color=CYAN),eq(r'\mathbb R^2',-3.7,2.1,31),eq(r'\mathbb F_5^2',3.7,2.1,31,GOLD))
        line=Line(a.c2p(-2.6,1),a.c2p(2.6,1),color=GOLD,stroke_width=2)
        finite_line=VGroup(*[Dot(fa.c2p(x,1),color=GOLD,radius=.08) for x in range(5)])
        self.play(Create(line),FadeIn(finite_line),run_time=.8)
        self.play(FadeIn(eq('y=1',y=-2.3,size=37,color=GOLD)),FadeIn(t('유한체의 직선도 다섯 개의 점',3.7,-1.85,22,MUTED)),run_time=.6)
    def s15(self):
        a,c,fa,grid,pts=comparison();self.add(a,c,grid,pts,eq('y^2=x^3-x+1',y=2.85,size=40,color=CYAN),Line(a.c2p(-2.6,1),a.c2p(2.6,1),color=GOLD,stroke_width=2),*[Dot(fa.c2p(x,1),color=GOLD,radius=.055) for x in range(5)])
        self.play(Write(eq('x(x-1)(x+1)=0',y=-2.6,size=35,color=GREEN)),run_time=.8)
        self.play(FadeIn(VGroup(*[Dot(a.c2p(x,1),color=ORANGE,radius=.085) for x in [-1,0,1]])),FadeIn(VGroup(*[Dot(fa.c2p(x,1),color=ORANGE,radius=.09) for x in [0,1,4]])),run_time=.6)
        self.play(FadeIn(eq('x=-1,0,1',-3.7,-1.95,28,ORANGE)),FadeIn(eq('x=4,0,1',3.7,-1.95,28,ORANGE)),run_time=.6)
    def s16(self):
        a,c,fa,grid,pts=comparison();self.add(a,c,grid,pts,eq('y^2=x^3-x+1',y=2.85,size=40,color=CYAN),eq(r'\mathbb R^2',-3.7,2.1,31),eq(r'\mathbb F_5^2',3.7,2.1,31,GOLD));self.to(87)
        self.clear_body(.4)
        a,c=real_curve(x=0,scale=1);self.add(a)
        self.play(FadeIn(c),FadeIn(eq('y^2=x^3-x+1',y=2.85,size=40,color=CYAN)),Create(Line(a.c2p(-2.6,1),a.c2p(2.6,1),color=GOLD,stroke_width=2)),run_time=.6)
        for x,label in [(-1,'R'),(0,'P'),(1,'Q')]:
            point=Dot(a.c2p(x,1),color=ORANGE,radius=.08);pos=a.c2p(x,1)+UP*.38
            self.add(point,eq(label,pos[0],pos[1],27,ORANGE if x!=-1 else MUTED))
        self.play(FadeIn(eq(r'P=(0,1),\quad Q=(1,1)',y=-2.55,size=33)),run_time=.4)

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
