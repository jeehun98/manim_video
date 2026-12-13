import os
import json
from functools import lru_cache
from itertools import product
from pathlib import Path
from manim import *

HERE = Path(__file__).parent
DATA = json.loads((HERE/'timing.json').read_text(encoding='utf8'))
config.frame_width, config.frame_height = 16,9
config.pixel_width, config.pixel_height = (640,360) if os.getenv('SD_PREVIEW')=='1' else (1920,1080)
config.background_color = '#09121E'
config.frame_rate = 30
B,G,M,W,D = '#72B9FF','#FFCF72','#56D6B9','#F2F3F2','#A1B5CB'
NAVY = '#102339'

def pt(x,y):
    return np.array([x,y,0.])

def ease(t,start,duration=1):
    u=np.clip((t-start)/duration,0,1)
    return u*u*(3-2*u)

@lru_cache(None)
def glyph(s,size,color,font):
    return Text(s,font=font,font_size=size,color=color,disable_ligatures=True)

def label(s,pos,size=34,color=W,font='Malgun Gothic'):
    return glyph(str(s),size,color,font).copy().move_to(pos)

def math(s,x,y,size=42,c=W):
    return label(s,pt(x,y),size,c,'Cambria Math')

def node(p,value,color=B,r=.38):
    return VGroup(Circle(radius=r,color=color,stroke_width=3,fill_color=NAVY,fill_opacity=1).move_to(p),
                  label(value,p,round(76*r),W))

def edge(a,b,color=B,dash=False):
    if dash:
        return DashedLine(a,b,dash_length=.14,dashed_ratio=.6,color=color,stroke_width=3)
    return Line(a,b,color=color,stroke_width=3)

def grid():
    return VGroup(*[Line(pt(i,-2.75),pt(i,4.5)) for i in range(-8,9)],
                  *[Line(pt(-8,i),pt(8,i)) for i in range(-2,5)]).set_stroke('#20344A',1,.48)

