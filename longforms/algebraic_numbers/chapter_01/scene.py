"""Independent Manim scenes for the first algebraic numbers short."""

import json
from pathlib import Path
import textwrap

from manim import (
    DOWN, AnimationGroup, Arrow, DashedLine, Dot, FadeIn, FadeOut, Indicate,
    Line, MathTex, RoundedRectangle, Scene, Text, Transform, TransformMatchingTex,
    VGroup, config,
)

TIMING = json.loads(Path(__file__).with_name("timing.json").read_text(encoding="utf-8"))
BG, INK, MUTED = "#10151E", "#F1F5F9", "#94A3B8"
MINT, GOLD, BLUE, PURPLE, ORANGE = "#5EEAD4", "#FACC15", "#60A5FA", "#C084FC", "#FB923C"
PANEL, BORDER = "#192536", "#36465A"
config.frame_width, config.frame_height = 9, 16
config.background_color = BG


def place(mob, x, y, width):
    if mob.width > width:
        mob.scale_to_fit_width(width)
    return mob.move_to([x, y, 0])


def label(text, x=0, y=0, size=28, color=INK, width=7.3):
    return place(Text(text, font="Malgun Gothic", font_size=size, color=color), x, y, width)


def math(*parts, x=0, y=0, size=51, width=7.3, color=INK, colors=None):
    result = MathTex(*parts, font_size=size, color=color)
    for part, role in (colors or {}).items():
        result[part].set_color(role)
    return place(result, x, y, width)


def panel(x, y, width, height, stroke=BORDER, fill=PANEL, opacity=1):
    return RoundedRectangle(
        width=width, height=height, corner_radius=0.14, stroke_color=stroke,
        stroke_width=1.4, fill_color=fill, fill_opacity=opacity,
    ).move_to([x, y, 0])


def rule(formula):
    return VGroup(panel(0, 4.65, 6.95, 1.15, MINT, "#13262C"),
                  math(formula, y=4.65, size=53, color=MINT))


def divider(y):
    return Line([-3.55, y, 0], [3.55, y, 0], stroke_color=BORDER, stroke_width=1.4)


def basis(symbols, y, coefficients=None):
    colors = [GOLD, BLUE, PURPLE]
    cell_width = 6.95 / len(symbols)
    cells = VGroup()
    for i, symbol in enumerate(symbols):
        x = (i - (len(symbols) - 1) / 2) * cell_width
        cell = VGroup(panel(x, y, cell_width - 0.13, 1.12, colors[i], BG),
                      math(symbol, x=x, y=y + (0.19 if coefficients else 0), size=38, color=colors[i]))
        if coefficients:
            cell.add(math(str(coefficients[i]), x=x, y=y - 0.26, size=29, color=colors[i]))
        cells.add(cell)
    return cells


def number_line(digits):
    left, right, y = -3.15, 3.15, 0.15
    value = 2 ** 0.5
    denominator = 10 ** digits
    low = int(value * denominator) / denominator
    position = left + (right - left) * (value - low) * denominator
    result = VGroup(Line([left, y, 0], [right, y, 0], color=MUTED))
    for i in range(11):
        x = left + (right - left) * i / 10
        result.add(Line([x, y - 0.11, 0], [x, y + 0.11, 0], color=MUTED))
    result.add(label(f"{low:.{digits}f}", left, y - 0.45, 26, MUTED),
               label(f"{low + 1 / denominator:.{digits}f}", right, y - 0.45, 26, MUTED),
               Arrow([position, y + 0.85, 0], [position, y + 0.12, 0], color=MINT, buff=0),
               Dot([position, y, 0], color=MINT),
               math(r"\sqrt2", x=position, y=y + 1.2, size=33, color=MINT))
    return result


def coordinates(cubic):
    x = 1.9 if cubic else -1.95
    origin = [x - 0.35, -1.45, 0]
    vectors = [(1.46, -0.32), (-1.04, -0.66), (0, 2.02)] if cubic else [(1.7, 0), (0, 2.02)]
    symbols = ["1", r"\alpha", r"\alpha^2"] if cubic else ["1", "x"]
    amounts = [0.65, 0.45, 0.83] if cubic else [0.82, 0.78]
    point = origin.copy()
    group = VGroup()
    for (dx, dy), symbol, amount, color in zip(vectors, symbols, amounts, [GOLD, BLUE, PURPLE]):
        axis_end = [origin[0] + dx, origin[1] + dy, 0]
        group.add(Line(origin, axis_end, color=color, stroke_width=3),
                  math(symbol, x=axis_end[0] + (0.17 if dx >= 0 else -0.12),
                       y=axis_end[1] + (0.21 if dy > 0 else -0.25), size=29, color=color))
        point[0] += dx * amount
        point[1] += dy * amount
    group.add(Arrow(origin, point, buff=0, color=MINT, stroke_width=4), Dot(point, color=MINT))
    projection = point.copy()
    projection[1] = origin[1] + sum(dy * a for (_, dy), a in zip(vectors[:-1], amounts[:-1]))
    group.add(DashedLine(projection, point, color=MUTED, stroke_width=1.5),
              math("(a,b,c)" if cubic else "(a,b)", x=point[0] + 0.22, y=point[1] + 0.29,
                   size=29, color=MINT))
    return group


