"""User-timed 116-second chapter with independently replaceable sentence shots."""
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
config.tex_dir=ROOT/'media/algebraic_geometry_07/tex'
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

from longforms.algebraic_geometry.chapter_07.math_utils import ec_add, scalar_mul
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



def toy(x=-3.7,y=.15,unit=.78):
    a,g,pts=finite_grid(x,y,unit)
    return a,VGroup(g,pts)

def ep(a,xy,label,color=GREEN,offset=(.2,.25)):
    return point(a,xy,label,color,offset)

def coord(P):return r'\mathcal O' if P is None else f'({P[0]},{P[1]})'

def public_label():return t('공개 정보'+'  E, P',y=2.7,size=27,color=MUTED)

def dual():
    a,g=toy(-3.7,-.15,.65);b,h=toy(3.7,-.15,.65)
    return a,b,VGroup(g,h,t('Alice',-3.7,2.25,30,CYAN),t('Bob',3.7,2.25,30,GOLD),t('원리 설명용 작은 예시 · 보안성 없음',y=-2.65,size=20,color=MUTED))

def exchange(y=.4,right=True,label='A=aP',color=CYAN):
    start,end=([-1.85,y,0],[1.85,y,0]) if right else ([1.85,y,0],[-1.85,y,0])
    return VGroup(Arrow(start,end,buff=0,color=color,stroke_width=2),eq(label,0,y+.32,28,color))

def network():
    return VGroup(RoundedRectangle(width=4.2,height=3.5,corner_radius=.12,color=CYAN,stroke_width=1.2).move_to([-4.7,.3,0]),RoundedRectangle(width=4.2,height=3.5,corner_radius=.12,color=GOLD,stroke_width=1.2).move_to([4.7,.3,0]),t('Alice',-4.7,1.55,31,CYAN),t('Bob',4.7,1.55,31,GOLD))

