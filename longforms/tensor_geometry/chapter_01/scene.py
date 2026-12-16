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

def cell(i,j):
    return pt(-2.6+1.76*j,1.55-1.76*i)

def matrix(opacity=1):
    result=VGroup()
    for i,j in product(range(2),repeat=2):
        p=cell(i,j)
        color=B if i==j else '#435368'
        result.add(RoundedRectangle(width=1.65,height=1.65,corner_radius=.09,
                   color=color,stroke_width=2,fill_color=color,fill_opacity=.16*opacity,stroke_opacity=opacity).move_to(p),
                   label(int(i==j),p,44,B if i==j else D).set_opacity(opacity))
    return result

def cube(t):
    # Orthographic camera with fixed screen-facing labels.
    depth=ease(t,56.4,2.5)
    az=.66*ease(t,55,2.5)+.56*ease(t,58,6)
    tilt=.42*ease(t,55,3)
    scale=1.76+.98*ease(t,54,4)-.54*ease(t,63,2)
    center=pt(-1.72-1.43*ease(t,63,2),.67)
    pts={}
    for i,j,k in product(range(2),repeat=3):
        x,y,z=j-.5,.5-i,(k-.5)*depth
        horizontal=x*np.cos(az)+z*np.sin(az)
        vertical=y*np.cos(tilt)+(z*np.cos(az)-x*np.sin(az))*np.sin(tilt)
        pts[i,j,k]=center+scale*pt(horizontal,vertical)
    group=VGroup()
    for key,p in pts.items():
        for axis in range(3):
            if key[axis] or (axis==2 and depth==0):continue
            other=list(key)
            other[axis]=1
            group.add(Line(p,pts[tuple(other)],color=D,stroke_width=2,stroke_opacity=.6))
    for key in sorted(pts,key=lambda v:len(set(v)),reverse=True):
        i,j,k=key
        if depth==0 and k!=i:continue
        valid=i==j==k
        p=pts[key]
        mark=node(p,int(valid),B if valid else '#60778F',.31 if valid else .22)
        if not valid:mark.set_opacity(.8-.65*ease(t,63,2))
        group.add(mark)
        if valid and t>=58:
            group.add(label(f'({i}, {j}, {k})',p+UP*(.65 if i==0 else -.65),22,B).set_opacity(ease(t,58)))
    return group,pts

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
        self.paper=ImageMobject(str(HERE/'paper.png')) if shot['id']=='03' else None
        stage=Group()
        duration=shot['duration_seconds']
        def frame(group,alpha):
            t=shot['start']+min(alpha*duration,duration-1/30)
            cap=next((c for end,c in captions if t<end),captions[-1][1])
            group.submobjects=[*self.draw(t),cap]
        stage.add(VectorizedPoint())
        self.add(stage)
        self.play(UpdateFromAlphaFunc(stage,frame),run_time=duration,rate_func=linear)

    def draw(self,t):
        if t<40:return self.opening(t)
        if t<53:return self.table(t)
        if t<69:return self.volume(t)
        return self.placement(t)

    def volume(self,t):
        shape,points=cube(t)
        if t<55:
            yield matrix(1-ease(t,54))
        if t>=54:yield shape.set_opacity(ease(t,54)) if t<55 else shape
        if t<63:
            yield math('i,  j,  k',3.65,2.35,46,G).set_opacity(ease(t,53))
            yield math('2 × 2 × 2',3.65,1.08,43,D).set_opacity(ease(t,55))
            yield math('T₀₀₀ = T₁₁₁ = 1',3.65,-.32,38,B).set_opacity(ease(t,57))
            yield label('나머지 여섯 성분은 0',pt(3.65,-1.32),25,D).set_opacity(ease(t,59))
        else:
            for i in range(2):
                u=ease(t,64.5+i,.95)
                p=interpolate(points[i,i,i],pt(3,2-i*1.48),u)
                yield VGroup(RoundedRectangle(width=4.35,height=1.1,corner_radius=.16,color=B,
                    fill_color=NAVY,fill_opacity=1,stroke_width=2).move_to(p),
                    math(f'{i}      {i}      {i}',*p[:2],36,B)).set_opacity(u)
            yield math('i = j = k',3,-1,44,G).set_opacity(ease(t,67))

    def table(self,t):
        if t<46:
            a,b=pt(-2.5,.9),pt(2.5,.9)
            yield edge(a,b)
            for p,v in [(a,'i'),(b,'j')]:
                yield node(p,v,B,.47)
                for i in range(2):
                    dest=p+pt((i-.5)*1.55,-1.65)
                    yield node(interpolate(p,dest,ease(t,43.5)),i,M).set_opacity(ease(t,43.5))
            yield math('i, j ∈ {0, 1}',0,2.65,40,G).set_opacity(ease(t,41))
            return
        yield matrix(ease(t,46))
        for v in range(2):
            yield node(pt(-4.25,cell(v,0)[1]),v,M)
            yield node(pt(cell(0,v)[0],3.2),v,B)
        yield math('i',-5.2,.67,36,M)
        yield math('j',-1.72,3.93,33,B)
        if t<50.4:
            i,j=divmod(max(0,int((t-47.2)/.8)),2)
            p=cell(i,j)
            yield SurroundingRectangle(Square(1.6).move_to(p),buff=.035,color=G,stroke_width=5)
            yield edge(pt(-3.84,p[1]),p+LEFT*.84,G,True)
            yield edge(pt(p[0],2.79),p+UP*.84,G,True)
            yield math(f'i = {i}       j = {j}',3.4,1.5,38)
            yield math(f'T{["₀","₁"][i]}{["₀","₁"][j]} = {int(i==j)}',3.4,.1,50,G)
        else:
            yield label('단위행렬',pt(3.35,2),31,G)
            yield math('i = j      →      1',3.35,.85,38,B)
            yield math('i ≠ j      →      0',3.35,-.27,38,D)

    def placement(self,t):
        if t<71:
            shape,_=cube(69)
            yield shape.set_opacity(1-ease(t,69,2))
            yield math('i = j = k',3,1,44,G).set_opacity(1-ease(t,69,2))
        top=pt(2.05*np.sin((t-81)*np.pi) * np.sin((t-81)*np.pi/2)**2 if 81<t<83 else 0,3.1)
        corners=[top,pt(-2.65,-1.49),pt(2.65,-1.49)]
        if t>=75:
            for i in range(3):
                a,b=corners[i],corners[i-1]
                yield edge(a,b,B,True).set_opacity(ease(t,75,1.5))
                if t>=79:
                    shift=[pt(.64,.15),pt(-.64,.15),pt(0,-.46)][i]
                    yield math(f'{np.linalg.norm(a-b)/5.3:.2f}',*((a+b)/2+shift)[:2],28,G).set_opacity(ease(t,79))
        for i,(v,color,p) in enumerate(zip('ijk',[B,M,G],corners)):
            q=interpolate(pt((i-1)*2.3,.5),p,ease(t,72.5,2.5))
            value=v if t<76.6 else int(77.5<t<78.55)
            yield node(q,value,color).set_opacity(ease(t,70+i*.3))
            offset=RIGHT*.93 if i!=1 else LEFT*.93
            yield label(('Vᵢ','Vⱼ','Vₖ')[i] if t<79 else ('xᵢ','xⱼ','xₖ')[i],q+offset,25,color).set_opacity(ease(t,71+i*.3))
        if t<74:
            yield math('T ∈ Vᵢ ⊗ Vⱼ ⊗ Vₖ',0,2.7,39).set_opacity(ease(t,70)*(1-ease(t,73)))
        elif t<84:
            yield math('i = j = k',0,.15,36,W).set_opacity(ease(t,75))
        else:
            yield math('H(T; xᵢ, xⱼ, xₖ) = ?',0,-.24,27,G)
            if t>=85:
                x=-8+6.05*ease(t,85,2)
                yield edge(pt(x,-2.55),pt(x,4.4),D,True)

    def opening(self,t):
        if t<12:
            radius=3.5-.85*ease(t,8,2)
            y=1.3-2.79*ease(t,10,2)
            a,b=pt(-radius,y),pt(radius,y)
            if t>=4:
                yield edge(a,interpolate(a,b,max(.001,ease(t,4,1.6))))
            for p,v in [(a,'A'),(b,'B')]:
                mark=node(p,int(2.7<t<3.55),B,.5-.12*ease(t,8,2))
                if t<2:mark[1].set_opacity(0)
                if t<1.6:mark[0].set_opacity(ease(t,.45,1.1))
                yield mark
                yield label(v,p+UP*.91,28,D).set_opacity(ease(t,.5)*(1-ease(t,10)))
            if 6<=t<11:
                bracket=VMobject(color=G,stroke_width=2).set_points_as_corners([a+DOWN*.85,a+DOWN*1.12,b+DOWN*1.12,b+DOWN*.85])
                yield bracket.set_stroke(opacity=ease(t,6)*(1-ease(t,10)))
                yield math('d = 1',0,y-1.57,33,G).set_opacity(ease(t,6)*(1-ease(t,10)))
                yield math('Cost = 1',0,y-2.67,42).set_opacity(ease(t,8)*(1-ease(t,10)))
            return
        u=ease(t,22,3)
        scale=1-.3*u
        offset=pt(-4.1*u,.27*u)
        a,b,c=[p*scale+offset for p in (pt(-2.65,-1.49),pt(2.65,-1.49),pt(0,3.1))]
        tri=VGroup()
        for index,(p,q,shift) in enumerate([(a,b,DOWN),(a,c,LEFT),(b,c,RIGHT)]):
            color=G if t>=18+.48*index else B
            opacity=1 if not index else ease(t,13.6+index*.45,1.15)
            tri.add(edge(p,q,color,index>0 and t<18).set_opacity(opacity))
            if t>=14:
                tri.add(label('1',(p+q)/2+shift*.46,26,G).set_opacity(ease(t,14+index*.45)))
        for p in (a,b,c):
            tri.add(node(p,int(t>=16.3),B,.38*scale).set_opacity(ease(t,12) if p is c else 1))
        if t>=16:
            value='Cost = ?' if t<18 else '(1 + 1 + 1) / 2' if t<20 else 'Cost = 1.5'
            tri.add(math(value,offset[0],offset[1]-.05,22 if t<20 or t>=22 else 30,G if t>=20 else W))
        if t>=36:tri.set_opacity(.16)
        yield tri
        if 25<=t<33:
            zoom=ease(t,27,3)
            paper=self.paper
            paper.width=7+1.45*zoom
            paper.move_to(pt(2.65,-.55-.1*zoom))
            paper.set_opacity(ease(t,25)*(1-ease(t,31,2)))
            # Mask below the body to keep subtitles clear.
            yield paper
            yield Rectangle(width=16,height=1.72,stroke_width=0,fill_color='#09121E',fill_opacity=1).move_to(pt(0,-3.65))
            if 29<=t<33:
                yield Rectangle(width=5.36,height=.53,color='#BF8217',stroke_width=4).move_to(pt(2.65,.34)).set_stroke(opacity=ease(t,29)*(1-ease(t,31,2)))
        if 32<=t<36:
            yield math('(1 + 1 + 1) / 2 = 1.5',2.65,1,39,G).set_opacity(ease(t,32))
            yield label('이미 알려진 반둘레',pt(2.65,-.15),30,D).set_opacity(ease(t,34))
        if t>=36:
            yield label('인공지능은 어떤 수학을 새로 발견했을까?',pt(0,.72),40,W).set_opacity(ease(t,36))

class Shot01(Chapter): pass
class Shot02(Chapter): pass
class Shot03(Chapter): pass
class Shot04(Chapter): pass
class Shot05(Chapter): pass
class Shot06(Chapter): pass
class Shot07(Chapter): pass
class Shot08(Chapter): pass
