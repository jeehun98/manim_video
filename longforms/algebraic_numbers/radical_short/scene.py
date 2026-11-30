"""Radical operations, solvability, and arithmetic in a quintic number field."""

import json
import math as trig
from pathlib import Path
import sys

from manim import Arc, Arrow, Axes, Circle, DashedLine, Dot, Ellipse, Line, MoveAlongPath, VGroup

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from chapter_01.scene import (
    AlgebraScene, BG, BLUE, BORDER, GOLD, MINT, MUTED, ORANGE, PANEL, PURPLE,
    divider, label, math, panel, rule,
)

PINK = "#F472B6"
INK_COLOR = "#F1F5F9"
POWERS = ("1", r"\alpha", r"\alpha^2", r"\alpha^3", r"\alpha^4")
COLORS = (GOLD, BLUE, PURPLE, PINK, MINT)
QUINTIC = r"\alpha^5-\alpha-1=0"
CUBIC = r"x^3+px+q=0"
QUARTIC = r"x^4+px^2+qx+r=0"
RECIPROCAL = r"\frac{1}{\alpha}=\alpha^4-1"
BASIS_FORM = r"a+b\alpha+c\alpha^2+d\alpha^3+e\alpha^4"


def card(formula, x, y, width=2.1, color=MINT, size=45):
    return VGroup(panel(x, y, width, 1.06, color, PANEL),
                  math(formula, x=x, y=y, size=size, width=width - 0.22, color=color))


def arrow(x, start, end, color=MUTED):
    return Arrow([x, start, 0], [x, end, 0], buff=0, color=color, stroke_width=2.3)


def stack(rows, top=4.5, spacing=1.4, size=49):
    return VGroup(*(math(formula, y=top - i * spacing, color=color, size=size)
                    for i, (formula, color) in enumerate(rows)))


def domains(*, complex_set=False, excluded=False, initial=False):
    y = 0.62 if initial else -0.18
    result = VGroup()
    if complex_set:
        y = 0.9
        result.add(Ellipse(width=7.55, height=7.2, color=MUTED, stroke_width=1.5).move_to([0, y, 0]),
                   label("복소수", y=y + 3.07, size=24, color=MUTED),
                   math(r"\pi", x=2.62, y=y+1.92, size=34, color=MUTED),
                   math("e", x=2.67, y=y-1.94, size=34, color=MUTED))
    if not initial:
        result.add(Ellipse(width=6.62, height=5.48, color=BLUE, stroke_width=2).move_to([-0.15, y, 0]),
                   label("대수적 수", -0.28, y + 2.22, 25, BLUE))
    inner = VGroup(Ellipse(width=4.35 if not initial else 7.1, height=3.44 if not initial else 6.05,
                          color=MINT, stroke_width=2).move_to([-0.78 if not initial else 0, y, 0]),
                   label("근호로 표현되는 수", -0.8 if not initial else 0,
                         y + (1.22 if not initial else 2.51), 25, MINT),
                   Ellipse(width=1.85 if not initial else 3.5, height=1.15 if not initial else 2.83,
                           color=MUTED, stroke_width=1.4).move_to([-1.2 if not initial else 0, y, 0]),
                   math(r"\mathbb Q", x=-1.2 if not initial else 0, y=y, color=MUTED, size=42))
    if initial:
        inner.add(math(r"\tfrac12", x=-0.77, y=y+0.62, color=MUTED, size=33),
                  math("-2", x=0.82, y=y-0.62, color=MUTED, size=32),
                  math(r"\sqrt2", x=-2.42, y=y+0.7, color=MINT, size=48),
                  math(r"\sqrt[3]{3}", x=2.52, y=y+0.47, color=MINT, size=45),
                  math(r"\sqrt{1+\sqrt2}", x=0.37, y=y-2.04, color=MINT, size=45))
    else:
        inner.add(math(r"\sqrt2", x=0.42, y=y+0.2, color=MINT, size=42),
                  math(r"\sqrt[3]{3}", x=-0.85, y=y-1.05, color=MINT, size=40))
    result.add(inner)
    if excluded:
        result.add(Dot([2.13, y+0.05, 0], color=ORANGE, radius=.11),
                   math(r"\alpha" if complex_set else "?", x=2.13, y=y+0.62, color=ORANGE, size=48))
    return result


