"""Complex potential and particle advection on a portrait complex plane."""
import json
import os
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, DashedLine, Dot, FadeIn, ImageMobject, Line,
    MathTex, Rectangle, Scene, Text, ValueTracker, VGroup, VMobject, config,
    linear, smooth,
)

config.pixel_width = int(os.environ.get("VIDEO_WIDTH", 1080))
config.pixel_height = int(os.environ.get("VIDEO_HEIGHT", 1920))
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#0B111B"

INK = "#E8EEF6"
MUTED = "#9DB1C6"
PANEL = "#101B2A"
GRID = "#26384B"
AXIS = "#657B91"
BLUE = "#56ADCF"
ICE = "#A4E8FF"
GOLD = "#F3C06B"
GREEN = "#6CDBAE"
AMBER = "#FFAA65"
ORIGIN = 0.8j
EDGE = 3.8
HEIGHT = 3.25
LEVELS = np.array([-2.42, -1.70, -1.06, -.55, -.23, .23, .55, 1.06, 1.70, 2.42])
POTENTIAL = r"W(z)=U\left(z+\frac{a^2}{z}\right)"
DERIVATIVE = r"W'(z)=U\left(1-\frac{a^2}{z^2}\right)"
STEP = r"z_{n+1}=z_n+\Delta t\,\overline{W'(z_n)}"
TITLES = (
    "복소함수로 만드는 유체의 흐름", "복소평면 위에 흐름 정의하기",
    "역수 항이 만드는 원형 경계", "원 위에서 허수부가 상쇄된다",
    "복소미분으로 읽는 속력", "미분값으로 입자 움직이기",
    "속력과 경계를 조절하기", "함수에서 입자 운동까지",
    "복소함수가 정의하는 흐름",
)


def point(z):
    return np.array([z.real, z.imag, 0.0])


def text(value, y, size=34, color=INK, x=0):
    return Text(value, font="Malgun Gothic", font_size=size, color=color,
                line_spacing=0.85).move_to([x, y, 0])


def equation(value, y, scale=1.22):
    obj = MathTex(value, color=INK).scale(scale)
    if obj.width > 7.65:
        obj.scale_to_fit_width(7.65)
    return obj.move_to([0, y, 0])


def speed(z, radius, upstream):
    return upstream if radius == 0 else upstream * (1 - (radius / np.conj(z))**2)


def streamline_y(x, levels, radius):
    """Solve psi/U = y(1-a²/(x²+y²)) on the exterior branch."""
    if radius == 0:
        return np.broadcast_arrays(x, levels)[1]
    low = np.broadcast_to(np.sqrt(np.maximum(0, radius**2 - x*x)),
                          np.broadcast_shapes(x.shape, levels.shape)).copy()
    high = np.broadcast_to(np.abs(levels) + radius, low.shape).copy()
    for _ in range(23):
        mid = (low + high) / 2
        value = mid * (1 - radius**2 / (x*x + mid*mid))
        low, high = np.where(value < abs(levels), mid, low), np.where(value < abs(levels), high, mid)
    return np.sign(levels) * (low + high) / 2


def curve(coordinates, color=BLUE, width=2.2):
    return VMobject(stroke_color=color, stroke_width=width).set_points_as_corners(
        np.column_stack((coordinates.real, coordinates.imag, np.zeros(coordinates.size)))
    )


def arrow(start, end, color=GREEN, width=4):
    return Arrow(point(start), point(end), buff=0, color=color, stroke_width=width,
                 max_tip_length_to_length_ratio=.25)


def grid():
    board = Rectangle(width=2*EDGE, height=2*HEIGHT, stroke_width=0,
                      fill_color=PANEL, fill_opacity=1).move_to(point(ORIGIN))
    lines = VGroup()
    for x in np.arange(-3.5, 3.51, .5):
        lines.add(Line(point(ORIGIN+x-HEIGHT*1j), point(ORIGIN+x+HEIGHT*1j),
                       color=AXIS if x == 0 else GRID, stroke_width=1.5))
    for y in np.arange(-3, 3.01, .5):
        lines.add(Line(point(ORIGIN-EDGE+y*1j), point(ORIGIN+EDGE+y*1j),
                       color=AXIS if y == 0 else GRID, stroke_width=1.5))
    return VGroup(board, lines, text("Im", 3.83, 22, MUTED, .28),
                  text("Re", 1.06, 22, MUTED, 3.49))


