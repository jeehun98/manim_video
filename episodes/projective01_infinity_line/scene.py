"""User-timed 173-second chapter with independently replaceable sentence shots."""
import os, sys, json, math, hashlib
from pathlib import Path
import numpy as np
from manim import *

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from quantum_series.shared.theme import text
TEX=ROOT/'.tools/TinyTeX/TinyTeX/bin/windows'
if TEX.exists(): os.environ['PATH']=str(TEX)+os.pathsep+os.environ.get('PATH','')
config.frame_width,config.frame_height=9,16
config.pixel_width,config.pixel_height=(360,640) if os.getenv('QCS_PREVIEW')=='1' else (1080,1920)
config.frame_rate=30
config.tex_dir=ROOT/'media/projective01_infinity_line/tex'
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
def t(s,x=0,y=0,size=30,color=INK,width=7.4):return text(s,x,y,size,color,width)
def eq(s,x=0,y=0,size=38,color=INK):
    return MathTex(s,font_size=size,color=color).move_to([x,y,0])


from episodes.projective01_infinity_line.math_utils import direction,disk
PURPLE='#ab90df'
def T(s,y=0,size=29,color=INK,x=0):return t(s,x,y,size,color,7.4)
def E(s,y=0,size=39,color=INK,x=0):
    m=eq(s,x,y,size,color)
    if m.width>7.5:m.scale_to_fit_width(7.5)
    return m

def aff(theta=PI/4,bs=(-1,1),y=1.1,size=6.4):
    a=NumberPlane(x_range=[-3,3,1],y_range=[-3,3,1],x_length=size,y_length=size,background_line_style={'stroke_color':DIM,'stroke_opacity':.4,'stroke_width':1},axis_config={'include_ticks':False,'stroke_color':MUTED,'stroke_width':1}).move_to([0,y,0])
    d=direction(theta)[:2];n=np.array([-d[1],d[0]]);lines=VGroup()
    for i,b in enumerate(bs):
        lo,hi=-20.,20.
        for j in range(2):
            if abs(d[j])>1e-8:
                aa,bb=sorted([(-2.8-b*n[j])/d[j],(2.8-b*n[j])/d[j]]);lo=max(lo,aa);hi=min(hi,bb)
        lines.add(Line(a.c2p(*(lo*d+b*n)),a.c2p(*(hi*d+b*n)),color=CYAN if i%2==0 else GOLD,stroke_width=3))
    return a,lines

def P(v,center=(0,.5),scale=.85):
    X,Y,Z=v
    return np.array([center[0]+scale*(.9*X-.25*Y),center[1]+scale*(.15*X+.3*Y+1.2*Z),0.])
def level(z=0,center=(0,.5),scale=.85,color=PURPLE):
    return Polygon(*[P((x,y,z),center,scale) for x,y in [(-2,-2),(2,-2),(2,2),(-2,2)]],stroke_color=color,stroke_width=1.4,fill_color=color,fill_opacity=.09)
def axes3(center=(0,.5),scale=.85):
    return VGroup(*[Line(P(-2.2*np.eye(3)[i],center,scale),P(2.5*np.eye(3)[i],center,scale),color=DIM,stroke_width=1.4) for i in range(3)],Dot(P((0,0,0),center,scale),color=INK,radius=.06))
def coneplane(sign=1,center=(0,.5),scale=.85):
    return Polygon(*[P((u,u+sign*v,v),center,scale) for u,v in [(-2,-1.4),(2,-1.4),(2,1.5),(-2,1.5)]],stroke_color=CYAN if sign==1 else GOLD,stroke_width=1.4,fill_color=CYAN if sign==1 else GOLD,fill_opacity=.16)
