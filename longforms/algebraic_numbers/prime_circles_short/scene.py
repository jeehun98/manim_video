"""Prime splitting, lattice points, and Gaussian prime angles."""

from cmath import phase
from functools import lru_cache
import json
from math import atan2, cos, isqrt, pi, sin, sqrt
from pathlib import Path
import sys

import numpy as np
from manim import Arc, Arrow, Circle, Create, DashedLine, Dot, FadeIn, FadeOut, LaggedStart, Line, Rectangle, Rotate, Transform, VGroup

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from chapter_01.scene import AlgebraScene, BLUE, BORDER, GOLD, INK, MINT, MUTED, PURPLE, label, math, panel

RED = "#FF777D"
# First 29 positive ordinates, rounded to six decimal places.
# Andrew Odlyzko, https://www-users.cse.umn.edu/~odlyzko/zeta_tables/
ZEROS = (
    14.134725, 21.022040, 25.010858, 30.424876, 32.935062, 37.586178,
    40.918719, 43.327073, 48.005151, 49.773832, 52.970321, 56.446248,
    59.347044, 60.831779, 65.112544, 67.079811, 69.546402, 72.067158,
    75.704690, 77.144840, 79.337375, 82.910381, 84.735493, 87.425275,
    88.809111, 92.491899, 94.651344, 95.870634, 98.831194,
)


def eq(value, y, color=INK, x=0, width=7.3, size=51):
    return math(value, x=x, y=y, color=color, width=width, size=size)


def point(x, y):
    return np.array([x, y, 0.0])


def axes(x=0, y=.58, radius=3.43):
    return VGroup(Line(point(x-radius,y),point(x+radius,y),color=MUTED,stroke_width=1.5),
                  Line(point(x,y-radius),point(x,y+radius),color=MUTED,stroke_width=1.5))


def lattice(step=.70, limit=4, y=.58, dots=True):
    span=step*limit
    grid=axes(y=y,radius=span+.18)
    for i in range(-limit,limit+1):
        if i:
            for start,end in [(point(i*step,y-span),point(i*step,y+span)),
                              (point(-span,y+i*step),point(span,y+i*step))]:
                grid.add(Line(start,end,color=BORDER,stroke_width=1,stroke_opacity=.64))
    if dots:
        grid.add(*(Dot(point(a*step,y+b*step),radius=.037,color=MUTED,fill_opacity=.48)
                   for a in range(-limit,limit+1) for b in range(-limit,limit+1)))
    return grid


@lru_cache
def representations(n):
    limit=isqrt(n)
    return tuple((a,b) for a in range(-limit,limit+1) for b in range(-limit,limit+1) if a*a+b*b==n)


def rings(n, step, color, x=0, y=.58, dots=True, rays=False, size=.072):
    origin=point(x,y)
    circle=VGroup(Circle(radius=sqrt(n)*step,color=color,stroke_width=2.5).move_to(origin))
    if dots:
        for a,b in representations(n):
            end=origin+point(a*step,b*step)
            if rays:
                circle.add(Line(origin,end,color=color,stroke_opacity=.25,stroke_width=1))
            circle.add(Dot(end,color=color,radius=size))
    return circle


def vector(z, step, color, x=0, y=.58):
    origin=point(x,y)
    end=origin+point(z.real*step,z.imag*step)
    return VGroup(Arrow(origin,end,buff=0,color=color,stroke_width=3.6),
                  Dot(end,color=color,radius=.076))


def prime_line(gaps=True):
    primes=(2,3,5,7,11,13,17,19,23,29)
    pos=lambda n: -3.38+(n-1)*6.76/29
    y=.66
    diagram=VGroup(Line(point(-3.55,y),point(3.55,y),color=MUTED))
    for n in range(1,31):
        x=pos(n)
        diagram.add(Line(point(x,y-.07),point(x,y+.07),color=MUTED,stroke_width=1))
    for n in primes:
        x=pos(n)
        diagram.add(Dot(point(x,y),color=GOLD,radius=.06),eq(str(n),y-.5,GOLD,x,.52,23))
    if gaps:
        for a,b in zip(primes,primes[1:]):
            middle=(pos(a)+pos(b))/2
            radius=(pos(b)-pos(a))/2
            curve=Arc(radius=radius,start_angle=0,angle=pi,arc_center=point(middle,y),color=GOLD,stroke_width=1.6)
            diagram.add(curve,eq(str(b-a),y+radius+.21,MUTED,middle,.4,22))
    return diagram