class Chapter(Scene):
    def get_moving_and_static_mobjects(self, animations):
        # The stage replaces its children, so cache only the fixed background.
        return [self.mobjects[-1]], self.mobjects[:-1]

    def construct(self):
        shot=DATA['scenes'][int(type(self).__name__[-2:])-1]
        self.add(grid())
        captions=[]
        for row in DATA['sentences']:
            if shot['start']<=row['start']<shot['end']:
                cap=VGroup(*[label(line,ORIGIN,28) for line in row['text'].splitlines()])
                cap.arrange(DOWN,buff=.13).move_to(pt(0,-3.57))
                if cap.width>14.8:cap.scale_to_fit_width(14.8)
                assert cap.height<1.6
                captions.append((row['end'],cap))
        self.add(Line(pt(-7.1,-2.79),pt(7.1,-2.79),color='#304256',stroke_width=1.5))
        draw=getattr(self,'s'+str(int(shot['id'])))
        stage=Group()
        duration=shot['duration_seconds']
        def frame(group,alpha):
            t=shot['start']+min(alpha*duration,duration-1/30)
            cap=next((c for end,c in captions if t<end),captions[-1][1])
            group.submobjects=[*draw(t),cap]
        stage.add(VectorizedPoint())
        self.add(stage)
        self.play(UpdateFromAlphaFunc(stage,frame),run_time=duration,rate_func=linear)


    def rule(self):
        return math('F(U ⊕ V) = F(U) + F(V)',0,3.83,31,G)

    @lru_cache(None)
    def cells(self,rows,step,color):
        group=VGroup()
        for i,row in enumerate(rows):
            for j,value in enumerate(row):
                point=pt((j-(len(row)-1)/2)*step,((len(rows)-1)/2-i)*step)
                group.add(Square(step*.94,color=color,stroke_width=1.6,fill_color=color,
                    fill_opacity=.18 if value=='1' else .035).move_to(point),
                    label(value,point,int(43*step),W if value=='1' else D))
        return group

    def s7(self,t):
        yield self.rule()
        if t<94:
            u=ease(t,91,2)
            for x,name in [(-3,'A'),(3,'B'),(-3,'C'),(3,'D')]:
                y=2 if name in 'AB' else -.85
                yield label(name,pt(x+.99,y),25,D)
                for sign,col,v in [(1,B,'U'),(-1,M,'V')]:
                    p=pt(x-sign*(1-u)*1.5,y+.37*sign)
                    yield RoundedRectangle(width=1.44,height=.65,corner_radius=.1,color=col,
                                           fill_color=col,fill_opacity=.16).move_to(p)
                    yield label(v,p,24,col)
            yield edge(pt(-2.28-1.5*(1-u),2.37),pt(2.28-1.5*(1-u),2.37))
            left=-3+1.5*(1-u)-.72
            yield VMobject(color=M).set_points_as_corners([pt(left,1.63),pt(left-.55,1.63),
                pt(left-.55,-1.22),pt(left,-1.22)])
            yield label('각 지점에서 U와 V의 블록을 분리',pt(0,-2.08),25,D)
            return
        for x,vertical in [(-3.4,True),(3.4,False)]:
            yield label('수직 분할' if vertical else '수평 분할',pt(x,2.99),26,D)
            size=.55
            ident=('10','01')
            vec=('1','0','0','1')
            top,bottom=(ident,vec) if vertical else (vec,ident)
            for rows,col,sign in [(top,B,1),(bottom,M,-1)]:
                center=pt(x-sign*(3-len(rows[0]))*size/2,1-sign*(len(rows)-6)*size/2)
                yield self.cells(rows,size,col).copy().move_to(center)
            if t>=95:
                yield math('2 + 1 = 3' if vertical else '1 + 2 = 3',x,-1.15,31,G)
        yield label('영행과 영열 생략',pt(0,1),19,D)
        if t>=96.5:
            yield math('F(U ⊕ V) = √(3 × 3) = 3',0,-2.05,36,W)

    def s8(self,t):
        red='#FF827D'
        fade=1-ease(t,108.7,1.3)
        if fade>0:
            yield self.rule().set_opacity(fade)
            for x,title,formula,col,start in [(-3.55,'직합을 평가한 값','√(3 × 3)',B,99),
                    (3.55,'두 평가값의 합','√2 + √2',M,101)]:
                alpha=ease(t,start,.8)*fade
                yield label(title,pt(x,2.76),28,col).set_opacity(alpha)
                yield math(formula,x,1.86,38).set_opacity(alpha)
        progress=ease(t,109,1.2)
        for x,value,start in [(-1.48,'3',99),(1.48,'2√2',103)]:
            yield math(value,x,.56,round(51+19*progress),W).set_opacity(ease(t,start))
        if t>=104:
            yield math('≠' if t>=105.6 else '≟',0,.56,54,red if t>=105.6 else G)
        if 106.5<t<110:
            u=ease(t,106.5,1.25)
            for y,v,col in [(-.72,3,B),(-1.59,np.sqrt(8),M)]:
                w=3.1*v*u
                yield Rectangle(width=w,height=.46,stroke_width=0,fill_color=col,fill_opacity=fade).move_to(pt(-5+w/2,y))
                yield math(f'{v:.3f}',5.42,y,26,col).set_opacity(fade)
            if t>=108:
                yield edge(pt(3.1*np.sqrt(8)-5,-2),pt(3.1*np.sqrt(8)-5,-.29),red,True).set_opacity(fade)
        if t>=109:yield label('직합 가법성 위반',pt(0,-.84),30,red).set_opacity(progress)

    def s9(self,t):
        if t<116.6:
            u=ease(t,111,1.8)
            alpha=1-ease(t,116,.6)
            yield math('3 ≠ 2√2',-4.7*u,.56,round(66-17*u),'#FF827D').set_opacity(alpha)
            if t>=112:
                for page,y in [(2,1.22),(3,.26)]:
                    crop=ImageMobject(str(HERE/f'excerpt{page}.png'))
                    crop.width=9.4
                    yield crop.move_to(pt(2.42,y)).set_opacity(ease(t,112)*alpha)
                yield label('OpenAI   ·   § 1.1    Why a spectral point is needed',pt(2.42,2.55),23,D)
                yield Rectangle(width=9.56,height=1.96,color=G,stroke_width=3).move_to(pt(2.42,.92)).set_stroke(opacity=ease(t,113))
            return
        for x,col,title in [(-3.5,B,'공간의 거리'),(3.5,M,'직합의 가법성')]:
            yield RoundedRectangle(width=6.2,height=2.4,corner_radius=.18,color=col,stroke_width=2).move_to(pt(x,2.24))
            yield label(title,pt(x,2.88),28,col)
            if x<0:
                yield edge(pt(x-1.5,1.83),pt(x+1.5,1.83))
                for dx in [-1.5,1.5]:yield Dot(pt(x+dx,1.83),radius=.13,color=B)
                yield math('d',x,2.23,25,G)
            else:yield math('F(U ⊕ V) = F(U) + F(V)',x,1.91,29)
            if t>118.1:
                yield Arrow(pt(x,1),pt(x*.21,-.49),buff=.05,color=col,stroke_width=3).set_opacity(ease(t,118,1.6))
        if t>=119.5:
            yield DashedVMobject(RoundedRectangle(width=5,height=1.45,corner_radius=.15,color=G).move_to(pt(0,-1.32)),num_dashes=50)
            yield math('H(T; x)    ?',0,-1.32,40,G).set_opacity(ease(t,119.5))





    def s1(self,t):
        u=ease(t,0,2)
        y=-1.49+2.7*u
        x=-1.95+1.95*ease(t,2,3)+4.9*ease(t,13,3)
        a,b=pt(-2.65,y),pt(2.65,y)
        if t<2:
            top=pt(0,3.1)
            for p in [a,b]:yield edge(top,p,B,True).set_opacity(1-u)
            yield node(top,0).set_opacity(1-u)
            yield math('H(T; xᵢ, xⱼ, xₖ) = ?',0,-.24,27,G).set_opacity(1-ease(t,0,.6))
        for left,right,col,name in [(-7,x,B,'L'),(x,7,M,'R')]:
            yield Rectangle(width=right-left,height=4.65,stroke_width=0,fill_color=col,
                            fill_opacity=.105*ease(t,2,2)).move_to(pt((left+right)/2,1.22))
            if t>=11:yield math(name,(left+right)/2,3,30,col).set_opacity(ease(t,11))
        yield edge(a,b,B,t<1)
        yield edge(pt(x,-2.55+1.36*u),pt(x,4.4-.8*u),D,True)
        for p,name in [(a,'A'),(b,'B')]:
            yield node(p,int(6<t<7.6 or 9<t<12),B if p[0]<x or t<2 else M,.4)
            yield label(name,p+UP*.85,27,D).set_opacity(u)
        if t>=8:
            cross=x<2.65
            if cross:yield Circle(radius=.26,color=G).move_to(pt(x,y))
            yield label('두 영역에 걸친 정보 공유' if cross else '한 영역 안에서 정보 공유',pt(0,-1.94),31,G if cross else W)

    def s2(self,t):
        for side in [-1,1]:
            x=side*3.6
            offset=0 if side<0 else 2.18
            y=2.95
            yield edge(pt(x-1.45,y),pt(x+1.45,y))
            yield edge(pt(x+offset,y-.75),pt(x+offset,y+.75),D,True)
            yield node(pt(x-1.45,y),'i')
            yield node(pt(x+1.45,y),'j',M if side<0 else B)
            if t>=19:
                yield math('i   |   j' if side<0 else '(i, j)   |   ∅',x,1.84,32,G).set_opacity(ease(t,19))
            if t>=20:
                u=ease(t,21,2)
                for k,v in enumerate('1001'):
                    p=pt(x+(.81*(k%2-.5) if side<0 else 0),.1+(.81*(.5-k//2) if side<0 else .69*(1.5-k)))
                    q=interpolate(pt(x,1.22-k*.72),p,u)
                    color=(B if side<0 else M) if v=='1' else D
                    yield Square(.64,color=color,stroke_width=1.6,fill_color=color,fill_opacity=.13).move_to(q)
                    yield label(v,q,26,color)
                    yield math(f'({k//2}, {k%2})',x-1.75,1.22-k*.72,22,D).set_opacity(1-u)
            if t>=23:
                yield math('Rank = 2' if side<0 else 'Rank = 1',x,-1.99,35,G).set_opacity(ease(t,23 if side<0 else 24.7))

    def s3(self,t):
        if t<36:
            d=2.15+1.95*ease(t,32,3.6)
            x=-5.45+10.9*ease(t,27,3)-6.2*ease(t,30,2)
            hit=abs(x)<d
            yield Rectangle(width=2*d,height=2.3,fill_color=G,fill_opacity=.13,stroke_width=0).move_to(pt(0,2.1))
            yield edge(pt(-d,2.1),pt(d,2.1))
            for a in [-d,d]:
                yield edge(pt(a,-1.76),pt(a,3.24),D,True).set_opacity(.43)
                yield Dot(pt(a,2.1),radius=.17,color=B)
            yield edge(pt(x,.62),pt(x,3.66),W,True)
            yield math('log₂ Rank',-6.15,.38,27,D)
            yield math('1',-6,-.48,25,D)
            yield math('0',-6,-1.76,25,D)
            yield VMobject(color=B,stroke_width=4).set_points_as_corners([pt(-5.5,-1.76),pt(-d,-1.76),
                pt(-d,-.48),pt(d,-.48),pt(d,-1.76),pt(5.5,-1.76)])
            yield Dot(pt(x,-.48 if hit else -1.76),radius=.12,color=G)
            yield math('Rank = 2' if hit else 'Rank = 1',0,-2.27,27,G)
            return
        theta=np.pi*ease(t,36,5.4)
        center=pt(-3.35,.81)
        axis=pt(np.cos(theta),np.sin(theta))
        normal=pt(-axis[1],axis[0])
        extent=2.47*abs(axis[0])
        yield edge(center-2.47*RIGHT,center+2.47*RIGHT)
        yield edge(center-2.86*axis,center+2.86*axis,D)
        if extent>.01:
            yield Rectangle(width=extent*2,height=3.44,stroke_width=0,fill_color=G,fill_opacity=.12).rotate(theta).move_to(center)
            yield edge(center-extent*axis,center+extent*axis,G)
        for sign in [-1,1]:
            foot=center+sign*extent*axis
            yield edge(foot-1.74*normal,foot+1.74*normal,G,True)
            yield Dot(center+sign*2.47*RIGHT,radius=.13,color=B)
            yield Dot(foot,radius=.095,color=G)
        yield label('분할선의 법선 방향',pt(3.44,2.78),26,D)
        yield math(f'θ = {np.degrees(theta):.0f}°',3.44,1.84,33)
        yield math(f'|cos θ| = {abs(axis[0]):.3f}',3.44,.71,37,G)
        if t>=39:
            yield math('½',1.15,-.68,33,B)
            yield math('∫',1.68,-.68,42,B)
            yield math('π',1.96,-.32,19,B)
            yield math('0',1.84,-1.08,18,B)
            yield math('|cos θ| dθ = 1',4.1,-.68,30,B)
            yield label('두 점 사이의 거리  1',pt(3.44,-1.62),25,D)



    def s4(self,t):
        if t<55:
            center=pt(-3.7,.85)
            yield label('공간의 거리',pt(-3.7,3.12),32,B)
            yield edge(center-2*RIGHT,center+2*RIGHT)
            for sign in [-1,1]:
                yield Dot(center+sign*2*RIGHT,radius=.16,color=B)
            yield math('d',-3.7,1.45,36,G)
            angle=1.1*ease(t,42,3)
            delta=2*pt(np.sin(angle),np.cos(angle))
            yield edge(center-delta,center+delta,D,True)
            if t>=45:
                yield label('직합의 가법성',pt(3.37,3.12),32,M).set_opacity(ease(t,45))
                u=ease(t,49,2.6)
                for sign,name,col in [(-1,'U',B),(1,'V',M)]:
                    p=pt(3.37+sign*(1.96-1.18*u),.85-sign*.78*u)
                    yield Square(1.49,color=col,fill_color=col,fill_opacity=.16).move_to(p)
                    yield label(name,p,34,col)
                    if t>=51:
                        q=p+UP*sign*1.56*u
                        yield Square(1.49,color='#405166',stroke_width=2).move_to(q)
                        yield label('0',q,29,D)
                if t<50:yield math('⊕',3.37,.85,40)
            if t>=52:yield self.rule().move_to(pt(0,-1.9)).set_opacity(ease(t,52))
            return
        yield self.rule()
        for x,name,vert in [(-3.25,'수직 분할',True),(3.25,'수평 분할',False)]:
            center=pt(x,1.5)
            yield Square(2.14,color='#4B6076',stroke_width=2).move_to(center)
            delta=1.37*(UP if vert else RIGHT)
            yield edge(center-delta,center+delta,B if vert else M,True)
            yield label(name,pt(x,-.34),26,D)
        if t>=57:
            yield math('F(T) = √(rᵥ(T) × rₕ(T))',0,-1.34,37,G).set_opacity(ease(t,57))
        if t>=59:
            yield math('log₂ F(T) = ½ (log₂ rᵥ + log₂ rₕ)',0,-2.19,26,D).set_opacity(ease(t,59))

    def s5(self,t):
        yield self.rule()
        for vertical_wire in [False,True]:
            if vertical_wire and t<81:continue
            x=3.55 if vertical_wire else -3.55*ease(t,80,1.6)
            c=pt(x,1.11)
            color=M if vertical_wire else B
            corners=[c+pt(dx,dy) for dy in [1.43,-1.43] for dx in [-1.43,1.43]]
            yield Square(2.86,stroke_width=2,color='#51647B').move_to(c)
            target=2 if vertical_wire else 1
            if t>=67:
                yield Line(corners[0],interpolate(corners[0],corners[target],max(.001,ease(t,81 if vertical_wire else 67,1.45))),color=color,stroke_width=7)
            for i,p in enumerate(corners):
                yield node(p,'ABCD'[i],color if i in [0,target] and t>=67 else D,.3).set_opacity(ease(t,64+i*.45))
            if t>=70:
                yield math('V' if vertical_wire else 'U',x+.78,3.05,30,color)
            if 72<=t<80:
                angle=np.pi/2*ease(t,76,1.7)
                delta=2.09*pt(np.sin(angle),np.cos(angle))
                yield edge(c-delta,c+delta,W,True)
                if angle<np.pi/4:
                    yield Circle(radius=.19,color=G).move_to(c+pt(1.43*np.tan(angle),1.43))
                if t>=73:
                    yield label('수직 분할     AC | BD' if t<76 else '수평 분할     AB | CD',pt(0,-1.25),26,D).set_opacity(1-ease(t,76,.6) if t<77 else ease(t,77,.8))
                if 74<=t<76 or t>=78:
                    yield math('Rank = 2' if t<76 else 'Rank = 1',0,-2.07,33,G)
            if t>=81.6:
                for direction in [UP,RIGHT]:
                    yield edge(c-1.86*direction,c+1.86*direction,D,True)
                if t>=84 or not vertical_wire:
                    yield label('수직       수평',pt(x,-1.08),22,D)
                    yield math('1          2' if vertical_wire else '2          1',x,-1.79,31,color)

    def s6(self,t):
        yield from self.s5(85)
        if t>=86:
            for x,v,col in [(-3.55,'√(2 × 1)',B),(3.55,'√(1 × 2)',M)]:
                pos=pt(x+(-1 if x<0 else 1)*2.72,1.13)
                yield label(v if t<89 else '√2',pos,29 if t<89 else 42,col,'Cambria Math').set_opacity(ease(t,86))
            if t>=89:
                yield math('=',0,1.13,46,G)

class Shot01(Chapter): pass
class Shot02(Chapter): pass
class Shot03(Chapter): pass
class Shot04(Chapter): pass
class Shot05(Chapter): pass
class Shot06(Chapter): pass
class Shot07(Chapter): pass
class Shot08(Chapter): pass
class Shot09(Chapter): pass
