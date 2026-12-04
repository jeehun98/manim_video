"""A characteristic function, fuzzy operations, and reconstruction by alpha cuts."""

import json
from pathlib import Path
import sys

import numpy as np
from manim import Circle, DashedLine, Dot, Ellipse, Line, Polygon, Rectangle, VGroup, VMobject

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "algebraic_numbers"))
from chapter_01.scene import (
    AlgebraScene, BG, BLUE, BORDER, GOLD, INK, MINT, MUTED, PURPLE, label, math, panel,
)

AMBER = "#E2A33C"
TRI = [(0,0),(1,0),(3,1),(5,0),(6,0)]
OTHER = [(0,0),(2,0),(4,1),(6,0)]


def eq(formula,y,color=INK,x=0,size=47,width=7.15):
    return math(formula,x=x,y=y,size=size,color=color,width=width)


def xy(x,y):
    return np.array([x,y,0.])


def project(x,value,y,h):
    return xy((x-3)*1.06,y+h*value)


def axis(y,h,ticks=True,levels=(0,1)):
    grid=VGroup(Line(project(0,0,y,h),project(6,0,y,h),color=MUTED,stroke_width=1.4))
    if h>0:
        grid.add(Line(project(0,0,y,h),project(0,1.06,y,h),color=MUTED,stroke_width=1.4))
        for level in levels:
            grid.add(eq(f"{level:g}",y+h*level,MUTED,-3.56,24,.55))
            if level:
                grid.add(DashedLine(project(0,level,y,h),project(6,level,y,h),
                                    color=BORDER,stroke_width=1,dash_length=.12))
    if ticks:
        for x in range(7):
            grid.add(eq(str(x),y-.31,MUTED,(x-3)*1.06,23,.38))
    return grid


def curve(knots,y,h,color,fill=0):
    path=[project(x,v,y,h) for x,v in knots]
    stroke=VMobject(color=color,stroke_width=3.1).set_points_as_corners(path)
    if not fill:
        return stroke
    area=Polygon(project(knots[0][0],0,y,h),*path,project(knots[-1][0],0,y,h),
                 stroke_width=0,fill_color=color,fill_opacity=fill)
    return VGroup(area,stroke)


def crisp(left,right,y,h,color,invert=False):
    g=VGroup()
    for a,b,height in [(0,left,0),(left,right,1),(right,6,0)]:
        height=1-height if invert else height
        g.add(Line(project(a,height,y,h),project(b,height,y,h),color=color,stroke_width=3.1))
    for x in (left,right):
        closed=0 if invert else 1
        g.add(Dot(project(x,closed,y,h),color=color,radius=.066),
              Circle(radius=.065,color=color,stroke_width=1.8,fill_color=BG,fill_opacity=1).move_to(project(x,1-closed,y,h)))
    return g


def membership(knots,x):
    xs,ys=zip(*knots)
    return float(np.interp(x,xs,ys))


def complement(knots):
    return [(x,1-v) for x,v in knots]


def combine(a,b,operation):
    breaks=sorted({x for x,_ in a+b})
    crossings=[]
    for left,right in zip(breaks,breaks[1:]):
        start=membership(a,left)-membership(b,left)
        end=membership(a,right)-membership(b,right)
        if start*end<0:
            crossings.append(left+(right-left)*start/(start-end))
    return [(x,operation(membership(a,x),membership(b,x))) for x in sorted(breaks+crossings)]


def interval(left,right,y,color=BLUE):
    return VGroup(Line(project(left,0,y,0),project(right,0,y,0),color=color,stroke_width=6),
                  *(Dot(project(x,0,y,0),color=color,radius=.075) for x in (left,right)))


def cut(alpha):
    return 1+2*alpha,5-2*alpha


def cut_overlay(alpha,y=-1.07,h=4.67):
    a,b=cut(alpha)
    floor=-2.63
    g=VGroup(DashedLine(project(0,alpha,y,h),project(6,alpha,y,h),color=GOLD,stroke_width=1.5),
             eq(fr"\alpha={alpha:.2f}",y+h*alpha+.26,GOLD,-2.48,35,1.4),
             Line(project(a,alpha,y,h),project(b,alpha,y,h),color=GOLD,stroke_width=4),
             interval(a,b,floor,GOLD))
    for x in (a,b):
        g.add(Dot(project(x,alpha,y,h),color=GOLD,radius=.071),
              DashedLine(project(x,alpha,y,h),project(x,0,floor,0),color=GOLD,stroke_width=1))
    return g