class AlgebraScene(Scene):
    index = 1
    timing = TIMING
    series_label = "대수적 수"

    def construct(self):
        spec = self.timing["scenes"][self.index - 1]
        self.body = {}
        self.caption = VGroup()
        self.add(panel(-0.24, -5.85, 7.55, 1.95, "#28394D", "#151F2D"))
        self.add(label(self.series_label, -2.64, 6.93, 22, MINT),
                 label(spec["title"], 0, 6.17, 32), divider(5.65))
        shots = dict(getattr(self, f"shots_{self.index}")())
        captions = {row["start"]: row["text"] for row in self.timing["lines"]
                    if spec["start"] <= row["start"] < spec["end"]}
        assert spec["start"] in shots and spec["start"] in captions
        events = sorted(shots.keys() | captions.keys() | {spec["end"]})
        for time, following in zip(events, events[1:]):
            if time in captions:
                self.set_caption(captions[time])
            animations = self.change(shots[time], initial=time == spec["start"]) if time in shots else []
            animations.extend(self.accents(time))
            if animations:
                self.play(AnimationGroup(*animations), run_time=0.6)
                self.wait(following - time - 0.6)
            else:
                self.wait(following - time)

    def accents(self, time):
        if self.index == 3 and time in (54, 57):
            return [Indicate(self.body["rule"][1], color=MINT, scale_factor=1.12)]
        return []

    def set_caption(self, text):
        self.remove(self.caption)
        lines = textwrap.wrap(text, width=29, break_long_words=False, break_on_hyphens=False)
        self.caption = VGroup(*(label(line, size=28, width=6.95) for line in lines)).arrange(DOWN, buff=0.13)
        if self.caption.height > 1.62:
            self.caption.scale_to_fit_height(1.62)
        self.caption.move_to([-0.24, -5.85, 0]).set_z_index(10)
        assert self.caption.get_bottom()[1] >= -6.67
        assert self.caption.get_right()[0] <= 3.3
        self.add(self.caption)

    def change(self, target, initial):
        animations = []
        for name, old in list(self.body.items()):
            if name not in target:
                animations.append(FadeOut(old))
                self.body.pop(name)
        for name, new in target.items():
            if isinstance(new, str):
                assert new == "keep" and name in self.body
                continue
            assert new.get_left()[0] >= -4.02 and new.get_right()[0] <= 4.02, (self.index, name, new.width)
            assert new.get_bottom()[1] >= -4.66 and new.get_top()[1] <= 5.52, (self.index, name, new.get_center())
            old = self.body.get(name)
            if initial:
                self.add(new)
            elif old is None:
                animations.append(FadeIn(new, shift=0.14 * DOWN))
            elif isinstance(old, MathTex) and isinstance(new, MathTex):
                animations.append(TransformMatchingTex(old, new, transform_mismatches=True))
            else:
                animations.append(Transform(old, new, replace_mobject_with_target_in_scene=True))
            self.body[name] = new
        return animations

    def shots_1(self):
        general = lambda y: math("a", "+", "b", "=", "b", "+", "a", y=y, size=65,
                                 colors={0: BLUE, 2: PURPLE, 4: PURPLE, 6: BLUE})
        arith = lambda value, y: math(value, x=-1.86, y=y, size=43, width=3.1)
        yield 0, dict(main=label("Algebra", y=1.9, size=75, color=MINT),
                      subtitle=label("대수", y=0.58, size=34))
        yield 3, dict(main=label("Algebra", y=4.18, size=51, color=MINT),
                      subtitle=label("대수", y=3.33, size=28), example=math("2+3", y=0.8, size=67))
        yield 8, dict(left=label("구체적인 계산", -1.86, 3.4, 25, MUTED),
                      example=arith("2+3=5", 2.05), reverse=arith("3+2=5", 0.9))
        yield 12, dict(left="keep", example="keep", reverse="keep",
                       other=arith("4+7=11", -0.35), swapped=arith("7+4=11", -1.5))
        yield 16, dict(left="keep", example="keep", reverse="keep", other="keep", swapped="keep",
                       right=label("일반적인 연산 관계", 1.85, 3.4, 25, MINT),
                       pattern=math("a+b", "=", "b+a", x=1.85, y=0.9, size=44, width=3.2,
                                    colors={0: BLUE, 2: PURPLE}))
        yield 19, dict(pattern=general(1.12), meaning=label("덧셈의 교환법칙", y=-0.55, color=MINT))

    def shots_2(self):
        yield 23, dict(value=math(r"\sqrt2", y=1.3, size=83))
        yield 26, dict(value=math(r"\sqrt2", y=3.83, size=66),
                       decimal=math(r"1.41421356\ldots", y=2.15, color=MUTED))
        for t, n in [(29, 1), (31, 2), (33, 3)]:
            yield t, dict(value="keep", decimal="keep", line=number_line(n),
                          kind=label("십진 근삿값", y=-1.55, color=MUTED))
        yield 34, dict(value=math(r"\sqrt2", y=2.9, size=71), relation=math(r"x=\sqrt2", y=0.25, size=67))
        yield 39, dict(relation=math("x^2", "=", r"(\sqrt2)^2", y=0.25, size=67))
        yield 41, dict(relation=math("x^2", "=", "2", y=0.25, size=72, color=MINT),
                       tag=label("대수적 관계", y=-1.35, color=MINT))
        yield 42, dict(relation=math("x^2=2", y=4.65, size=53, color=MINT),
                       card=panel(0, 4.65, 6.95, 1.15, MINT, "#13262C").set_z_index(-1))

    def shots_3(self):
        yield 43, dict(rule=rule("x^2=2"), expression=math("(1+x)^3", y=1.75, size=71))
        yield 46, dict(rule="keep", expression=math("(1+x)", "(1+x)", "(1+x)", y=1.75, size=56))
        yield 48, dict(rule="keep", expression=math("(1+x)", "(1+2x+x^2)", y=1.75, size=53),
                       step=label("분배법칙", y=-0.75, color=MUTED))
        yield 50, dict(rule="keep", expression=math("1", "+2x", "+x^2", "+x", "+2x^2", "+x^3",
                       y=1.75, size=43, colors={0: GOLD, 1: BLUE, 2: ORANGE, 3: BLUE, 4: ORANGE, 5: ORANGE}))
        yield 52, dict(rule="keep", expression=math("1", "+3x", "+3x^2", "+x^3", y=1.75,
                       colors={0: GOLD, 1: BLUE, 2: ORANGE, 3: ORANGE}))
        yield 54, dict(rule="keep", expression="keep",
                       left=math("3x^2", r"\to", r"3\cdot2", x=-1.85, y=-0.65, width=3.18, color=ORANGE),
                       right=math("x^3", r"\to", r"x\cdot x^2", x=1.85, y=-0.65, width=3.18, color=ORANGE),
                       boxes=VGroup(panel(-1.85,-0.65,3.45,1.5,fill=BG), panel(1.85,-0.65,3.45,1.5,fill=BG)).set_z_index(-1))
        yield 57, dict(rule="keep", expression="keep", boxes="keep",
                       left=math(r"3\cdot2", "=", "6", x=-1.85, y=-0.65, color=GOLD, width=3.18),
                       right=math(r"x\cdot2", "=", "2x", x=1.85, y=-0.65, color=BLUE, width=3.18))
        yield 59, dict(rule="keep", expression=math("1", "+3x", "+6", "+2x", y=1.75,
                       colors={0: GOLD, 1: BLUE, 2: GOLD, 3: BLUE}))
        yield 61, dict(rule="keep", expression=math("(1+6)", "+", "(3+2)x", y=1.75,
                       colors={0: GOLD, 2: BLUE}))
        yield 63, dict(rule="keep", expression=math("7", "+", "5x", y=1.75, size=79, colors={0: GOLD, 2: BLUE}),
                       basis=basis(["1", "x"], -2.04, [7, 5]))
        yield 65, dict(rule="keep", expression=math(r"7+5\sqrt2", y=1.65, size=70, color=MINT),
                       exact=label("정확한 값", y=2.75, color=MINT),
                       decimal=math(r"\approx 14.07106781\ldots", y=-0.84, color=MUTED),
                       line=divider(0.36), approximation=label("십진 근삿값", y=-1.94, color=MUTED))

    def shots_4(self):
        yield 70, dict(rule=rule("x^2=2"), expression=math("7", "+", "5x", y=1.65, size=70, colors={0: GOLD, 2: BLUE}),
                       basis=basis(["1", "x"], -2.04, [7, 5]))
        cards = {}
        for t, n in enumerate(range(2, 8), 72):
            x, y = (-1.8 if n % 2 == 0 else 1.8), 2.88 - 0.94 * ((n - 2) // 2)
            power = f"{2 ** (n // 2)}" + ("x" if n % 2 else "")
            cards[f"power{n}"] = math(f"x^{n}", "=", power, x=x, y=y, size=36,
                                      colors={2: GOLD if n % 2 == 0 else BLUE})
            yield t, dict(rule="keep", **cards, basis=basis(["1", "x"], -2.04,
                          [2 ** (n // 2), 0] if n % 2 == 0 else [0, 2 ** (n // 2)]))
            cards[f"power{n}"] = "keep"
        yield 79, dict(rule="keep", basis=basis(["1", "x"], -2.04),
                       expression=math("x^n", r"\longrightarrow", "a", "+", "bx", y=1.55,
                                       colors={2: GOLD, 4: BLUE}))

    def shots_5(self):
        yield 81, dict(rule=rule("x^2=2"), new=math(r"\alpha^3", "=", r"\alpha+1", y=1.6, color=MINT))
        yield 86, dict(rule=rule(r"\alpha^3=\alpha+1"),
                       new=math(r"\alpha", y=1.6, size=76), label=label("새로운 관계", y=-0.05, color=MUTED))
        yield 88, dict(rule="keep", new=math(r"\alpha^4", "=", r"\alpha\cdot", r"\alpha^3", y=1.95, colors={3: ORANGE}))
        yield 92, dict(rule="keep", new=math(r"\alpha^4", "=", r"\alpha(\alpha+1)", y=1.95))
        yield 95, dict(rule="keep", new=math(r"\alpha^4", "=", r"\alpha^2", "+", r"\alpha", y=1.95,
                       colors={2: PURPLE, 4: BLUE}))
        yield 98, dict(rule="keep", new="keep",
                       fifth=math(r"\alpha^5", "=", r"\alpha^3", "+", r"\alpha^2", y=-0.1, colors={2: ORANGE, 4: PURPLE}))
        yield 100, dict(rule="keep", new="keep", fifth=math(r"\alpha^5", "=", r"\alpha^2", "+", r"\alpha", "+", "1",
                        y=-0.1, colors={2: PURPLE, 4: BLUE, 6: GOLD}))
        yield 103, dict(rule="keep", fifth=math(r"\alpha^n", r"\longrightarrow", "a", "+", r"b\alpha", "+", r"c\alpha^2",
                        y=0.5, colors={2: GOLD, 4: BLUE, 6: PURPLE}),
                        basis=basis(["1", r"\alpha", r"\alpha^2"], -2.18))

    def shots_6(self):
        yield 108, dict(heading=label("대수적 수", y=4.36, size=38, color=MINT),
                        left=math(r"x=\sqrt2", x=-1.8, y=2.68, width=3.27),
                        right=math(r"\alpha^3=\alpha+1", x=1.8, y=2.68, width=3.27))
        yield 111, dict(heading="keep", left=math("x^2-2=0", x=-1.8, y=2.68, width=3.27),
                        right=math(r"\alpha^3-\alpha-1=0", x=1.8, y=2.68, width=3.27),
                        note=label("유리수 계수의 영이 아닌 다항식의 근", y=0.2))
        yield 114, dict(heading=label("최소 다항식", y=4.36, size=38, color=MINT),
                        left=math("t^4-4", y=2.68), right=math("2t^2-4", y=0.3),
                        note=label("두 다항식 모두 √2에서 0", y=-2.8, color=MUTED))
        yield 118, dict(heading="keep", left=math("(t^2-2)", "(t^2+2)", y=2.68, colors={0: MINT}),
                        right=math("2", "(t^2-2)", y=0.3, colors={1: MINT}), note="keep")
        yield 121, dict(heading="keep", left=math("t^2-2", y=2.68, size=64, color=MINT),
                        note=label("최소 차수  ·  최고차항 계수 1", y=-0.13, color=MINT))
        yield 123, dict(heading="keep", left=math(r"m_{\sqrt2}(t)=t^2-2", y=2.68, size=56),
                        right=math(r"m_\alpha(t)=t^3-t-1", y=0.48, size=56), note="keep")

    def shots_7(self):
        rows = dict(top=math(r"\deg m_{\sqrt2}=2", y=4.49, color=MINT),
                    bottom=math(r"\deg m_\alpha=3", y=0.08, color=MINT), line=divider(0.91))
        yield 132, rows
        yield 135, dict(top="keep", bottom="keep", line="keep",
                        powers1=math(r"1,\ x,\ x^2,\ x^3,\ x^4,\ \ldots", y=3.26),
                        powers2=math(r"1,\ \alpha,\ \alpha^2,\ \alpha^3,\ \alpha^4,\ \ldots", y=-1.07))
        yield 138, dict(top="keep", bottom="keep", line="keep",
                        powers1=math(r"x^2=2,\quad x^3=2x", y=3.26, size=43, color=ORANGE),
                        powers2=math(r"\alpha^3=1+\alpha,\quad\alpha^4=\alpha+\alpha^2", y=-1.07, size=43, color=ORANGE),
                        basis1=basis(["1", "x"], 2.02),
                        basis2=basis(["1", r"\alpha", r"\alpha^2"], -2.38))
        yield 141, dict(top="keep", bottom="keep", line="keep", basis1="keep", basis2="keep",
                        powers1=math("a", "+", "bx", y=3.26, colors={0: GOLD, 2: BLUE}),
                        powers2=math("a", "+", r"b\alpha", "+", r"c\alpha^2", y=-1.07,
                                     colors={0: GOLD, 2: BLUE, 4: PURPLE}))
        yield 144, dict(powers1=math("a+bx", x=-1.9, y=3.2, width=3.1),
                        powers2=math(r"a+b\alpha+c\alpha^2", x=1.9, y=3.2, width=3.1),
                        basis1=coordinates(False), basis2=coordinates(True),
                        count1=label("차원 2", -1.88, -2.85, color=MINT),
                        count2=label("차원 3", 1.88, -2.85, color=MINT),
                        heading=label("최소 다항식의 차수 = 유리수 위 차원", y=-4.04, color=MINT))

    def shots_8(self):
        yield 151, dict(top=label("십진 근삿값", y=4.69, color=MUTED),
                        decimal=math(r"1.3247\ldots", y=3.5, color=MUTED), line=divider(2.45),
                        rule=math(r"\alpha^3=\alpha+1", y=1.41, color=MINT),
                        power=math(r"\alpha^5", "=", "1", "+", r"\alpha", "+", r"\alpha^2", y=-0.12,
                                   colors={2: GOLD, 4: BLUE, 6: PURPLE}),
                        basis=basis(["1", r"\alpha", r"\alpha^2"], -2, [1, 1, 1]))
        yield 154, dict(top="keep", line="keep", rule="keep", power="keep", basis="keep",
                        decimal=math(r"1.324717957244746\ldots", y=3.5, color=MUTED))
        yield 157, dict(top="keep", decimal="keep", line="keep", rule="keep",
                        power=math(r"\alpha^{12}", "=", "5", "+", r"9\alpha", "+", r"7\alpha^2", y=-0.12,
                                   colors={2: GOLD, 4: BLUE, 6: PURPLE}),
                        basis=basis(["1", r"\alpha", r"\alpha^2"], -2, [5, 9, 7]),
                        note=label("계수가 바뀌어도 기저 성분은 3개", y=-3.4, color=MINT))

    def shots_9(self):
        yield 162, dict(decimal=math(r"1.324717957244746\ldots", y=3.55, color=MUTED),
                        value=label("수치", y=4.58, color=MUTED),
                        relation=math(r"\alpha^3-\alpha-1=0", y=0.92, color=MINT),
                        rule=label("관계", y=1.96, color=MINT),
                        down1=Arrow([0, 3.03, 0], [0, 2.35, 0], color=MINT, buff=0))
        yield 165, dict(decimal="keep", value="keep", relation="keep", rule="keep", down1="keep",
                        structure=math("a", "+", r"b\alpha", "+", r"c\alpha^2", y=-1.92,
                                       colors={0: GOLD, 2: BLUE, 4: PURPLE}),
                        label=label("연산 구조", y=-0.83), basis=basis(["1", r"\alpha", r"\alpha^2"], -3.51),
                        down2=Arrow([0, 0.35, 0], [0, -0.40, 0], color=MINT, buff=0))


class Algebra01(AlgebraScene):
    index = 1


class Algebra02(AlgebraScene):
    index = 2


class Algebra03(AlgebraScene):
    index = 3


class Algebra04(AlgebraScene):
    index = 4


class Algebra05(AlgebraScene):
    index = 5


class Algebra06(AlgebraScene):
    index = 6


class Algebra07(AlgebraScene):
    index = 7


class Algebra08(AlgebraScene):
    index = 8


class Algebra09(AlgebraScene):
    index = 9