def unit_circle(n, x=0, y=0.9, radius=1.78):
    points = [[x+radius*trig.cos(2*trig.pi*i/n), y+radius*trig.sin(2*trig.pi*i/n), 0] for i in range(n)]
    diagram = VGroup(Circle(radius=radius, color=BORDER).move_to([x,y,0]),
                     Line([x-radius-.25,y,0],[x+radius+.25,y,0],color=MUTED,stroke_width=1),
                     Line([x,y-radius-.23,0],[x,y+radius+.23,0],color=MUTED,stroke_width=1))
    for i, point in enumerate(points):
        if n > 2:
            diagram.add(Line(point, points[(i+1)%n], color=PURPLE, stroke_width=2.2))
        diagram.add(Dot(point, color=PURPLE, radius=.08))
    return diagram


def chain(symbols, quotients, x, top, width, stop=False):
    group = VGroup()
    for i, symbol in enumerate(symbols):
        y = top - i * 1.48
        group.add(card(symbol, x, y, width, ORANGE if stop and i == len(symbols)-1 else MINT, 35))
        if i < len(quotients):
            group.add(arrow(x, y-.53, y-.95, BLUE),
                      math(quotients[i], x=x+.56, y=y-.73, size=27, color=MUTED))
    return group


def slots(coefficients):
    group = VGroup()
    for i, (symbol, color, count) in enumerate(zip(POWERS, COLORS, coefficients)):
        x = (i-2)*1.43
        group.add(card(symbol, x, -2.9, 1.30, color, 37))
        if count:
            height = .23 * count
            group.add(panel(x, -2.25+height/2, .68, height, color, color, .64))
        group.add(math(str(count), x=x, y=-1.97+.23*count, size=29, color=color))
    return group