def layered(n,y=-1.93,h=5.25,depth=0,filled=False):
    group=VGroup()
    for index in range(1,n+1):
        alpha=index/(n+1)
        a,b=cut(alpha)
        left,right=project(a,alpha,y,h),project(b,alpha,y,h)
        if depth:
            offset=xy(depth,.29*depth)
            group.add(Polygon(left,right,right+offset,left+offset,color=MINT,stroke_width=.8,
                              fill_color=MINT,fill_opacity=.19))
        elif filled:
            bottom=y+h*(index-1)/(n+1)
            group.add(Rectangle(width=right[0]-left[0],height=h/(n+1),stroke_width=.35,
                                stroke_color=MINT,fill_color=MINT,fill_opacity=.31).move_to(xy(0,(bottom+left[1])/2)))
        else:
            group.add(Line(left,right,color=GOLD,stroke_width=2))
    return group


class FuzzyScene(AlgebraScene):
    timing=json.loads((ROOT/"timing.json").read_text(encoding="utf-8"))
    series_label="퍼지 집합"

    def accents(self,time):
        return []

    def shots_1(self):
        inside=[(-1.3,1.4),(.85,2.2),(.36,.52),(-.75,-.1),(1.18,.94)]
        outside=[(-3.12,3.03),(3,2.74),(-3.1,-.68),(3.22,-.8),(1.45,-1.85)]
        g=VGroup(Ellipse(width=4.85,height=3.8,color=BLUE,fill_color=BLUE,fill_opacity=.09).move_to(xy(0,1)),
                 eq("A",3.3,BLUE),
                 *(Dot(xy(x,y),color=color,radius=.096) for coords,color in [(inside,BLUE),(outside,MUTED)] for x,y in coords))
        yield 0,dict(set=g)
        yield 3,dict(set="keep",inside=eq(r"x\in A",-2.65,BLUE,-1.75),
                     outside=eq(r"x\notin A",-2.65,MUTED,1.75))
        for time,x,color in [(6,-.91,BLUE),(8,.75,MUTED)]:
            yield time,dict(line=VGroup(Line(xy(-3.2,.8),xy(3.2,.8),color=MUTED),
                                        Line(xy(0,-.32),xy(0,2.2),color=BLUE),
                                        label("소속",-1.65,2.75,color=BLUE),label("비소속",1.65,2.75,color=MUTED)),
                            dot=Dot(xy(x,.8),color=color,radius=.14),
                            ask=label("소속 관계를 일반화하면?",y=-1.59,color=MINT,size=35))
        yield 11,dict(line=axis(.46,0),interval=interval(2,4,.46),
                      eq=eq("A=[2,4]",3.13,BLUE,size=65),domain=eq(r"x\in\mathbb R",-1.6,MUTED))

    def shots_2(self):
        y,h=-1.35,4.13
        yield 16,dict(axis=axis(y,h),interval=interval(2,4,y),name=eq("A=[2,4]",4.08,BLUE))
        dots=VGroup()
        for x in np.linspace(0,6,25):
            value=int(2<=x<=4)
            dots.add(Dot(project(x,value,y,h),color=BLUE if value else MUTED,radius=.059))
            if value:
                dots.add(DashedLine(project(x,0,y,h),project(x,1,y,h),color=BORDER,stroke_width=1))
        yield 19,dict(axis="keep",interval="keep",name="keep",dots=dots)
        yield 22,dict(axis="keep",name="keep",dots=crisp(2,4,y,h,BLUE))
        yield 27,dict(axis="keep",dots="keep",name=label("특성 함수",y=4.1,color=BLUE,size=40),
                      formula=eq(r"\chi_A(x)=\begin{cases}1&x\in A\\0&x\notin A\end{cases}",-3.18,BLUE))

    def shots_3(self):
        y,h=-1.35,4.13
        yield 31,dict(axis=axis(y,h),plot=crisp(2,4,y,h,BLUE))
        for time,w in [(33,.32),(35,.68),(37,1)]:
            yield time,dict(axis=axis(y,h,levels=(0,.25,.5,.75,1)),
                            plot=curve([(0,0),(2-w,0),(2+w,1),(4-w,1),(4+w,0),(6,0)],y,h,MINT,.13),
                            range=eq(r"\mu_A(x)\in[0,1]",-3.25,MINT))
        yield 38,dict(axis="keep",plot=curve(TRI,y,h,MINT,.14),range="keep",
                      markers=VGroup(*(Dot(project(x,membership(TRI,x),y,h),color=MINT,radius=.076) for x in (1,2,3,4,5))))
        yield 44,dict(axis="keep",plot="keep",markers="keep",range="keep",
                      title=label("퍼지 집합의 소속 함수",y=4.31,color=MINT,size=37))
        p=project(3.8,.6,y,h)
        yield 51,dict(axis="keep",plot="keep",
                      marker=VGroup(Dot(p,color=GOLD,radius=.108),
                                    DashedLine(project(0,.6,y,h),p,color=GOLD),
                                    DashedLine(project(3.8,0,y,h),p,color=GOLD)),
                      formula=eq(r"\mu_A(3.8)=0.6",2.32,GOLD,1.67,40,3.3),
                      term=VGroup(label("소속도 · 개념에 부합하는 정도",y=-2.77,color=GOLD),
                                  label("확률 · 사건 발생의 불확실성",y=-3.73,color=MUTED,size=25)))

    def shots_4(self):
        def rows(result=None):
            group=VGroup(axis(2.62,1.45,False),crisp(2,4,2.62,1.45,BLUE),
                         axis(.10,1.45,False),crisp(3,5,.10,1.45,AMBER),
                         eq("A",4.45,BLUE,-2.84,32),eq("B",1.9,AMBER,-2.84,32))
            if result:
                group.add(axis(-2.57,1.39),crisp(*result,-2.57,1.39,PURPLE))
            return group

        yield 58,dict(rows=rows(),question=label("교집합과 합집합도 확장할 수 있을까?",y=-1.92,color=MINT))
        yield 62,dict(rows=rows(),formula=eq(r"A=[2,4],\quad B=[3,5]",-2.85,MUTED))
        for time,x in [(66,2.5),(68,3.5),(70,4.5)]:
            heights=(int(2<=x<=4),int(3<=x<=5),int(3<=x<=4))
            yield time,dict(rows=rows((3,4)) if time==66 else "keep",
                            scan=VGroup(*(Dot(project(x,v,y,h),color=c,radius=.09)
                                for (y,h,c),v in zip([(2.62,1.45,BLUE),(.10,1.45,AMBER),(-2.57,1.39,PURPLE)],heights))),
                            formula=eq(r"\chi_{A\cap B}=\min(\chi_A,\chi_B)",-3.73,PURPLE))
        yield 72,dict(rows=rows((2,5)),formula=eq(r"\chi_{A\cup B}=\max(\chi_A,\chi_B)",-3.73,PURPLE))
        for time,op,name in [(77,min,r"\mu_{A\cap B}=\min(\mu_A,\mu_B)"),
                             (84,max,r"\mu_{A\cup B}=\max(\mu_A,\mu_B)")]:
            yield time,dict(rows=VGroup(axis(1.55,2.67,False),curve(TRI,1.55,2.67,BLUE),
                                        curve(OTHER,1.55,2.67,AMBER),axis(-2.42,2.67),
                                        curve(combine(TRI,OTHER,op),-2.42,2.67,PURPLE,.17)),
                            formula=eq(name,-3.68,PURPLE))
        yield 90,dict(rows=VGroup(axis(-1.35,4.13,levels=(0,.5,1)),
                                  curve(TRI,-1.35,4.13,BLUE),curve(complement(TRI),-1.35,4.13,AMBER)),
                      formula=eq(r"\mu_{A^c}(x)=1-\mu_A(x)",-3.32,AMBER))

    def shots_5(self):
        yield 94,dict(formula=eq(r"\min,\quad\max,\quad1-\mu",2.74,PURPLE),
                      question=label("기존 집합의 법칙은 그대로일까?",y=.3,color=MINT,size=35))
        yield 99,dict(rows=VGroup(axis(2.14,1.6,False),crisp(2,4,2.14,1.6,BLUE),
                                  axis(-.9,1.6,False),
                                  crisp(2,4,-.9,1.6,AMBER,invert=True)),
                      formula=eq(r"A\cup A^c=U,\qquad A\cap A^c=\varnothing",-3.44,PURPLE))
        for time,count in [(108,1),(111,2),(114,4)]:
            bars=VGroup()
            for i,(sign,val,c) in enumerate([(r"A",.6,BLUE),(r"A^c",.4,AMBER),
                                            (r"\max",.6,PURPLE),(r"\min",.4,PURPLE)][:count]):
                x=-2.49+1.66*i
                bars.add(panel(x,.8,1.19,4.0,BORDER,BG,0),Rectangle(width=1.17,height=4*val,
                    stroke_width=0,fill_color=c,fill_opacity=.53).move_to(xy(x,-1.2+2*val)),
                    eq(sign,-1.83,c,x,39,1.31),eq(f"{val:.1f}",-.91+4*val,c,x,38,1.17))
            yield time,dict(rows=bars,formula=eq(r"\mu_A(x)=0.6" if count==1 else r"1-0.6=0.4" if count==2 else
                            r"\max(0.6,0.4)=0.6\quad \min(0.6,0.4)=0.4",-3.35,PURPLE,size=42))
        yield 120,dict(rows=VGroup(axis(1.54,2.17,False),curve(TRI,1.54,2.17,BLUE),
                                    curve(complement(TRI),1.54,2.17,AMBER),
                                    axis(-1.97,2.45),curve(combine(TRI,complement(TRI),max),-1.97,2.45,PURPLE),
                                    curve(combine(TRI,complement(TRI),min),-1.97,2.45,MINT,.12)),
                       formula=eq(r"A\cup A^c\ne U,\qquad A\cap A^c\ne\varnothing",-3.46,PURPLE))
        result=complement(combine(TRI,OTHER,max))
        yield 126,dict(formula=eq(r"(A\cup B)^c=A^c\cap B^c",4.31,MINT),
                       route=VGroup(eq(r"1-\max(u,v)",2.9,BLUE,-1.76,39,3.4),
                                    eq(r"\min(1-u,1-v)",2.9,AMBER,1.76,37,3.4)),
                       rows=VGroup(axis(-1.83,3.25),curve(result,-1.83,3.25,BLUE)),
                       note=label("드모르간 법칙",y=-3.4,color=MINT))
        yield 132,dict(formula="keep",route="keep",rows=VGroup(axis(-1.83,3.25),curve(result,-1.83,3.25,BLUE),
                        *(DashedLine(project(a,v,-1.83,3.25),project(b,w,-1.83,3.25),color=AMBER,stroke_width=2)
                          for (a,v),(b,w) in zip(result,result[1:]))),
                       note=label("두 연산 경로의 그래프가 일치",y=-3.4,color=MINT))

    def shots_6(self):
        y,h=-1.07,4.67
        yield 137,dict(axis=axis(y,h),plot=curve(TRI,y,h,MINT,.13))
        for time,alpha in [(142,.27),(145,.71),(149,.5)]:
            a,b=cut(alpha)
            yield time,dict(axis="keep",plot="keep",cut=cut_overlay(alpha),
                            formula=eq(fr"A_{{{alpha:g}}}=[{a:g},{b:g}]",-3.69,GOLD))
        yield 154,dict(axis="keep",plot="keep",cut="keep",
                       formula=eq(r"A_\alpha=\{x:\mu_A(x)\geq\alpha\}",-3.69,GOLD))
        yield 156,dict(axis=axis(-1.93,5.25),plot=curve(TRI,-1.93,5.25,MINT,.1),
                        layers=layered(5),formula=eq(r"0<\alpha\leq1",-3.59,GOLD))
        yield 159,dict(axis="keep",plot="keep",layers=layered(19),formula="keep")

    def shots_7(self):
        yield 162,dict(axis=axis(-1.93,5.25),plot=curve(TRI,-1.93,5.25,MINT,.1),
                        layers=layered(19),formula=eq(r"0<\alpha\leq1",-3.59,GOLD))
        yield 164,dict(layers=layered(19,depth=.75),
                        formula=label("기준 높이에 따라 배열한 고전적 집합",y=-3.58,color=MINT))
        for time,n in [(166,8),(168,24),(170,52)]:
            yield time,dict(axis=axis(-1.93,5.25),
                            plot=curve(TRI,-1.93,5.25,MINT),
                            layers=layered(n,filled=True),
                            exact=eq(r"\mu_A(x)=\sup\!\left(\{0\}\cup\{\alpha:x\in A_\alpha\}\right)",-3.56,GOLD,size=42))


for index in range(1,8):
    name=f"Algebra{index:02d}"
    globals()[name]=type(name,(FuzzyScene,),{"index":index,"__module__":__name__})
