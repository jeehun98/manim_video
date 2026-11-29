import json
import os
from math import ceil, sqrt
from pathlib import Path
from textwrap import wrap

import numpy as np
from manim import (
    Axes, Arrow, Create, DashedLine, Dot, FadeIn, FadeOut, Line, MathTex,
    Rectangle, ReplacementTransform, Rotate, RoundedRectangle, Scene, Text,
    VGroup, Write, config, linear, UP, DOWN, RIGHT, LEFT,
)

HERE = Path(__file__).parent
CUES = json.loads((HERE / "timing.json").read_text(encoding="utf-8-sig"))
BG, PAPER, BLUE, MINT, GOLD, ROSE = (
    "#0C1018", "#E9EDF5", "#79A9ED", "#64C9AC", "#E5BF65", "#E88E9B",
)
MUTED = "#9CAAC1"
PHI = (1 + sqrt(5)) / 2
FIB = (1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89)
RECURRENCE = r"r_{n+1}=1+\frac{1}{r_n}"
FIXED = r"\varphi=1+\frac{1}{\varphi}"
config.frame_width, config.frame_height = 9, 16
config.pixel_width = int(os.getenv("VIDEO_WIDTH", "1080"))
config.pixel_height = int(os.getenv("VIDEO_HEIGHT", "1920"))
config.frame_rate = 30 if config.pixel_width == 360 else 60
config.background_color = BG


def label(value, size=36, color=PAPER):
    return Text(value, font="Malgun Gothic", font_size=size, color=color)


def equation(value, size=65, color=PAPER):
    return MathTex(value, font_size=size, color=color)


def box(w, h, color, opacity=0.1):
    return Rectangle(width=w, height=h, color=color, stroke_width=2,
                     fill_color=color, fill_opacity=opacity)


def stack(*items, center=0.7, gap=0.54):
    return VGroup(*items).arrange(DOWN, buff=gap).move_to([-.22, center, 0])


def tiled(width, height, count, scale, color, numbers=(), highlight=None):
    """Peel off squares left, top, right, bottom in a common coordinate system."""
    x, y, w, h = -width / 2, -height / 2, width, height
    result = VGroup()
    for i in range(count):
        side = min(w, h)
        edge = i % 4
        sx = x + (w - side if edge == 2 else 0)
        sy = y + (h - side if edge == 1 else 0)
        ink = highlight if i == 0 and highlight else color
        square = box(side * scale, side * scale, ink)
        square.move_to([(sx + side / 2) * scale, (sy + side / 2) * scale, 0])
        tile = VGroup(square)
        if i < len(numbers) and side * scale > .64:
            tile.add(label(str(numbers[i]), min(43, side * scale * 24), ink)
                     .move_to(square))
        result.add(tile)
        if edge == 0:
            x += side
        if edge == 3:
            y += side
        if edge % 2 == 0:
            w -= side
        else:
            h -= side
    return result, (x, y, w, h)


def fibonacci(count, width=6.1, max_height=5, current=None):
    if count == 1:
        return VGroup(box(1.5, 1.5, BLUE), label("1", 43, BLUE))
    w, h = FIB[count], FIB[count - 1]
    return tiled(w, h, count, min(width / w, max_height / h), BLUE,
                 FIB[:count][::-1], current)[0]


def golden(width=6.1):
    return tiled(PHI, 1, 8, width / PHI, GOLD)[0]


def iterations(start, steps):
    values = [start]
    for _ in range(steps):
        values.append(1 + 1 / values[-1])
    return values


