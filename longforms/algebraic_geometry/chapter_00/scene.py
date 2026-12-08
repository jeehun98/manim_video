"""User-timed 48-second introduction, seven independently replaceable shots."""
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
def finite():
    a=Axes(x_range=[0,4,1],y_range=[0,4,1],x_length=4.5,y_length=4.5,tips=False,
           axis_config={'include_ticks':False,'stroke_opacity':0}).move_to([0,.05,0])
    g=VGroup(*[Line(a.c2p(i,0),a.c2p(i,4),color=DIM,stroke_width=1) for i in range(5)],
             *[Line(a.c2p(0,i),a.c2p(4,i),color=DIM,stroke_width=1) for i in range(5)])
    labels=VGroup(*[t(str(i),*a.c2p(i,0)[:2]+np.array([0,-.27]),size=19,color=MUTED) for i in range(5)],
                  *[t(str(i),*a.c2p(0,i)[:2]+np.array([-.28,0]),size=19,color=MUTED) for i in range(5)])
    dots=VGroup(*[Dot(a.c2p(x,y),radius=.042,color=DIM) for x in range(5) for y in range(5)])
    solutions=[(x,y) for x in range(5) for y in range(5) if (y*y-x*x*x+x-1)%5==0]
    assert solutions==[(0,1),(0,4),(1,1),(1,4),(3,0),(4,1),(4,4)]
    points=VGroup(*[Dot(a.c2p(x,y),radius=.085,color=CYAN) for x,y in solutions])
    return a,VGroup(g,labels,dots),points