class RadicalScene(AlgebraScene):
    timing = json.loads((ROOT / "timing.json").read_text(encoding="utf-8"))

    def accents(self, time):
        if self.index == 7 and time in (92, 97, 100):
            if time == 92:
                centers, radii, angles = [(0, .9)], [1.78], [2*trig.pi]
            else:
                centers, radii = [(-1.81, .83), (1.81, .83)], [1.28, 1.28]
                angles = [2*trig.pi/3, 4*trig.pi/3] if time == 97 else [4*trig.pi/3, 2*trig.pi/3]
            return [MoveAlongPath(self.body[f"marker{i}"], Arc(radius=radius,
                    start_angle=2*trig.pi-angle if time == 100 else 0, angle=angle,
                    arc_center=[x,y,0])) for i, ((x,y), radius, angle) in enumerate(zip(centers,radii,angles))]
        return []

    def shots_1(self):
        yield 0, dict(title=label("Radical Operation", y=4.17, size=52, color=MINT),
                      subtitle=label("근호 연산", y=3.2, color=MUTED),
                      number=card("2", -2.52, .71, 1.52, MUTED),
                      op=card(r"\sqrt{\phantom{x}}", 0, .71, 1.72),
                      links=VGroup(Arrow([-1.75,.71,0],[-.88,.71,0],buff=0,color=MUTED),
                                   Arrow([.88,.71,0],[1.75,.71,0],buff=0,color=MINT)))
        yield 3, dict(title="keep", subtitle="keep", number="keep", op="keep", links="keep",
                      result=card(r"\sqrt2", 2.52, .71, 1.52),
                      note=label("연산으로 새로운 수 만들기", y=-1.33, color=MINT))
        yield 7, dict(sets=domains(initial=True),
                      operations=math(r"+\quad -\quad \times\quad \div\quad \sqrt[n]{\phantom{x}}",
                                      y=-3.28, color=MINT),
                      note=label("어디까지 만들 수 있을까?", y=-4.12, color=MUTED))

    def shots_2(self):
        rows = ["2", r"\sqrt2", r"1+\sqrt2", r"\alpha=\sqrt{1+\sqrt2}"]
        down = [r"\sqrt{\phantom{x}}", "+1", r"\sqrt{\phantom{x}}"]
        up = [r"(\cdot)^2", "-1", r"(\cdot)^2"]
        cards = {}
        for i, t in enumerate([15, 17, 18, 20]):
            y = 4.25-i*2.12
            cards[f"value{i}"] = card(rows[i], 0, y, 3.42, MINT if i==3 else MUTED)
            if i:
                cards[f"down{i}"] = VGroup(arrow(-2.09,y+1.63,y+.50,MINT),
                                           math(down[i-1], x=-2.68, y=y+1.12, color=MINT, size=31))
            yield t, dict(cards)
            cards = {name:"keep" for name in cards}
        yield 23, dict(cards, reverse=VGroup(*(VGroup(arrow(2.09, 4.25-i*2.12-.5, 4.25-i*2.12+.59, BLUE),
                           math(up[i-1],x=2.72,y=4.25-i*2.12+.12,color=BLUE,size=31))
                           for i in range(1,4))),
                       generate=label("수의 생성", -2.05, -3.74, 25, MINT),
                       extract=label("관계의 추출", 2.05, -3.74, 25, BLUE))

    def shots_3(self):
        forms = [r"\alpha=\sqrt{1+\sqrt2}", r"\alpha^2=1+\sqrt2", r"\alpha^2-1=\sqrt2",
                 r"(\alpha^2-1)^2=2", r"\alpha^4-2\alpha^2+1=2", r"\alpha^4-2\alpha^2-1=0"]
        hints = ["중첩 근호", "양변 제곱", "양변에서 1 빼기", "다시 양변 제곱", "전개", "유리수 계수의 다항식"]
        for i, t in enumerate([26,27,28,29,31,34]):
            yield t, dict(original=math(forms[0], y=4.25, color=MUTED) if i else math(forms[0], y=4.25, color=MINT),
                          active=math(forms[i], y=1.22, size=65, color=MINT),
                          step=label(hints[i],y=2.54,color=BLUE),
                          **({"box":panel(0,1.22,7.0,1.75,MINT,BG).set_z_index(-1)} if i==5 else {}))

    def shots_4(self):
        yield 37, dict(radical=card(r"\sqrt{1+\sqrt2}", 0, 4.1, 5.1),
                       down=arrow(-1.45,3.45,1.93,MINT),
                       allowed=label("항상 가능", 0.34, 2.68, color=MINT),
                       poly=card(r"\alpha^4-2\alpha^2-1=0",0,1.15,5.1,BLUE))
        yield 41, dict(sets=domains(), meaning=label("근호로 만든 수는 대수적 수",y=-3.54,color=MINT))
        yield 45, dict(sets=domains(excluded=True), meaning=label("반대로 근호 표현이 항상 가능한 것은 아니다",y=-3.54,color=ORANGE))

    def shots_5(self):
        yield 48, dict(rows=stack([(r"x^2+bx+c=0",MUTED),
                                   (r"(x+\tfrac b2)^2=\tfrac{b^2}4-c",BLUE),
                                   (r"x=-\tfrac b2\pm\sqrt{\tfrac{b^2}4-c}",MINT)], spacing=2.35),
                       caption=label("완전제곱 → 제곱근",y=-3.1,color=MINT))
        yield 53, dict(rows=stack([(CUBIC,MUTED),(r"x=u+v",BLUE),(r"3uv+p=0",BLUE),
                                   (r"t^2+qt-\tfrac{p^3}{27}=0",INK_COLOR),
                                   (r"u^3,\ v^3",MINT)], spacing=1.57),
                       caption=label("보조 2차 방정식 → 세제곱근",y=-3.3,color=MINT))
        yield 57, dict(rows="keep",caption=label("세제곱근은 3uv+p=0을 만족하도록 짝짓는다",y=-3.3,size=25,color=MINT))
        yield 60, dict(top=math(QUARTIC,y=4.25), cubic=label("보조 3차 방정식",y=2.4,color=PURPLE),
                       branch=VGroup(Line([0,1.85,0],[0,1.14,0],color=MUTED),
                                     Line([-1.8,1.14,0],[1.8,1.14,0],color=MUTED),
                                     arrow(-1.8,1.14,.5,BLUE),arrow(1.8,1.14,.5,BLUE)),
                       left=card("x^2+ax+b", -1.8, -.19, 3.35, BLUE, 39),
                       right=card("x^2-ax+c", 1.8, -.19, 3.35, BLUE, 39),
                       caption=label("두 개의 2차 방정식",y=-2.12,color=MINT))
        yield 66, dict(rows=stack([(r"2\longrightarrow1",MINT),
                                   (r"3\longrightarrow2\longrightarrow1",MINT),
                                   (r"4\longrightarrow3\longrightarrow2\longrightarrow1",MINT),
                                   (r"5\dashrightarrow\ ?",ORANGE)], top=4.31,spacing=1.75),
                       caption=label("일반적인 근호 풀이의 한계",y=-3.03,color=ORANGE))

    def shots_6(self):
        yield 71, dict(eq=math("f(x)=x^5+ax^4+bx^3+cx^2+dx+e",y=4.33,size=49))
        yield 73, dict(eq=math(r"f(x)=(x-r_1)\cdots(x-r_5)",y=4.33),
                       nodes=VGroup(*(card(f"r_{i}",2.28*trig.cos(2*trig.pi*i/5),
                                            .55+2.15*trig.sin(2*trig.pi*i/5),1.07,PURPLE,36)
                                      for i in range(1,6))))
        coeff=VGroup(math(r"x^3-(a+b+c)x^2",y=.38),
                     math(r"+(ab+bc+ca)x-abc",y=-.83))
        yield 76, dict(eq=math("(x-a)", "(x-b)", "(x-c)",y=4.0,size=59,colors={0:GOLD,1:BLUE,2:PURPLE}),
                       coeff=coeff)
        yield 79, dict(eq=math("(x-c)", "(x-a)", "(x-b)",y=4.0,size=59,colors={0:PURPLE,1:GOLD,2:BLUE}),
                       coeff="keep", invariance=label("근을 재배열해도 계수는 그대로",y=-2.51,color=MINT))
        yield 83, dict(title=label("갈루아 군",y=4.36,size=43,color=PURPLE),
                       universe=VGroup(panel(0,.54,6.96,4.87,MUTED,BG),
                                       label("근들의 순열",y=2.42,size=28,color=MUTED),
                                       panel(0,.42,5.58,2.78,PURPLE,PANEL),
                                       math(r"\sigma\ \colon\ r_i\mapsto r_{\sigma(i)}",y=.77,color=PURPLE),
                                       label("유리수 위 대수적 관계를 보존",y=-.35,color=PURPLE)),
                       note=label("계수의 불변성과 근 사이 관계의 보존을 구분",y=-3.52,size=25,color=MUTED))

    def shots_7(self):
        yield 89, dict(eq=math("z^2=1",y=4.36,color=MINT), circle=unit_circle(2),
                       roots=math(r"1,\ -1",y=-2.12), note=label("제곱근의 두 방향",y=-3.2,color=MUTED))
        yield 91, dict(eq=math("z^3=1",y=4.36,color=MINT),circle=unit_circle(3),
                       marker0=Dot([1.78,.9,0],radius=.12,color=MINT),
                       roots=math(r"1,\ \zeta,\ \zeta^2",y=-2.12),
                       note=label("ζ를 곱하면 120° 회전",y=-3.2,color=MINT))
        yield 92, dict.fromkeys(("eq", "circle", "marker0", "roots", "note"), "keep")
        yield 95, dict(eq=math(r"\zeta=e^{2\pi i/3}",y=4.36,color=MINT),
                       circle=VGroup(unit_circle(3,-1.81,.83,1.28),unit_circle(3,1.81,.83,1.28)),
                       marker0=Dot([-.53,.83,0],radius=.115,color=MINT),
                       marker1=Dot([3.09,.83,0],radius=.115,color=MINT),
                       roots=VGroup(math(r"\zeta\cdot\zeta^2",x=-1.81,y=3.06),
                                    math(r"\zeta^2\cdot\zeta",x=1.81,y=3.06)))
        for time in (97, 100):
            yield time, dict.fromkeys(("eq", "circle", "marker0", "marker1", "roots"), "keep")
        yield 101, dict(eq="keep",circle="keep",marker0="keep",marker1="keep",roots="keep",
                        note=math(r"\zeta\zeta^2=\zeta^2\zeta=1",y=-2.05,color=MINT),
                        meaning=label("순서를 바꿔도 같은 회전 · 가환",y=-3.47,color=MUTED))

    def shots_8(self):
        four=chain(["S_4","A_4","V_4","C_2",r"\{e\}"],["C_2","C_3","C_2","C_2"],1.83,4.57,3.35)
        yield 103, dict(four=four,lower=VGroup(
            chain(["S_3","A_3",r"\{e\}"],["C_2","C_3"],-1.83,4.57,3.35),
            math(r"S_2\triangleright\{e\}",x=-1.83,y=-.18,size=39,color=MINT),
            label("가환 몫군",x=-1.83,y=-2.63,color=MINT)))
        yield 109, dict(four="keep",five=chain(["S_5","A_5"],["C_2"],-1.83,4.57,3.35,True),
                        obstacle=math(r"\times",x=-1.83,y=1.61,color=ORANGE,size=71),
                        order=math(r"|A_5|=60",x=-1.83,y=.52,color=ORANGE,size=39),
                        caption=label("비가환 단순군",x=-1.83,y=-.59,color=ORANGE))
        yield 116, dict(summary=stack([(r"S_4:\quad C_2,\ C_3,\ C_2,\ C_2",MINT),
                                       (r"S_5:\quad C_2,\ A_5",ORANGE)],top=4.4,spacing=2.12),
                        line=divider(.86), theorem=label("아벨–루피니 정리",y=-.34,size=40,color=MINT),
                        fact=label("일반적인 5차 방정식에는 근호 공식이 없다",y=-1.72,size=29),
                        nuance=label("개별 5차 방정식은 근호로 풀릴 수 있다",y=-2.84,size=26,color=MUTED))

    def shots_9(self):
        yield 123, dict(sets=domains(excluded=True),
                        question=label("근호로 도달할 수 없는 수는 어떻게 계산할까?",y=-3.48,size=27,color=MUTED))
        axes=Axes(x_range=[-1.5,1.51,1],y_range=[-5,6,2],x_length=6.72,y_length=5.4,
                  axis_config={"color":MUTED,"include_ticks":False,"include_tip":False}).move_to([0,.54,0])
        graph=axes.plot(lambda x:x**5-x-1,x_range=[-1.45,1.46],color=BLUE,stroke_width=3)
        root=axes.c2p(1.1673039782614187,0)
        yield 128, dict(eq=math("f(x)=x^5-x-1",y=4.61,color=BLUE),
                        graph=VGroup(axes,graph,Dot(root,color=ORANGE,radius=.11),
                                     math(r"\alpha",x=root[0]+.12,y=root[1]-.55,color=ORANGE)),
                        decimal=math(r"\alpha\approx 1.167303978",y=-3.39,color=MUTED))
        yield 133, dict(eq=math(QUINTIC,y=4.61,color=BLUE),
                        group=math(r"\operatorname{Gal}_{\mathbb Q}(x^5-x-1)\cong S_5",y=2.85,color=ORANGE,size=43),
                        note=label("이 실근은 근호로 표현할 수 없다",y=1.77,color=ORANGE),
                        relation=math(r"\alpha^5=\alpha+1",y=-.27,size=70,color=MINT))
        yield 137, dict(eq="keep", group="keep",note="keep",
                        relation=math(r"\alpha^5",r"\longrightarrow",r"\alpha+1",y=-.27,size=72,colors={0:ORANGE,2:MINT}),
                        operation=label("관계식을 계산 규칙으로 사용",y=-2.28,color=BLUE))

    def shots_10(self):
        yield 141, dict(rule=rule(r"\alpha^5=\alpha+1"),
                        power=math(r"\alpha^{10}", "=", r"(\alpha^5)^2",y=2.82,size=55))
        yield 143, dict(rule="keep", power=math(r"\alpha^{10}", "=", r"(\alpha+1)^2",y=2.82,size=55))
        yield 145, dict(rule="keep", power=math(r"\alpha^{10}", "=", "1", "+", r"2\alpha", "+", r"\alpha^2",
                        y=2.82,size=53,colors={2:GOLD,4:BLUE,6:PURPLE}), slots=slots([1,2,1,0,0]),
                        note=label("유리수 위 기저 성분 5개",y=-4.04,color=MINT))
        yield 147, dict(rule="keep", power=math(r"\alpha^{20}", "=", "1", "+", r"4\alpha", "+", r"6\alpha^2", "+",
                        r"4\alpha^3", "+", r"\alpha^4",y=2.82,size=44,
                        colors={2:GOLD,4:BLUE,6:PURPLE,8:PINK,10:MINT}),slots=slots([1,4,6,4,1]),note="keep")
        yield 149, dict(eq=math(QUINTIC,y=4.35,color=MUTED),
                        power=math(r"\alpha^5-\alpha=1",y=2.30,size=63))
        yield 150, dict(eq="keep", power=math(r"\alpha(\alpha^4-1)=1",y=2.30,size=63,color=BLUE))
        yield 151, dict(eq="keep", power=math(RECIPROCAL,y=1.02,size=70,color=MINT),
                        box=panel(0,1.02,6.8,1.95,MINT,BG).set_z_index(-1),
                        note=label("역수도 정확하게 계산",y=-1.33,color=MINT))

    def shots_11(self):
        yield 153, dict(eq=math(QUINTIC,y=4.51,color=BLUE),
                        blocked=label("근호 표현에는 한계가 있다",y=2.72,color=ORANGE),
                        exact=label("대수적 관계로 정확하게 계산",y=1.35,color=MINT),
                        line=divider(.63), results=stack([(r"\alpha^{10}=1+2\alpha+\alpha^2",BLUE),
                                                         (RECIPROCAL,MINT)],top=-.55,spacing=1.87))
        yield 160, dict(sets=domains(complex_set=True,excluded=True),
                        relation=math(r"\alpha^5=\alpha+1",y=-3.08,color=BLUE,size=41),
                        basis=math(BASIS_FORM,y=-4.07,color=MINT,size=44))


for index in range(1, 12):
    name = f"Algebra{index:02d}"
    globals()[name] = type(name, (RadicalScene,), {"index": index, "__module__": __name__})