def chart(series, bounds, ticks=(), rows=()):
    points = len(series[0][0])
    low, high, step = bounds
    axes = Axes(x_range=[0, points - 1, 1], y_range=[low, high, step],
                x_length=6.2, y_length=4.1, tips=False,
                axis_config={"color": MUTED, "stroke_width": 1.3, "include_ticks": False})
    grid = VGroup()
    for y in np.arange(low + step, high + .001, step):
        grid.add(Line(axes.c2p(0, y), axes.c2p(points - 1, y),
                      color=MUTED, stroke_opacity=.18, stroke_width=1))
        grid.add(label(f"{y:g}", 21, MUTED).next_to(axes.c2p(0, y), LEFT, buff=.17))
    ref = DashedLine(axes.c2p(0, PHI), axes.c2p(points - 1, PHI), color=GOLD)
    grid.add(ref, equation(r"\varphi", 32, GOLD).next_to(ref, UP, buff=.08).align_to(ref, RIGHT))
    for i, value in enumerate(ticks):
        grid.add(label(value, 20, MUTED).next_to(axes.c2p(i, low), DOWN, buff=.23))
    paths = VGroup()
    for values, color in series:
        locations = [axes.c2p(i, value) for i, value in enumerate(values)]
        paths.add(VGroup(
            *[Line(a, b, color=color, stroke_width=3) for a, b in zip(locations, locations[1:])],
            *[Dot(point, radius=.052, color=color) for point in locations],
        ))
    group = VGroup(axes, grid, paths)
    if rows:
        legend = VGroup(*[label(value, 24, color) for value, color in rows])
        group.add(legend.arrange(RIGHT, buff=.42).next_to(axes, DOWN, buff=.43))
    group.move_to([-.17, .65, 0])
    return group, paths


def machine(fixed=False):
    ink = GOLD if fixed else BLUE
    source = equation(r"\varphi" if fixed else "x_0", 77, ink).move_to(UP * 2.5)
    output = equation(r"\varphi" if fixed else "x_1", 77, ink).move_to(DOWN * 2.5)
    body = RoundedRectangle(width=3.8, height=1.4, corner_radius=.2,
                            color=MINT, fill_opacity=.08)
    formula = equation(r"1+\frac1x", 74, MINT)
    up = Arrow(source.get_bottom(), body.get_top(), buff=.14, color=ink)
    down = Arrow(body.get_bottom(), output.get_top(), buff=.14, color=ink)
    loop = Arrow(output.get_right() + RIGHT * .35, source.get_right() + RIGHT * .35,
                 path_arc=.85, buff=.05, color=ink)
    return VGroup(source, output, body, formula, up, down, loop).shift(UP * .65 + LEFT * .38)


def geometry(stage):
    w = 5.85
    s = w / PHI
    center = np.array([-.35, 1.2, 0.])
    left = center + LEFT * w / 2
    remaining_width = w - s
    whole = box(w, s, GOLD, .045).move_to(center)
    removed = box(s, s, ROSE, .12).move_to(left + RIGHT * s / 2)
    rest = box(remaining_width, s, GOLD, .14).move_to(left + RIGHT * (s + remaining_width / 2))
    if stage == 0:
        return VGroup(whole, equation(r"\varphi", 58, GOLD).next_to(whole, UP),
                      equation("1", 53, BLUE).next_to(whole, LEFT))
    if stage == 1:
        removed.shift(LEFT * .48 + DOWN * .35)
        return VGroup(whole.set_stroke(opacity=.32), removed, rest,
                      equation(r"1\times1", 60, ROSE).move_to(removed))
    rest.move_to([-.3, .72, 0])
    width_label = equation(r"\varphi-1" if stage == 2 else r"1/\varphi", 55, GOLD)
    if stage in (2, 3):
        group = VGroup(rest, width_label.next_to(rest, UP),
                       equation("1", 55, BLUE).next_to(rest, RIGHT))
        if stage == 3:
            group.add(equation(r"\varphi-1=\frac1\varphi", 58, GOLD).move_to([-.3, 4.63, 0]))
        return group
    normalized = box(w, s, GOLD, .14).move_to([-.3, 1.35, 0])
    return VGroup(normalized, equation(r"\varphi", 55, GOLD).next_to(normalized, UP),
                  equation("1", 55, BLUE).next_to(normalized, RIGHT),
                  equation(r"\frac{1}{1/\varphi}=\varphi", 70, GOLD)
                  .next_to(normalized, DOWN, buff=.48))