def zero_plane(low, high):
    left,right=-1.68,1.68
    bottom,top=-2.73,4.48
    y=lambda t: bottom+(t-low)/(high-low)*(top-bottom)
    strip=Rectangle(width=right-left,height=top-bottom,stroke_width=0,fill_color=BLUE,
                    fill_opacity=.12).move_to(point(0,(top+bottom)/2))
    grid=VGroup(Line(point(left,bottom),point(left,top),color=MUTED),
                Line(point(right,bottom),point(right,top),color=MUTED),
                Line(point(-3.05,bottom),point(3.05,bottom),color=MUTED))
    for tick in range(low,high+1,10):
        grid.add(Line(point(left,y(tick)),point(right,y(tick)),color=BORDER,stroke_width=1),
                 eq(str(tick),y(tick),MUTED,-2.05,.65,25))
    grid.add(eq("0",bottom-.28,MUTED,left,.45,24),eq("1",bottom-.28,MUTED,right,.45,24),
             eq(r"\mathrm{Im}(s)",top+.35,MUTED,-1.67,1.5,27),
             eq(r"\mathrm{Re}(s)",bottom+.24,MUTED,2.75,1.2,26))
    critical=VGroup(DashedLine(point(0,bottom),point(0,top),color=GOLD,stroke_width=2.2),
                    eq(r"\frac12",bottom-.34,GOLD,0,.5,30),
                    label("임계선",1.03,4.05,24,GOLD))
    dots=VGroup(*(Dot(point(0,y(t)),color=GOLD,radius=.062) for t in ZEROS if low<=t<=high))
    return strip,grid,critical,dots


def zero_footer():
    return VGroup(eq(r"\zeta(s)=0,\quad s=\tfrac12+it",-3.61,GOLD,size=41),
                  label("양의 허수부를 가진 처음 29개 영점",y=-4.26,color=MUTED,size=26))


def gaussian_directions(bound):
    for p in range(5,bound+1,4):
        if all(p%d for d in range(2,isqrt(p)+1)):
            for a,b in representations(p):
                yield atan2(b,a)%(2*pi)


def angular_plot(bound, y=1.19, radius=2.39, chart=True):
    directions=list(gaussian_directions(bound))
    result=VGroup(axes(y=y,radius=radius+.18),
                  Circle(radius=radius,color=MINT,stroke_width=1.9).move_to(point(0,y)))
    result.add(*(Dot(point(radius*cos(t),y+radius*sin(t)),color=MINT,radius=.037 if bound>100 else .065)
                 for t in directions))
    if chart:
        hist=np.histogram(directions,bins=24,range=(0,2*pi))[0]
        baseline=-3.34
        for i,count in enumerate(hist):
            height=max(.015,count/max(hist)*1.05)
            result.add(Rectangle(width=.235,height=height,stroke_width=0,fill_color=MINT,
                                 fill_opacity=.72).move_to(point(-3.22+i*.28,baseline+height/2)))
        result.add(label("15° 구간별 방향의 개수",y=-3.85,color=MUTED,size=25))
    return result


