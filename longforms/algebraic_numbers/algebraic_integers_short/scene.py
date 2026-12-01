"""Monic relations, integer coefficients, and closure."""

import json
from pathlib import Path
import sys

from manim import Arrow, Axes, DashedLine, Dot, Ellipse, Line, Rectangle, VGroup

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from chapter_01.scene import AlgebraScene, BG, BLUE, GOLD, INK, MINT, MUTED, ORANGE, PURPLE, divider, label, math, panel, rule

Z = r"\mathbb Z"
PHI = r"\varphi"
MONIC = r"1x^n+a_{n-1}x^{n-1}+\cdots+a_0=0"
PHI_RULE = r"\varphi^2=\varphi+1"


def eq(value, y, color=INK, x=0, width=7.25, size=51):
    return math(value, x=x, y=y, color=color, width=width, size=size)


def card(value, x, y, width, color, height=1.03):
    return VGroup(panel(x, y, width, height, color, BG),
                  eq(value, y, color, x, width-.22, 43))


def down(x, start, end, color=MUTED):
    return Arrow([x,start,0],[x,end,0],buff=0,color=color,stroke_width=2)


def scale_line(lo, hi, y):
    pos = lambda v: [6.4*((v-lo)/(hi-lo)-.5),y,0]
    line = VGroup(Line(pos(lo),pos(hi),color=MUTED,stroke_width=1.7))
    for value in range(lo,hi+1):
        line.add(Dot(pos(value),color=BLUE,radius=.09),
                 eq(str(value),y-.43,MUTED,pos(value)[0],.55,30))
    return line,pos


def root_plots():
    axes = Axes(x_range=[-2.1,2.1,1],y_range=[-2.4,2.4,1],x_length=3.14,y_length=3.5,
                axis_config={"include_ticks":False,"include_tip":False,"color":MUTED}).move_to([-1.84,.59,0])
    graph = axes.plot(lambda x:x*x-2,x_range=[-2.05,2.05],color=MINT,stroke_width=3)
    hit = axes.c2p(2**.5,0)
    return VGroup(axes,graph,Dot(axes.c2p(-2**.5,0),color=MINT),Dot(hit,color=GOLD),
                  eq(r"\sqrt2",hit[1]-.44,GOLD,hit[0]+.14,.7,26),
                  Line([.27,.59,0],[3.43,.59,0],color=MUTED),
                  Line([1.85,-1.3,0],[1.85,2.47,0],color=MUTED),
                  Dot([1.85,1.58,0],color=PURPLE),Dot([1.85,-.4,0],color=PURPLE),
                  eq("i",1.58,PURPLE,2.19,.5,35),eq("-i",-.4,PURPLE,2.23,.6,35))


def golden_rectangle():
    height=2.64
    right_width=height*(5**.5-1)/2
    left=-.5*(height+right_width)
    return VGroup(Rectangle(width=height,height=height,color=BLUE).move_to([left+height/2,1.52,0]),
                  Rectangle(width=right_width,height=height,color=MINT).move_to([left+height+right_width/2,1.52,0]),
                  eq("1",1.52,BLUE,left+height/2),eq(r"\varphi-1",1.52,MINT,left+height+right_width/2,1.45),
                  eq(r"\varphi=\frac{1+\sqrt5}{2}",-.78,MINT),
                  eq(r"\varphi^2-\varphi-1=0",-2.38,GOLD))


def powers_table(count):
    rows=VGroup()
    before,current=0,1
    for n in range(1,count+1):
        y=3.05-(n-1)*.93
        rows.add(eq(fr"\varphi^{n}=",y,MUTED,-2.8,1.15,37),
                 card(fr"{current}\varphi",-.72,y,2.09,MINT,.72),
                 eq("+",y,MUTED,.66,.55,33),card(str(before),1.9,y,1.75,BLUE,.72))
        before,current=current,before+current
    return rows


def unit_comparison(count):
    result=VGroup()
    for i,(units,den) in enumerate(zip((1,2,3,5,8),(1,2,4,8,16))):
        if i>=count:
            break
        y=2.48-i*.96
        result.add(eq(str(units),y,MINT,-3.4,.45,25),
                   eq("1" if den==1 else fr"\tfrac1{{{den}}}",y,ORANGE,.28,.67,27))
        for k in range(units):
            result.add(Rectangle(width=.27,height=.48,color=MINT,stroke_width=1,fill_color=MINT,
                                 fill_opacity=.54).move_to([-2.98+k*.32,y,0]))
        for k in range(den):
            width=2.65/den
            result.add(Rectangle(width=width,height=.48,color=MUTED,stroke_width=1,
                                 fill_color=ORANGE if k==0 else BG,
                                 fill_opacity=.63 if k==0 else 1).move_to([.82+(k+.5)*width,y,0]))
    return result