def ray(v=(1,2,1),lo=-1.1,hi=2.1,center=(0,.5),scale=.85):return Line(P(np.array(v)*lo,center,scale),P(np.array(v)*hi,center,scale),color=GREEN,stroke_width=3.5)
def spatial():return VGroup(level(0),level(1,color=CYAN),axes3(),E('Z=1',1.3,25,CYAN,2.8),E('Z=0',.25,25,PURPLE,2.8))
def planes():return VGroup(level(0),coneplane(1),coneplane(-1),axes3())
def circle_model(theta=PI/4,y=.5):
    group=VGroup(Ellipse(width=6.4,height=2.5,color=PURPLE,stroke_width=2).move_to([0,y,0]))
    for angle in np.linspace(0,PI,8,endpoint=False):group.add(Line([-3.2*np.cos(angle),y-1.25*np.sin(angle),0],[3.2*np.cos(angle),y+1.25*np.sin(angle),0],color=PURPLE,stroke_opacity=.35,stroke_width=1))
    ends=[np.array([sgn*3.2*np.cos(theta),y+sgn*1.25*np.sin(theta),0]) for sgn in [-1,1]]
    group.add(Line(*ends,color=GREEN,stroke_width=3),*[Dot(v,color=GREEN,radius=.09) for v in ends],Dot([0,y,0],radius=.055,color=MUTED))
    return group

def disk_curve(b,theta=PI/4,center=(0,1),radius=3.1,color=CYAN):
    d=direction(theta);n=direction(theta+PI/2)
    def f(u):
        v=(-d if u<=-PI/2+1e-6 else d if u>=PI/2-1e-6 else disk(*(np.tan(u)*d+b*n)[:2]))
        return radius*v+np.array([*center,0.])
    return ParametricFunction(f,t_range=[-PI/2,PI/2,.018],color=color,stroke_width=2.3)
