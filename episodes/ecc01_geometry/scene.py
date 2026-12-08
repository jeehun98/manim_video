"""A timed portrait explainer for the geometry behind ECDH."""
import json
import os
from math import sqrt
from pathlib import Path

import numpy as np
from manim import (
    Arc, Arrow, Axes, Create, DashedLine, Dot, FadeIn, FadeOut, Line, MovingCameraScene,
    NumberPlane, ParametricFunction, ReplacementTransform, RoundedRectangle, Text, Transform, VGroup,
    config, DOWN, LEFT, RIGHT, UP,
)

config.pixel_width = int(os.getenv("VIDEO_WIDTH", "1080"))
config.pixel_height = int(os.getenv("VIDEO_HEIGHT", "1920"))
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#101622"

BLUE, GREEN, GOLD, RED = "#62A5ED", "#4ED8AE", "#FFC66D", "#EF7777"
INK, MUTED, GRID = "#E0E5EC", "#9AAAC0", "#526072"
P = 17
G = (5, 1)
EQUATION = "y² = x³ + 2x + 2"
TITLE = "정보 보호의 기하학"
CUES = json.loads(Path(__file__).with_name("timing.json").read_text(encoding="utf-8"))


def cubic(x):
    return x**3 + 2*x + 2


def add(p, q):
    if p is None or q is None:
        return p if q is None else q
    x, y = p
    u, v = q
    if x == u and (y+v) % P == 0:
        return None
    numerator, denominator = (3*x*x+2, 2*y) if p == q else (v-y, u-x)
    slope = numerator * pow(denominator, -1, P) % P
    w = (slope*slope-x-u) % P
    return w, (slope*(x-w)-y) % P


POINTS = [(x, y) for x in range(P) for y in range(P) if (y*y-cubic(x)) % P == 0]
MULTIPLES = [None]
for _ in range(19):
    MULTIPLES.append(add(MULTIPLES[-1], G))


def label(text, y=0, size=39, color=INK, x=-.25, width=7):
    mob = Text(text, font="Malgun Gothic", font_size=size, color=color, line_spacing=.8)
    if mob.width > width:
        mob.scale_to_fit_width(width)
    return mob.move_to([x, y, 0])


def caption(text):
    lines = []
    current = ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if len(candidate) > 25 and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    lines.append(current)
    mob = label("\n".join(lines), -5.9, 31, width=7.1).set_z_index(10)
    if mob.height > 1.75:
        mob.scale_to_fit_height(1.75)
    return mob


def graph():
    axes = Axes(x_range=[-1.55, 2.35, 1], y_range=[-4.8, 4.8, 2],
                x_length=6.65, y_length=6.15, tips=False,
                axis_config={"color": GRID, "stroke_width": 2,
                             "include_ticks": False}).move_to(UP*.45 + LEFT*.25)
    roots = np.roots([1, 0, 2, 2])
    root = float(roots[np.isreal(roots)][0].real)
    # Parameterize by a square root of the distance from the leftmost point.
    def branch(t):
        x = root + t*t
        return axes.c2p(x, np.sign(t)*sqrt(max(0, cubic(x))))
    curve = ParametricFunction(branch, t_range=[-1.7, 1.7, .015],
                              color=BLUE, stroke_width=4)
    return axes, curve


def field(size=6.4, x=-.25, y=.35):
    grid = NumberPlane(x_range=[0,16,1], y_range=[0,16,1],
                       x_length=size, y_length=size, tips=False,
                       axis_config={"stroke_width": 1.25, "color": MUTED},
                       background_line_style={"stroke_color": GRID, "stroke_width": 1,
                                              "stroke_opacity": .55}).move_to([x,y,0])
    points = VGroup(*(Dot(grid.c2p(*p), radius=size*.012, color=BLUE) for p in POINTS))
    return grid, points


def node(text, x, y, color, w=2.75):
    box = RoundedRectangle(width=w, height=1.35, corner_radius=.17,
                           color=color, stroke_width=1.6, fill_color=color,
                           fill_opacity=.09).move_to([x,y,0])
    return VGroup(box, label(text,y,33,color,x,w-.27))