def flow_geometry(radius, solid=True, highlight=False):
    x = np.linspace(-EDGE, EDGE, 111)[None, :]
    ys = streamline_y(x, LEVELS[:, None], radius)
    paths = VGroup(*[curve(x[0] + 1j*y + ORIGIN) for y in ys])
    for left, right in ((-EDGE, -radius), (radius, EDGE)):
        paths.add(curve(np.array([left, right]) + ORIGIN, BLUE, 1.75))
    boundary = Circle(radius=max(.001, radius), color=GOLD if highlight else INK,
                      stroke_width=3.2, fill_color="#172534",
                      fill_opacity=float(solid)).move_to(point(ORIGIN))
    if radius == 0:
        boundary.set_opacity(0)
    return VGroup(paths, boundary)


def heatmap(radius):
    x, y = np.meshgrid(np.linspace(-EDGE, EDGE, 420), np.linspace(HEIGHT, -HEIGHT, 360))
    z = x + 1j*y
    ratio = np.abs(speed(np.where(abs(z) < radius, radius+0j, z), radius, 1))
    stops = np.array([[20, 42, 91], [42, 102, 132], [242, 158, 79]])
    rgb = np.stack([np.interp(ratio, [0, 1, 2], stops[:, i]) for i in range(3)], axis=-1)
    return ImageMobject(rgb.astype("uint8")).stretch_to_fit_width(2*EDGE).stretch_to_fit_height(
        2*HEIGHT).move_to(point(ORIGIN))


