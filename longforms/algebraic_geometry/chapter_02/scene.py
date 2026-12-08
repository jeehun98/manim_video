"""User-timed 92-second chapter with independently replaceable shots."""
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

def circle(a,r=1):return ParametricFunction(lambda u:a.c2p(r*np.cos(u),r*np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
def solution_points(a,n=64):return VGroup(*[Dot(a.c2p(np.cos(u),np.sin(u)),radius=.037,color=CYAN) for u in np.linspace(0,TAU,n,endpoint=False)])
def conic(a,value):
    # Parameterize by y so the a=0 degeneration remains exact and stable.
    lim=min(2.35,1/np.sqrt(value)) if value>0 else 2.35
    ys=np.linspace(-lim,lim,161)
    g=VGroup()
    for sign in [-1,1]:
        pts=[a.c2p(sign*np.sqrt(max(0,1-value*y*y)),y) for y in ys]
        m=VMobject(color=CYAN,stroke_width=3);m.set_points_as_corners(pts);g.add(m)
    return g

def cusp(a):return ParametricFunction(lambda u:a.c2p(u*u,u**3),t_range=[-1.3,1.3,.012],color=CYAN,stroke_width=3)
def lemniscate(a):return ParametricFunction(lambda u:a.c2p(np.cos(u)/(1+np.sin(u)**2),np.sin(u)*np.cos(u)/(1+np.sin(u)**2)),t_range=[0,TAU,.015],color=CYAN,stroke_width=3)
def project(v,angle=.55,scale=1.6,center=(0,0)):
    x,y,z=v;c,s=np.cos(angle),np.sin(angle)
    xx=c*x-s*y;yy=s*x+c*y
    return np.array([center[0]+scale*xx,center[1]+scale*(.42*yy+.907524*z),0])
def projected_curve(func,lo=0,hi=TAU,angle=.55,scale=1.6,center=(0,0),color=CYAN,width=1.3):
    return ParametricFunction(lambda u:project(func(u),angle,scale,center),t_range=[lo,hi,.045],color=color,stroke_width=width)
def space_axes(angle=.55,scale=1.6,center=(0,0)):
    g=VGroup()
    for i,label in enumerate('xyz'):
        v=np.zeros(3);v[i]=1.2
        g.add(Line(project(-v,angle,scale,center),project(v,angle,scale,center),color=MUTED,stroke_width=1,stroke_opacity=.65))
        pos=project(v*1.12,angle,scale,center)
        g.add(eq(label,pos[0],pos[1],23,GOLD if i==2 else MUTED))
    return g

def sphere_wire(angle=.55,scale=1.8,center=(0,0),heights=None):
    g=VGroup()
    for h in (np.linspace(-.9,.9,9) if heights is None else heights):
        r=np.sqrt(max(0,1-h*h))
        g.add(projected_curve(lambda u:np.array([r*np.cos(u),r*np.sin(u),h]),angle=angle,scale=scale,center=center))
    for theta in np.linspace(0,PI,8,endpoint=False):
        g.add(projected_curve(lambda u:np.array([np.cos(theta)*np.cos(u),np.sin(theta)*np.cos(u),np.sin(u)]),angle=angle,scale=scale,center=center))
    return g

def torus_wire(angle=.55,scale=1.15,center=(0,0)):
    g=VGroup();R,r=1.4,.45
    for v in np.linspace(0,TAU,10,endpoint=False):
        g.add(projected_curve(lambda u:np.array([(R+r*np.cos(v))*np.cos(u),(R+r*np.cos(v))*np.sin(u),r*np.sin(v)]),angle=angle,scale=scale,center=center))
    for u in np.linspace(0,TAU,18,endpoint=False):
        g.add(projected_curve(lambda v:np.array([(R+r*np.cos(v))*np.cos(u),(R+r*np.cos(v))*np.sin(u),r*np.sin(v)]),angle=angle,scale=scale,center=center))
    return g

def intersection_state(radius=1):
    a=plane(-3.7,.1,.85);c=circle(a,radius);l=a.plot(lambda x:x,x_range=[-2.4,2.4],color=GOLD,stroke_width=3)
    q=radius/np.sqrt(2);pts=VGroup(*[Dot(a.c2p(x,x),radius=.085,color=ORANGE) for x in [-q,q]])
    return a,c,l,pts

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 2',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        a=plane(scale=.85);c=circle(a)
        e=eq('x^2+y^2-1=0',y=2.6,size=40,color=CYAN)
        self.add(a,c,e)
        self.play(a.animate.shift(LEFT*3.4),c.animate.shift(LEFT*3.4).set_stroke(opacity=.2),Transform(e,eq('f(x,y)=x^2+y^2-1',3.2,1.8,38)),run_time=.8)
        self.play(FadeIn(eq(r'(x,y)\in\mathbb R^2',3.2,.4,35,CYAN)),run_time=.5)
    def s02(self):
        a=plane(-3.4,scale=.85);self.add(a,circle(a).set_stroke(opacity=.2),eq('f(x,y)=x^2+y^2-1',3.2,1.8,38))
        for point,expr,yy,color in [((0,0),'f(0,0)=-1',.65,ORANGE),((.5,.5),'f(0.5,0.5)=-0.5',-.25,ORANGE),((1,0),'f(1,0)=0',-1.15,GREEN)]:
            dot=Dot(a.c2p(*point),color=color,radius=.08)
            self.play(FadeIn(dot),Write(eq(expr,3.2,yy,31,color)),run_time=.7)
            if color!=GREEN:self.play(dot.animate.set_color(DIM),run_time=.25)
        dots=solution_points(a,8)
        self.play(LaggedStart(*[FadeIn(d) for d in dots],lag_ratio=.07),FadeIn(eq('f(x,y)=0',3.2,-2.2,36,GREEN)),run_time=1)
    def s03(self):
        a=plane(scale=1.05);dots=solution_points(a,8)
        self.add(a,dots,eq('x^2+y^2-1=0',y=2.7,size=40,color=CYAN))
        label=t('해의 일부: 8개 점',4.8,1.8,23,MUTED);self.add(label)
        for n,duration in [(16,1),(64,1.5)]:
            self.play(Transform(dots,solution_points(a,n)),Transform(label,t(f'해의 일부: {n}개 점',4.8,1.8,23,MUTED)),run_time=duration)
        self.play(Create(circle(a)),dots.animate.set_opacity(.3),Transform(label,t('모든 실수 해의 집합',4.8,1.8,23,MUTED)),run_time=1.2)
        self.play(Create(DashedLine(a.c2p(0,0),a.c2p(np.sqrt(.5),np.sqrt(.5)),color=GOLD)),FadeIn(eq('r=1',2.1,.4,30,GOLD)),run_time=.6)
    def s04(self):
        a=plane(scale=.95);self.add(a,circle(a))
        e=eq('x^2+1y^2=1',y=2.7,size=42);self.add(e)
        self.play(TransformMatchingTex(e,eq('x^2+ay^2=1',y=2.7,size=42,color=GOLD)),FadeIn(t('계수 a',4.5,1.6,26,GOLD)),run_time=.8)
    def s05(self):
        a=plane(scale=.95);v=ValueTracker(1);g=always_redraw(lambda:conic(a,v.get_value()))
        value=DecimalNumber(1,num_decimal_places=2,font_size=34,color=GOLD).move_to([4.8,.7,0]);value.add_updater(lambda m:m.set_value(v.get_value()))
        self.add(a,g,eq('x^2+ay^2=1',y=2.7,size=42,color=GOLD),t('계수 a',4.8,1.6,26,GOLD),value)
        label=t('원',4.8,-.3,28);ell=t('타원',4.8,-.3,28);parallel=t('두 평행선',4.8,-.3,28);hyp=t('쌍곡선',4.8,-.3,28);self.add(label);self.to(21)
        self.play(v.animate.set_value(.4),FadeOut(label),FadeIn(ell),run_time=1.5,rate_func=linear)
        self.play(v.animate.set_value(0),FadeOut(ell),FadeIn(parallel),run_time=1,rate_func=linear)
        self.to(24)
        self.play(v.animate.set_value(-1),FadeOut(parallel),FadeIn(hyp),run_time=1.8,rate_func=linear)
        value.clear_updaters();g.clear_updaters()
    def s06(self):
        a=plane(scale=.95);c=conic(a,-1);e=eq('x^2-y^2=1',y=2.7,size=42)
        self.add(a,c,e)
        self.play(Transform(e,eq('y^2-x^3=0',y=2.7,size=42,color=GOLD)),FadeIn(t('2차 → 3차',4.8,1.6,29,GOLD)),c.animate.set_stroke(opacity=.15),run_time=1)
    def s07(self):
        a=plane(scale=.95);self.add(a,eq('y^2-x^3=0',y=2.7,size=42,color=GOLD))
        up=ParametricFunction(lambda u:a.c2p((1.3-u)**2,(1.3-u)**3),t_range=[0,1.3,.01],color=CYAN,stroke_width=3)
        down=ParametricFunction(lambda u:a.c2p((1.3-u)**2,-(1.3-u)**3),t_range=[0,1.3,.01],color=CYAN,stroke_width=3)
        self.play(Create(up),Create(down),run_time=2)
        self.play(FadeIn(Dot(a.c2p(0,0),color=ORANGE,radius=.09)),Create(Circle(radius=.22,color=ORANGE,stroke_width=1.4).move_to(a.c2p(0,0))),FadeIn(t('첨점',-3.6,1.3,30,ORANGE)),Create(Line([-2.8,1.1,0],a.c2p(0,0)+LEFT*.25,color=ORANGE,stroke_width=1)),run_time=.8)
        self.play(FadeIn(eq(r'(x,y)=(t^2,t^3)',y=-2.5,size=33)),run_time=.7)
    def s08(self):
        a=plane(scale=1.5);e=eq('(x^2+y^2)^2=x^2-y^2',y=2.7,size=38)
        # Keep the display within the body region with a custom square-unit grid.
        a=NumberPlane(x_range=[-1.8,1.8,.5],y_range=[-1,1,.5],x_length=9,y_length=5,background_line_style={'stroke_color':DIM,'stroke_opacity':.35,'stroke_width':1},axis_config={'stroke_color':MUTED,'include_ticks':False,'stroke_width':1}).move_to([0,.1,0])
        self.add(e)
        self.play(Write(eq('x^4+2x^2y^2+y^4=x^2-y^2',y=1.1,size=36,color=GOLD)),run_time=1)
        self.to(39)
        self.clear_body(.4);self.add(e,a)
        self.play(Create(lemniscate(a)),run_time=2)
        self.play(FadeIn(Dot(a.c2p(0,0),color=ORANGE,radius=.08)),FadeIn(t('자기교차',y=-2.5,size=25,color=ORANGE)),run_time=.3)
        self.to(44)
        self.clear_body(.4)
        curves=[]
        for i,kind in enumerate(['circle','cusp','lem']):
            ax=plane([-4.8,0,4.8][i],.2,.55)
            cu=circle(ax) if kind=='circle' else cusp(ax) if kind=='cusp' else lemniscate(ax)
            curves.append(VGroup(ax,cu,t(['2차 · 원','3차 · 첨점','4차 · 자기교차'][i],[-4.8,0,4.8][i],-1.65,25)))
        self.play(FadeIn(VGroup(*curves)),run_time=.6)
    def s09(self):
        a=plane(scale=.85);c=circle(a);e=eq('f(x,y)=0',y=2.7,size=42)
        self.add(a,c,e)
        self.play(Transform(e,eq('f(x,y,z)=0',y=2.7,size=42,color=GOLD)),FadeOut(a),Transform(c,projected_curve(lambda u:np.array([np.cos(u),np.sin(u),0]),scale=1.8,width=3)),FadeIn(space_axes(scale=1.8)),run_time=1.5)
        self.play(FadeIn(eq(r'\mathbb R^2\longrightarrow\mathbb R^3',y=-2.5,size=36)),run_time=.7)
    def s10(self):
        self.add(space_axes(scale=1.8),eq('x^2+y^2+z^2=1',y=2.7,size=42,color=GOLD))
        equator=projected_curve(lambda u:np.array([np.cos(u),np.sin(u),0]),scale=1.8,width=3)
        self.add(equator)
        rings=sphere_wire(scale=1.8)
        self.play(LaggedStart(*[Create(r) for r in rings],lag_ratio=.05),equator.animate.set_stroke(opacity=.3),run_time=1.5)
        h=ValueTracker(-.8)
        cut=always_redraw(lambda:projected_curve(lambda u:np.array([np.sqrt(1-h.get_value()**2)*np.cos(u),np.sqrt(1-h.get_value()**2)*np.sin(u),h.get_value()]),scale=1.8,color=GOLD,width=3))
        number=DecimalNumber(-.8,num_decimal_places=2,font_size=30,color=GOLD).move_to([4.9,.7,0]);number.add_updater(lambda m:m.set_value(h.get_value()))
        self.add(cut,number,t('단면 높이 z',4.9,1.5,24,GOLD))
        self.play(h.animate.set_value(0),run_time=1,rate_func=linear)
        self.play(h.animate.set_value(.8),run_time=1,rate_func=linear)
        self.play(FadeIn(eq('x^2+y^2=1-z^2',y=-2.5,size=34)),run_time=.5)
        cut.clear_updaters();number.clear_updaters()
    def s11(self):
        eqs=eq('x^2+y^2+z^2=1',y=2.7,size=38);sphere=sphere_wire(scale=1.8);self.add(eqs,sphere)
        self.play(FadeOut(sphere),Transform(eqs,eq('(x^2+y^2+z^2+R^2-r^2)^2=4R^2(x^2+y^2)',y=2.7,size=30)),run_time=.6)
        angle=ValueTracker(.55);torus=always_redraw(lambda:torus_wire(angle.get_value(),scale=1.25))
        self.play(FadeIn(torus),run_time=.5)
        self.play(angle.animate.set_value(1.1),run_time=1.5,rate_func=linear)
        self.play(FadeIn(eq(r'x^2y^2,\quad y^2z^2,\quad z^2x^2',y=-2.35,size=34,color=GOLD)),run_time=.6)
        self.to(65);torus.clear_updaters();self.clear_body(.4)
        self.play(FadeIn(sphere_wire(scale=1.65,center=(-3.8,.4))),FadeIn(torus_wire(scale=1,center=(3.8,.4))),run_time=.5)
        self.play(FadeIn(t('구면 · 2차',-3.8,-1.9,27)),FadeIn(t('원환면 · 4차',3.8,-1.9,27)),run_time=.4)
    def s12(self):
        a=plane(-3.7,.45,.65);c=circle(a)
        b=plane(3.7,.45,.65);bc=circle(b);line=b.plot(lambda x:x,x_range=[-2,2],color=GOLD,stroke_width=2.5)
        self.add(a,c,eq('f=0',-3.7,-1.45,32,CYAN),b,bc,line,eq('f=g=0',3.7,-1.45,32,GREEN))
        q=1/np.sqrt(2)
        self.play(bc.animate.set_stroke(opacity=.3),line.animate.set_stroke(opacity=.3),FadeIn(VGroup(*[Dot(b.c2p(x,x),color=GREEN,radius=.09) for x in [-q,q]])),run_time=.8)
        self.play(Write(eq(r'V(f_1,\ldots,f_m)=\{p\in\mathbb R^n\mid f_1(p)=\cdots=f_m(p)=0\}',y=-2.2,size=27)),run_time=1)
        self.play(FadeIn(t('모든 방정식의 공통해',y=2.7,size=28)),run_time=.5)
    def s13(self):
        a=plane(-3.5,scale=1);dots=solution_points(a,64);self.add(a,dots,circle(a).set_stroke(opacity=.3))
        rows=[r'(1,0)',r'(0,1)',r'(\sqrt2/2,\sqrt2/2)',r'(-1,0)',r'p_1,p_2,p_3,\ldots']
        for i,lab in enumerate(rows):self.play(FadeIn(eq(lab,3.4,1.8-i*.8,30,CYAN)),run_time=.5)
        self.play(Transform(dots,solution_points(a,128)),FadeIn(t('해를 하나씩 기록한다면…',3.4,-2.45,25,MUTED)),run_time=1)
    def s14(self):
        a=plane(-3.5,scale=1);self.add(a,solution_points(a,128),circle(a).set_stroke(opacity=.3))
        listing=eq(r'p_1,p_2,p_3,\ldots',3.4,.4,36);self.add(listing)
        self.play(Transform(listing,eq('x^2+y^2-1=0',3.4,.4,42,GOLD)),GrowArrow(Arrow([-.5,.4,0],[1,.4,0],buff=0,color=GOLD)),run_time=1)
        self.play(FadeIn(t('하나의 다항식으로 정확히 정의',3.4,-1.1,26,GOLD)),run_time=.6)
    def s15(self):
        a,c,l,pts=intersection_state(1);self.add(a,c)
        question=t('교점은 어디에, 몇 개 있을까?',3.2,1.4,28)
        self.play(Create(l),FadeIn(pts),FadeIn(question),run_time=1)
        self.to(87)
        newc=circle(a,2);q=np.sqrt(2);newpts=VGroup(*[Dot(a.c2p(x,x),color=ORANGE,radius=.085) for x in [-q,q]])
        self.play(Transform(c,newc),Transform(pts,newpts),FadeOut(question),Write(eq('f=x^2+y^2-4',3.3,1.4,36,CYAN)),Write(eq('g=y-x',3.3,.3,36,GOLD)),run_time=1)
        self.play(GrowArrow(Arrow([-.8,.7,0],[1,.7,0],buff=0,color=MUTED)),FadeIn(t('대수적 구조를 연구한다면?',3.3,-1.3,27)),run_time=.6)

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
