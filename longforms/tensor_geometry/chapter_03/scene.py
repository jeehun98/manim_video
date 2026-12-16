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




    polygon=np.array([pt(-1.64,-.67),pt(-.85,1.14),pt(.55,1.53),pt(1.63,.18),pt(.94,-1.15)])
    triangle=np.array([pt(-.5,-.289),pt(.5,-.289),pt(0,np.sqrt(3)/2-.289)])
    colors=[B,M,'#BB9CF8']

    def panel(self,x,y,w,h,col):
        return RoundedRectangle(width=w,height=h,corner_radius=.16,color=col,stroke_width=2,
                                fill_color=NAVY,fill_opacity=.82).move_to(pt(x,y))

    def wire(self,x,y,r,bit='i',col=B):
        a,b=pt(x-r,y),pt(x+r,y)
        return VGroup(edge(a,b,col),node(a,bit,col),node(b,bit,col))

    def projection(self,points,center,scale,angle,progress=1):
        axis=pt(np.cos(angle),np.sin(angle))
        coords=points@axis
        lo,hi=min(coords),max(coords)
        screen=center+points*scale
        result=VGroup()
        for i,p in enumerate(screen):
            if len(points)==2 and i:continue
            col=self.colors[i] if len(points)==3 else B
            result.add(edge(p,screen[(i+1)%len(points)],col))
        if progress:
            span=max(np.linalg.norm(points,axis=1))*scale+.31
            result.add(edge(center-axis*span,center+axis*span,D).set_stroke(width=1))
            for p,value in zip(screen,coords):
                foot=center+value*scale*axis
                if np.linalg.norm(p-foot)>.08:
                    result.add(edge(p,interpolate(p,foot,progress),D,True).set_stroke(width=1.5))
            if hi-lo>.001:
                result.add(edge(center+axis*lo*scale,center+axis*hi*scale,G).set_stroke(width=6,opacity=progress))
            for p,value in zip(screen,coords):
                result.add(Dot(interpolate(p,center+value*scale*axis,progress),radius=.088,color=G))
        for p in screen:result.add(Dot(p,color=B,radius=.116))
        return result

    def s6(self,t):
        center=pt(-3.34,.82)
        if t<59:
            for i,p in enumerate(self.triangle*4.45+center):
                yield node(p,'i' if i<2 or t>=56 else 'C',B if i<2 or t>=56 else D)
            yield edge(center+pt(-1.8,-1.286),center+pt(1.8,-1.286))
            yield label('같은 비트를 공유하는 세 지점',pt(3.18,1.64),29,D)
            yield math('H(T; x) = ?',3.18,.24,45,G).set_opacity(ease(t,55))
            return
        angle=np.radians(18+34*ease(t,66,5))
        values=self.polygon@pt(np.cos(angle),np.sin(angle))
        yield self.projection(self.polygon,center,1.52,angle,ease(t,60,3))
        yield label('정사영 방향',pt(3.5,3),27,D)
        yield math(f'θ = {np.degrees(angle):.0f}°',3.5,2.16,34)
        if t>=63:
            yield label('가장 바깥의 두 점 사이',pt(3.5,.94),28,D)
            yield math(f'{max(values):.2f} − ({min(values):.2f})',3.5,.1,32,W)
            yield math(f'w(θ) = {np.ptp(values):.2f}',3.5,-.95,42,G).set_opacity(ease(t,64))
        if t>=68:yield label('분할선이 공유 지점을 나누는 범위',pt(3.5,-1.98),22,M)

    def s7(self,t):
        theta=np.pi*ease(t,72,5)
        center=pt(-3.75,.86)
        yield self.projection(self.polygon,center,1.45,theta)
        angles=np.linspace(0,np.pi,241)
        widths=np.ptp(self.polygon[:,:2]@np.array([np.cos(angles),np.sin(angles)]),axis=0)
        mean=np.linalg.norm(self.polygon-np.roll(self.polygon,1,axis=0),axis=1).sum()/np.pi
        width=np.ptp(self.polygon@pt(np.cos(theta),np.sin(theta)))
        x=.45+6.15*theta/np.pi
        yield edge(pt(.45,-.54),pt(6.6,-.54),D)
        yield edge(pt(.45,-.54),pt(.45,3.54),D)
        for i in range(3):yield math(f'{90*i}°',.45+3.075*i,-.94,22,D)
        yield VMobject(color=B,stroke_width=3).set_points_as_corners(
            [pt(.45+6.15*a/np.pi,w-.54) for a,w in zip(angles,widths)])
        yield edge(pt(x,-.54),pt(x,width-.54),G,True)
        if t>=76:
            yield edge(pt(.45,mean-.54),pt(6.6,mean-.54),M,True)
            yield Rectangle(width=6.15,height=mean,stroke_width=0,fill_color=M,
                            fill_opacity=.13*ease(t,76)).move_to(pt(3.525,mean/2-.54))
            yield label(f'평균 폭   {mean:.3f}',pt(3.52,-1.85),30,M)
        yield Dot(pt(x,width-.54),radius=.106,color=G)
        yield math(f'w(θ) = {width:.3f}',3.5,3.8,29,G)

    def s8(self,t):
        if t<83:
            angle=np.pi*ease(t,79,3.8)
            yield self.projection(np.array([pt(-.5,0),pt(.5,0)]),pt(-3.65,1),5,angle)
            yield math(f'w(θ) = {abs(np.cos(angle)):.3f}',-3.65,-2,29,G)
            yield label('길이 1인 선분',pt(3.55,3),30,B)
            yield math('w(θ) = |cos θ|',3.55,1.96,37)
            yield label('방향별 평균     2 / π',pt(3.55,.62),29,M).set_opacity(ease(t,80))
            yield math('W = (π / 2) × (2 / π) = 1',3.55,-.78,32,G).set_opacity(ease(t,81))
            return
        center=pt(-3.65,.57)
        angle=.14+1.86*ease(t,83,4)
        coords=self.triangle@pt(np.cos(angle),np.sin(angle))
        lengths=np.abs(np.roll(coords,-1)-coords)
        width=np.ptp(coords)
        yield self.projection(self.triangle,center,4.67,angle,1-ease(t,87,.6))
        yield label('세 변의 정사영 길이 합',pt(3.43,3.11),27,D)
        x=.67
        for value,col in zip(lengths,self.colors):
            w=value*2.72
            if w>.001:yield Rectangle(width=w,height=.37,fill_color=col,fill_opacity=1,stroke_width=0).move_to(pt(x+w/2,2.4))
            x+=w
        yield label('세 점의 폭',pt(3.43,1.48),27,D)
        yield Rectangle(width=width*2.72,height=.37,fill_color=G,fill_opacity=1,stroke_width=0).move_to(pt(.67+width*1.36,.79))
        yield math('∑ |proj| = 2 w(θ)',3.43,-.15,31)
        if t>=86.7:
            yield math('W = (1 + 1 + 1) / 2',3.43,-1.34,35,G).set_opacity(ease(t,86.7))
            yield math('1.5',-3.65,.44,49,G).set_opacity(ease(t,87))



    def s1(self,t):
        if t<2:
            for x,col,title in [(-3.5,B,'공간의 거리'),(3.5,M,'직합의 가법성')]:
                yield self.panel(x,2.24,6.2,2.4,col)
                yield label(title,pt(x,2.88),28,col)
                if x<0:
                    yield edge(pt(x-1.5,1.83),pt(x+1.5,1.83))
                    for dx in [-1.5,1.5]:yield Dot(pt(x+dx,1.83),radius=.13,color=B)
                    yield math('d',x,2.23,25,G)
                else:yield math('F(U ⊕ V) = F(U) + F(V)',x,1.91,29)
                yield Arrow(pt(x,1),pt(x*.21,-.49),buff=.05,color=col,stroke_width=3)
            yield DashedVMobject(RoundedRectangle(width=5,height=1.45,corner_radius=.15,color=G).move_to(pt(0,-1.32)),num_dashes=50)
            yield math('H(T; x)    ?',0,-1.32,40,G)
            return
        u=ease(t,6,2)
        yield math('1988     ·     Volker Strassen',0,1.8+1.85*u,34,G).set_opacity(ease(t,2))
        yield label('텐서의 점근적 스펙트럼',pt(0,.4+2.25*u),36,W).set_opacity(ease(t,4))
        if t<8:
            yield math('Asymptotic Spectrum of Tensors',0,-.58+2.25*u,30,D).set_opacity(ease(t,5)*(1-u))
            return
        if t<11:
            for sign,name,col in [(-1,'T',B),(1,'U',M)]:
                x=sign*(2.44-1.7*ease(t,8,2))
                y=.28-sign*.74*ease(t,8,2)
                yield self.panel(x,y,1.42,1.42,col)
                yield math(name,x,y,37,col)
            yield math('F(T ⊕ U) = F(T) + F(U)',0,-1.86,36,G)
            return
        for i,(title,formula) in enumerate([('직합','F(T ⊕ U) = F(T) + F(U)'),('텐서 곱','F(T ⊗ U) = F(T) F(U)'),('국소 선형변환','F(T′) ≤ F(T)')]):
            y=1.35-1.46*i
            opacity=ease(t,[10,12.4,13.45][i])
            yield label(title,pt(-4.4,y),28,B).set_opacity(opacity)
            yield math(formula,1.75,y,35).set_opacity(opacity)

    def s2(self,t):
        if t<20:
            u=ease(t,16.7,1.8)
            for sign,v,col in [(-1,'i',B),(1,'j',M)]:
                x=sign*3.45*(1-u)
                yield self.wire(x,2.4-u*(1.6+sign*.54),1.85+u,v,col)
                yield math('F = 2',x,1.34,30,col).set_opacity(1-u)
            yield math('⊗',0,2.4,39).set_opacity(1-u)
            yield math('F(T ⊗ U) = F(T) F(U)',0,-1.94,32)
            yield math('2 × 2 = 4',0,-.91,37,G).set_opacity(ease(t,18))
            if t>=18.3:yield math('00       01       10       11',0,2.91,32,D).set_opacity(ease(t,18.3))
            return
        yield self.wire(0,3,3.5)
        yield math('T = e₀ ⊗ e₀ + e₁ ⊗ e₁',0,2.16,32)
        yield math('A = (1   0)',3.5,1.18,31,G).set_opacity(ease(t,20))
        if t>=21:
            yield math('T′ = (I ⊗ A) T = e₀ ⊗ 1',0,.02,36,M).set_opacity(ease(t,21))
            yield math('F :   2  →  1',0,-1.04,38,G).set_opacity(ease(t,21.6))
            yield math('F(T′) ≤ F(T)',0,-2,32).set_opacity(ease(t,22))

    def s3(self,t):
        u=ease(t,24.6,1.4)
        x=-3.7*u
        yield label('평가값',pt(x,3.2),30,B)
        yield math('2 × 2 = 4',x,2.13,42)
        for i in range(4):
            p=pt(x+(i%2-.5)*1.55,.55-i//2*1.43)
            yield self.panel(*p[:2],1.34,1.26,B)
            yield label(f'{i:02b}',p,30)
        if t>=26:
            yield math('log₂  →',0,1.02,32,G)
            yield label('비용' if t>=30 else '로그 평가값',pt(3.7,3.2),30,M)
            yield math('1 + 1 = 2',3.7,2.13,42,M).set_opacity(ease(t,26))
            for i,col in enumerate([B,M]):
                p=pt(2.6+i*2.2,-.15)
                yield self.panel(*p[:2],2,1.45,col)
                yield label('1 bit',p,28,col).set_opacity(ease(t,27+i*.5))
            yield math('log₂ F(T ⊗ U) = log₂ F(T) + log₂ F(U)',0,-2.03,33,G).set_opacity(ease(t,28))

    def s4(self,t):
        distance=1+.9*ease(t,33,2)-.9*ease(t,35.2,2.7)
        r=2.4*distance
        yield self.wire(0,.67,r)
        for sign,name in [(-1,'A'),(1,'B')]:
            yield label(name,pt(sign*r,1.57),27,D)
            yield edge(pt(sign*r,-.08),pt(sign*r,-.46),G)
        yield edge(pt(-r,-.46),pt(r,-.46),G)
        yield math(f'd = {distance:.2f}',0,-.98,31,G)
        yield math(f'H = {distance:.2f}',0,-1.99,40,W).set_opacity(ease(t,33))
        if t<38:
            yield label('한 비트를 공유하는 두 지점',pt(0,3.16),30,D)
        else:
            x=1.67*np.sin((t-38)*1.15)
            yield DashedVMobject(Circle(radius=.39,color=D).move_to(pt(x,3.42)),num_dashes=14)
            yield label('C',pt(x,3.42),27,D)
            yield math('dim V(C) = 1',x,2.55,24,D)
            if t>=41:yield math('T  →  T ⊗ e',4.68,2.33,28,M).set_opacity(ease(t,41))

    def s5(self,t):
        for x,col,title,rows,start in [(-3.65,B,'대수적 조건',['직합의 가법성','텐서 곱의 곱셈성','국소 선형변환의 단조성'],45),
                (3.65,M,'기하학적 조건',['공유 비용과 거리의 일치','보조 지점 추가의 일관성'],46.4)]:
            if t<start:continue
            yield self.panel(x,2.02,6.6,3.64,col)
            yield label(title,pt(x,3.14),30,col)
            for i,row in enumerate(rows):
                yield label(row,pt(x,2.31-.8*i),26,W).set_opacity(ease(t,start+i*.48))
            if t>48:
                yield Arrow(pt(x,.22),pt(.26*x,-.78),color=col,buff=.06,stroke_width=3).set_opacity(ease(t,48))
        if t>=49:
            yield self.panel(0,-1.61,9.2,1.64,G)
            yield math('Theorem 1.1    ·    Euclidean prices',0,-1.23,25,D)
            yield label('일관된 가격 체계  H(T; x)  가 존재한다',pt(0,-1.95),29,G).set_opacity(ease(t,49.6))



    def s9(self,t):
        if t<99:
            bits=1 if t<97 else 2 if t<98 else 3
            value=format(int(t*1.4)%(2**bits),f'0{bits}b')
            corners=self.triangle*5.08+pt(-3.52,.34)
            for i,p in enumerate(corners):yield edge(p,corners[i-1],B,True)
            for p in corners:
                yield self.panel(*p[:2],1.38,.75,B)
                yield label(value,p,26)
            yield math(f'H = {1.5*bits:.1f}',-3.52,.02,33,G)
            yield label('공통 인덱스',pt(3.41,3.07),29,B)
            yield label(f'{2**bits}가지 값     ·     {bits} bit',pt(3.41,2.15),26,D)
            yield math('W(S) = 3 / 2',3.41,.98,35,M).set_opacity(ease(t,92))
            if t>=94:
                yield label('공동 볼록성 조건 아래',pt(3.41,-.19),24,D)
                yield math('H(Δₛ(2)) = W(S)' if bits==1 else 'H(Δₛ(q)) = W(S) log₂ q',3.41,-1.22,34,G).set_opacity(ease(t,94))
            return
        for sign,col,title,description,start in [(-1,M,'볼록기하학 · 다양성 이론','정규화된 평균 폭',99),
                (1,B,'스트라센의 점근적 스펙트럼','직합 · 텐서 곱 · 국소 선형변환',101.8)]:
            if t<start:continue
            x=3.65*sign
            yield self.panel(x,1.91,6.68,3.98,col)
            yield label(title,pt(x,3.22),27,col)
            yield label(description,pt(x,.43),23,D)
            corners=self.triangle*2.05+pt(x,1.66)
            for i,p in enumerate(corners):yield edge(p,corners[i-1],col,sign>0)
            for p in corners:yield Dot(p,color=col,radius=.09) if sign<0 else node(p,'i',col,.21)
            yield math('P / 2' if sign<0 else 'H',x,1.55,22)
            if t>107:yield Arrow(pt(x,-.08),pt(.28*x,-.94),buff=.04,color=col,stroke_width=3).set_opacity(ease(t,107))
        if 104<=t<107:
            yield math('3 ≠ 2√2',0,-1.03,40,'#FF827D')
            yield label('분할 랭크의 기하평균은 직합 가법성을 위반',pt(0,-1.97),25,D)
        if t>=107:
            yield label('유클리드 가격의 존재 정리',pt(0,-1.27),28,G).set_opacity(ease(t,107))
            yield math('H(Δₛ(2)) = W(S)',0,-2.07,36,G).set_opacity(ease(t,109))

    def s10(self,t):
        if t<121:
            u=1-ease(t,120)
            paper=ImageMobject(str(HERE/'theorem.png'))
            paper.width=7.12
            yield paper.move_to(pt(-3.82,1.1)).set_opacity(u)
            yield math('Theorem 1.1    ·    Euclidean prices',-3.82,3.28,27,D).set_opacity(u)
            yield label('Lean 형식화 범위',pt(3.62,3.28),29,M).set_opacity(u)
            for i,(title,condition) in enumerate([('유클리드 가격 체계','유한차원 유클리드 공간'),('정규화된 평균 폭 공식','공동 볼록성 조건을 갖춘 유클리드 차트')]):
                y=2.02-1.9*i
                alpha=u*ease(t,114.4+i*2.25)
                yield label(title,pt(3.62,y),27,G).set_opacity(alpha)
                yield label(condition,pt(3.62,y-.72),22,D).set_opacity(alpha)
            yield math('OpenAI   /   Lean formalization   /   Family 379',0,-1.8,23,D).set_opacity(u)
            return
        u=ease(t,121,1.7)
        corners=self.triangle*(3.4+1.73*u)+pt(0,.33)
        for i,p in enumerate(corners):
            q=corners[(i+1)%3]
            active=t>=125+i*.4
            col=self.colors[i] if active else B
            yield edge(p,q,col,not active)
            if active:
                pos=(p+q)/2+[DOWN*.52,RIGHT*.53,LEFT*.53][i]
                yield label('kij'[i],pos,32,col)
        for i,p in enumerate(corners):
            yield node(p,'i' if t<124 else 'BCA'[i],B if t<124 else D)
        if t<124:yield math('1.5',0,.1,44,G).set_opacity(1-ease(t,123))

class Shot01(Chapter): pass
class Shot02(Chapter): pass
class Shot03(Chapter): pass
class Shot04(Chapter): pass
class Shot05(Chapter): pass
class Shot06(Chapter): pass
class Shot07(Chapter): pass
class Shot08(Chapter): pass
class Shot09(Chapter): pass
class Shot10(Chapter): pass