class PrimeScene(AlgebraScene):
    timing=json.loads((ROOT/"timing.json").read_text(encoding="utf-8"))

    def accents(self,time):
        return []

    def construct(self):
        if self.index not in (2,3):
            return super().construct()
        spec=self.timing["scenes"][self.index-1]
        self.caption=VGroup()
        self.add(panel(-.24,-5.85,7.55,1.95,"#28394D","#151F2D"),
                 label("대수적 수",-2.64,6.93,22,MINT),label(spec["title"],0,6.17,32),
                 Line(point(-3.55,5.65),point(3.55,5.65),color=BORDER))
        self.set_caption(next(row["text"] for row in self.timing["lines"] if row["start"]==spec["start"]))
        if self.index==2:
            self.animate_zeros()
        else:
            self.animate_circle()

    def animate_zeros(self):
        old=prime_line()
        self.add(old)
        strip,grid,critical,dots=zero_plane(0,40)
        self.play(FadeOut(old),Create(grid),run_time=1)
        self.play(FadeIn(strip),FadeIn(critical),run_time=1)
        self.bring_to_front(grid,critical)
        self.play(LaggedStart(*(FadeIn(dot,scale=2.2) for dot in dots),lag_ratio=.29),run_time=1)
        view=VGroup(strip,grid,critical,dots)
        self.remove(strip,grid,critical,*dots)
        self.add(view)
        self.play(Transform(view,VGroup(*zero_plane(60,100))),run_time=1.5)
        self.play(Transform(view,VGroup(*zero_plane(0,100))),FadeIn(zero_footer()),run_time=.5)

    def animate_circle(self):
        strip,grid,critical,dots=zero_plane(0,100)
        footer=zero_footer()
        self.add(strip,grid,critical,dots,footer)
        bare=VGroup(Line(point(-3.17,-.92),point(3.17,-.92),color=MUTED),
                    Line(point(-.95,-3.01),point(-.95,4.01),color=MUTED))
        self.play(FadeOut(strip,critical,dots,footer),Transform(grid,bare),run_time=2)
        center=point(0,.58)
        radius=.70*sqrt(5)
        self.play(Transform(grid,axes(radius=2.98)),
                  FadeIn(eq(r"\operatorname{Re}",.35,MUTED,3.22,.65,24)),
                  FadeIn(eq(r"\operatorname{Im}",3.87,MUTED,.16,.85,24)),run_time=2)
        ray=Arrow(center,center+point(radius,0),buff=0,color=GOLD)
        arc=Arc(radius=radius,start_angle=0,angle=2*pi,arc_center=center,color=GOLD,stroke_width=3)
        self.add(ray)
        self.play(Rotate(ray,angle=2*pi,about_point=center,rate_func=lambda t:t),
                  Create(arc,rate_func=lambda t:t),FadeIn(eq(r"|z|=\sqrt p",-3.19,GOLD)),run_time=3)

    def shots_1(self):
        yield 0,dict(line=prime_line(False),intro=label("소수는 어떤 간격으로 나타날까?",y=3.6,color=GOLD,size=34))
        yield 2,dict(intro="keep",line=prime_line())

    def shots_4(self):
        yield 18,dict(grid=lattice(),circle=rings(5,.70,GOLD,dots=False))
        yield 21,dict(grid="keep",circle="keep",a=vector(2+1j,.70,GOLD),
                      v=eq("2+i",1.62,GOLD,1.72,1.1,36),formula=eq(r"a+bi,\quad a,b\in\mathbb Z",-3.31,BLUE))
        yield 23,dict(grid="keep",circle="keep",a="keep",v="keep",formula="keep",
                      name=label("가우스 정수",y=4.22,color=BLUE))

    def shots_5(self):
        yield 25,dict(grid=lattice(),circle=rings(5,.70,GOLD,dots=False),formula=eq(r"x^2+y^2=5",-3.22,GOLD))
        yield 29,dict(grid="keep",circle=rings(5,.70,GOLD),formula="keep")
        yield 32,dict(grid="keep",circle="keep",v=vector(2+1j,.70,GOLD),
                      triangle=VGroup(DashedLine(point(0,.58),point(1.4,.58),color=GOLD),
                                      DashedLine(point(1.4,.58),point(1.4,1.28),color=GOLD),
                                      eq("2",.29,GOLD,.7,.45,28),eq("1",.88,GOLD,1.65,.45,28)),
                      formula=eq("2^2+1^2=5",-3.22,GOLD,size=63))

    def shots_6(self):
        x,y,step=-1.92,.58,.91
        yield 36,dict(axis=VGroup(Line(point(-3.73,y),point(3.46,y),color=MUTED),
                                  Line(point(x,-2.52),point(x,3.61),color=MUTED)),
                      pair=VGroup(vector(2+1j,step,GOLD,x,y),vector(2-1j,step,GOLD,x,y),
                                  eq("2+i",1.83,GOLD,.45,1.3,36),eq("2-i",-.69,GOLD,.46,1.3,36)))
        yield 41,dict(axis="keep",pair="keep",product=vector(5+0j,step,MINT,x,y),
                      formula=eq(r"(2+i)(2-i)=5",-3.38,GOLD,size=63))

    def shots_7(self):
        yield 47,dict(grid=lattice(),circle=rings(7,.70,RED),formula=eq(r"x^2+y^2=7",-3.22,RED))
        yield 50,dict(grid="keep",circle="keep",formula="keep",count=label("원 위의 정수 격자점 0개",y=4.22,color=RED))

    def shots_8(self):
        yield 55,dict(grid=lattice(),circle=rings(13,.70,BLUE),formula=eq("3^2+2^2=13",-3.22,BLUE))
        yield 59,dict(sets=VGroup(*(VGroup(rings(n,.36,c,x=x,y=2.1),eq(str(n),.26,c,x,1,38))
                                    for n,c,x in [(5,GOLD,-2.43),(7,RED,0),(13,BLUE,2.38)])),
                      rule=eq(r"p\equiv1\pmod4\quad\Longleftrightarrow\quad p=a^2+b^2",-1.18,MINT,size=43),
                      cond=label("홀수 소수 p · 정수 a, b",y=-2.45,color=MUTED))
        yield 66,dict(sets="keep",rule="keep",cond="keep",note=label("격자점이 있으면 가우스 정수에서 분해",y=-3.49,color=MINT))

    def shots_9(self):
        yield 71,dict(grid=lattice(),circles=VGroup(rings(5,.70,GOLD),rings(13,.70,BLUE)))
        yield 75,dict(grid="keep",circles="keep",a=vector(2+1j,.70,GOLD),
                      b=vector(3+2j,.70,BLUE),formula=eq(r"(2+i)(3+2i)",-3.24,GOLD))

    def shots_10(self):
        yield 80,dict(grid=lattice(.38,8,.58,False),circle=rings(65,.38,PURPLE,dots=False),
                      v=vector(2+1j,.38,GOLD),formula=eq(r"|z_1z_2|=|z_1||z_2|",-2.98))
        for t,fraction in [(81,.21),(82,.43),(83,.67),(84,1)]:
            z=(2+1j)*abs(3+2j)**fraction*complex(cos(phase(3+2j)*fraction),sin(phase(3+2j)*fraction))
            yield t,dict(grid="keep",circle="keep",v=vector(z,.38,PURPLE),
                         formula=eq(r"\arg(z_1z_2)=\arg z_1+\arg z_2",-2.98,size=44),
                         **({"result":eq(r"(2+i)(3+2i)=4+7i",-3.87,PURPLE)} if t==84 else {}))

    def shots_11(self):
        yield 89,dict(grid=lattice(.38,8,.58,False),circle=rings(65,.38,PURPLE,dots=False),
                      a=vector(4+7j,.38,PURPLE),formula=eq(r"(2+i)(3+2i)=4+7i",-2.98,PURPLE))
        yield 91,dict(grid="keep",circle="keep",a="keep",b=vector(8-1j,.38,MINT),
                      formula=eq(r"(2+i)(3-2i)=8-i",-2.98,MINT))
        yield 93,dict(grid="keep",circle="keep",a="keep",b="keep",
                      formula=eq(r"4^2+7^2=8^2+1^2=65",-3.14,PURPLE))

    def shots_12(self):
        yield 95,dict(groups=VGroup(*(VGroup(rings(n,1.02/sqrt(n),c,x=x,y=2.18,rays=True,size=.062),
                                                 eq(str(n),.66,c,x,1.1,35),
                                                 eq(str(len(representations(n))),-.26,c,x,1.2,57))
                          for n,c,x in [(5,GOLD,-2.35),(13,BLUE,0),(65,PURPLE,2.35)])),
                      caption=label("원의 크기를 맞춰 격자점 수를 비교",y=-2.1,color=MUTED))
        yield 100,dict(groups="keep",caption="keep",product=eq(r"5\times13=65",-3.38,PURPLE))

    def shots_13(self):
        yield 104,dict(circle=rings(65,2.91/sqrt(65),PURPLE,rays=True),formula=eq(r"5\times13=65",-3.14,PURPLE))
        yield 107,dict(circle=rings(1105,2.91/sqrt(1105),PURPLE,rays=True),
                       formula=eq(r"5\times13\times17=1105",-3.14,PURPLE),count=label("16개 → 32개",y=4.38,color=MINT))
        yield 113,dict(circle="keep",formula="keep",count=eq(r"r_2(n)=4\cdot2^k",4.41,MINT),
                       scope=label("서로 다른 4k+1 꼴 소수들의 곱",y=-4.06,color=MUTED,size=28))

    def shots_14(self):
        yield 119,dict(circle=rings(1105,2.39/sqrt(1105),PURPLE,y=1.69),
                       count=eq("32",1.69,PURPLE,size=82),text=label("격자점",y=.76,color=MUTED))
        yield 122,dict(circle="keep",count="keep",text="keep",factor=eq(r"32\div4=8=2^3",-2.03,MINT))
        yield 125,dict(circle="keep",count="keep",text="keep",factor="keep",
                       result=label("이 조건에서 서로 다른 소인수 3개",y=-3.38,color=MINT))

    def shots_15(self):
        examples=(2+1j,3+2j,4+1j,5+2j,4+5j)
        colors=(GOLD,BLUE,PURPLE,RED,MINT)
        yield 129,dict(axes=axes(radius=2.8),
                       arrows=VGroup(*(vector(z,.40,c) for z,c in zip(examples,colors))),
                       title=label("길이가 다른 가우스 정수",y=4.34,color=MUTED))
        yield 135,dict(axes="keep",
                       arrows=VGroup(*(vector(z/abs(z),2.35,c) for z,c in zip(examples,colors))),
                       ring=Circle(radius=2.35,color=MINT).move_to(point(0,.58)),
                       formula=eq(r"z\longmapsto\frac{z}{|z|}=e^{i\theta}",-3.34,MINT))

    def shots_16(self):
        for time,bound in [(140,29),(143,100),(146,1000)]:
            yield time,dict(plot=angular_plot(bound),count=eq(fr"p\leq {bound}",4.52,MINT),
                            region=label("4로 나눈 나머지가 1인 소수",y=-4.36,color=MUTED,size=24))

    def shots_17(self):
        yield 149,dict(plot=angular_plot(100,2.69,1.45,False),
                       title=label("헤케의 각도 균등분포 정리",y=.69,color=MINT,size=31),
                       formula=eq(r"\zeta(s)=\prod_p(1-p^{-s})^{-1}",-.8,BLUE))
        yield 153,dict(plot="keep",title="keep",formula="keep",
                       related=eq(r"L(s,\chi)=\prod_{\mathfrak p}(1-\chi(\mathfrak p)N(\mathfrak p)^{-s})^{-1}",
                                  -2.51,MINT,size=42),
                       scope=eq(r"\operatorname{Re}(s)>1",-3.63,MUTED,size=32))

    def shots_18(self):
        yield 157,dict(grid=lattice(.37,8,.92,False),
                       circles=VGroup(*(rings(n,.37,c,y=.92) for n,c in [(5,GOLD),(13,BLUE),(65,PURPLE)])),
                       final=label("소수의 분해 · 격자점의 개수 · 각도의 분포",y=-3.02,color=INK,size=28))
        yield 166,dict(grid="keep",circles="keep",final="keep",
                       end=label("소수를 원으로 표현하면",y=-4.02,color=MINT,size=31))


for index in range(1,19):
    name=f"Algebra{index:02d}"
    globals()[name]=type(name,(PrimeScene,),{"index":index,"__module__":__name__})