class EllipticCurveCryptography(MovingCameraScene):
    def construct(self):
        self.body = []
        self.sub = None
        self.heading = label(TITLE, 6.5, 47)
        self.add(self.heading, Line([-3.8,5.72,0],[3.3,5.72,0], color=GRID))
        actions = [
            self.opening, self.intro_add, self.question, self.real_plane,
            self.real_points, self.chord, self.reflection, self.tangent, self.real_repeat,
            self.switch, self.residues, self.field_points, self.field_add, self.base,
            self.walk, self.reverse_intro, self.forward, self.eight, self.cost,
            self.reverse, self.large, self.discrete, self.keys_intro, self.keys,
            self.parties, self.exchange, self.paths, self.merge, self.public, self.kdf,
            self.ecdh, self.close,
        ]
        for index, (cue, action) in enumerate(zip(CUES, actions, strict=True)):
            if self.sub is not None:
                self.remove(self.sub)
            self.sub = caption(cue["text"])
            self.add(self.sub)
            action()
            frames = round((cue["end"] - self.time) * config.frame_rate)
            if frames < 0:
                raise ValueError(f"Cue {index + 1} exceeds its allotted time")
            if frames:
                self.wait(frames / config.frame_rate)

    def show(self, *objects, run=.45):
        self.body.extend(objects)
        self.play(*(FadeIn(obj) for obj in objects), run_time=run)

    def clear(self, *keep):
        discard = [obj for obj in self.body if obj not in keep]
        if discard:
            self.play(*(FadeOut(obj) for obj in discard), run_time=.35)
        self.body = list(keep)

    def opening(self):
        self.eq = label(EQUATION, 4.65, 56)
        self.axes, self.curve = graph()
        self.show(self.eq, self.axes)
        self.body.append(self.curve)
        self.play(Create(self.curve), run_time=1.15)

    def intro_add(self):
        self.show(Dot(self.axes.c2p(0, sqrt(2)), color=GREEN),
                  Dot(self.axes.c2p(1, sqrt(5)), color=GOLD),
                  label("곡선 위의 점을 더한다", -3.6, 37, GREEN))

    def question(self):
        self.show(label("기하학은 어떻게 정보를 보호할까?", -4.45, 31, GOLD))

    def real_plane(self):
        self.clear(self.eq, self.axes, self.curve)
        self.show(label("실수 위의 타원곡선", -3.65, 29, MUTED))

    def mark(self, x, y, name, color=GREEN, offset=UP*.3):
        at = self.axes.c2p(x, y)
        return VGroup(Dot(at, color=color), label(name, size=29, color=color).move_to(at+offset))

    def real_points(self):
        self.real_marks = VGroup(self.mark(0,sqrt(2),"P"),self.mark(1,sqrt(5),"Q"))
        self.show(self.real_marks)

    def chord(self):
        m = sqrt(5)-sqrt(2)
        self.sx = m*m-1
        self.sy = sqrt(2)+m*self.sx
        chord = Line(self.axes.c2p(-1.25,sqrt(2)-1.25*m),
                     self.axes.c2p(2,sqrt(2)+2*m), color=INK, stroke_width=2)
        self.body.append(chord)
        self.play(Create(chord), run_time=.8)
        self.show(self.mark(self.sx,self.sy,"S",GOLD,LEFT*.3+UP*.27))

    def reflection(self):
        a = self.axes.c2p(self.sx,self.sy)
        b = self.axes.c2p(self.sx,-self.sy)
        self.show(DashedLine(a,b,color=GOLD),
                  self.mark(self.sx,-self.sy,"R",GOLD,DOWN*.34),
                  label("P + Q = R", -4.4, 47, GOLD))

    def tangent(self):
        self.clear(self.eq,self.axes,self.curve)
        slope = 1/sqrt(2)
        p = self.mark(0,sqrt(2),"P")
        start = self.axes.c2p(-1.25,sqrt(2)-1.25*slope)
        end = self.axes.c2p(2,sqrt(2)+2*slope)
        self.show(p)
        moving = Line(self.axes.c2p(-1.25,sqrt(2)-1.25*(sqrt(5)-sqrt(2))),
                      self.axes.c2p(2,sqrt(2)+2*(sqrt(5)-sqrt(2))),color=INK)
        self.show(moving,self.mark(1,sqrt(5),"Q"))
        q = self.body[-1]
        self.play(Transform(moving,Line(start,end,color=GOLD)),
                  q.animate.shift(self.axes.c2p(0,sqrt(2))-self.axes.c2p(1,sqrt(5)))
                  .set_opacity(0), run_time=1.45)
        y = sqrt(2)+.5*slope
        self.show(DashedLine(self.axes.c2p(.5,y), self.axes.c2p(.5,-y), color=GOLD),
                  self.mark(.5,-y,"2P",GOLD,DOWN*.34))

    def real_repeat(self):
        self.show(label("P  →  2P  →  3P  →  …", -4.1, 46, GOLD))

    def switch(self):
        self.clear(self.eq,self.axes,self.curve)
        self.show(label("실수  ℝ   →   유한체  𝔽₁₇", -3.9, 42, GOLD))

    def residues(self):
        self.clear(self.eq,self.axes,self.curve)
        self.grid, self.dots = field()
        self.play(ReplacementTransform(self.axes,self.grid), FadeOut(self.curve), run_time=1.35)
        self.body = [self.eq,self.grid]
        self.play(Transform(self.eq,label("y² ≡ x³ + 2x + 2  (mod 17)",4.65,44)), run_time=.6)
        self.mod = label("0, 1, …, 16   ·   17 ≡ 0", -3.8, 40)
        self.show(self.mod)

    def field_points(self):
        self.clear(self.eq,self.grid)
        test = label("G = (5, 1)     1² ≡ 137 ≡ 1", -3.73, 36, GOLD)
        self.show(test,Dot(self.grid.c2p(*G),radius=.13,color=GREEN))
        self.show(self.dots,label("289개 후보 중 아핀 해 18개", -4.45, 30, MUTED),run=.85)

    def field_add(self):
        self.clear(self.eq,self.grid,self.dots)
        self.show(label("G + G = 2G = (6, 3)", -4.1, 42, GREEN))
        self.show(Dot(self.grid.c2p(*G),radius=.13,color=GREEN),
                  Dot(self.grid.c2p(*MULTIPLES[2]),radius=.13,color=GOLD))

    def base(self):
        self.clear(self.eq,self.grid,self.dots)
        self.show(Dot(self.grid.c2p(*G),radius=.14,color=GREEN))
        self.counter = label("G = (5, 1)", -4.15, 43, GREEN)
        self.show(self.counter)

    def walk(self):
        for i in range(2,14):
            prior,next_point = MULTIPLES[i-1:i+1]
            trail = DashedLine(self.grid.c2p(*prior),self.grid.c2p(*next_point),
                               color=GOLD,stroke_opacity=.55)
            point = Dot(self.grid.c2p(*next_point),radius=.095,color=GOLD)
            target = label(f"{i}G = {next_point}", -4.15, 43, GOLD)
            self.body.extend([trail,point])
            self.play(Create(trail),FadeIn(point),Transform(self.counter,target),run_time=.35)

    def reverse_intro(self):
        self.clear()
        self.show(label("점과 정수에서 결과점으로",2.55,41))

    def forward(self):
        self.show(label("G   ── k배 ──▶   Q = kG",.35,48,GREEN))

    def eight(self):
        self.clear()
        self.show(label("반복 덧셈",3.45,42,BLUE),
                  label("G → 2G → 3G → 4G",2.3,34),
                  label("→ 5G → 6G → 7G → 8G",1.57,34),
                  label("7회",.65,39,BLUE))
        self.show(label("배가 연산",-1.03,42,GREEN),
                  label("G → 2G → 4G → 8G",-2.15,44),
                  label("3회",-3.3,39,GREEN))

    def cost(self):
        self.clear()
        self.show(label("1024G를 계산한다면",3.28,44))
        for y,color,name,count,length in [(1.4,BLUE,"반복 덧셈","1023회",6),(-.7,GREEN,"배가 연산","10회",.15)]:
            self.show(label(name,y,34,color,x=-2.2),label(count,y,38,color,x=2.05),
                      Line([-3.25,y-.65,0],[-3.25+length,y-.65,0],stroke_width=12,color=color))
        self.show(label("일반적인 k배  ·  배가와 덧셈", -2.88,34),
                  label("O(k)   →   O(log k)", -4,42,GREEN))

    def reverse(self):
        self.clear()
        self.show(node("출발점 G",-2.48,1.87,GREEN,2.25),
                  node("결과점 Q",1.98,1.87,GOLD,2.25),
                  Arrow([-1.27,1.87,0],[.78,1.87,0],color=GREEN,buff=0),
                  label("k배",2.65,31,GREEN),
                  label("◀ ┄ ┄ ┄   k = ?   ┄ ┄ ┄",-0.05,43,RED))

    def large(self):
        examples = []
        for center, prime in [(-2.1,17),(1.6,97)]:
            plane = NumberPlane(x_range=[0,prime-1,(prime-1)//8],
                                y_range=[0,prime-1,(prime-1)//8], x_length=2.25,y_length=2.25,
                                tips=False,axis_config={"stroke_width": 1, "color": GRID},
                                background_line_style={"stroke_color": GRID, "stroke_width": 1,
                                                       "stroke_opacity": .4}).move_to([center,-1.75,0])
            points = VGroup(*(Dot(plane.c2p(x,y),radius=.04 if prime == 17 else .023,color=BLUE)
                              for x in range(prime) for y in range(prime) if (y*y-cubic(x)) % prime == 0))
            examples.extend([plane,points,label(f"mod {prime}의 해", -3.14, 23, MUTED, center)])
        self.show(*examples)

    def discrete(self):
        self.show(label("타원곡선 이산로그 문제",-3.72,40,GOLD))

    def keys_intro(self):
        self.clear()
        self.show(label("타원곡선의 키 쌍",3.5,42))

    def keys(self):
        self.show(node("개인키  k",-.25,1.58,GREEN),
                  Arrow([-.25,.83,0],[-.25,-.62,0],buff=0,color=MUTED),
                  label("G의 k배",.12,30,x=1.28),
                  node("공개키  Q = kG",-.25,-1.5,BLUE,4.65))

    def parties(self):
        self.clear()
        self.party = []
        for x,color,name,k in [(-2.08,BLUE,"Alice",3),(1.58,GREEN,"Bob",5)]:
            grid,dots = field(3.12,x,.48)
            point = MULTIPLES[k]
            packet = VGroup(grid,dots,Dot(grid.c2p(*point),color=color,radius=.12),
                            label(name,3.77,43,color,x),
                            label(f"개인키  {k}",2.95,29,color,x),
                            label(f"{k}G = {point}",-1.52,30,color,x,3.25))
            self.party.append((grid,packet))
        self.show(*(packet for _,packet in self.party))

    def exchange(self):
        self.exchange_arrows = [
            Arrow([-2.1,-2.55,0],[1.58,-2.55,0],color=BLUE,buff=0),
            Arrow([1.58,-3.45,0],[-2.1,-3.45,0],color=GREEN,buff=0),
            label("A", -2.55,29,BLUE,x=-2.63), label("B",-3.45,29,GREEN,x=2.1)]
        self.show(*self.exchange_arrows)

    def paths(self):
        self.clear(*(packet for _,packet in self.party))
        self.paths_on_screen = []
        for (grid,_),k,count,color,alias in zip(self.party,[5,3],[3,5],[BLUE,GREEN],["3B","5A"]):
            x = grid.get_center()[0]
            objects = [label(alias,-2.65,41,color,x)]
            for j in range(1,count):
                a,b = MULTIPLES[j*k], MULTIPLES[(j+1)*k]
                objects.append(DashedLine(grid.c2p(*a),grid.c2p(*b),color=color,stroke_width=3))
            objects.append(Dot(grid.c2p(*MULTIPLES[15]),color=GOLD,radius=.13))
            self.paths_on_screen.append(VGroup(*objects))
        self.show(*self.paths_on_screen)

    def merge(self):
        self.show(label("3(5G) = 5(3G) = 15G", -3.65, 43, GOLD))
        target_grid,target_dots = field(5.6)
        shared = MULTIPLES[15]
        self.play(*(FadeOut(obj) for obj in self.paths_on_screen),
                  *(packet.animate.shift((target_grid.get_center()-grid.get_center()))
                    .set_opacity(.2) for grid,packet in self.party), run_time=1.05)
        self.clear()
        self.show(target_grid,target_dots,Dot(target_grid.c2p(*shared),color=GOLD,radius=.14),
                  label("3(5G) = 5(3G) = 15G",4.12,46,GOLD),
                  label(f"S = {shared}",-3.35,45,GOLD))

    def public(self):
        self.clear()
        self.show(node("Alice   A = 3G",-2.2,2.22,BLUE,3.35),
                  node("Bob   B = 5G",1.71,2.22,GREEN,3.35),
                  label("공개 채널   G, A, B",.55,37,MUTED),
                  label("공유점   S = 15G",-1.1,46,GOLD))

    def kdf(self):
        self.show(label("공유점  →  키 유도 함수  →  비밀키",-3.25,37,GREEN))

    def ecdh(self):
        self.show(label("타원곡선 디피–헬만 키 교환",-4.32,32))

    def close(self):
        self.clear()
        axes,curve = graph()
        grid,dots = field(5.7)
        dots.set_opacity(.35)
        lock = VGroup(
            Arc(radius=.29,start_angle=0,angle=np.pi,color=GOLD,stroke_width=4)
            .move_arc_center_to([-.25,.78,0]),
            RoundedRectangle(width=.86,height=.66,corner_radius=.12,color=GOLD,stroke_width=4,
                             fill_color=config.background_color,fill_opacity=1).move_to([-.25,.45,0]),
            Dot([-.25,.45,0],radius=.052,color=GOLD),
        )
        self.show(axes,curve,dots,label(EQUATION,4.62,54),lock,
                  label("방정식에서 키 교환까지",-3.48,43,GOLD))