class GoldenRatioShort(Scene):
    def animate_clip(self, *animations, run_time, **kwargs):
        # Cairo samples animated clips at frame intervals and rounds their length up.
        self.beat_frames += ceil(run_time * config.frame_rate - 1e-7)
        self.play(*animations, run_time=run_time, **kwargs)

    def caption(self, value):
        lines = wrap(value, width=25, break_long_words=False)
        words = VGroup(*[label(line, 35) for line in lines]).arrange(DOWN, buff=.13)
        if words.width > 7.2:
            words.scale_to_fit_width(7.2)
        words.move_to([-.38, -5.88, 0])
        return words.set_z_index(10)

    def heading(self, value):
        return label(value, 40).move_to([-.24, 6.38, 0])

    def change(self, obj, duration=.72):
        self.animate_clip(FadeOut(self.body), FadeIn(obj, shift=UP * .12), run_time=duration)
        self.body = obj

    def show_chart(self, series, bounds, ticks=(), rows=()):
        group, lines = chart(series, bounds, ticks, rows)
        self.change(group.remove(lines))
        self.animate_clip(Create(lines), run_time=2.0, rate_func=linear)
        self.remove(lines)
        self.body.add(lines)

    def construct(self):
        pages = (
            (0, "황금비"), (2, "비율의 수렴"), (5, "비율을 만드는 규칙"),
            (9, "연분수"), (11, "반복 연산"), (16, "고정점"),
            (20, "황금 직사각형"), (25, "자기유사성"), (27, "붙이기와 떼어 내기"),
            (30, "황금비"),
        )
        headings = dict(pages)
        representative = os.getenv("GOLDEN_REVIEW") == "1"
        selected = {1, 3, 10, 13, 19, 24, 25, 28, 30} if representative else range(len(CUES))
        self.body = VGroup()
        heading = VGroup()
        for index in sorted(selected):
            cue = CUES[index]
            self.beat_frames = 0
            if index in headings or representative:
                self.remove(heading)
                heading = self.heading(next(title for i, title in reversed(pages) if i <= index))
                self.add(heading)
            caption = self.caption(cue["text"])
            self.add(caption)
            self.beat(index)
            target_frames = round((cue["end"] - cue["start"]) * config.frame_rate)
            remaining = target_frames - self.beat_frames
            if remaining < 0:
                raise ValueError(f"Caption {index + 1} exceeded its duration")
            if remaining:
                # Cairo truncates frozen waits. A fraction of a frame keeps
                # floating-point rounding from removing the last frame.
                self.wait((remaining + .01) / config.frame_rate)
            self.remove(caption)

    def beat(self, i):
        if i == 0:
            sequence = VGroup(*[label(str(n), 45, BLUE) for n in FIB[:9]])
            sequence.arrange(RIGHT, buff=.34).move_to([-.2, 2.15, 0])

            self.animate_clip(FadeIn(sequence, shift=RIGHT * .14), run_time=1.3)
            note = equation("5+8=13", 71, MINT).move_to([-.2, -.4, 0])
            self.animate_clip(Write(note), run_time=1.1)
            self.remove(sequence, note)
            self.body = VGroup(sequence, note)
            self.add(self.body)
        elif i == 1:
            self.change(fibonacci(1).shift(UP * .95))
            for count in range(2, 9):
                shape = fibonacci(count, current=MINT).shift(UP * .95 + LEFT * .2)
                self.animate_clip(ReplacementTransform(self.body, shape), run_time=.65)
                self.body = shape
        elif i == 2:
            shape = fibonacci(8).move_to([-.35, 1.82, 0])
            long = label("34", 39, MINT).next_to(shape, UP, buff=.2)
            short = label("21", 39, BLUE).next_to(shape, RIGHT, buff=.2)
            ratio = equation(r"\frac{34}{21}\approx1.619", 68).next_to(shape, DOWN, buff=.42)
            self.change(VGroup(shape, long, short))
            self.animate_clip(Write(ratio), run_time=1.0)
            self.remove(ratio)
            self.body.add(ratio)
        elif i == 3:
            ratios = [a / b for a, b in zip(FIB[2:9], FIB[1:8])]
            self.show_chart([(ratios, BLUE)], (1.4, 2.1, .1),
                            ("2/1", "3/2", "5/3", "8/5", "13/8", "21/13", "34/21"))
        elif i == 4:
            a, b = 1.615, 1.626
            axis = Line(LEFT * 3.25, RIGHT * 3.25, color=MUTED)
            markers = VGroup()
            for k, (name, value) in enumerate(
                [("21/13", 21/13), ("55/34", 55/34),
                 (r"\varphi", PHI), ("34/21", 34/21), ("13/8", 13/8)]
            ):
                point = axis.point_from_proportion((value-a)/(b-a))
                sign = 1 if k in (0, 2, 4) else -1
                tip = point + UP * sign * (.49 if k != 2 else .85)
                color = GOLD if k == 2 else BLUE
                markers.add(Dot(point, color=color, radius=.06),
                            Line(point, tip, color=color),
                            equation(name, 33, color).next_to(tip, UP * sign, buff=.09))
            self.change(stack(VGroup(axis, markers), equation("1.618033988\ldots", 77, GOLD), gap=.62))
        elif i == 5:
            self.change(stack(fibonacci(8), equation("21=13+8", 70, MINT)))
        elif i in (6, 7, 8):
            formulas = [
                (r"F_{n+1}=F_n+F_{n-1}", r"21=13+8"),
                (r"\frac{F_{n+1}}{F_n}=1+\frac{F_{n-1}}{F_n}",
                 r"r_n=\frac{F_n}{F_{n-1}}"),
                (r"\frac{F_{n+1}}{F_n}=1+\frac{F_{n-1}}{F_n}", RECURRENCE),
            ]
            first, second = formulas[i - 6]
            self.change(stack(equation(first), Arrow(UP*.3, DOWN*.3, buff=0, color=MUTED),
                              equation(second, 72, MINT), gap=.65))
        elif i in (9, 10):
            inner = r"r_{n-1}" if i == 9 else r"\ddots"
            depth = 2 if i == 9 else 4
            prefix = r"r_{n+1}=" if i == 9 else r"\varphi="
            for layer in range(1, depth + 1):
                inner = r"1+\frac{1}{" + inner + "}"
                fraction = equation(prefix + inner, 83, MINT if i == 9 else GOLD)
                if fraction.width > 6.75:
                    fraction.scale_to_fit_width(6.75)
                self.change(fraction.move_to([-.35, .95, 0]), duration=.94)
        elif i == 11:
            self.change(machine())
        elif i == 12:
            values = iterations(4, 6)
            self.show_chart([(values, BLUE)], (1, 4.5, .5), tuple(map(str, range(7))))
            note = equation(r"4\;\to\;1.25\;\to\;1.80\;\to\;1.556\;\to\;\cdots", 44, MINT)
            note.next_to(self.body, DOWN, buff=.35)
            self.animate_clip(Write(note), run_time=.75)
            self.remove(note)
            self.body.add(note)
        elif i == 13:
            values = iterations(4, 8)
            axis = Line(LEFT * 3.25, RIGHT * 3.25, color=MUTED).shift(UP*.65)
            def plot(value):
                return axis.point_from_proportion((value - 1.22) / .7)
            ref = DashedLine(plot(PHI) + DOWN*1.65, plot(PHI) + UP*1.65, color=GOLD)
            diagram = VGroup(axis, ref, equation(r"\varphi", 47, GOLD).next_to(ref, UP))
            arrows = VGroup()
            for parity, color, sign, title in [
                (1, BLUE, 1, "홀수 번째"), (0, MINT, -1, "짝수 번째"),
            ]:
                subset = values[parity or 2::2]
                diagram.add(label(title, 31, color).move_to([sign * -2.0, .65 + sign * 1.65, 0]))
                for a, b in zip(subset, subset[1:]):
                    arrows.add(Arrow(plot(a), plot(b), path_arc=-sign*1.45,
                                     buff=.015, color=color, stroke_width=2.5))
                diagram.add(*[Dot(plot(v), color=color, radius=.045) for v in subset])
            diagram.add(equation(r"f(f(x))=1+\frac{1}{1+1/x}", 58)
                        .move_to([-.18, -2.0, 0]))
            self.change(diagram)
            self.animate_clip(Create(arrows), run_time=1.4)
            self.remove(arrows)
            self.body.add(arrows)
        elif i == 14:
            examples = [(0.3, BLUE), (1, "#B3A5DF"), (3, MINT), (6, ROSE)]
            self.show_chart([(iterations(x, 10), c) for x, c in examples], (0, 6, 1),
                            rows=[(f"x₀ = {x}", c) for x, c in examples])
        elif i == 15:
            self.change(stack(equation(r"4\to1.25\to1.8\to\cdots", 56, BLUE),
                              Arrow(UP*.35, DOWN*.35, buff=0, color=MINT),
                              equation(r"1.618033988\ldots", 76, GOLD)))
        elif i in (16, 17):
            device = machine(fixed=True)
            if i == 16:
                device[1].set_opacity(0)
                device[-1].set_opacity(0)
            self.change(device)
        elif i == 18:
            ax = Axes(x_range=[0, 4, 1], y_range=[0, 4, 1], x_length=5.45,
                      y_length=5.45, tips=False, axis_config={"color": MUTED})
            diagonal = DashedLine(ax.c2p(0, 0), ax.c2p(4, 4), color=BLUE)
            curve = ax.plot(lambda x: 1 + 1/x, x_range=[.35, 4], color=MINT)
            point = Dot(ax.c2p(PHI, PHI), color=GOLD)
            guides = VGroup(DashedLine(ax.c2p(0, PHI), point, color=GOLD),
                            DashedLine(ax.c2p(PHI, 0), point, color=GOLD))
            graph = VGroup(ax, diagonal, curve, guides, point,
                           equation("y=x", 41, BLUE).move_to(ax.c2p(3.28, 3.95)),
                           equation("y=1+1/x", 39, MINT).move_to(ax.c2p(3.19, 1.78)),
                           equation(r"(\varphi,\varphi)", 39, GOLD).next_to(point, UP+LEFT))
            self.change(stack(graph, equation(r"f(\varphi)=\varphi", 62, GOLD)))
        elif i == 19:
            chain = stack(equation(FIXED, 68, GOLD), equation(r"\varphi^2-\varphi-1=0", 63),
                          equation(r"\frac{1-\sqrt5}{2}\ ,\quad \frac{1+\sqrt5}{2}", 63), gap=.83)
            positive = equation(r"\varphi=\frac{1+\sqrt5}{2}", 76, GOLD)
            positive.next_to(chain, DOWN, buff=.64)
            self.change(chain)
            self.animate_clip(Write(positive), run_time=1.55)
            self.remove(positive)
            self.body.add(positive)
        elif 20 <= i <= 24:
            stage = i - 20
            if stage == 4 and len(self.body) == 4:
                shape = self.body[0]
                self.animate_clip(FadeOut(VGroup(*list(self.body)[1:])), Rotate(shape, -np.pi/2), run_time=.85)
                self.body = shape
            self.change(geometry(stage))
        elif i in (25, 26):
            width = 6.05
            scale = width / PHI
            if i == 25:
                self.change(golden(width).shift(UP * .9))
                for count in range(1, 6):
                    ghost, (x, y, w, h) = tiled(PHI, 1, count, scale, GOLD)
                    ghost.set_opacity(.25)
                    rest = box(w * scale, h * scale, GOLD, .18)
                    rest.move_to([(x+w/2)*scale, .9+(y+h/2)*scale, 0])
                    self.change(VGroup(ghost.shift(UP*.9), rest), duration=.58)
            else:
                gold = golden(5.0)
                self.change(stack(gold, equation(r"\frac{\text{long}}{\text{short}}=\varphi", 57, GOLD),
                                  label("비율은 그대로", 34, MUTED)))
        elif i == 27:
            self.change(stack(fibonacci(7), equation(r"r_n\longrightarrow\varphi", 76, BLUE)))
        elif i == 28:
            top = VGroup(*[fibonacci(n, width=w) for n, w in [(4, 1.25), (6, 1.62), (8, 2.05)]])
            bottom = VGroup(*[golden(w) for w in (2.05, 1.62, 1.25)])
            self.change(stack(label("정사각형 추가", 35, BLUE), top.arrange(RIGHT, buff=.38),
                              equation(r"r_n\longrightarrow\varphi", 56, BLUE),
                              label("정사각형 제거", 35, GOLD), bottom.arrange(RIGHT, buff=.38),
                              equation(r"\varphi\longrightarrow\varphi", 56, GOLD), gap=.42))
        elif i == 29:
            a = stack(equation(r"f(\varphi)=\varphi", 54, GOLD), label("고정점", 33))
            b = stack(golden(2.75), label("자기유사성", 33))
            self.change(stack(VGroup(a, b).arrange(RIGHT, buff=.7),
                              Arrow(UP*.4, DOWN*.4, buff=0, color=GOLD),
                              equation(FIXED, 88, GOLD), gap=.62))
        else:
            self.change(stack(label("1, 1, 2, 3, 5, 8, 13, …", 36, BLUE), golden(),
                              equation(FIXED, 86, GOLD),
                              label("변화 속에서 유지되는 구조", 39), center=.9))