def integers_diagram(with_operations=False):
    outer=Ellipse(width=7.1,height=6.65,color=MINT,stroke_width=2.1).move_to([0,.45,0])
    inner=Ellipse(width=2.36,height=1.73,color=BLUE,stroke_width=1.6).move_to([-1.64,1.06,0])
    diagram=VGroup(outer,inner,label("대수적 정수",y=3.15,color=MINT,size=32),
                   eq(Z,1.26,BLUE,-1.64,1.22,46),
                   eq(r"-1,0,1,2",.72,BLUE,-1.64,1.88,26),
                   eq(r"\sqrt2",1.92,MINT,1.38),eq("i",-.63,PURPLE,-1.52),
                   eq(PHI,-.71,MINT,-.3))
    if with_operations:
        diagram.add(eq(r"\sqrt3",1.07,MINT,2.14,size=39),
                    card(r"+\quad-\quad\times",1.47,.12,2.17,MINT),
                    down(1.47,-.44,-.94,MINT),
                    eq(r"\sqrt2+\sqrt3",-1.46,MINT,1.4,2.75,37),
                    eq(r"\sqrt6",-1.88,MINT,-.91,1.25,43))
    return diagram


class IntegerScene(AlgebraScene):
    timing=json.loads((ROOT/"timing.json").read_text(encoding="utf-8"))

    def accents(self,time):
        return []

    def shots_1(self):
        axis,_=scale_line(-3,3,.48)
        yield 0,dict(axis=axis,formula=eq(Z+r"=\{\ldots,-1,0,1,\ldots\}",3.48,BLUE))
        axis,point=scale_line(1,2,.7)
        locations=[(2**.5,r"\sqrt2","1.414213\\ldots",2.59),((1+5**.5)/2,PHI,"1.618033\\ldots",-1.38)]
        marks=VGroup()
        for number,symbol,decimal,y in locations:
            p=point(number)
            marks.add(Dot(p,color=MINT,radius=.11),DashedLine(p,[p[0],y+(-.47 if y>0 else .47),0],color=MINT),
                      eq(symbol,y,MINT,p[0],1.4,67),eq(decimal,y+(.64 if y>0 else -.64),MUTED,p[0],2.25,30))
        yield 4,dict(axis=axis,marks=marks)
        yield 10,dict(axis="keep",marks="keep",formula=eq(r"\sqrt2,\ \varphi\ \notin\mathbb Z",-3.36,MINT))

    def shots_2(self):
        yield 14,dict(formula=eq(r"x-n=0",3.31,BLUE),note=label("정수를 다항식의 근으로 표현하기",y=.44,color=MUTED))
        axes=Axes(x_range=[0,5.1,1],y_range=[-3.3,3.3,1],x_length=6.35,y_length=4.63,
                  axis_config={"include_ticks":False,"include_tip":False,"color":MUTED}).move_to([0,1.09,0])
        diagram=VGroup(axes)
        for n,color in [(2,MINT),(3,BLUE)]:
            point=axes.c2p(n,0)
            diagram.add(axes.plot(lambda x:x-n,x_range=[0,5],color=color,stroke_width=3),
                        Dot(point,color=color),eq(str(n),point[1]-.42,color,point[0],.55,30))
        yield 18,dict(graph=diagram,formula=eq(r"y=x-2\qquad y=x-3",4.42,BLUE),
                      result=eq(r"x=2\qquad x=3",-2.41,MINT))
        yield 25,dict(formula=VGroup(*(math("1",fr"x-{n}=0",y=3.97-i*1.16,colors={0:GOLD})
                                       for i,n in enumerate([2,3,4]))),
                      result=math("1",r"x-n=0",y=-.49,size=65,colors={0:GOLD}),
                      note=eq(r"n\in\mathbb Z",-1.78,BLUE),
                      common=label("정수 계수 · 최고차항 계수 1",y=-3.32,color=GOLD))

    def shots_3(self):
        yield 31,dict(formula=eq(r"1x-n\quad\longrightarrow\quad 1x^2+ax+b",2.62,GOLD),
                      condition=eq(r"a,b\in\mathbb Z",.53,BLUE))
        yield 35,dict(formula=VGroup(eq(r"x^2-2=0",3.6,MINT,-1.82,3.25),
                                    eq(r"x^2+1=0",3.6,PURPLE,1.82,3.25)),plots=root_plots())
        yield 42,dict(rectangle=golden_rectangle())
        examples=[("2",r"1x-2=0",BLUE),("3",r"1x-3=0",BLUE),(r"\sqrt2",r"1x^2-2=0",MINT),
                  ("i",r"1x^2+1=0",PURPLE),(PHI,r"1x^2-x-1=0",MINT)]
        yield 47,dict(examples=VGroup(*(VGroup(eq(value,4.16-(j//2)*1.83,color,(j%2-.5)*3.46 if j<4 else 0,3.3,43),
                         math("1",formula[1:],x=(j%2-.5)*3.46 if j<4 else 0,y=3.48-(j//2)*1.83,
                              size=39,width=3.2,colors={0:GOLD})) for j,(value,formula,color) in enumerate(examples))),
                      common=label("정수 계수 · 최고차항 계수 1",y=-3.11,color=GOLD))
        yield 56,dict(formula=eq(MONIC,2.91,GOLD),condition=eq(r"a_0,\ldots,a_{n-1}\in\mathbb Z",1.33,BLUE),
                      name=label("대수적 정수",y=-.71,size=53,color=MINT))

    def shots_4(self):
        yield 58,dict(formula=math("1",r"x^n+a_{n-1}x^{n-1}+\cdots+a_0",y=2.8,colors={0:GOLD}),
                      note=label("최고차항 계수 1의 역할",y=.7,size=39,color=GOLD))
        yield 63,dict(phi=eq(PHI,3.67,MINT,-1.81),alpha=eq(r"\alpha",3.67,ORANGE,1.81),
                      values=VGroup(eq(r"\frac{1+\sqrt5}{2}",2.22,MINT,-1.81,3.1),
                                    eq(r"\frac1{\sqrt2}",2.22,ORANGE,1.81,3.1)),
                      examples=VGroup(card(r"1x^2-x-1", -1.81,.13,3.4,MINT),
                                      card(r"2x^2-1",1.81,.13,3.4,ORANGE)),
                      note=label("두 수의 거듭제곱을 비교",y=-2.38,color=MUTED))

    def shots_5(self):
        yield 68,dict(formula=eq(r"\varphi^2-\varphi-1=0",2.78,GOLD,size=64))
        yield 71,dict(formula=eq(PHI_RULE,2.78,MINT,size=68),arrow=down(0,1.9,.85),
                      parts=VGroup(card("1",-1.5,.24,2.2,BLUE),card(PHI,1.5,.24,2.2,MINT)))
        yield 75,dict(rule=rule(PHI_RULE),formula=eq(r"\varphi^3=\varphi(\varphi+1)",2.36,GOLD))
        yield 77,dict(rule="keep",formula=eq(r"\varphi^3=\varphi^2+\varphi",2.36,GOLD))
        yield 79,dict(rule="keep",formula=eq(r"\varphi^3=(\varphi+1)+\varphi",2.36,MINT))
        yield 82,dict(rule="keep",formula=eq(r"\varphi^3=2\varphi+1",2.36,MINT,size=67),
                      terms=VGroup(card(PHI,-1.65,-.44,1.37,MINT),card(PHI,0,-.44,1.37,MINT),
                                   card("1",1.65,-.44,1.37,BLUE)))
        for time,n in [(85,3),(87,4),(89,5)]:
            yield time,dict(rule="keep",table=powers_table(n),
                            footer=eq(r"\varphi^n=F_n\varphi+F_{n-1}",-2.62,MINT,size=47),
                            note=label("두 성분의 계수는 모두 정수",y=-3.7,color=BLUE))

    def shots_6(self):
        yield 92,dict(value=eq(r"\alpha=\frac{1}{\sqrt2}",3.62,ORANGE,size=68),
                      power=eq(r"\alpha^2=\frac12",.98,GOLD,size=67))
        yield 96,dict(value=eq(r"x^2-\frac12=0",3.51,MUTED),arrow=down(0,2.87,2.09,ORANGE),
                      power=math("2",r"x^2-1=0",y=1.38,size=64,colors={0:ORANGE}),
                      note=label("원시 정수 계수 다항식",y=-.57,color=ORANGE))
        yield 103,dict(value=eq(r"2\alpha^2=1",3.66,GOLD,size=65),
                       operation=eq(r"\div 2",2.02,ORANGE),power=eq(r"\alpha^2=\frac12",.34,ORANGE,size=70),
                       note=label("계수에 분모 2가 생긴다",y=-2.42,color=ORANGE))
        yield 109,dict(value=eq(r"\alpha^{2k}=\frac1{2^k}",3.6,ORANGE,size=61),
                       power=eq(r"\frac12\quad \frac14\quad \frac18\quad \frac1{16}\quad\cdots",1.12,ORANGE),
                       note=label("짝수 거듭제곱마다 분모가 두 배",y=-1.59,color=ORANGE))
        yield 114,dict(titles=VGroup(eq(PHI,4.51,MINT,-1.77),eq(r"\alpha",4.51,ORANGE,1.79),
                           eq(PHI_RULE,3.69,MINT,-1.77,3.25,40),
                           eq(r"\alpha^2=\tfrac12",3.69,ORANGE,1.79,3.2,40)),
                       compare=unit_comparison(3),line=divider(3.15),
                       note=VGroup(label("정수 계수 증가",-1.77,-2.35,26,MINT),
                                   label("분모가 계속 증가",1.79,-2.35,26,ORANGE)))
        yield 116,dict(titles="keep",compare=unit_comparison(5),line="keep",note="keep")

    def shots_7(self):
        yield 120,dict(formula=eq(MONIC.replace("x",r"\alpha"),4.17,GOLD))
        yield 123,dict(formula=eq(r"\alpha^n=-\sum_{k=0}^{n-1}a_k\alpha^k",4.17,MINT),
                       note=label("정수 계수 · 나눗셈 없는 환원",y=2.53,color=GOLD))
        yield 128,dict(formula=eq(r"\alpha^n,\ \alpha^{n+1},\ \alpha^{n+2},\ \ldots",4.17,GOLD),
                       arrow=down(0,3.5,2.48),slots=VGroup(*(card(symbol,(i-1.5)*1.72,1.59,1.56,MINT)
                                           for i,symbol in enumerate(["1",r"\alpha",r"\cdots",r"\alpha^{n-1}"]))),
                       result=eq(r"\alpha^m=\sum_{k=0}^{n-1}c_k\alpha^k",-.72,MINT),
                       condition=eq(r"c_k\in\mathbb Z,\quad m\ge0",-2.37,BLUE))

    def shots_8(self):
        yield 133,dict(inputs=VGroup(card(r"\sqrt2",-1.77,4.33,2.58,BLUE),card(r"\sqrt3",1.77,4.33,2.58,BLUE)),
                       operations=eq(r"+\qquad-\qquad\times",3.13,GOLD))
        examples=[(r"\sqrt2+\sqrt3",r"x^4-10x^2+1=0"),(r"\sqrt2-\sqrt3",r"x^4-10x^2+1=0"),(r"\sqrt6",r"x^2-6=0")]
        for time,count in [(135,1),(137,2),(139,3)]:
            yield time,dict(inputs="keep",operations="keep",examples=VGroup(*(VGroup(
                            eq(value,2.17-i*1.83,MINT,-1.69,3.02,43),
                            eq(formula,2.17-i*1.83,GOLD,1.72,3.47,37))
                            for i,(value,formula) in enumerate(examples[:count]))))
        yield 141,dict(diagram=integers_diagram(True),note=label("덧셈 · 뺄셈 · 곱셈에 대해 닫혀 있다",y=-3.75,color=MINT))

    def shots_9(self):
        yield 149,dict(examples=VGroup(*(VGroup(eq(symbol,3.8,MINT,x,2.15,55),
                     eq(decimal,2.58,MUTED,x,2.16,34)) for x,(symbol,decimal) in zip((-2.35,0,2.35),
                     [("2","2.000"),(r"\sqrt2",r"1.414\ldots"),(PHI,r"1.618\ldots")]))))
        yield 153,dict(examples=VGroup(*(VGroup(eq(symbol,3.8,MINT,x,2.15,55),
                     eq(poly,2.58,GOLD,x,2.16,37)) for x,(symbol,poly) in zip((-2.35,0,2.35),
                     [("2","x-2"),(r"\sqrt2","x^2-2"),(PHI,"x^2-x-1")]))),
                     formula=eq(MONIC,.43,GOLD),condition=eq(r"a_k\in\mathbb Z",-1.02,BLUE))
        yield 157,dict(formula=eq(r"\alpha^n=-\sum_{k=0}^{n-1}a_k\alpha^k",3.09,GOLD),
                       arrow=down(0,1.94,.93),condition=label("정수 계수의 보존",y=.1,color=MINT,size=41))
        yield 160,dict(diagram=integers_diagram(),condition=label("정수의 연산 구조를 더 넓은 수로",y=-3.71,color=MINT,size=28))


for index in range(1,10):
    name=f"Algebra{index:02d}"
    globals()[name]=type(name,(IntegerScene,),{"index":index,"__module__":__name__})