class IntroScene(Scene):
    shot=0
    def setup(self):
        self.info=DATA['scenes'][self.shot];self.offset=self.info['start'];self.audit=[]
        self.add(t('ALGEBRAIC GEOMETRY  /  CHAPTER 7',y=4.12,size=16,color=MUTED).set_z_index(70),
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
        a,g=toy();self.add(g,eq(r'E(\mathbb F_5):\ y^2=x^3-x+1',y=2.7,size=38,color=CYAN),infinity_panel(),ep(a,(0,1),'P',GOLD))
        self.play(Write(eq('P=(0,1)',3.8,-.1,38,GOLD)),run_time=.6);self.to(3)
        self.play(Create(DashedLine(a.c2p(0,1),a.c2p(4,1),color=GREEN)),FadeIn(ep(a,(4,1),'2P')),Write(eq('P+P=2P=(4,1)',3.8,-1.35,33,GREEN)),run_time=1)
        self.play(FadeIn(t('점선은 연산의 순서',y=-2.55,size=22,color=MUTED)),run_time=.4)
    def s02(self):
        a,g=toy();self.add(g,ep(a,(0,1),'P',GOLD),ep(a,(4,1),'2P'),eq(r'E(\mathbb F_5):\ y^2=x^3-x+1',y=2.7,size=38,color=CYAN))
        for i,n in enumerate([2,3,4]):
            target=scalar_mul(n,(0,1));old=scalar_mul(n-1,(0,1))
            self.play(Create(DashedLine(a.c2p(*old),a.c2p(*target),color=GOLD,stroke_opacity=.6)),FadeIn(ep(a,target,f'{n}P')),Write(eq(f'{n}P={coord(target)}',3.6,1.6-i*1.15,37,GREEN)),run_time=.8)
            if n<4:self.to(9 if n==2 else 11)
        self.play(FadeIn(t('같은 기준점 P를 한 번씩 더한다',y=-2.55,size=24,color=MUTED)),run_time=.4)
    def s03(self):
        self.play(Write(eq('P+P+P+P=4P',y=1.7,size=48)),run_time=.8)
        self.play(Write(eq(r'nP=\underbrace{P+P+\cdots+P}_{n\ \text{times}}',y=.15,size=48,color=GOLD)),run_time=.9)
        self.play(FadeIn(t('스칼라 곱',y=-1.5,size=36,color=GREEN)),FadeIn(t('좌표의 곱셈이 아니라 점 덧셈의 반복',y=-2.4,size=24,color=MUTED)),run_time=.6)
    def s04(self):
        self.add(eq('16P=?',y=2.5,size=44,color=GREEN))
        boxes=[]
        for n in range(1,17):
            k=n-1;x=-6.3+(k if k<8 else 15-k)*1.8;y=1 if k<8 else -1.1
            boxes.append(VGroup(RoundedRectangle(width=1.25,height=.9,corner_radius=.08,color=GREEN if n==16 else GOLD,stroke_width=1.5).move_to([x,y,0]),eq(f'{n}P',x,y,29, GREEN if n==16 else GOLD)))
        self.play(LaggedStart(*[FadeIn(b) for b in boxes],lag_ratio=.1),run_time=2)
        arrows=VGroup(*[Arrow(boxes[i].get_center(),boxes[i+1].get_center(),buff=.65,color=MUTED,stroke_width=1.4,max_tip_length_to_length_ratio=.25) for i in range(15)])
        self.play(Create(arrows),run_time=.8)
        self.play(Write(eq('T(n)=n-1',y=-2.5,size=35)),FadeIn(t('순차 계산: 15번의 점 덧셈',y=-.15,size=29,color=MUTED)),run_time=.6)
    def s05(self):
        self.add(t('같은 점을 자기 자신과 더한다',y=2.5,size=28,color=MUTED))
        xs=[-5.8,-2.9,0,2.9,5.8]
        boxes=[VGroup(RoundedRectangle(width=2,height=1.2,corner_radius=.1,color=GREEN if i==4 else GOLD,stroke_width=1.6).move_to([x,.65,0]),eq(f'{2**i}P' if i else 'P',x,.65,43,GREEN if i==4 else GOLD)) for i,x in enumerate(xs)]
        self.add(boxes[0])
        for i in range(1,5):
            self.play(TransformFromCopy(boxes[i-1],boxes[i]),Create(Arrow([xs[i-1]+1,.65,0],[xs[i]-1,.65,0],buff=0,color=MUTED)),FadeIn(eq(r'\times2',(xs[i-1]+xs[i])/2,1.7,28)),run_time=.8)
        self.play(Write(eq('16=2^4',y=-.8,size=39)),FadeIn(t('4번의 두 배 연산',y=-1.65,size=33,color=GREEN)),FadeIn(eq(r'\text{Here: }8P=16P=\mathcal O\quad(\operatorname{ord}P=8)',y=-2.55,size=28,color=MUTED)),run_time=.6)
    def s06(self):
        self.add(t('순차 덧셈',-3.7,2.4,28,color=GOLD),t('반복 두 배 연산',3.7,2.4,28,color=GREEN),eq('O(n)',-3.7,-1.5,41,GOLD),eq(r'O(\log n)',3.7,-1.5,41,GREEN))
        content=None
        for n,k in [(16,4),(256,8),(65536,16)]:
            new=VGroup(eq(f'n={n:,}',y=1.5,size=40),eq(f'{n-1:,}',-3.7,.4,48,GOLD),eq(str(k),3.7,.4,48,GREEN),Rectangle(width=5.8,height=.18,stroke_width=0,fill_color=GOLD,fill_opacity=.8).move_to([-3.7,-.6,0]),Rectangle(width=max(.02,5.8*k/(n-1)),height=.18,stroke_width=0,fill_color=GREEN,fill_opacity=.8).align_to([.8,-.6,0],LEFT).set_y(-.6))
            if content is None:self.play(FadeIn(new),run_time=.5)
            else:self.play(ReplacementTransform(content,new),run_time=.5)
            content=new;self.wait(.5,frozen_frame=False)
        self.play(FadeIn(t('위 비교는 n=2의 거듭제곱 · 일반 n은 두 배 연산과 덧셈을 조합',y=-2.55,size=22,color=MUTED)),run_time=.5)
    def s07(self):
        self.add(t('순방향',-5,2.25,28,color=GREEN),eq(r'(P,n)\longmapsto nP',y=1.25,size=49,color=GREEN))
        self.play(FadeIn(t('역방향',-5,-.2,28,color=ORANGE)),Write(eq(r'(P,T)\longmapsto n\;?',y=-1.1,size=49,color=ORANGE)),run_time=1)
        self.play(Write(eq('T=nP',y=-2.5,size=38)),run_time=.7)
    def s08(self):
        a,g=toy();self.add(g,ep(a,(0,1),'P',GOLD),ep(a,(1,1),'T',ORANGE),eq('T=(1,1)',y=2.7,size=38,color=ORANGE))
        for n in range(1,6):
            pt=scalar_mul(n,(0,1));col=GREEN if n==5 else MUTED
            self.play(FadeIn(eq(f'{n}P={coord(pt)}'+('=T' if n==5 else r'\ne T'),3.7,1.9-(n-1)*.78,31,col)),Indicate(Dot(a.c2p(*pt),radius=.10,color=col)),run_time=.5)
        self.play(Write(eq(r'n\equiv5\pmod8',y=-2.5,size=37,color=GREEN)),run_time=.6)
    def s09(self):
        clouds=VGroup()
        for x,p in [(-4.5,5),(0,17),(4.5,97)]:
            points=[(u,v) for u in range(p) for v in range(p) if (v*v-u*u*u+u-1)%p==0]
            dots=VGroup(*[Dot([x+(u/(p-1)-.5)*2.8,.9+(v/(p-1)-.5)*2.8,0],radius=.035 if p==97 else .05,color=CYAN) for u,v in points])
            clouds.add(VGroup(dots,eq(fr'\mathbb F_{{{p}}}',x,-.9,32,CYAN),t(str(len(points)+1)+'개 점 (O 포함)',x,-1.55,23)))
        self.play(FadeIn(clouds),run_time=.8);self.to(54)
        self.clear_body(.4)
        self.play(FadeIn(eq(r'n\longmapsto nP',y=1.65,size=48,color=GREEN)),FadeIn(eq(r'P,nP\longmapsto n\;?',y=.2,size=48,color=ORANGE)),run_time=.6)
        self.play(FadeIn(t('적절한 곡선과 큰 소수 위수의 부분군',y=-1.2,size=30)),FadeIn(t('입력 비트 수에 대한 효율적인 고전 알고리즘은 알려져 있지 않다',y=-2.25,size=25,color=MUTED)),run_time=.6)
    def s10(self):
        self.add(eq(r'T=nP\qquad n\;?',y=1.7,size=54,color=ORANGE))
        self.play(FadeIn(t('타원곡선 이산로그 문제',y=.2,size=40)),FadeIn(t('Elliptic Curve Discrete Logarithm Problem',y=-.75,size=25,color=MUTED)),FadeIn(eq(r'\mathrm{ECDLP}',y=-2,size=43,color=ORANGE)),run_time=.8)
    def s11(self):
        self.add(network(),eq('a',-4.7,.3,55,CYAN),eq('b',4.7,.3,55,GOLD))
        self.play(FadeIn(eq('abP',y=-2.3,size=50,color=GREEN)),Create(Line([-4.7,-1.45,0],[0,-1.9,0],color=CYAN)),Create(Line([4.7,-1.45,0],[0,-1.9,0],color=GOLD)),run_time=1)
        self.play(FadeIn(t('각자의 비밀을 사용해 같은 점을 계산',y=2.7,size=28)),run_time=.6)
    def s12(self):
        a,b,g=dual();self.add(g,public_label(),eq(r'E:\ y^2=x^3-x+1,\quad P=(0,1)',y=1.6,size=29))
        self.play(FadeIn(ep(a,(0,1),'P',GOLD)),FadeIn(ep(b,(0,1),'P',GOLD)),run_time=.7)
        self.play(FadeIn(eq(r'\mathbb F_5',y=-2.15,size=32,color=CYAN)),run_time=.5)
    def s13(self):
        a,b,g=dual();self.add(g,ep(a,(0,1),'P',MUTED),ep(b,(0,1),'P',MUTED))
        self.play(FadeIn(t('비밀 정수',-5.5,1.8,18,CYAN)),Write(eq('a=3',-3.7,1.8,32,CYAN)),run_time=.6)
        A=scalar_mul(3,(0,1))
        self.play(Create(DashedLine(a.c2p(0,1),a.c2p(*A),color=CYAN)),FadeIn(ep(a,A,'A',CYAN)),Write(eq('A=aP=3P=(1,4)',-3.7,-2.15,28,CYAN)),run_time=.8);self.to(75)
        self.play(Create(exchange(.3,True,'A=aP',CYAN)),TransformFromCopy(Dot(a.c2p(*A),color=CYAN),Dot(b.c2p(*A),color=CYAN,radius=.08)),run_time=1)
    def s14(self):
        a,b,g=dual();self.add(g,ep(a,(1,4),'A',CYAN),ep(b,(1,4),'A',CYAN),exchange(.5,True,'A=aP',CYAN),eq('a=3',-3.7,1.8,32,CYAN))
        self.play(FadeIn(t('비밀 정수',5.5,1.8,18,GOLD)),Write(eq('b=2',3.7,1.8,32,GOLD)),run_time=.6)
        B=scalar_mul(2,(0,1))
        self.play(FadeIn(ep(b,B,'B',GOLD)),Write(eq('B=bP=2P=(4,1)',3.7,-2.15,28,GOLD)),run_time=.7);self.to(81)
        self.play(Create(exchange(-.7,False,'B=bP',GOLD)),TransformFromCopy(Dot(b.c2p(*B),color=GOLD),Dot(a.c2p(*B),color=GOLD,radius=.08)),run_time=.9)
    def s15(self):
        a,b,g=dual();self.add(g,ep(a,(4,1),'B',CYAN,(.35,.1)),ep(b,(1,4),'A',GOLD),eq('a=3',-3.7,1.7,31,CYAN),eq('b=2',3.7,1.7,31,GOLD))
        self.play(Create(DashedLine(a.c2p(4,1),a.c2p(3,0),color=CYAN)),FadeIn(ep(a,(3,0),'2B',ORANGE,(-.45,.25))),run_time=.7)
        self.play(Create(DashedLine(a.c2p(3,0),a.c2p(4,4),color=CYAN)),FadeIn(ep(a,(4,4),'3B')),Write(eq('3B=(4,4)',-3.7,-2.15,32,GREEN)),run_time=.7);self.to(86)
        self.play(Create(DashedLine(b.c2p(1,4),b.c2p(4,4),color=GOLD)),FadeIn(ep(b,(4,4),'2A')),Write(eq('2A=(4,4)',3.7,-2.15,32,GREEN)),run_time=.9)
    def s16(self):
        a,b,g=dual();self.add(g,ep(a,(4,4),'S'),ep(b,(4,4),'S'),eq('a(bP)=(ab)P',-3.7,1.65,32,CYAN),eq('b(aP)=(ba)P',3.7,1.65,32,GOLD))
        self.play(Write(eq('ab=ba',y=.6,size=36)),run_time=.7)
        self.play(Write(eq('a(bP)=b(aP)=abP',y=-1.95,size=37,color=GREEN)),run_time=.8);self.to(93)
        self.play(FadeIn(eq('S=6P=(4,4)',y=-.4,size=37,color=GREEN)),run_time=.7)
    def s17(self):
        self.add(network(),eq(r'a\ \text{(private)}',-4.7,.5,29,CYAN),eq(r'b\ \text{(private)}',4.7,.5,29,GOLD),eq('abP',-4.7,-.6,37,GREEN),eq('abP',4.7,-.6,37,GREEN),exchange(.8,True,'A=aP',CYAN),exchange(-.25,False,'B=bP',GOLD))
        observer=VGroup(RoundedRectangle(width=5,height=1.2,corner_radius=.1,color=MUTED,stroke_width=1.2).move_to([0,-2.15,0]),t('외부 관찰자: 공개 정보',0,-1.8,23,MUTED),eq(r'P,A,B\quad\longmapsto\quad abP\;?',0,-2.4,33,ORANGE))
        self.play(FadeIn(observer),run_time=.7)
        self.play(FadeIn(t('적절한 매개변수에서 공유점 계산이 어렵다는 가정',y=2.7,size=27)),run_time=.7)
    def s18(self):
        self.add(network(),eq('a',-4.7,.35,50,CYAN),eq('b',4.7,.35,50,GOLD),exchange(.9,True,'aP',CYAN),exchange(-.4,False,'bP',GOLD))
        self.play(FadeIn(eq('a(bP)=b(aP)=abP',y=-2.15,size=43,color=GREEN)),FadeIn(eq(r'\mathrm{ECDH}',y=2.7,size=38)),run_time=.7)
    def s19(self):
        labels=[('기하학적 공간',r'E(\mathbb F_p)',CYAN),('점 덧셈과 스칼라 곱',r'P+Q,\quad nP',GOLD),('계산 방향에 따른 난이도',r'n\longmapsto nP',ORANGE),('공유 비밀의 구성','a(bP)=b(aP)',GREEN)]
        for i,(label,formula,color) in enumerate(labels):
            y=2.4-i*1.25
            self.play(FadeIn(t(label,-3.7,y,29,color)),Write(eq(formula,3.4,y,35,color)),run_time=.6)
        self.play(FadeIn(t('실제 키는 공유점에서 유도 · 상대방 인증도 필요',y=-2.65,size=22,color=MUTED)),run_time=.5)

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