def disk_scene(parallel=True):
    center=(0,1);r=3.1;g=VGroup(Circle(radius=r,color=PURPLE,stroke_width=2).move_to([0,1,0]))
    for angle in [0,PI/2]:
        for b in [-2,-1,0,1,2]:g.add(disk_curve(b,angle,center,r,DIM).set_stroke(width=.8,opacity=.5))
    g.add(disk_curve(.65,PI/4,center,r,CYAN),disk_curve(-.65,PI/4 if parallel else -PI/4,center,r,GOLD))
    if parallel:
        for sg in [-1,1]:g.add(Dot([sg*r/np.sqrt(2),1+sg*r/np.sqrt(2),0],radius=.10,color=GREEN))
    else:g.add(Dot(r*disk(-np.sqrt(2)*.65,0)+np.array([0,1,0]),radius=.10,color=GREEN))
    return g

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start']
        self.add(T('PROJECTIVE GEOMETRY',7.4,17,MUTED).set_z_index(70),T(self.info['title'],6.5,32).set_z_index(70))
        words=DATA['sentences'][self.shot]['text'].split();lines=[];line=''
        for w in words:
            if len(line)+len(w)+1>26:lines.append(line);line=w
            else:line=(line+' '+w).strip()
        lines.append(line);cap=T('\n'.join(lines),-6,27).set_z_index(60)
        assert cap.get_bottom()[1]>-7.3 and cap.get_top()[1]<-4.7
        self.add(Rectangle(width=9,height=2.7,stroke_width=0,fill_color=config.background_color,fill_opacity=1).move_to([0,-6.1,0]).set_z_index(50),cap)
        self.audit=[dict(sentence=self.shot+1,left=float(cap.get_left()[0]),right=float(cap.get_right()[0]),bottom=float(cap.get_bottom()[1]),top=float(cap.get_top()[1]))]
    def body(self):return [m for m in self.mobjects if m.z_index<40]
    def play(self,*args,**kwargs):
        super().play(*args,**kwargs)
        for m in self.body():
            if not m.width or not m.height:continue
            assert m.get_left()[0]>-4.3 and m.get_right()[0]<4.3,(self.shot,'x',m)
            assert m.get_bottom()[1]>-4.65 and m.get_top()[1]<5.8,(self.shot,'y',m,m.get_bottom(),m.get_top())
    def to(self,target):
        frames=round((target-self.offset-self.time)*30)
        if frames<0:raise RuntimeError(f'Overrun {target}')
        if frames:self.wait(frames/30,frozen_frame=False)
    def construct(self):
        getattr(self,'s'+self.info['id'])();self.to(self.info['end'])
        out=Path(os.getenv('QCS_AUDIT_DIR',str(HERE/'audit')));out.mkdir(parents=True,exist_ok=True)
        (out/(self.info['id']+'.json')).write_text(json.dumps(self.audit),encoding='utf-8')
    def s01(self):
        a,l=aff();self.play(Create(a),Create(l),run_time=1)
        self.play(FadeIn(T('사영기하학',-3.3,36,GREEN)),run_time=.6)
    def s02(self):
        self.add(disk_scene());self.play(FadeIn(T('무한원점',4.7,32,GREEN)),FadeIn(E(r'\ell_\infty',-2.7,45,PURPLE)),FadeIn(T('경계의 대척점은 같은 점',-3.6,25,MUTED)),run_time=.8)
    def s03(self):
        self.add(E(r'[X:Y:Z]',2.5,60,GREEN));self.play(FadeIn(T('무한히 멀리 있는 점을',.5,32)),FadeIn(T('어떻게 좌표로 표현할까?',-.6,32)),run_time=.8)
    def s04(self):
        rails=VGroup(Line([-1.1,-2.5,0],[-1.1,4,0],color=MUTED,stroke_width=5),Line([1.1,-2.5,0],[1.1,4,0],color=MUTED,stroke_width=5),*[Line([-1.4,y,0],[1.4,y,0],color=DIM,stroke_width=4) for y in np.linspace(-2.5,4,12)])
        self.play(Create(rails),run_time=1);self.play(FadeIn(E(r'd=\text{constant}',-3.5,36,GREEN)),run_time=.6)
    def s05(self):
        vp=np.array([0,4,0]);g=VGroup(Line([-2.6,-2.5,0],vp,color=MUTED,stroke_width=4),Line([2.6,-2.5,0],vp,color=MUTED,stroke_width=4))
        for k in np.geomspace(.035,1,13):
            y=4-6.5*k;g.add(Line([-2.6*k,y,0],[2.6*k,y,0],color=DIM,stroke_width=3))
        self.play(Create(g),run_time=1);self.play(FadeIn(Dot(vp,color=GREEN,radius=.1)),FadeIn(T('소실점',4.6,28,GREEN)),FadeIn(T('실제 간격은 일정 · 보이는 간격은 감소',-3.5,24)),run_time=.7)
    def s06(self):
        a,l=aff(bs=(1/np.sqrt(2),-1/np.sqrt(2)));self.add(a);self.play(Create(l),run_time=.8)
        self.play(Write(E('y=x+1',-2.7,40,CYAN)),Write(E('y=x-1',-3.6,40,GOLD)),run_time=.7)
    def s07(self):
        self.add(E('y=x+1',3.7,42,CYAN),E('y=x-1',2.4,42,GOLD))
        self.play(Write(E('x+1=x-1',.8,47)),run_time=.7);self.play(Write(E('1=-1',-.8,55,ORANGE)),FadeIn(T('기존 좌표평면에는 교점이 없다',-2.5,28)),run_time=.7)
    def s08(self):
        self.play(FadeIn(spatial()),run_time=.7)
        self.play(Write(E(r'x=\frac XZ,\quad y=\frac YZ',-2.6,45,GREEN)),FadeIn(E(r'Z\ne0',-3.7,33,MUTED)),run_time=.8)
    def s09(self):
        self.add(spatial());pos=P((1,2,1))
        self.play(FadeIn(Dot(pos,color=GREEN,radius=.1)),FadeIn(E('(1,2,1)',2.8,37,GREEN)),run_time=.7)
        self.play(Write(E(r'(x,y)=(1,2)\longmapsto[1:2:1]',-2.8,35)),FadeIn(T('Z=1에서 기존 평면을 표현',-3.8,25,MUTED)),run_time=.7)
    def s10(self):
        self.add(spatial(),Dot(P((1,2,1)),color=GREEN,radius=.1));self.play(Create(ray()),run_time=.8);self.play(FadeIn(E(r'\lambda(1,2,1)',-2.8,43,GREEN)),run_time=.5)
    def s11(self):
        c=(0,-1.4);stack=VGroup()
        for z in [1,2,3]:
            stack.add(Polygon(*[P((z+dx,2*z+dy,z),c,.85) for dx,dy in [(-1.3,-1.2),(1.3,-1.2),(1.3,1.2),(-1.3,1.2)]],stroke_color=CYAN,stroke_width=1.2,fill_color=CYAN,fill_opacity=.09),Dot(P((z,2*z,z),c,.85),color=GREEN,radius=.055))
            pos=P((z,2*z,z),c,.85);stack.add(E(f'Z={z}',pos[1],23,CYAN,pos[0]+1.55))
        self.add(axes3(c,.85),stack,ray(lo=-1,hi=3.1,center=c,scale=.85))
        dot=Dot(P((1,2,1),c,.85),color=GOLD,radius=.1);self.add(dot)
        label=None
        for k in [1,2,3,-1]:
            new=E(fr'({k},{2*k},{k})\mapsto\left(\frac{{{k}}}{{{k}}},\frac{{{2*k}}}{{{k}}}\right)=(1,2)',-3.7,31,GREEN)
            animations=[dot.animate.move_to(P((k,2*k,k),c,.85)),FadeIn(new)]
            if label is not None:animations.append(FadeOut(label))
            self.play(*animations,run_time=.7);label=new;self.wait(.4,frozen_frame=False)
    def s12(self):
        self.add(spatial(),ray());self.play(Write(E(r'[1:2:1]=[2:4:2]=[-1:-2:-1]',-2.5,33,GREEN)),FadeIn(E(r'\lambda\ne0',-3.6,35,MUTED)),run_time=.7)
    def s13(self):
        self.add(E(r'[X:Y:Z]',2,61,GREEN));self.play(FadeIn(T('동차좌표',.2,40)),FadeIn(E(r'[X:Y:Z]=[\lambda X:\lambda Y:\lambda Z]',-1.6,33)),FadeIn(E(r'\lambda\ne0,\quad(X,Y,Z)\ne(0,0,0)',-3.2,28,MUTED)),run_time=.7)
    def s14(self):
        self.add(level(0),axes3());self.play(Create(ray((1,1,0),-2.4,2.4)),Write(E('Z=0',-2.8,48,PURPLE)),run_time=.7)
    def s15(self):
        self.add(level(0),axes3(),ray((1,1,0),-2.4,2.4))
        self.play(Write(E(r'\left(\frac X0,\frac Y0\right)\quad\text{undefined}',-2.4,35,ORANGE)),run_time=.7)
        self.play(Write(E('[1:1:0]',-3.5,47,GREEN)),FadeIn(T('Z=1 평면과 만나지 않는 방향',3.8,27)),run_time=.7)
    def s16(self):
        for x,b,col in [(-1.9,1,CYAN),(1.9,-1,GOLD)]:
            self.add(E(f'y=x{b:+}',4,32,col,x))
            self.play(Write(E(fr'\frac YZ=\frac XZ{b:+}',2.1,34,col,x)),run_time=.6)
            self.play(Write(E('Y-X'+('-Z=0' if b==1 else '+Z=0'),-.3,32,col,x)),run_time=.6)
        self.play(FadeIn(T('분모를 제거해 동차방정식으로',-2.8,27)),run_time=.6)
    def s17(self):
        self.play(FadeIn(planes()),run_time=.8)
        self.play(Write(E(r'\Pi_1:Y-X-Z=0',-2.5,35,CYAN)),Write(E(r'\Pi_2:Y-X+Z=0',-3.6,35,GOLD)),run_time=.7)
    def s18(self):
        self.add(planes());self.play(Create(ray((1,1,0),-2.5,2.5)),run_time=.8)
        self.play(Write(E(r'2Z=0\Rightarrow Z=0',-2.5,41,GREEN)),Write(E('Y=X',-3.6,42,GREEN)),run_time=.8)
    def s19(self):
        self.add(level(0),axes3(),ray((1,1,0),-2.6,2.6))
        for k in [-1,1,2]:self.add(Dot(P((k,k,0)),radius=.09,color=GREEN))
        self.play(Write(E(r'[-1:-1:0]=[1:1:0]=[2:2:0]',-2.5,33,GREEN)),FadeIn(T('원점은 제외한다',-3.6,27,ORANGE)),run_time=.8)
    def s20(self):
        self.add(circle_model(),E('[1:1:0]',3.5,53,GREEN));self.play(FadeIn(T('두 평행선이 공유하는 무한원점',-2.6,29)),FadeIn(T('두 경계점은 하나의 사영점',-3.6,25,MUTED)),run_time=.7)
    def s21(self):
        a,l=aff(bs=[-1.5,-.75,0,.75,1.5]);self.play(Create(a),Create(l),run_time=1);self.play(Write(E('y=x+b',-3.4,43)),run_time=.6)
    def s22(self):
        self.add(E('y=mx+b',4.5,44,GOLD));self.play(Write(E('Y-mX-bZ=0',2.8,43)),run_time=.8)
        self.play(Write(E(r'Z=0\Rightarrow Y=mX',.7,41,GREEN)),run_time=.8)
        self.play(Write(E(r'P_\infty=[1:m:0]',-1.2,45,GREEN)),FadeIn(T('절편 b는 사라지고 기울기 m만 남는다',-3.1,26)),run_time=.8)
    def s23(self):
        self.add(planes(),ray((1,1,0),-2.5,2.5));self.play(Write(E(r'Y-X-bZ=0\quad\Longrightarrow\quad[1:1:0]',-2.6,32,GREEN)),FadeIn(T('위치가 달라도 같은 방향이면 같은 점',-3.7,26)),run_time=.7)
    def rotating(self,start,end,duration):
        theta=ValueTracker(start)
        family=always_redraw(lambda:VGroup(*aff(theta.get_value(),[-1.2,0,1.2],y=3,size=3.5)))
        model=always_redraw(lambda:circle_model(theta.get_value(),-.9))
        self.add(family,model,E(r'[\cos\theta:\sin\theta:0]',-3.5,34,GREEN))
        self.play(theta.animate.set_value(end),run_time=duration,rate_func=linear)
        family.clear_updaters();model.clear_updaters()
    def s24(self):self.rotating(0,PI/2,2.8)
    def s25(self):
        self.rotating(PI/2,PI,4.5)
        self.play(FadeIn(T('0°와 180°는 같은 방향의 사영점',-4.25,22,MUTED)),run_time=.4)
    def s26(self):
        self.add(circle_model(),E(r'\ell_\infty=\{[X:Y:0]:(X,Y)\ne(0,0)\}',3.5,30,PURPLE),T('무한원선',-2.5,38,PURPLE),E(r'\ell_\infty\cong\mathbb{RP}^1',-3.6,36))
    def s27(self):
        self.play(FadeIn(disk_scene()),run_time=.7)
        self.play(Write(E(r'\mathbb{RP}^2=\mathbb R^2\sqcup\ell_\infty',-2.8,39,GREEN)),FadeIn(T('원판 모형 · 경계의 대척점을 동일시',-3.9,25,PURPLE)),run_time=.7)
    def s28(self):
        self.play(FadeIn(disk_scene(False)),run_time=.7);self.to(154)
        self.play(ReplacementTransform(self.body()[0],disk_scene(True)),run_time=.7)
        self.play(FadeIn(T('서로 다른 두 사영직선의 교점은 하나',-2.8,28,GREEN)),FadeIn(T('경계의 두 표시점은 같은 점',-3.8,24,PURPLE)),run_time=.6)
    def s29(self):
        a,l=aff(y=2.4,size=4.2,bs=[-.7,0,.7]);self.add(a,l)
        self.play(Create(Arrow([0,2.4,0],[1.5,3.9,0],buff=0,color=GREEN)),run_time=.7)
        self.play(Write(E(r'(1,1)\longmapsto[1:1:0]',-1.2,40,GREEN)),FadeIn(T('방향을 새로운 공간의 점으로',-2.8,29)),run_time=.7)
    def s30(self):
        self.add(disk_scene());self.play(FadeIn(E(r'\mathbb R^2\quad+\quad\ell_\infty',-2.5,40)),run_time=.7)
        self.play(FadeIn(T('사영평면',-3.5,39,GREEN)),FadeIn(T('경계의 대척점은 같은 점',4.7,25,PURPLE)),run_time=.7)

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
class Shot24(IntroScene):shot=23
class Shot25(IntroScene):shot=24
class Shot26(IntroScene):shot=25
class Shot27(IntroScene):shot=26
class Shot28(IntroScene):shot=27
class Shot29(IntroScene):shot=28
class Shot30(IntroScene):shot=29
