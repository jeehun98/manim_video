"""User-timed 144-second chapter, independently replaceable sentence shots."""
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
config.tex_dir=ROOT/'media/algebraic_geometry_03/tex'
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

def diagram(x=-3.6,scale=.85,dim=False):
    a=plane(x,scale=scale)
    c=ParametricFunction(lambda u:a.c2p(2*np.cos(u),2*np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
    l=a.plot(lambda x:x,x_range=[-2.5,2.5],color=GOLD,stroke_width=3)
    if dim:c.set_stroke(opacity=.25);l.set_stroke(opacity=.25)
    q=np.sqrt(2);points=VGroup(*[Dot(a.c2p(v,v),radius=.085,color=ORANGE) for v in [-q,q]])
    return a,c,l,points

def functions(x=3.4):return VGroup(eq('f=x^2+y^2-4',x,1.5,36,CYAN),eq('g=y-x',x,.45,36,GOLD))

def generated(a,kind):
    if kind==0:return ParametricFunction(lambda u:a.c2p(.5+np.sqrt(4.5)*np.cos(u),-.5+np.sqrt(4.5)*np.sin(u)),t_range=[0,TAU],color=GREEN,stroke_width=3)
    if kind==1:return VGroup(*[Line(a.c2p(-2.8,z),a.c2p(2.8,z),color=GREEN,stroke_width=3) for z in [-np.sqrt(2),np.sqrt(2)]])
    return VGroup(*[Line(a.c2p(z,-2.3),a.c2p(z,2.3),color=GREEN,stroke_width=3) for z in [-np.sqrt(2),np.sqrt(2)]])

GEN=[r'f+g=x^2+y^2+y-x-4',r'f+(x+y)g=2y^2-4',r'f-(x+y)g=2x^2-4']

def ideal_picture(x=0,scale=1):
    g=VGroup(Ellipse(width=11*scale,height=3.9*scale,color=GREEN,stroke_width=1.8).move_to([x,.25,0]),eq('I=(f,g)',x,1.7*scale,36*scale,GREEN))
    for xx,yy,lab,col in [(-2,1,'f',CYAN),(2,1,'g',GOLD),(-3,-.15,'f+g',INK),(3,-.15,'xf',INK),(-3,-.85,'yg',INK),(3,-.85,'f-xg',INK),(0,-.7,'af+bg',GREEN),(0,-1.3,r'\cdots',MUTED)]:g.add(eq(lab,x+xx*scale,yy*scale,30*scale,col))
    return g

def classes():
    g=VGroup()
    for x,col,items,lab in [(-3.3,CYAN,['x^2','4-y^2','x^2+f','x^2+af'],'[x^2]'),(3.3,GOLD,['1','x^2+y^2-3','1+f','1+bf'],'[1]')]:
        group=VGroup(Ellipse(width=5.4,height=3,color=col,stroke_width=1.4).move_to([x,.65,0]),*[eq(v,x,1.6-i*.63,31,col if i==0 else INK) for i,v in enumerate(items)])
        g.add(group,eq(lab,x,-1.65,37,col),Arrow([x,-.95,0],[x,-1.3,0],buff=0,color=MUTED,stroke_width=2))
    return g

def quotient():return VGroup(eq(r'\mathbb R[x,y]',y=1.7,size=42),eq(r'\mathbb R[C]=\mathbb R[x,y]/(x^2+y^2-4)',y=-.1,size=41,color=GREEN),eq(r'[x^2]=[4-y^2]',y=-1.6,size=39,color=CYAN))

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 3',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        a,c,l,pts=diagram();self.add(a,c,l,pts,functions())
        self.play(Circumscribe(c,color=CYAN,fade_out=True),Circumscribe(l,color=GOLD,fade_out=True),run_time=1)
    def s02(self):
        a,c,l,pts=diagram();self.add(a,c,l,pts)
        self.play(Write(functions()[0]),run_time=1)
        self.play(Write(functions()[1]),FadeIn(eq('f=0',3.4,.9,27,CYAN)),run_time=1)
        self.play(FadeIn(eq('g=0',3.4,-.2,27,GOLD)),Create(DashedLine(a.c2p(0,0),a.c2p(2,0),color=CYAN)),FadeIn(eq('r=2',-2.8,-.25,25,CYAN)),run_time=.8)
    def s03(self):
        a,c,l,pts=diagram();self.add(a,c,l,pts)
        self.play(Write(eq(r'P=(\sqrt2,\sqrt2)',3.4,2.1,32)),Write(eq('f(P)=2+2-4=0',3.4,.9,33,CYAN)),run_time=1)
        self.play(Write(eq(r'g(P)=\sqrt2-\sqrt2=0',3.4,-.3,33,GOLD)),FadeIn(eq('f(P)=g(P)=0',3.4,-1.7,36,GREEN)),run_time=1)
    def s04(self):
        a,c,l,pts=diagram(dim=True);self.add(a,c,l,pts)
        self.play(Write(eq(r'\begin{cases}x^2+y^2-4=0\\y-x=0\end{cases}',3.4,.8,43)),run_time=1)
        self.play(Write(eq(r'V(f)\cap V(g)=V(f,g)',y=-2.5,size=38,color=GREEN)),run_time=1)
    def s05(self):
        a,c,l,pts=diagram(dim=True);self.add(a,c,l,pts,functions())
        self.play(Write(eq('h=af+bg',3.4,-1,43,GREEN)),FadeIn(eq(r'a,b\in\mathbb R[x,y]',3.4,-2.1,29)),run_time=1)
    def s06(self):
        a,c,l,pts=diagram(dim=True);self.add(a,c,l,pts)
        e=eq('h(P)=a(P)f(P)+b(P)g(P)',3.4,1.5,32);self.add(e)
        self.play(Transform(e,eq(r'h(P)=a(P)\cdot0+b(P)\cdot0',3.4,1.5,32,GREEN)),run_time=1)
        self.play(Write(eq('h(P)=0',3.4,.1,45,GREEN)),Write(eq('h(Q)=0',3.4,-1.2,37,GREEN)),run_time=1)
    def s07(self):
        a,c,l,pts=diagram(x=0,scale=.9,dim=True);self.add(a,c,l,pts)
        form=eq(GEN[0],y=2.7,size=35,color=GREEN);curve=generated(a,0)
        self.play(Create(curve),FadeIn(form),run_time=1)
        for i in [1,2]:
            new=generated(a,i);newform=eq(GEN[i],y=2.7,size=35,color=GREEN)
            self.play(FadeOut(curve),FadeIn(new),FadeOut(form),FadeIn(newform),run_time=.7)
            curve,form=new,newform;self.wait(.5,frozen_frame=False)
        self.play(FadeIn(t('방정식은 달라도 두 교점은 유지된다',y=-2.55,size=26)),run_time=.1)
    def s08(self):
        frame=RoundedRectangle(width=13.8,height=5.3,corner_radius=.2,color=MUTED,stroke_width=1).move_to([0,.1,0])
        g=ideal_picture();self.add(frame,eq(r'\mathbb R[x,y]',-5.8,2.4,27,MUTED))
        self.play(Create(g[0]),LaggedStart(*[FadeIn(m) for m in list(g)[1:]],lag_ratio=.08),run_time=1.6)
        self.play(Write(eq(r'I=(f,g)=\{af+bg\mid a,b\in\mathbb R[x,y]\}',y=-2.35,size=32,color=GREEN)),run_time=1)
    def s09(self):
        a,c,l,pts=diagram(x=0,scale=.9,dim=True);others=VGroup(*[generated(a,i).set_stroke(opacity=.3) for i in range(3)])
        self.add(a,c,l,others,pts)
        self.play(Write(eq(r'V(I)=V(f,g)=\{P,Q\}',y=2.7,size=40,color=GREEN)),run_time=1)
        self.play(FadeOut(c),FadeOut(l),FadeOut(others),run_time=1)
        self.play(FadeIn(eq(r'f,g\in I',4.4,1.1,32)),FadeIn(t('모든 다항식의 공통 영점',y=-2.5,size=28)),run_time=.6)
    def s10(self):
        a,c,l,pts=diagram(x=-3.8,scale=.75);self.add(a,pts)
        ideal=ideal_picture(3.8,.5);self.add(ideal)
        self.play(FadeIn(eq(r'\longleftrightarrow',y=.25,size=60,color=MUTED)),FadeIn(t('기하학적 공간',-3.8,-2.1,27)),FadeIn(t('대수적 구조',3.8,-2.1,27)),run_time=1)
        self.play(FadeIn(eq(r'V(I)=\{P,Q\}',y=-2.7,size=30,color=GREEN)),run_time=.6)
    def s11(self):
        a,c,l,pts=diagram();self.add(a,c,l,pts,eq(r'V(f)\cup V(g)\;?',3.4,.8,42,GREEN))
        self.play(c.animate.set_stroke(color=GREEN),l.animate.set_stroke(color=GREEN),run_time=.7)
    def s12(self):
        a,c,l,pts=diagram();self.add(a,c,l,functions())
        self.play(Write(eq('(x^2+y^2-4)(y-x)=0',3.3,-1.2,32,GREEN)),run_time=1)
        self.play(FadeIn(eq('fg=0',3.4,-2.2,38,GREEN)),run_time=.5)
    def s13(self):
        a,c,l,pts=diagram();self.add(a,c,l)
        table=VGroup()
        for i,(lab,fv,gv,prod,xy) in enumerate([('(2,0)',0,-2,0,(2,0)),('(0,0)',-4,0,0,(0,0)),('(1,0)',-3,-1,3,(1,0))]):
            dot=Dot(a.c2p(*xy),color=ORANGE,radius=.085)
            row=eq(lab+r':\quad '+str(fv)+r'\cdot('+str(gv)+')='+str(prod),3.4,1.6-i*1.2,29,GREEN if prod==0 else ORANGE)
            self.play(FadeIn(dot),FadeIn(row),run_time=.7)
    def s14(self):
        a,c,l,pts=diagram();self.add(a,c,l)
        self.play(c.animate.set_stroke(color=GREEN),l.animate.set_stroke(color=GREEN),run_time=.8)
        self.play(Write(eq(r'V(fg)=V(f)\cup V(g)',3.3,.6,34,GREEN)),Write(eq(r'fg=0\iff f=0\ \mathrm{or}\ g=0',y=-2.5,size=32)),run_time=1)
    def s15(self):
        for xx,union in [(-3.8,False),(3.8,True)]:
            a,c,l,pts=diagram(xx,.65,dim=not union)
            if union:c.set_stroke(color=GREEN);l.set_stroke(color=GREEN)
            else:pts.set_color(GREEN)
            self.add(a,c,l)
            if not union:self.add(pts)
            self.add(t('합집합' if union else '교집합',xx,2.7,31),eq(r'f=0\lor g=0' if union else r'f=0\land g=0',xx,-2,31),eq('V(fg)' if union else 'V(f,g)',xx,-2.65,33,GREEN))
        self.wait(1,frozen_frame=False)
    def s16(self):
        a,c,l,pts=diagram();self.add(a,c,l)
        self.play(FadeOut(l),FadeIn(eq('C=V(x^2+y^2-4)',3.3,1,36,CYAN)),FadeIn(t('정의역을 원 위로 제한',3.3,-.7,28)),run_time=1)
    def s17(self):
        a,c,l,pts=diagram();theta=ValueTracker(PI/4);point=always_redraw(lambda:Dot(a.c2p(2*np.cos(theta.get_value()),2*np.sin(theta.get_value())),color=ORANGE,radius=.085))
        self.add(a,c,point,eq('x^2+y^2=4',3.4,.7,46,CYAN))
        self.play(theta.animate.set_value(3*PI/4),run_time=2,rate_func=linear)
        point.clear_updaters()
    def s18(self):
        a,c,l,pts=diagram();theta=ValueTracker(PI/4);radius=ValueTracker(2)
        def xy():return radius.get_value()*np.cos(theta.get_value()),radius.get_value()*np.sin(theta.get_value())
        point=always_redraw(lambda:Dot(a.c2p(*xy()),color=ORANGE,radius=.085));self.add(a,c,point)
        self.add(eq('p=x^2',3.4,2.1,36,CYAN),eq('q=4-y^2',3.4,-.3,36,GOLD))
        bars=[];numbers=[]
        for yy,col,func in [(1.25,CYAN,lambda:xy()[0]**2),(-1.15,GOLD,lambda:4-xy()[1]**2)]:
            bg=Rectangle(width=3.8,height=.25,stroke_width=0,fill_color=col,fill_opacity=.12).move_to([3.4,yy,0]);self.add(bg)
            bar=always_redraw(lambda yy=yy,col=col,func=func:Rectangle(width=max(.005,func()/4*3.8),height=.25,stroke_width=0,fill_color=col,fill_opacity=.9).move_to([1.5+max(.005,func()/4*3.8)/2,yy,0]))
            num=DecimalNumber(func(),num_decimal_places=2,font_size=34,color=col).move_to([3.4,yy-.55,0]);num.add_updater(lambda m,dt=0,func=func:m.set_value(func()))
            bars.append(bar);numbers.append(num);self.add(bar,num)
        self.play(theta.animate.set_value(17*PI/12),run_time=3,rate_func=linear)
        same=eq(r'p|_C=q|_C',y=-2.6,size=34,color=GREEN);self.play(FadeIn(same),run_time=.4)
        self.play(radius.animate.set_value(0),run_time=.7)
        warning=t('평면 전체에서는 서로 다른 함수',3.4,-2.35,23,ORANGE)
        self.play(FadeOut(same),FadeIn(warning),run_time=.4)
        self.wait(.5,frozen_frame=False)
        self.play(radius.animate.set_value(2),FadeOut(warning),FadeIn(same),run_time=.7)
        for m in [point,*bars,*numbers]:m.clear_updaters()
    def s19(self):
        self.add(eq('p=x^2',-3.4,1.8,40,CYAN),eq('q=4-y^2',3.4,1.8,40,GOLD))
        self.play(Write(eq('p-q=x^2-(4-y^2)',y=.5,size=43)),run_time=.7)
        self.play(Write(eq('p-q=x^2+y^2-4=f',y=-.7,size=43,color=GREEN)),FadeIn(eq(r'(p-q)|_C=0',y=-2.15,size=34)),run_time=.8)
    def s20(self):
        g=classes();self.play(FadeIn(g),run_time=1)
        relation=eq(r'p\sim q\iff p-q\in(f)',y=-2.6,size=34,color=GREEN)
        self.play(FadeIn(relation),run_time=.6);self.to(113)
        self.clear_body(.5)
        self.play(FadeIn(quotient()),run_time=1)
        self.play(FadeIn(t('같은 함수로 작용하는 식들을 하나로 묶는다',y=-2.6,size=24)),run_time=.5)
    def s21(self):
        self.add(quotient());self.play(FadeIn(t('좌표환',y=2.7,size=36)),run_time=.4)
    def s22(self):
        left=plane(-3.8,.5,.65);right=plane(3.8,.5,.65)
        dots=VGroup(*[Dot(left.c2p(x,y),radius=.025,color=MUTED) for x in np.linspace(-2,2,9) for y in np.linspace(-2,2,9)])
        circle=ParametricFunction(lambda u:right.c2p(2*np.cos(u),2*np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3)
        self.add(left,dots,right,circle,eq(r'\mathbb R[x,y]',-3.8,-1.7,33),eq(r'\mathbb R[x,y]/(f)',3.8,-1.7,33,GREEN))
        self.play(GrowArrow(Arrow([-.9,.5,0],[.9,.5,0],buff=0,color=GOLD,stroke_width=2)),run_time=.7)
        self.play(Write(eq(r'[x^2]+[y^2]=[4]',y=-2.6,size=37,color=GREEN)),run_time=.8)
    def s23(self):
        field=eq(r'\mathbb R[x,y]\longrightarrow\mathbb C[x,y]',y=1,size=45)
        self.add(field,t('대수적으로 닫힌 체 위에서',y=-.5,size=30));self.to(128.5)
        self.clear_body(.5)
        labels=VGroup()
        for xx,lab in [(-3.8,'(x)'),(3.8,'(x^2)')]:
            a=plane(xx,.4,.55);line=Line(a.c2p(0,-2.3),a.c2p(0,2.3),color=CYAN,stroke_width=3)
            labels.add(a,line,eq(lab,xx,2.2,39),eq('V'+lab,xx,-1.5,32))
        self.play(FadeIn(labels),FadeIn(t('복소수 영점집합의 실수 단면 모식도',y=-2.6,size=21,color=MUTED)),run_time=.7)
        self.play(Write(eq(r'V(x)=V(x^2),\quad (x)\ne(x^2)',y=-2.1,size=31)),run_time=.6)
        self.to(132.5);self.clear_body(.5)
        self.play(FadeIn(eq(r'\sqrt I=I',-3.8,.8,46,GREEN)),FadeIn(eq('X',3.8,.8,50,CYAN)),FadeIn(t('근기 이데알',-3.8,2.1,31,GREEN)),FadeIn(t('대수적 집합',3.8,2.1,31,CYAN)),run_time=.6)
        self.play(GrowArrow(Arrow([-1.8,1.1,0],[1.8,1.1,0],buff=0,color=CYAN,stroke_width=2)),FadeIn(eq('V(I)',0,1.65,28,CYAN)),GrowArrow(Arrow([1.8,.1,0],[-1.8,.1,0],buff=0,color=GREEN,stroke_width=2)),FadeIn(eq('I(X)',0,-.5,28,GREEN)),run_time=.6)
        self.play(Write(eq(r'I(V(I))=\sqrt I',y=-1.65,size=42)),FadeIn(eq(r'k=\mathbb C',y=-2.6,size=31,color=MUTED)),run_time=.6)
    def s24(self):
        self.add(eq(r'\text{Geometry}\longleftrightarrow\text{Algebra}',y=.8,size=47),eq(r'I(V(I))=\sqrt I',y=-.8,size=41,color=GREEN));self.to(139.5)
        self.clear_body(.5)
        a=plane(-3.6,scale=.9);circle=ParametricFunction(lambda u:a.c2p(np.cos(u),np.sin(u)),t_range=[0,TAU],color=CYAN,stroke_width=3);para=a.plot(lambda x:x*x,x_range=[-1.5,1.5],color=GOLD,stroke_width=3)
        q=np.sqrt((np.sqrt(5)-1)/2);yy=q*q;pts=VGroup(*[Dot(a.c2p(x,yy),color=ORANGE,radius=.085) for x in [-q,q]])
        self.play(FadeIn(a),Create(circle),Create(para),FadeIn(pts),Write(eq('x^2+y^2-1=0',3.4,1.1,36,CYAN)),Write(eq('y-x^2=0',3.4,-.1,36,GOLD)),run_time=1)
        self.play(FadeIn(t('교점을 대수적으로 계산한다면?',3.4,-1.7,26)),run_time=.5)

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
