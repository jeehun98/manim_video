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

    def cells(self,x,y,values,color,step=.97,focus=-1):
        group=VGroup()
        for i,v in enumerate(values):
            p=pt(x+(i%2-.5)*step,y+(.5-i//2)*step)
            col=G if i==focus else color
            group.add(Square(step*.93,color=col,stroke_width=4 if i==focus else 1.7,
                             fill_color=col,fill_opacity=.24 if i==focus else .08).move_to(p),
                      label(v,p,round(25*step),col))
        return group

    def s7(self,t):
        u=ease(t,101,7)
        left=pt(-5.65,-.98)
        right=pt(-1.05,-.98)
        top=pt(-3.35+2.37*np.sin(2*np.pi*u),-.98+2.3*np.sqrt(3)-1.8*np.sin(np.pi*u)**2)
        vertices=[left,right,top]
        lengths=[]
        for i,p in enumerate(vertices):
            q=vertices[(i+1)%3]
            length=np.linalg.norm(p-q)/2.3
            lengths.append(length)
            yield edge(p,q)
            yield math(f'{length:.2f}',*((p+q)/2+[DOWN,RIGHT,LEFT][i]*.51)[:2],24,G)
            yield Dot(p,radius=.135,color=B)
        perimeter=sum(lengths)
        yield label('유클리드 평면',pt(3.46,3.12),29,D)
        yield math(f'P = {perimeter:.3f}',3.46,1.99,33,B)
        yield math(f'D = P / 2 = {perimeter/2:.3f}',3.46,.91,32,M)
        yield math('P / D = 2',3.46,-.37,46,G)
        if t>=108:yield label('공간 자체를 바꾸면?',pt(3.46,-1.75),29,W).set_opacity(ease(t,108,1.5))

    def s8(self,t):
        pair=int((t-117)/1.64)%3 if t>=117 else -1
        x=3.66*ease(t,121.5,1.8)
        c=pt(x,1.03)
        if t<116:
            for i,v in enumerate(self.directions):
                p=c+v*(2.12*max(.005,ease(t,112+.65*i,1.8)))
                yield edge(c,p,M)
                yield node(p,'ABC'[i],M,.31)
            yield Dot(c,color=W)
        else:
            yield self.diagram(round(x,2),1.03,2.12,'tree',pair)
        for i,v in enumerate(self.directions):
            yield label('1',c+v*1.13+[RIGHT,DOWN,DOWN][i]*.39,24,W).set_opacity(ease(t,115))
        if pair>=0:
            yield math('1 + 1 = 2',x,-1.18,34,G)
            yield label('중심을 지나는 경로',pt(x,3.93),27,M)
        if t>=120:yield math('2 + 2 + 2 = 6',0,-2.12,32,W).set_opacity(ease(t,120))
        if t>=122.7:
            yield self.diagram(-3.66,1.03,2.12,'plane',pair)
            yield label('유클리드 직선 거리',pt(-3.66,3.93),27,B)
            yield math('d = 2',-3.66,-1.18,34,G)

    def s9(self,t):
        if t<141:
            c=pt(-4,.72)
            u=ease(t,130,2.4)-ease(t,134,2.2)
            lengths=np.array([1+.35*u,1+.52*u,1-.29*u])
            price=lengths.sum()-1/np.sum(1/lengths)
            for i,(v,length) in enumerate(zip(self.directions,lengths)):
                end=c+v*length*1.98
                yield edge(c,end,self.colors[i])
                yield Dot(end,radius=.16,color=self.colors[i])
                shift=[RIGHT*.94,DOWN*.92,DOWN*.92][i]
                yield label(f'{"abc"[i]} = {length:.2f}',(c+end)/2+shift,23,self.colors[i])
            yield Dot(c,radius=.12,color=W)
            yield label('공통 인덱스 한 비트의 가격 하한',pt(3.05,3.14),27,D)
            yield math('D ≥ D*',3.05,2.16,39,G).set_opacity(ease(t,129))
            if t>=132:
                yield math('D* = a + b + c − (1/a + 1/b + 1/c)⁻¹',3.05,1.02,28,W).set_opacity(ease(t,132))
                yield math(f'D* ≈ {price:.3f}' if t<136.2 else 'D* = 3 − 1/3 = 8/3',3.05,-.21,36,G)
            if t>=137:
                yield label('원고의 등호 성립 조건 아래',pt(3.05,-1.23),24,D).set_opacity(ease(t,137))
                yield math('D = D* = 8/3',3.05,-2.01,32,M).set_opacity(ease(t,138))
            return
        for x,kind,title,formula in [(-3.63,'plane','유클리드 평면','6 / 3 = 2'),(3.63,'tree','임계 가격을 갖는 세 갈래 공간','6 / (8/3) = 9/4')]:
            yield label(title,pt(x,3.82),26,D)
            yield self.diagram(x,1.02,1.94,kind)
            yield math(formula,x,-1.26,38,G if x>0 else W).set_opacity(ease(t,141 if x<0 else 142.5))
        yield label('세 쌍의 거리 합  /  공통 비트의 비용',pt(0,-2.23),23,D)

    def s10(self,t):
        if t<153:
            yield self.diagram(-5,1.12,1.66,'tree')
            yield math('6 / (8/3) = 9/4',-5,-.82,29,G)
            u=ease(t,145.5,2.6)
            squeeze=ease(t,148,2.7)
            points={}
            for i,j in product(range(4),range(6)):
                end=pt(.36+(j-2.5)*(1-.31*squeeze),1.51+(i-1.5)*(.89-.27*squeeze))
                p=interpolate(pt(-5,1.12)+self.directions[(i+j)%3]*1.66,end,u)
                points[i,j]=p
                for key in [(i-1,j),(i,j-1)]:
                    if key in points:yield Line(points[key],p,color=D,stroke_width=1.5,stroke_opacity=u)
                yield Dot(p,radius=.077,color=B).set_opacity(u)
            yield label('텐서 네트워크 추가 논증',pt(.36,-.82),24,B).set_opacity(u)
            if t>=150:
                yield math('ω ≥ 9/4',5.29,1.52,42,G).set_opacity(ease(t,150))
                yield label('원고의 하한',pt(5.29,.49),26,D)
            return
        yield label('정사각행렬 곱셈의 복잡도 지수  ω',pt(0,3.54),31,W)
        yield edge(pt(-5.6,.49),pt(5.6,.49),D)
        for i in range(5):
            x=-5.6+2.8*i
            yield edge(pt(x,.32),pt(x,.66),D)
            yield math(f'{2+i/4:.2f}',x,-.07,25,D)
        for x,y,col,v,start in [(-5.6,2.32,M,'하한   ω ≥ 9/4',153),(5.6,1.25,B,'상한   ω ≤ 9/4',154.8)]:
            u=ease(t,start,158.5-start)
            if u>.03:yield Arrow(pt(x,y),pt(x+(-2.8-x)*u,y),buff=0,color=col,stroke_width=5)
            yield label(v,pt(np.sign(x)*3.7,y+.44),25,col).set_opacity(ease(t,start))
        if t>=158:
            yield edge(pt(-2.8,.52),pt(-2.8,2.66),G,True)
            yield Dot(pt(-2.8,.49),radius=.13,color=G)
            yield math('ω = 9/4 = 2.25',0,-1.13,43,G).set_opacity(ease(t,158))
            yield label('공개 원고에서 제시한 결론',pt(0,-2.09),23,D).set_opacity(ease(t,159))



    def s1(self,t):
        if t<1:
            yield self.diagram(0,.33,2.96)
            return
        j=int(t*1.3)%2
        for m,(x,name,col,indices) in enumerate([(-4.85,'A',B,'ij'),(0,'B',M,'jk'),(4.85,'C',self.purple,'ik')]):
            yield math(name,x,3.7,34,col)
            focus=[j,2*j+1,1][m] if t>=3+2*m else -1
            values=[name.lower()+k for k in ['₁₁','₁₂','₂₁','₂₂']]
            yield self.cells(x,1.58,values,col,1.06,focus)
            yield math(indices[0],x-1.45,1.58,28,col)
            yield math(indices[1],x,3,28,col)
        for x,symbol in [(-2.43,'×'),(2.43,'=')]:yield math(symbol,x,1.58,39)
        if t<12:
            yield math('c₁₂ = a₁₁ b₁₂ + a₁₂ b₂₂',0,-.5,38,G).set_opacity(ease(t,4))
            yield math('Cᵢₖ = ∑ⱼ Aᵢⱼ Bⱼₖ',0,-1.81,36).set_opacity(ease(t,8))
        else:
            yield label('행렬 곱셈 텐서',pt(0,-.33),28,D)
            yield math('Tₙ = ∑  eᵢⱼ ⊗ eⱼₖ ⊗ eₖᵢ',0,-1.32,38,G)
            yield math('1 ≤ i, j, k ≤ n',0,-2.14,24,D)

    def s2(self,t):
        u=ease(t,16,4)
        corners=self.directions*2.95+pt(0,.47)
        for i,p in enumerate(corners):
            q=corners[(i+1)%3]
            v=ease(t,20+i*1.74,1.3)
            col=[M,self.purple,B][i]
            if v>0:
                yield edge(p,interpolate(p,q,v),col)
                yield math('jki'[i],*((p+q)/2+[LEFT,DOWN,RIGHT][i]*.48)[:2],32,col).set_opacity(v)
        for i,p in enumerate(corners):
            q=interpolate(pt((i-1)*4.85,1.3),p,u)
            yield self.panel(*q[:2],2.08,1.1,D)
            yield math(['A (i, j)','B (j, k)','C (i, k)'][i],*q[:2],27)
        yield label('한 변의 길이  1',pt(0,-2.26),23,D).set_opacity(ease(t,20))

    def s3(self,t):
        yield self.diagram(-3.7,.53,2.69)
        n=[2,4,8,16][min(3,int((t-28)/1.52))] if t<34 else 'n'
        yield label(f'각 인덱스의 값  {n}개',pt(3.31,3.42),27,D)
        for i,col in enumerate([B,M,self.purple]):
            end=pt(3.3,2.39-i*.94)
            start=pt(-3.7,.53)-self.directions[(i+1)%3]*1.34
            u=ease(t,28.5+i*1.25)
            p=interpolate(start,end,u)
            yield math(f'{"ijk"[i]}      1 × log₂ {n}',*p[:2],30,col).set_opacity(u)
        if t<34:
            yield math(f'log₂ {n} = {int(np.log2(n))}',3.3,-1.12,36,G)
        else:
            yield math('H(Tₙ) = 3 log₂ n',3.3,-1.06,41,G).set_opacity(ease(t,34,1.5))
            yield label('독립적인 세 연결의 합',pt(3.3,-2),24,D).set_opacity(ease(t,36))

    def s11(self,t):
        if t<167:
            yield self.cells(-5,1.14,['a₁₁','a₁₂','a₂₁','a₂₂'],B,1.08)
            yield label('행렬 곱셈',pt(-5,-1.22),26,D)
            if t>=162.5:
                yield Arrow(pt(-3.65,1.18),pt(-2,1.18),buff=.05,color=D)
                yield self.diagram(0,.94,1.76)
                yield label('세 인덱스의 공유',pt(0,-1.22),26,D)
            if t>=164.6:
                yield Arrow(pt(2,1.18),pt(3.3,1.18),buff=.05,color=D)
                yield self.diagram(5,.94,1.76,'tree')
                yield label('공간의 변화',pt(5,-1.22),26,D)
                yield math('6 / (8/3) = 9/4',5,-2.1,28,G).set_opacity(ease(t,165))
            return
        u=ease(t,167,1.8)
        for i,j in product(range(3),repeat=2):
            p=pt(-3.56+(i-1)*1.12,.92+(j-1)*1.12)
            col=G if i==j==1 else D
            yield self.panel(*p[:2],1.02,1.02,col)
            yield math('x' if i==j==1 else '0',*p[:2],29,col)
        for sign in [-1,1]:
            yield edge(pt(-3,.92+.5*sign),pt(1,.92+1.83*sign),G,True).set_opacity(u)
        yield self.panel(3.12,.92,4.2,3.7,G)
        yield math('x',3.12,.92,round(34+45*u),G)
        yield label('텐서의 계수',pt(3.12,-1.73),27,D)



    def s4(self,t):
        if t<43:
            yield self.diagram(0,1.71,1.72)
            yield math('Tₙ = R₁ + R₂ + ⋯ + Rᵣ',0,-1.21,41,G).set_opacity(ease(t,39,1.6))
            yield label('단순한 텐서들의 합',pt(0,-2.14),24,D).set_opacity(ease(t,41))
        elif t<49:
            for i,(values,col) in enumerate([('1, 2',B),('1, 3',M),('1, 4',self.purple)]):
                yield math(f'{"uvw"[i]} = ({values})',-4.65,2.59-i*1.27,34,col)
            yield math('R = u ⊗ v ⊗ w',-4.65,-1.33,33,G)
            u=ease(t,44.2,2.35)
            angle=.19+.43*ease(t,46,2.6)
            offset=pt(3.63*np.cos(angle),3.63*np.sin(angle))*u
            center=pt(2.23,.95)
            for sign in [-1,1]:
                p=center+sign*offset/2
                values=['1','3','2','6'] if sign<0 else ['4','12','8','24']
                if sign>0 and u<.55:continue
                yield self.cells(*p[:2],values,B if sign<0 else self.purple,1.03)
                yield math('× 1' if sign<0 else '× 4',p[0],p[1]+1.43,25,D)
            yield label('랭크 1 텐서',pt(2.23,-1.92),29,G).set_opacity(ease(t,47))
        else:
            for x,name,col in [(-4,'uℓ(A)',B),(4,'vℓ(B)',M)]:
                yield self.panel(x,2.86,3.47,1.16,col)
                yield math(name,x,2.86,35,col)
                yield Arrow(pt(x,2.23),pt(np.sign(x)*.59,1.26),color=col,buff=.07).set_opacity(ease(t,50))
            yield node(pt(0,1.14),'×',G,.53)
            yield math('uℓ(A) × vℓ(B) × wℓ',0,-.22,33,W).set_opacity(ease(t,52))
            if t>=54:
                yield math('C = ∑ℓ uℓ(A) vℓ(B) wℓ',0,-1.15,35,G).set_opacity(ease(t,54))
                yield label('최소 곱셈 수  =  텐서 랭크',pt(0,-2.12),26,D).set_opacity(ease(t,56))

    def s5(self,t):
        if t<68:
            yield math('ℓ = 1, 2, … , r',0,3.72,33,G)
            row=min(3,max(0,int((t-64)/1)))
            for i,suffix in enumerate(['₁','₂','₃','ᵣ']):
                y=2.56-i*1.16
                if row==i and t>=63:
                    yield RoundedRectangle(width=10.55,height=1.09,corner_radius=.14,color=G,stroke_width=3).move_to(pt(0,y))
                yield math('ℓ = '+['1','2','3','r'][i],-3.92,y,27,G).set_opacity(ease(t,61+i*.45))
                for j,col in enumerate(self.colors):
                    x=-1.48+j*2.67
                    yield self.panel(x,y,2.1,.85,col)
                    yield math('uvw'[j]+suffix,x,y,30,col)
            yield math('Rℓ = uℓ ⊗ vℓ ⊗ wℓ',0,-1.98,32,W)
            return
        yield self.diagram(-3.73,.74,2.61,'common')
        for i,col in enumerate(self.colors):
            yield math(['L₁(eℓ) = uℓ','L₂(eℓ) = vℓ','L₃(eℓ) = wℓ'][i],3.24,3.24-.9*i,30,col).set_opacity(ease(t,68+i*.55))
        yield math('Tₙ = (L₁ ⊗ L₂ ⊗ L₃) Δ₃(r)',3.24,.28,30,W).set_opacity(ease(t,70))
        yield math('W = 3 / 2',3.24,-.8,28,D).set_opacity(ease(t,71.6))
        yield math('H(Δ₃(r)) = 1.5 log₂ r',3.24,-1.9,35,G).set_opacity(ease(t,74))

    def s6(self,t):
        if t<89:
            for x,kind,title,formula in [(-4.19,'common','공통 인덱스 텐서','1.5 log₂ r'),(4.19,'matrix','행렬 곱셈 텐서','3 log₂ n')]:
                yield self.diagram(x,1.53,2.01,kind)
                yield label(title,pt(x,-.72),27,D)
                yield math(formula,x,-1.8,38,G)
            yield Arrow(pt(-1.98,1.55),pt(1.98,1.55),color=G,buff=.18).set_opacity(ease(t,79,1.5))
            yield label('국소 선형변환',pt(0,2.26),24,W).set_opacity(ease(t,80))
            yield label('비용 증가 불가',pt(0,.84),23,D).set_opacity(ease(t,81))
            yield math('≥',0,-1.8,47,G).set_opacity(ease(t,83))
        elif t<94:
            for i,line in enumerate(['3 log₂ n ≤ 1.5 log₂ r','2 log₂ n ≤ log₂ r','log₂(n²) ≤ log₂ r','r ≥ n²']):
                yield math(line,0,3.11-i*1.49,38 if i<3 else 48,G if i==3 else W).set_opacity(ease(t,88.1+1.35*i))
        else:
            r=round(8+8*ease(t,94,2)+16*ease(t,97,2))
            yield math(f'n = 4       r = {r}',0,3.54,33,D)
            for y,v,col,title in [(2.24,1.5*np.log2(r),B,'출발 비용'),(.95,6,M,'목표 비용')]:
                yield label(title,pt(-5.62,y),25,col)
                yield Rectangle(width=v*1.13,height=.53,stroke_width=0,fill_color=col,fill_opacity=.88).move_to(pt(-3.98+v*.565,y))
                yield math(f'{v:.2f}',5.87,y,29,col)
            yield math('r ≥ n² = 16',0,-.49,42,G)
            yield label('비용 조건 미달' if r<16 else '필요조건 충족',pt(0,-1.45),26,D)
            yield label('실제 분해의 존재는 별도 문제',pt(0,-2.21),22,D)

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
class Shot11(Chapter): pass