class ComplexFlowShort(Scene):
    def animate_flow(self, duration, radius, upstream=1.0, target_radius=None,
                     target_speed=None, solid=True, highlight=False, heat=False,
                     vectors=False, emphasize=False):
        changing_radius = target_radius is not None
        geometry = flow_geometry(radius, solid, highlight)
        if heat:
            self.add(heatmap(radius))
        self.add(geometry)
        if heat:
            self.add(text("0", -3.01, 25, "#76B8FF", -1.8),
                     text("U", -3.01, 25, BLUE), text("2U", -3.01, 25, AMBER, 1.8))
            legend = [Rectangle(width=.72, height=.12, fill_color=c, fill_opacity=1,
                                stroke_width=0).move_to([i*.72, -2.74, 0])
                      for i,c in enumerate(("#193B78","#25558A","#2A6684","#817B6F","#F29E4F"), -2)]
            self.add(*legend)
        if emphasize:
            for sign in (-1, 1):
                self.add(Dot(point(ORIGIN+sign*radius), radius=.09, color="#76B8FF"),
                         text("0", ORIGIN.imag, 33, "#76B8FF", sign*(radius+.35)))
                z = ORIGIN+sign*radius*1j
                self.add(arrow(z, z+.85, AMBER), Dot(point(z), radius=.085, color=AMBER),
                         text("2U", z.imag+sign*.4, 32, AMBER))
        if vectors:
            direction_field = []
            for y in (-1.85, -.9, 0, .9, 1.85):
                for x in np.linspace(-3.3, 3.0, 7):
                    z = complex(x, y)
                    if abs(z) > radius+.35:
                        direction_field.append((z, speed(z, radius, upstream)))
            self.add(*(arrow(z+ORIGIN, z+ORIGIN+.36*v, width=3)
                       for z,v in direction_field))

        pointer = None
        if changing_radius:
            radius_labels = VGroup(text("반지름  a", -3.27, 28, GOLD),
                                   Line([-2.45,-3.75,0],[2.45,-3.75,0],color=GRID,stroke_width=6))
            pointer = Dot(radius=.085, color=GOLD)
            self.add(radius_labels, pointer)

        # Static-radius shots use RK4. Radius transitions compare instantaneous
        # streamline geometries and place tracers along those sampled curves.
        levels = np.repeat(LEVELS, 5)
        initial_x = np.tile(np.linspace(-EDGE+0.12, EDGE-.12, 5), len(LEVELS))
        initial_x += np.repeat(np.linspace(0, .32, len(LEVELS)), 5)
        initial_x = (initial_x+EDGE) % (2*EDGE)-EDGE
        positions = initial_x + 1j*streamline_y(initial_x, levels, radius)
        dots = VGroup(*(Dot(radius=.046, color=ICE) for _ in positions))
        self.add(dots)
        clock = ValueTracker(0)
        previous = 0

        def update(group):
            nonlocal positions, previous
            time = clock.get_value()
            progress = smooth(time/duration)
            u = upstream if target_speed is None else upstream + (target_speed-upstream)*progress
            if changing_radius:
                a = radius + (target_radius-radius)*progress

                x = (initial_x+time*u+EDGE) % (2*EDGE)-EDGE
                positions = x + 1j*streamline_y(x, levels, a)
            else:
                dt = max(0, time-previous)
                k1 = speed(positions, radius, u)
                k2 = speed(positions+dt*k1/2, radius, u)
                k3 = speed(positions+dt*k2/2, radius, u)
                k4 = speed(positions+dt*k3, radius, u)
                positions += dt*(k1+2*k2+2*k3+k4)/6
                # Re-enter at the inlet on the original streamfunction level.
                wrapped = positions.real > EDGE
                x = positions.real[wrapped]-2*EDGE
                positions[wrapped] = x+1j*streamline_y(x, levels[wrapped], radius)
            previous = time
            for dot, z in zip(group, positions):
                dot.move_to(point(z+ORIGIN))
                dot.set_opacity(float(abs(z.imag) < HEIGHT-.04))

        if changing_radius:
            def update_geometry(group):
                progress = smooth(clock.get_value()/duration)
                a = radius + (target_radius-radius)*progress
                group.become(flow_geometry(a, solid, highlight))
                radius_line.put_start_and_end_on(point(ORIGIN), point(ORIGIN+max(.001,a)*np.exp(.65j)))
                radius_line.set_opacity(float(a > .18))
                pointer.move_to([-2.45+4.9*min(a/1.7,1),-3.75,0])

            radius_line = Line(point(ORIGIN), point(ORIGIN+.1), color=GOLD, stroke_width=2.5)
            self.add(radius_line)
            geometry.add_updater(update_geometry)

        update(dots)
        dots.add_updater(update)
        self.play(clock.animate.set_value(duration), run_time=duration, rate_func=linear)
        dots.clear_updaters()
        geometry.clear_updaters()

    def conjugate(self, duration, cue):
        radius = 2.22
        self.add(Circle(radius=radius, color=INK, stroke_width=3).move_to(point(ORIGIN)))
        theta = ValueTracker(.56)
        glyphs = VGroup()
        self.add(glyphs)

        def update(group):
            z = radius*np.exp(1j*theta.get_value())
            conjugate = z.conjugate()
            items = [arrow(ORIGIN, ORIGIN+z, ICE)]
            if cue >= 11:
                items.extend([arrow(ORIGIN, ORIGIN+conjugate, GOLD),
                              DashedLine(point(ORIGIN+z), point(ORIGIN+conjugate), color=MUTED)])
            if cue == 12:
                items = [arrow(ORIGIN, ORIGIN+z, ICE),
                         arrow(ORIGIN+z, ORIGIN+z+conjugate, GOLD),
                         arrow(ORIGIN, ORIGIN+z+conjugate, GREEN)]
            group.become(VGroup(*items))

        labels = VGroup(equation("z", 0,.85).set_color(ICE),
                        equation(r"a^2/z", 0,.75).set_color(GOLD))
        self.add(labels)

        def update_labels(group):
            z = radius*np.exp(1j*theta.get_value())
            group[0].move_to(point(ORIGIN+z+.23j))
            endpoint = z+z.conjugate() if cue == 12 else z.conjugate()
            group[1].move_to(point(ORIGIN+endpoint-.3j))
            group[1].set_opacity(float(cue >= 11))

        glyphs.add_updater(update)
        labels.add_updater(update_labels)
        self.play(theta.animate.set_value(2.58 if cue != 12 else 1.24),
                  run_time=duration, rate_func=smooth)
        glyphs.clear_updaters()
        labels.clear_updaters()

    def velocity_reflection(self, duration):
        start = ORIGIN-1.65
        end = 1.65+1.45j
        self.add(arrow(start, end.conjugate()+1.6j, GOLD),
                 arrow(start, end, GREEN),
                 DashedLine(point(end), point(end.conjugate()+1.6j), color=MUTED),
                 equation(r"u+iv", 1.87,.85).set_color(GREEN).shift([2.43,0,0]),
                 equation(r"u-iv", -.26,.85).set_color(GOLD).shift([2.43,0,0]))
        self.wait(duration)

    def euler_demo(self, duration):
        self.add(flow_geometry(1.18))
        z = -3.05+.69j
        marks = VGroup(Dot(point(z+ORIGIN),radius=.085,color=ICE))
        segments = []
        for _ in range(9):
            next_z = z + .56*speed(z, 1.18, 1.1)
            segments.append(VGroup(arrow(z+ORIGIN, next_z+ORIGIN, GREEN, 4),
                                   Dot(point(next_z+ORIGIN), radius=.075,color=ICE)))
            z = next_z
        self.add(marks)
        for segment in segments:
            self.play(FadeIn(segment), run_time=.4)
        self.wait(duration - 3.6)

    def construct(self):
        timing = json.loads(Path(__file__).with_name("timing.json").read_text(encoding="utf-8"))
        # Representative shots can be rendered in isolation before the master.
        selected = os.environ.get("FLOW_REVIEW")
        indices = {int(v) for v in selected.split(",")} if selected else None
        ranges = (4, 7, 10, 15, 18, 23, 26, 27, 29)
        formulas = {
            3:POTENTIAL, 4:r"W(z)=Uz,\qquad z=x+iy", 5:r"W(z)=Ux+iUy",
            6:r"W'(z)=U", 7:POTENTIAL, 8:POTENTIAL, 9:POTENTIAL,
            10:r"|z|=a", 11:r"\frac{a^2}{z}=\bar z\quad (|z|=a)",
            12:r"(x+iy)+(x-iy)=2x", 13:r"\operatorname{Im}W(z)=0\quad (|z|=a)",
            14:r"\psi\big|_{|z|=a}=0", 15:DERIVATIVE,
            16:r"|\mathbf{v}(z)|=|W'(z)|", 17:r"|\mathbf{v}(z)|=|W'(z)|",
            18:DERIVATIVE, 19:r"z_n=x_n+iy_n", 20:r"W'(z)=u-iv",
            21:STEP, 22:STEP, 23:POTENTIAL, 24:POTENTIAL, 25:POTENTIAL,
            26:POTENTIAL, 27:POTENTIAL, 28:POTENTIAL,
        }
        for i, cue in enumerate(timing["cues"]):
            if indices is not None and i not in indices:
                continue
            duration = cue["end"] - cue["start"]
            section = next(j for j, end in enumerate(ranges) if i < end)
            self.clear()
            heading = text(TITLES[section], 6.54, 37)
            caption = text(cue["caption"], -5.85, 31)
            if caption.width > 6.95:
                caption.scale_to_fit_width(6.95)
            assert caption.get_bottom()[1] > -7.03 and caption.get_top()[1] < -4.65
            self.add(heading, grid(), caption)
            if i in formulas:
                self.add(equation(formulas[i], 5.13))
            details = {
                5:(r"\operatorname{Im}W=Uy\qquad W'(z)=U", -3.45),
                14:(r"\mathbf{v}\cdot\mathbf{n}=0", -3.45),
                20:(r"\overline{W'(z)}=u+iv", -3.45),
                24:(r"U:\ 0.6\longrightarrow1.8", -3.43),
                26:(r"W(z)\;\longrightarrow\;\overline{W'(z)}\;\longrightarrow\;z_{n+1}", -3.45),
                28:(r"\mathbf{v}(z)\;\leftrightarrow\;\overline{W'(z)}", -3.45),
            }
            if i in details:
                value, y = details[i]
                self.add(equation(value, y, 1.04))
            if i in (24,25):
                self.add(text("같은 경로, 달라지는 속력" if i == 24 else "균일 유동의 속력  U  고정",
                              4.37, 25, MUTED))
            if i == 27:
                self.add(text("비점성 · 비압축성 · 비회전 · 정상 유동", -3.5, 27, MUTED))
            if i in (10,11,12,13):
                self.conjugate(duration, i)
            elif i == 20:
                self.velocity_reflection(duration)
            elif i == 21:
                self.euler_demo(duration)
            else:
                radius = {0:0,1:0,2:1.15,3:1.15,4:0,5:0,6:0,7:0,8:.55,9:1.27,
                          14:1.27,24:.73,25:.73}.get(i,1.18)
                target_radius = {1:1.15,7:.55,8:1.27,25:1.55}.get(i)
                if i == 19:
                    self.add(equation(r"z_n", -3.45, .95).set_color(ICE))
                self.animate_flow(duration, radius, upstream=.6 if i==24 else 1,
                                  target_radius=target_radius, target_speed=1.8 if i==24 else None,
                                  solid=i not in (7,8,9), highlight=i in (7,8,9,14,25),
                                  heat=i in (16,17), vectors=i in (5,6,14),
                                  emphasize=i == 17)
