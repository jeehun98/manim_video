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




    colors=[B,M,'#BB9CF8']

    def panel(self,x,y,w,h,col):
        return RoundedRectangle(width=w,height=h,corner_radius=.16,color=col,stroke_width=2,
                                fill_color=NAVY,fill_opacity=.82).move_to(pt(x,y))



    purple='#BF9CF6'
    directions=np.array([UP,pt(-np.sqrt(3)/2,-.5),pt(np.sqrt(3)/2,-.5)])

    @lru_cache(128)
    def diagram(self,x,y,r,kind='matrix',pair=-1):
        center=pt(x,y)
        corners=center+r*self.directions
        group=VGroup()
        for i,p in enumerate(corners):
            q=corners[(i+1)%3]
            color=[M,self.purple,B][i]
            if kind=='tree':
                selected=i in (pair,(pair+1)%3) and pair>=0
                group.add(edge(center,p,G if selected else M).set_stroke(width=6 if selected else 3))
            else:
                if kind=='plane':color=G if pair==i else B
                if kind=='common':color=B
                group.add(edge(p,q,color,kind=='common'))
                if kind=='matrix':
                    shift=[LEFT,DOWN,RIGHT][i]*.44
                    group.add(label('jki'[i],(p+q)/2+shift,26,color))
        if kind=='tree':group.add(Dot(center,radius=.115,color=W))
        for i,p in enumerate(corners):
            group.add(node(p,'ℓ' if kind=='common' else 'ABC'[i],B if kind=='common' else D,.31))
        return group



    @lru_cache(8)
    def coefficients(self,symbols=False):
        grid_cells=VGroup()
        for i,j in product(range(3),repeat=2):
            p=pt((j-1)*1.12,(1-i)*1.12)
            middle=i==j==1
            col=G if middle else B if symbols else D
            value='x' if middle else 'abcdefghi'[3*i+j] if symbols else '0'
            grid_cells.add(self.panel(*p[:2],1.02,1.02,col),math(value,*p[:2],29,col))
        return grid_cells

    def s1(self,t):
        u=ease(t,2,4)
        if t<6:
            yield self.coefficients().copy().move_to(pt(-3.56-6.4*u,.92))
            for sign in [-1,1]:
                yield edge(pt(-3-6.4*u,.92+.5*sign),pt(1-3.12*u,.92+1.83*sign),G,True).set_opacity(1-u)
        yield self.panel(3.12*(1-u),.92,4.2,3.7,G)
        yield math('x' if t<7 else 'x = 2ᵐ',3.12*(1-u),.92,79 if t<7 else 56,G)
        if t<4:yield label('텐서의 계수',pt(3.12*(1-u),-1.73),27,D).set_opacity(1-ease(t,2))
        yield math('Arithmetic Tensor Geometry',0,3.55,35,W).set_opacity(ease(t,2))
        if t<7:yield label('2026년 12월 12일 공개',pt(0,-1.91),25,D).set_opacity(ease(t,3)*(1-ease(t,6)))
        for i in range(6):
            if t>7+i*.35:yield math(str(2**i),(i-2.5)*1.78,-1.87,35,B).set_opacity(ease(t,7+i*.35,.65))

    def s2(self,t):
        yield Arrow(pt(-6.25,-1.13),pt(6.71,-1.13),buff=0,color=D,stroke_width=2)
        yield math('0',-6.25,-1.67,23,D)
        for i in range(6):
            x=-6.25+12.5*2**(i-5)
            pos=interpolate(pt((i-2.5)*1.78,2.28),pt(x,-1.13),ease(t,10+i*.09,1.13))
            yield Dot(pos,radius=.097,color=B)
            if i>=2:
                yield math(str(2**i),x,-1.68,24,B)
                u=ease(t,11.7+(i-2)*.55,.7)
                y=-.38+(i-2)*.99
                if u>0:
                    end=pt(-6.25+u*(x+6.25),y)
                    yield edge(pt(-6.25,y),end,B)
                    yield Dot(end,radius=.095,color=B)
                    yield math(str(2**i),x,y+.31,22,W).set_opacity(u)
        yield math('|2ᵐ|∞ = 2ᵐ',0,3.7,37,B).set_opacity(ease(t,13.45))

    def s3(self,t):
        if t<21:
            yield math('16 = 2⁴',0,3.18,47,G)
            for i in range(5):
                x=2.71*(i-2)
                u=ease(t,16+.65*i,.58)
                if not u:continue
                if i:
                    yield Arrow(pt(x-1.98,1.18),pt(x-.72,1.18),buff=.06,color=M).set_opacity(u)
                    yield math('÷ 2',x-1.35,1.71,23,M).set_opacity(u)
                yield self.panel(x,1.18,1.34,1.3,M)
                yield math(str(16>>i),x,1.18,37).set_opacity(u)
            yield math('16 = 2 × 2 × 2 × 2',0,-.5,33,D).set_opacity(ease(t,18.4))
            yield math('v₂(16) = 4',0,-1.67,40,M).set_opacity(ease(t,19))
            return
        for x,col,title in [(-3.73,B,'일반적인 절댓값'),(3.73,M,'2진 절댓값')]:
            yield label(title,pt(x,3.74),28,col)
            yield edge(pt(x-3.21,-.64),pt(x+3.21,-.64),D)
            for i in range(6):
                u=ease(t,21+i*.36,.65)
                px=x+(i-2.5)*1.03
                h=3.15*u*2**(i-5 if x<0 else -i)
                if h>0:
                    yield Rectangle(width=.67,height=h,stroke_width=0,fill_color=col,fill_opacity=.76).move_to(pt(px,-.64+h/2))
                    yield math(str(2**i) if x<0 or not i else f'1/{2**i}',px,h-.27,21,col)
                yield math(str(i),px,-1.03,19,D)
            yield math('m',x+3.23,-1.04,20,D)
        yield math('|16|₂ = 2⁻⁴ = 1/16',0,-1.99,32,G).set_opacity(ease(t,23.5))

    def s4(self,t):
        if t<36:
            m=min(6,int((t-27)*1.06))
            for x,col,formula,sign in [(-3.72,B,'|2ᵐ|∞ = 2ᵐ',1),(3.72,M,'|2ᵐ|₂ = 2⁻ᵐ',-1)]:
                yield math(formula,x,3.61,36,col)
                yield edge(pt(x-2.86,.16),pt(x+2.86,.16),D)
                yield edge(pt(x-2.86,.16),pt(x-2.86,2.97),D)
                def point(k):
                    return pt(x-2.86+k*.95,.16+2.6*2**(sign*k-(6 if sign>0 else 0)))
                yield VMobject(color=col,stroke_width=3).set_points_as_corners([point(k) for k in np.linspace(0,6,121)])
                for i in range(7):yield math(str(i),x-2.86+i*.95,-.21,19,D)
                yield math('m',x+3.27,-.21,21,D)
                yield Dot(point(m),color=G,radius=.117)
                yield math(str(2**m) if sign>0 or not m else f'1/{2**m}',x,-.94,37,col)
            yield label('각 그래프의 세로축 최댓값은 64와 1',pt(0,-2.07),22,D).set_opacity(1-ease(t,32.4,.6))
            if t>=33:yield math('2ᵐ × 2⁻ᵐ = 1',0,-2.05,39,G).set_opacity(ease(t,33))
            return
        yield math('12 = 2² × 3',0,3.62,37,G)
        for i,(v,value,col) in enumerate([('∞','12',B),('2','1/4',M),('3','1/3',self.purple),('5, 7, …','1',D)]):
            x=(i-1.5)*3.38
            u=ease(t,36+i*.34,.65)
            if u:
                yield edge(pt(0,3.1),pt(x,2.22),col).set_opacity(u)
                yield self.panel(x,1.25,2.9,1.94,col)
                yield math(v,x,1.68,27,col).set_opacity(u)
                yield math(value,x,.84,32,W).set_opacity(u)
        yield math('12 × 1/4 × 1/3 = 1',0,-.46,34,G).set_opacity(ease(t,38))
        yield math('|x|∞  ∏ₚ |x|ₚ = 1',0,-1.48,37,W).set_opacity(ease(t,39))
        yield label('0이 아닌 유리수 x   ·   모든 소수 p',pt(0,-2.27),22,D).set_opacity(ease(t,40))



    def s5(self,t):
        if t<47:
            u=ease(t,42,3)
            yield math('x',-4.4*u,.91,round(78-17*u),G)
            yield Arrow(pt(-3.34,.91),pt(-.32,.91),buff=.12,color=D).set_opacity(u)
            yield self.coefficients(True).copy().move_to(pt(2.62+8*(1-u),.91))
            yield label('하나의 수',pt(-4.4,-1.82),27,D).set_opacity(u)
            yield label('텐서의 계수들',pt(2.62,-1.82),27,D).set_opacity(u)
            return
        if t<56:
            yield math('T',0,3.49,42,G)
            for i,(x,col,name) in enumerate([(-4.74,B,'ℝ'),(0,M,'ℚ₂'),(4.74,self.purple,'ℚ₃')]):
                u=ease(t,47+i*.61,1.2)
                if not u:continue
                yield edge(pt(0,3.02),pt(x,2.28),col).set_opacity(u)
                yield self.panel(x,.72,3.83,3.1,col)
                yield math(name,x,1.81,30,col).set_opacity(u)
                points=pt(x,.43)+self.directions*.94
                for j,p in enumerate(points):
                    yield edge(p,points[j-1],col).set_opacity(u)
                    yield Dot(p,color=col,radius=.102).set_opacity(u)
                yield label('국소 가격',pt(x,-1.31),23,col).set_opacity(ease(t,52+i*.42))
            yield math('Arithmetic Tensor Geometry',0,-2.12,31,G).set_opacity(ease(t,50))
            return
        yield self.coefficients(True).copy().move_to(pt(3.86,1.4))
        for i,col in enumerate(self.colors):
            points=pt(-4.85+i,1.94-.57*i)+self.directions*1.32
            yield Polygon(*points,color=col,stroke_width=3,fill_opacity=.05)
        yield label('여러 장소에서 측정한 가격',pt(-3.85,-.83),26,B)
        yield label('계수의 산술적 크기',pt(3.86,-.83),26,G)
        yield math('↔',0,1.34,55,W).set_opacity(ease(t,58))
        yield label('아델적 비교 부등식',pt(0,-1.98),30,G).set_opacity(ease(t,58.6))

    def s6(self,t):
        yield label('산술적 텐서 기하학',pt(0,3.73),33,G)
        titles=['샤누엘 추측','abc 추측','확장 리만 가설','홀수 제타값의 독립성','보이타 추측','멈퍼드–테이트 추측']
        for i,title in enumerate(titles):
            x=(i%3-1)*4.7
            y=1.75-(i//3)*1.45
            col=self.colors[i%3]
            u=ease(t,62+i*.69)
            if i<3:yield edge(pt(0,3.23),pt(x,2.36),col).set_opacity(ease(t,61+i*.3))
            if u:
                yield self.panel(x,y,4.28,1.17,col)
                yield label(title,pt(x,y),24,col).set_opacity(u)
        yield label('2026년 12월 12일 공개 원고의 연구 주제',pt(0,-.94),25,D).set_opacity(ease(t,66))
        if t>=68:
            yield label('증명의 타당성과 독창성은 결과별로 독립적인 검토 필요',pt(0,-1.99),27,G).set_opacity(ease(t,68))
        if t>=74:yield Rectangle(width=16,height=7.2,stroke_width=0,fill_color='#09121E',fill_opacity=ease(t,74)).move_to(pt(0,.88))

    def s7(self,t):
        u=ease(t,79,2)
        r=3.06-.94*u
        center=pt(-3.65*u,.04+1.17*u)
        corners=center+r*self.directions
        col=M if t>=81 else B
        for i,p in enumerate(corners):
            q=corners[i-1]
            yield edge(p,q,col,t<81).set_opacity(ease(t,75,1.7))
            if t<81:
                shift=[RIGHT,LEFT,DOWN][i]*.48
                yield math('1',*((p+q)/2+shift)[:2],25,G).set_opacity(ease(t,76)*(1-u))
        for p in corners:
            if t<81:yield node(p,1,B).set_opacity(ease(t,75,1.6))
            else:yield Dot(p,radius=.14,color=M)
        yield math('1.5' if t<81 else 'P / 2',center[0],center[1]-.12,40,G).set_opacity(ease(t,76.5))
        if t>=81:
            for i,j in product(range(4),repeat=2):
                col=B if i<2 and j<2 else self.purple if i>=2 and j>=2 else '#304255'
                p=pt(3.65+(j-1.5)*.77,1.52+(.5*3-i)*.77)
                yield Square(.7,color=col,stroke_width=1.8,fill_color=col,fill_opacity=.15).move_to(p)
            for x,y in [(2.88,2.29),(4.42,.75)]:
                yield Square(.76,stroke_width=0,fill_color=NAVY,fill_opacity=1).move_to(pt(x,y))
            yield math('T',2.88,2.29,35,B)
            yield math('U',4.42,.75,35,self.purple)
            yield math('F(T ⊕ U) = F(T) + F(U)',3.65,-1.71,28,W).set_opacity(ease(t,82))
            yield math('W(S) = P / 2',-3.65,-1.71,30,W)
            yield label('볼록기하학과 다양성 이론',pt(-3.65,-.78),25,M).set_opacity(ease(t,83))
            yield label('스트라센의 점근적 스펙트럼',pt(3.65,-.78),25,B).set_opacity(ease(t,84))



    def s8(self,t):
        if t<95:
            for x,title,formula,col in [(-3.7,'기하학적 측정','W(S)',M),(3.7,'텐서의 대수적 규칙','F(T ⊗ U) = F(T) F(U)',B)]:
                yield self.panel(x,2.56,6.4,2.32,col)
                yield label(title,pt(x,3.07),27,col)
                yield math(formula,x,2.12,31,W)
                yield edge(pt(x,1.38),pt(0,.63),col).set_opacity(ease(t,87,1.5))
            if t<91:
                yield label('분할 랭크의 기하평균',pt(0,-.09),26,D).set_opacity(ease(t,88))
                yield math('3 ≠ 2√2',0,-1.34,44,'#FF827D').set_opacity(ease(t,89))
            else:
                yield label('유클리드 가격 체계의 존재',pt(0,.03),29,G).set_opacity(ease(t,91))
                yield math('H(Δₛ(q)) = W(S) log₂ q',0,-1.06,40,G).set_opacity(ease(t,92))
                yield label('공통 인덱스의 비용   ·   공동 볼록성 조건 아래',pt(0,-2.07),23,D).set_opacity(ease(t,93))
            return
        u=ease(t,95,2)
        for side,kind,formula in [(-1,'common','1.5 log₂ r'),(1,'matrix','3 log₂ n')]:
            x=side*(2.4+1.74*u)
            yield self.diagram(round(x,2),1.49,2.06,kind)
            yield math(formula,x,-.95,34,W).set_opacity(ease(t,97))
        yield Arrow(pt(-1.76,1.48),pt(1.76,1.48),color=G,buff=.04).set_opacity(ease(t,97))
        yield label('국소 선형변환',pt(0,2.13),24,G).set_opacity(ease(t,97))
        yield math('≥',0,-.95,43,G).set_opacity(ease(t,98))
        yield math('r ≥ n²',0,-2.01,41,G).set_opacity(ease(t,100.6))

    def s9(self,t):
        center=pt(0,1.2)
        tilt=.075*np.sin(np.pi*ease(t,115,5))
        scale=1-.13*ease(t,118,2.65)
        final=ease(t,118.4,2)
        for i,(title,sign,level,col,symbol) in enumerate([
            ('볼록기하학',-1,1,M,'W'),('텐서 대수학',1,1,B,'T'),
            ('계산 복잡도',-1,-1,self.purple,'ω'),('정수론',1,-1,D,'ℚ')]):
            pos=center+scale*pt(sign*5.01-level*tilt,level*1.94+sign*tilt*3)
            start=[104,105,113,114][i]
            if t<start:continue
            u=ease(t,start,1.4)
            connect=ease(t,[107,108,113.6,114.6][i],1.4)
            if connect>0:
                yield edge(pos,interpolate(pos,center,connect),G).set_stroke(width=2,opacity=.86)
            if final<1:
                if i==0:
                    pts=pos+self.directions*.89
                    yield Polygon(*pts,color=M,stroke_width=2).set_stroke(opacity=u*(1-final))
                    yield math('W',*pos[:2],24,M).set_opacity(u*(1-final))
                elif i==1:
                    tiles=self.coefficients().copy().scale(.45).move_to(pos)
                    for cell in tiles:
                        if isinstance(cell,RoundedRectangle):
                            cell.set_fill(opacity=.98*u*(1-final)).set_stroke(opacity=u*(1-final))
                        else:
                            cell.set_opacity(u*(1-final))
                    yield tiles
                elif i==2:
                    for v in self.directions:
                        yield edge(pos,pos+v*.9,col).set_opacity(u*(1-final))
                        yield Dot(pos+v*.9,radius=.1,color=col).set_opacity(u*(1-final))
                else:
                    yield math('|x|∞    |x|₂    |x|ₚ',*pos[:2],28,W).set_opacity(u*(1-final))
            if final>0:yield node(pos,symbol,col,.49).set_opacity(final)
            yield label(title,pos+DOWN*(1.21-.28*final),24,col).set_opacity(u)
        if t<107:yield math('r ≥ n²',0,1.2,39,G).set_opacity(1-ease(t,105,2))
        if t>=109:
            radius=1.46-.54*final
            yield Circle(radius=radius,color=G,stroke_width=3,fill_color=NAVY,fill_opacity=1).move_to(center)
            if final<1:
                yield label('유클리드',center+UP*.56,23,W).set_opacity(1-final)
                yield label('텐서 기하학',center,23,W).set_opacity(1-final)
                yield math('H(T; x)',0,.57,29,G).set_opacity(1-final)
            if final>0:yield math('H',0,1.2,43,G).set_opacity(final)
        if t>=119:
            yield label('수학적 구조 사이의 새로운 연결',pt(0,-2.07),31,G).set_opacity(ease(t,119,1.6))
        if t>121.65:
            yield Rectangle(width=16.1,height=7.25,stroke_width=0,fill_color='#09121E',
                fill_opacity=ease(t,121.65,1.31)).move_to(pt(0,.88))

class Shot01(Chapter): pass
class Shot02(Chapter): pass
class Shot03(Chapter): pass
class Shot04(Chapter): pass
class Shot05(Chapter): pass
class Shot06(Chapter): pass
class Shot07(Chapter): pass
class Shot08(Chapter): pass
class Shot09(Chapter): pass