def spectrum(x=0,y=.2,scale=1):
    top=np.array([x,y+1.3*scale,0]); g=VGroup(Dot(top,color=GOLD,radius=.08),eq('(0)',x+.45*scale,y+1.3*scale,26*scale,GOLD))
    for i,p in enumerate([2,3,5,7,11,13]):
        q=np.array([x+(i-2.5)*1.45*scale,y-1.1*scale,0])
        g.add(DashedLine(top,q,color=MUTED,stroke_opacity=.55,stroke_width=1.3),Dot(q,color=CYAN,radius=.065),eq(f'({p})',q[0],q[1]-.35*scale,24*scale,CYAN))
    return g

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 0',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        a,l,c=initial(scale=1.05)
        self.play(Create(a),run_time=1)
        self.play(Create(l),run_time=1.3)
        self.play(Create(c),run_time=1.7)
    def s02(self):
        g=initial(scale=1.05);self.add(g)
        self.play(g.animate.scale(.83).shift(LEFT*3.4),run_time=.7)
        self.play(Write(eq('y=x',3.3,1.25,color=GOLD)),run_time=.7)
        self.play(Write(eq('x^2+y^2=4',3.3,-.6,color=CYAN)),run_time=.8)
        self.play(Create(DashedLine([-1.8,1.6,0],[1.9,1.25,0],color=GOLD,stroke_width=1)),
                  Create(DashedLine([-1.6,-.6,0],[1.4,-.6,0],color=CYAN,stroke_width=1)),run_time=.6)
    def s03(self):
        g=initial(-3.4,.8715);a=plane(scale=.9)
        e=eq('x^2+y^2=4',3.3,-.6,color=CYAN)
        self.add(g,eq('y=x',3.3,1.25,color=GOLD),e)
        self.play(FadeOut(g),FadeOut(self.mobjects[-2]),Transform(e,eq('x^2+y^2-4=0',y=2.65,color=CYAN)),FadeIn(a),run_time=1.5)
        dots=VGroup(*[Dot(a.c2p(2*np.cos(u),2*np.sin(u)),radius=.045,color=CYAN) for u in np.linspace(0,TAU,60,endpoint=False)])
        self.play(LaggedStart(*[FadeIn(d) for d in dots[:12]],lag_ratio=.08),run_time=1.5)
        self.play(LaggedStart(*[FadeIn(d) for d in dots[12:]],lag_ratio=.025),run_time=2)
        c=ParametricFunction(lambda u:a.c2p(2*np.cos(u),2*np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
        self.play(Create(c),dots.animate.set_opacity(.3),run_time=1)
        self.play(Transform(e,eq('f(x,y)=0',y=2.65)),run_time=.6)
    def s04(self):
        self.add(eq('f(x,y)=0',y=2.65))
        groups=[]
        for x in [-4.8,0,4.8]:groups.append(plane(x,.1,.58))
        self.add(*groups)
        curves=[ParametricFunction(lambda u:groups[0].c2p(2*np.cos(u),2*np.sin(u)),t_range=[0,TAU],color=CYAN),
                ParametricFunction(lambda u:groups[1].c2p(u*u,u**3),t_range=[-1.25,1.25],color=CYAN),
                ParametricFunction(lambda u:groups[2].c2p(2*np.cos(u)/(1+np.sin(u)**2),2*np.sin(u)*np.cos(u)/(1+np.sin(u)**2)),t_range=[0,TAU],color=CYAN)]
        for i,(c,s) in enumerate(zip(curves,['x^2+y^2-1=0','y^2-x^3=0','(x^2+y^2)^2=x^2-y^2'])):
            # Shapes are uniformly scaled for comparison; labels identify their defining model.
            if i==0:c.scale(.5,about_point=groups[0].c2p(0,0))
            if i==2:c.scale(.5,about_point=groups[2].c2p(0,0))
            self.play(Create(c),FadeIn(eq(s,[-4.8,0,4.8][i],-1.95,24)),FadeIn(t(f'{i+2}차',[-4.8,0,4.8][i],-2.5,23,MUTED)),run_time=1)
    def s05(self):
        label=eq('f(x,y,z)=0',y=2.7);self.add(label)
        sphere=Surface(lambda u,v:np.array([1.6*np.cos(u)*np.sin(v),1.6*np.sin(u)*np.sin(v),1.6*np.cos(v)]),u_range=[0,TAU],v_range=[0,PI],resolution=(24,16),checkerboard_colors=[CYAN,'#24677f'],stroke_width=.25).rotate(65*DEGREES,RIGHT).shift(UP*.1)
        torus=Surface(lambda u,v:np.array([(1.5+.52*np.cos(v))*np.cos(u),(1.5+.52*np.cos(v))*np.sin(u),.52*np.sin(v)]),u_range=[0,TAU],v_range=[0,TAU],resolution=(32,16),checkerboard_colors=[CYAN,'#34557d'],stroke_width=.25).rotate(65*DEGREES,RIGHT).shift(UP*.1)
        self.play(FadeIn(sphere),run_time=.5)
        self.play(Rotate(sphere,angle=.6,axis=UP),run_time=1)
        self.play(ReplacementTransform(sphere,torus),run_time=.7)
        self.play(Rotate(torus,angle=.5,axis=UP),run_time=1.3)
        self.clear_body(.5)
        a=plane(-3.6,scale=.9)
        c=ParametricFunction(lambda u:a.c2p(np.cos(u),np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
        p=a.plot(lambda x:x*x,x_range=[-1.5,1.5],color=GOLD,stroke_width=3)
        self.play(FadeIn(a),Create(c),Create(p),run_time=.8)
        xx=np.sqrt((np.sqrt(5)-1)/2); yy=xx*xx
        self.play(FadeIn(VGroup(*[Dot(a.c2p(x,yy),color=ORANGE,radius=.09) for x in [-xx,xx]])),
                  Write(eq('x^2+y^2-1=0',3.1,1.4,34,CYAN)),Write(eq('y-x^2=0',3.1,.5,34,GOLD)),run_time=.8)
        self.play(GrowArrow(Arrow([3.1,.0,0],[3.1,-.85,0],buff=0,color=MUTED)),FadeIn(t('변수 소거',4.5,-.4,22,MUTED)),run_time=.6)
        self.play(Write(eq('x^4+x^2-1=0',3.1,-1.5,36,ORANGE)),run_time=.8)
    def s06(self):
        e=eq('y^2=x^3-x+1',y=2.7,color=CYAN);field=eq(r'\mathbb R^2',5.5,1.7,36)
        a=plane(scale=.9);root=-1.324717957244746
        upper=ParametricFunction(lambda u:a.c2p(root+u*u,np.sqrt(max(0,(root+u*u)**3-(root+u*u)+1))),t_range=[0,np.sqrt(2-root),.015],color=CYAN,stroke_width=3)
        # Restrict y to the body region while retaining the real root and both branches.
        upper=ParametricFunction(lambda u:a.c2p(root+u*u,np.sqrt(max(0,(root+u*u)**3-(root+u*u)+1))),t_range=[0,1.62,.012],color=CYAN,stroke_width=3)
        lower=upper.copy().flip(RIGHT,about_point=a.c2p(0,0));curve=VGroup(upper,lower)
        self.add(e,field,a);self.play(Create(curve),run_time=1.2);self.to(32)
        fa,grid,pts=finite()
        self.play(FadeOut(a),FadeOut(curve),Transform(field,eq(r'\mathbb F_5^2',5.5,1.7,36)),FadeIn(grid),run_time=1)
        self.play(LaggedStart(*[FadeIn(d) for d in pts],lag_ratio=.12),run_time=1.2);self.to(36)
        P,Q=Dot(fa.c2p(0,1),color=GOLD,radius=.11),Dot(fa.c2p(1,1),color=GOLD,radius=.11)
        self.play(FadeIn(P),FadeIn(Q),FadeIn(eq('P',-2.5,-.65,24,GOLD)),FadeIn(eq('Q',-1.1,-.65,24,GOLD)),run_time=.4)
        self.play(Create(DashedLine(fa.c2p(0,1),fa.c2p(4,1),color=GOLD)),run_time=.5)
        self.play(Create(DashedLine(fa.c2p(4,1),fa.c2p(4,4),color=ORANGE)),FadeIn(Dot(fa.c2p(4,4),color=ORANGE,radius=.12)),run_time=.5)
        self.play(FadeIn(eq('P+Q=(4,4)',4.9,-.3,30,ORANGE)),run_time=.4)
    def s07(self):
        A=t('Alice',-4.5,1.9,28,MUTED);B=t('Bob',4.5,1.9,28,MUTED)
        self.add(A,B,eq('a',-4.5,.9,44,CYAN),eq('b',4.5,.9,44,GOLD))
        self.play(GrowArrow(Arrow([-3.6,1.2,0],[3.6,1.2,0],color=CYAN,buff=0)),FadeIn(eq('aP',0,1.55,30,CYAN)),run_time=.6)
        self.play(GrowArrow(Arrow([3.6,.4,0],[-3.6,.4,0],color=GOLD,buff=0)),FadeIn(eq('bP',0,.05,30,GOLD)),run_time=.6)
        self.play(Create(Line([-4.5,.2,0],[-1,-1.2,0],color=MUTED)),Create(Line([4.5,.2,0],[1,-1.2,0],color=MUTED)),Write(eq('a(bP)=b(aP)=abP',0,-1.65,37,GREEN)),run_time=.8)
        self.to(42.6);self.clear_body(.4)
        z=eq(r'\mathbb Z',y=2.6,size=46);sp=spectrum(y=.1)
        self.play(FadeIn(z),run_time=.3)
        self.play(LaggedStart(*[FadeIn(m) for m in sp],lag_ratio=.035),run_time=1)
        name=eq(r'\operatorname{Spec}(\mathbb Z)',y=-2.15,size=37)
        self.play(Write(name),FadeIn(t('특수화 관계 · 소수의 일부만 표시',4.7,-2.45,17,MUTED)),run_time=.5)
        self.to(46.5)
        self.clear_body(.3)
        self.play(FadeIn(initial(-4.6,.55)),FadeIn(spectrum(4.6,.5,.55)),
                  FadeIn(eq(r'\longleftrightarrow',0,.6,60,MUTED)),FadeIn(t('대수기하학',0,-1.35,43)),
                  FadeIn(t('Algebraic Geometry',0,-2,23,MUTED)),run_time=.5)

class Shot01(IntroScene):shot=0
class Shot02(IntroScene):shot=1
class Shot03(IntroScene):shot=2
class Shot04(IntroScene):shot=3
class Shot05(IntroScene):shot=4
class Shot06(IntroScene):shot=5
class Shot07(IntroScene):shot=6
